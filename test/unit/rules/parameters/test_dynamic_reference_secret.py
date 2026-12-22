"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.config import ManualArgs
from cfnlint.context import Path, create_context_for_template
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.parameters.DynamicReferenceSecret import DynamicReferenceSecret
from cfnlint.template import Template


@pytest.fixture(scope="module")
def rule():
    rule = DynamicReferenceSecret()
    yield rule


@pytest.fixture(scope="module")
def cfn():
    return Template(
        "",
        {
            "Parameters": {
                "MyParameter": {
                    "Type": "String",
                }
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )


@pytest.fixture(scope="module")
def context(cfn):
    return create_context_for_template(cfn)


@pytest.mark.parametrize(
    "name,instance,path,expected",
    [
        (
            "REFing a parameter without a string",
            [],
            deque([]),
            [],
        ),
        (
            "REFing a resource=",
            "MyResource",
            deque([]),
            [],
        ),
        (
            "REFing a parameter",
            "MyParameter",
            deque([]),
            [
                ValidationError(
                    "Use dynamic references over parameters for secrets",
                    rule=DynamicReferenceSecret(),
                )
            ],
        ),
        (
            "REFing a parameter in a sub",
            "MyParameter",
            deque(["Fn::Sub"]),
            [],
        ),
    ],
)
def test_validate(name, instance, path, expected, rule, context, cfn):
    validator = CfnTemplateValidator(context=context.evolve(path=Path(path)), cfn=cfn)
    errs = list(rule.validate(validator, {}, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


@pytest.mark.parametrize(
    "resource_type,properties",
    [
        (
            "AWS::DocDB::DBCluster",
            {
                "MasterUsername": "example",
                "MasterUserPassword": {"Ref": "MyParameter"},
            },
        ),
        (
            "AWS::OpenSearchService::Domain",
            {
                "AdvancedSecurityOptions": {
                    "MasterUserOptions": {
                        "MasterUserPassword": {"Ref": "MyParameter"},
                    },
                },
            },
        ),
        (
            "AWS::AmazonMQ::Broker",
            {
                "Users": [
                    {
                        "Username": "example",
                        "Password": {"Ref": "MyParameter"},
                    }
                ],
            },
        ),
        (
            "AWS::ElasticLoadBalancingV2::Listener",
            {
                "DefaultActions": [
                    {
                        "Type": "authenticate-oidc",
                        "AuthenticateOidcConfig": {
                            "ClientSecret": {"Ref": "MyParameter"},
                        },
                    }
                ],
            },
        ),
    ],
)
def test_secret_properties(resource_type, properties):
    template = {
        "Parameters": {"MyParameter": {"Type": "String", "NoEcho": True}},
        "Resources": {"MyResource": {"Type": resource_type, "Properties": properties}},
    }
    matches = lint(json.dumps(template), config=ManualArgs(regions=["us-east-1"]))
    assert [m.rule.id for m in matches if m.rule.id == "W1011"] == ["W1011"]


@pytest.mark.parametrize(
    "properties",
    [
        {"MasterUserPassword": "{{resolve:secretsmanager:example:SecretString:pw}}"},
        {
            "MasterUserPassword": {
                "Fn::Sub": "{{resolve:secretsmanager:${MyParameter}}}"
            }
        },
        {"MasterUserPassword": {"Ref": "AWS::NoValue"}},
        {"MasterUsername": {"Ref": "MyParameter"}},
        {},
    ],
)
def test_secret_properties_silent(properties):
    template = {
        "Parameters": {"MyParameter": {"Type": "String"}},
        "Resources": {
            "MyResource": {"Type": "AWS::DocDB::DBCluster", "Properties": properties}
        },
    }
    matches = lint(json.dumps(template), config=ManualArgs(regions=["us-east-1"]))
    assert [m for m in matches if m.rule.id == "W1011"] == []
