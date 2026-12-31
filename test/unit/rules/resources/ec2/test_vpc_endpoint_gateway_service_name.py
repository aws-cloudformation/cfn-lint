"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.ectwo.VpcEndpointGatewayServiceName import (
    VpcEndpointGatewayServiceName,
)


@pytest.fixture(scope="module")
def rule():
    rule = VpcEndpointGatewayServiceName()
    yield rule


@pytest.fixture
def template():
    return {
        "Parameters": {"Service": {"Type": "String"}},
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
        },
        "Resources": {},
    }


def _error(service, instance, path=("ServiceName",)):
    return ValidationError(
        f"{service!r} does not offer a Gateway VPC endpoint. "
        "Gateway endpoints are available for 'dynamodb', 's3', 's3express'; "
        "use 'VpcEndpointType' 'Interface' for other services",
        path=deque(path),
        instance=instance,
        rule=VpcEndpointGatewayServiceName(),
    )


_sub_sqs = {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"}
_vpce_svc = "com.amazonaws.vpce.us-east-1.vpce-svc-0123456789abcdef0"


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            "Gateway services",
            {"VpcEndpointType": "Gateway", "ServiceName": "com.amazonaws.us-east-1.s3"},
            [],
        ),
        (
            "DynamoDB with Fn::Sub",
            {
                "VpcEndpointType": "Gateway",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.dynamodb"},
            },
            [],
        ),
        (
            "S3 Express with the default type",
            {"ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.s3express"}},
            [],
        ),
        (
            "China Regions prefix",
            {"ServiceName": "cn.com.amazonaws.cn-north-1.s3"},
            [],
        ),
        (
            "Interface endpoint for another service",
            {"VpcEndpointType": "Interface", "ServiceName": _sub_sqs},
            [],
        ),
        (
            "Gateway load balancer endpoint",
            {
                "VpcEndpointType": "GatewayLoadBalancer",
                "ServiceName": _vpce_svc,
            },
            [],
        ),
        (
            "Endpoint service name is not an AWS service",
            {"ServiceName": _vpce_svc},
            [],
        ),
        (
            "Other provider name",
            {"ServiceName": "aws.sagemaker.us-east-1.notebook"},
            [],
        ),
        (
            "Unresolved type",
            {"VpcEndpointType": {"Ref": "Type"}, "ServiceName": _sub_sqs},
            [],
        ),
        (
            "Unresolved service",
            {"VpcEndpointType": "Gateway", "ServiceName": {"Ref": "Service"}},
            [],
        ),
        (
            "Service part from a parameter",
            {
                "VpcEndpointType": "Gateway",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.${Service}"},
            },
            [],
        ),
        (
            "Service part from a function in the variable map",
            {
                "ServiceName": {
                    "Fn::Sub": [
                        "com.amazonaws.${AWS::Region}.${Service}",
                        {"Service": {"Ref": "Service"}},
                    ]
                },
            },
            [],
        ),
        (
            "Fn::Join is not read",
            {
                "ServiceName": {
                    "Fn::Join": [
                        "",
                        ["com.amazonaws.", {"Ref": "AWS::Region"}, ".sqs"],
                    ]
                },
            },
            [],
        ),
        (
            "Bad Fn::Sub forms",
            {"ServiceName": {"Fn::Sub": [{"Ref": "A"}]}},
            [],
        ),
        (
            "Bad Fn::Sub variable map",
            {"ServiceName": {"Fn::Sub": ["com.amazonaws.${AWS::Region}.sqs", []]}},
            [],
        ),
        (
            "Not an object",
            [],
            [],
        ),
        (
            "Not a string",
            {"ServiceName": 1},
            [],
        ),
        (
            "No service name",
            {"VpcEndpointType": "Gateway"},
            [],
        ),
        (
            "Gateway endpoint for SQS",
            {
                "VpcEndpointType": "Gateway",
                "ServiceName": "com.amazonaws.us-east-1.sqs",
            },
            [_error("sqs", "com.amazonaws.us-east-1.sqs")],
        ),
        (
            "Default type is Gateway",
            {"ServiceName": _sub_sqs},
            [_error("sqs", _sub_sqs)],
        ),
        (
            "Type removed with AWS::NoValue is Gateway",
            {"VpcEndpointType": {"Ref": "AWS::NoValue"}, "ServiceName": _sub_sqs},
            [_error("sqs", _sub_sqs)],
        ),
        (
            "Service part with dots",
            {"ServiceName": "com.amazonaws.us-east-1.ecr.dkr"},
            [_error("ecr.dkr", "com.amazonaws.us-east-1.ecr.dkr")],
        ),
        (
            "Service part from the variable map",
            {
                "ServiceName": {
                    "Fn::Sub": [
                        "com.amazonaws.${AWS::Region}.${Service}",
                        {"Service": "sqs"},
                    ]
                },
            },
            [
                _error(
                    "sqs",
                    {
                        "Fn::Sub": [
                            "com.amazonaws.${AWS::Region}.${Service}",
                            {"Service": "sqs"},
                        ]
                    },
                )
            ],
        ),
        (
            "One branch of Fn::If",
            {
                "VpcEndpointType": "Gateway",
                "ServiceName": {
                    "Fn::If": [
                        "IsUsEast1",
                        "com.amazonaws.us-east-1.s3",
                        _sub_sqs,
                    ]
                },
            },
            [_error("sqs", _sub_sqs, ("ServiceName", "Fn::If", 2))],
        ),
        (
            "Type and service picked by the same condition",
            {
                "VpcEndpointType": {"Fn::If": ["IsUsEast1", "Interface", "Gateway"]},
                "ServiceName": {
                    "Fn::If": [
                        "IsUsEast1",
                        _sub_sqs,
                        "com.amazonaws.us-west-2.s3",
                    ]
                },
            },
            [],
        ),
        (
            "Gateway type with a service from the other branch",
            {
                "VpcEndpointType": {"Fn::If": ["IsUsEast1", "Gateway", "Interface"]},
                "ServiceName": {
                    "Fn::If": [
                        "IsUsEast1",
                        _sub_sqs,
                        "com.amazonaws.us-west-2.s3",
                    ]
                },
            },
            [_error("sqs", _sub_sqs, ("ServiceName", "Fn::If", 1))],
        ),
    ],
)
def test_validate(name, instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Test {name!r} expected {expected!r} got {errs!r}"


@pytest.mark.parametrize(
    "name,properties,expected",
    [
        (
            "Gateway endpoint for SQS",
            {"VpcEndpointType": "Gateway", "ServiceName": _sub_sqs},
            ["W3067"],
        ),
        (
            "Gateway endpoint for S3",
            {
                "VpcEndpointType": "Gateway",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.s3"},
            },
            [],
        ),
        (
            "Interface endpoint for SQS",
            {
                "VpcEndpointType": "Interface",
                "ServiceName": _sub_sqs,
                "SubnetIds": [{"Ref": "Subnet"}],
            },
            [],
        ),
    ],
)
def test_lint(name, properties, expected):
    template = {
        "Resources": {
            "Vpc": {
                "Type": "AWS::EC2::VPC",
                "Properties": {"CidrBlock": "10.0.0.0/16"},
            },
            "Subnet": {
                "Type": "AWS::EC2::Subnet",
                "Properties": {"VpcId": {"Ref": "Vpc"}, "CidrBlock": "10.0.0.0/24"},
            },
            "Endpoint": {
                "Type": "AWS::EC2::VPCEndpoint",
                "Properties": {"VpcId": {"Ref": "Vpc"}, **properties},
            },
        },
    }
    matches = lint(json.dumps(template), regions=["us-east-1"])

    assert [m.rule.id for m in matches] == expected, f"Test {name!r} got {matches!r}"
