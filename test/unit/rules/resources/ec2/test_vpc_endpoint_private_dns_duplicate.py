"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.ectwo.VpcEndpointPrivateDnsDuplicate import (
    VpcEndpointPrivateDnsDuplicate,
)


@pytest.fixture(scope="module")
def rule():
    rule = VpcEndpointPrivateDnsDuplicate()
    yield rule


@pytest.fixture
def template():
    return {
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "IsUsWest2": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-2"]},
        },
        "Resources": {},
    }


@pytest.mark.parametrize(
    "name,instance,starting_endpoints,expected",
    [
        (
            "Valid first endpoint in VPC",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid with unresolvable VpcId function",
            {
                "VpcId": {"Fn::Select": [0, ["vpc-123"]]},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid with unresolvable ServiceName function",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Select": [0, ["svc"]]},
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid with non-dict non-string VpcId",
            {
                "VpcId": 123,
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid with GetAtt VpcId",
            {
                "VpcId": {"Fn::GetAtt": ["MyResource", "VpcId"]},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid with Fn::Sub list form ServiceName",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {
                    "Fn::Sub": ["com.amazonaws.${Region}.sqs", {"Region": "us-east-1"}]
                },
                "PrivateDnsEnabled": True,
            },
            {},
            [],
        ),
        (
            "Valid same service different VPC",
            {
                "VpcId": {"Ref": "Vpc2"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc1", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [],
        ),
        (
            "Valid different service same VPC",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sns"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [],
        ),
        (
            "Valid different service via Fn::GetAtt list form",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::GetAtt": ["ServiceNames", "SqsName"]},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "GetAtt:ServiceNames.StsName"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [],
        ),
        (
            "Valid different service via Fn::Sub variable map",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {
                    "Fn::Sub": [
                        "com.amazonaws.${AWS::Region}.${Service}",
                        {"Service": "sqs"},
                    ]
                },
                "PrivateDnsEnabled": True,
            },
            {
                (
                    "Ref:Vpc",
                    'Sub:com.amazonaws.${AWS::Region}.${Service}:{"Service": "sts"}',
                ): [(["Resources", "Endpoint1"], {})],
            },
            [],
        ),
        (
            "Invalid duplicate via Fn::GetAtt list form",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::GetAtt": ["ServiceNames", "StsName"]},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "GetAtt:ServiceNames.StsName"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Invalid duplicate via Fn::Sub variable map",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {
                    "Fn::Sub": [
                        "com.amazonaws.${AWS::Region}.${Service}",
                        {"Service": "sts"},
                    ]
                },
                "PrivateDnsEnabled": True,
            },
            {
                (
                    "Ref:Vpc",
                    'Sub:com.amazonaws.${AWS::Region}.${Service}:{"Service": "sts"}',
                ): [(["Resources", "Endpoint1"], {})],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Valid PrivateDnsEnabled is false",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": False,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [],
        ),
        (
            "Valid Gateway type duplicate",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Gateway",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.s3"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.s3"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [],
        ),
        (
            "Valid with mutually exclusive conditions via Fn::If on PrivateDns",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": {"Fn::If": ["IsUsWest2", True, False]},
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (
                        ["Resources", "Endpoint1"],
                        {"IsUsEast1": True, "IsUsWest2": False},
                    ),
                ],
            },
            [],
        ),
        (
            "Valid with Fn::If on VpcId resolving to different VPCs",
            {
                "VpcId": {"Fn::If": ["IsUsEast1", {"Ref": "Vpc1"}, {"Ref": "Vpc2"}]},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc1", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (
                        ["Resources", "Endpoint1"],
                        {"IsUsEast1": True},
                    ),
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Valid with PrivateDnsEnabled via Fn::If resolving to false",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": {"Fn::If": ["IsUsEast1", False, True]},
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (
                        ["Resources", "Endpoint1"],
                        {"IsUsEast1": True},
                    ),
                ],
            },
            [],
        ),
        (
            "Invalid with same conditions on both endpoints",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (
                        ["Resources", "Endpoint1"],
                        {"IsUsEast1": True},
                    ),
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Invalid duplicate same service same VPC",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Invalid with Fn::If on ServiceName matching saved in same condition",
            {
                "VpcId": {"Ref": "Vpc"},
                "VpcEndpointType": "Interface",
                "ServiceName": {
                    "Fn::If": [
                        "IsUsEast1",
                        {"Fn::Sub": "com.amazonaws.${AWS::Region}.sqs"},
                        {"Fn::Sub": "com.amazonaws.${AWS::Region}.sns"},
                    ]
                },
                "PrivateDnsEnabled": True,
            },
            {
                ("Ref:Vpc", "Sub:com.amazonaws.${AWS::Region}.sqs"): [
                    (
                        ["Resources", "Endpoint1"],
                        {"IsUsEast1": True},
                    ),
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
        (
            "Invalid duplicate with hardcoded VPC ID",
            {
                "VpcId": "vpc-12345678",
                "VpcEndpointType": "Interface",
                "ServiceName": "com.amazonaws.us-east-1.execute-api",
                "PrivateDnsEnabled": True,
            },
            {
                ("vpc-12345678", "com.amazonaws.us-east-1.execute-api"): [
                    (["Resources", "Endpoint1"], {})
                ],
            },
            [
                ValidationError(
                    (
                        "Only one Interface VPC Endpoint per service "
                        "can have 'PrivateDnsEnabled' set to true in "
                        "a VPC. A second endpoint will fail to create "
                        "due to a conflicting private DNS domain."
                    ),
                    rule=VpcEndpointPrivateDnsDuplicate(),
                )
            ],
        ),
    ],
)
def test_validate(name, instance, starting_endpoints, expected, rule, validator):
    rule._endpoints = starting_endpoints
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, (
        f"Expected test {name!r} to have {expected!r} but got {errs!r}"
    )


def _endpoint(condition):
    return {
        "Type": "AWS::EC2::VPCEndpoint",
        "Condition": condition,
        "Properties": {
            "VpcEndpointType": "Interface",
            "PrivateDnsEnabled": True,
            "VpcId": {"Ref": "Vpc"},
            "ServiceName": {"Fn::Sub": "com.amazonaws.${AWS::Region}.ssm"},
            "SubnetIds": [{"Ref": "Subnet"}],
        },
    }


@pytest.mark.parametrize(
    "name,west_flags,expected",
    [
        (
            "Mapping makes exactly one endpoint condition true per region",
            {"CreateEndpointA": "false", "CreateEndpointB": "true"},
            [],
        ),
        (
            "Mapping makes both endpoint conditions true in a region",
            {"CreateEndpointA": "true", "CreateEndpointB": "true"},
            ["E3064"],
        ),
    ],
)
def test_find_in_map_conditions(name, west_flags, expected):
    template = {
        "Mappings": {
            "RegionConfig": {
                "us-east-1": {"CreateEndpointA": "true", "CreateEndpointB": "false"},
                "us-west-2": west_flags,
            }
        },
        "Conditions": {
            key: {
                "Fn::Equals": [
                    {"Fn::FindInMap": ["RegionConfig", {"Ref": "AWS::Region"}, key]},
                    "true",
                ]
            }
            for key in ["CreateEndpointA", "CreateEndpointB"]
        },
        "Resources": {
            "Vpc": {
                "Type": "AWS::EC2::VPC",
                "Properties": {"CidrBlock": "10.0.0.0/16"},
            },
            "Subnet": {
                "Type": "AWS::EC2::Subnet",
                "Properties": {"VpcId": {"Ref": "Vpc"}, "CidrBlock": "10.0.0.0/24"},
            },
            "EndpointA": _endpoint("CreateEndpointA"),
            "EndpointB": _endpoint("CreateEndpointB"),
        },
    }
    matches = lint(json.dumps(template), regions=["us-east-1", "us-west-2"])

    assert [match.rule.id for match in matches] == expected, (
        f"Test {name!r} failed with {matches!r}"
    )


def _endpoint_with_service(service_name):
    return {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
            "VpcEndpointType": "Interface",
            "PrivateDnsEnabled": True,
            "VpcId": {"Ref": "Vpc"},
            "ServiceName": service_name,
            "SubnetIds": [{"Ref": "Subnet"}],
        },
    }


@pytest.mark.parametrize(
    "name,service_name_b,expected",
    [
        (
            "Empty variable map keys the same as the plain string form",
            {"Fn::Sub": ["com.amazonaws.${AWS::Region}.sts", {}]},
            {"E3064"},
        ),
        (
            "Map holding only variables the string does not use keys the same",
            {"Fn::Sub": ["com.amazonaws.${AWS::Region}.sts", {"Unused": "x"}]},
            {"W1019", "E3064"},
        ),
        (
            "Map with a used variable resolving to a different service stays distinct",
            {
                "Fn::Sub": [
                    "com.amazonaws.${AWS::Region}.${Service}",
                    {"Service": "sqs"},
                ]
            },
            set(),
        ),
    ],
)
def test_sub_list_variable_map(name, service_name_b, expected):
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
            "EndpointA": _endpoint_with_service(
                {"Fn::Sub": "com.amazonaws.${AWS::Region}.sts"}
            ),
            "EndpointB": _endpoint_with_service(service_name_b),
        },
    }
    matches = lint(json.dumps(template), regions=["us-east-1"])

    assert {match.rule.id for match in matches} == expected, (
        f"Test {name!r} failed with {matches!r}"
    )


@pytest.mark.parametrize(
    "name,value,expected",
    [
        ("String", "vpc-123", "vpc-123"),
        ("Non-dict non-string", 123, None),
        ("Unknown function", {"Fn::Select": [0, ["a"]]}, None),
        ("Dict that is not a function", {"a": "b", "c": "d"}, None),
        ("Ref", {"Ref": "Vpc"}, "Ref:Vpc"),
        ("GetAtt as string", {"Fn::GetAtt": "Vpc.VpcId"}, "GetAtt:Vpc.VpcId"),
        ("GetAtt as list", {"Fn::GetAtt": ["Vpc", "VpcId"]}, "GetAtt:Vpc.VpcId"),
        (
            "GetAtt with different attributes",
            {"Fn::GetAtt": ["Vpc", "CidrBlock"]},
            "GetAtt:Vpc.CidrBlock",
        ),
        ("Sub as string", {"Fn::Sub": "a.${B}"}, "Sub:a.${B}"),
        ("Sub empty list", {"Fn::Sub": []}, None),
        ("Sub list with only a string", {"Fn::Sub": ["a.${B}"]}, "Sub:a.${B}"),
        ("Sub with empty map", {"Fn::Sub": ["a.${B}", {}]}, "Sub:a.${B}"),
        (
            "Sub with unreferenced variable",
            {"Fn::Sub": ["a.${B}", {"C": "x"}]},
            "Sub:a.${B}",
        ),
        (
            "Sub with referenced variable",
            {"Fn::Sub": ["a.${B}", {"B": "x", "C": "y"}]},
            'Sub:a.${B}:{"B": "x"}',
        ),
        (
            "Sub with non-dict second item",
            {"Fn::Sub": ["a.${B}", "x"]},
            'Sub:a.${B}:"x"',
        ),
        (
            "Sub with non-string first item",
            {"Fn::Sub": [{"Ref": "A"}, {"B": "x"}]},
            "Sub:{'Ref': 'A'}:{\"B\": \"x\"}",
        ),
    ],
)
def test_resolve_key(name, value, expected):
    assert VpcEndpointPrivateDnsDuplicate._resolve_key(value) == expected, (
        f"Test {name!r} failed"
    )
