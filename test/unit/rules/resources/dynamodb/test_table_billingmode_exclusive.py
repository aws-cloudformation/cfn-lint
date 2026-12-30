"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.dynamodb.TableBillingModeExclusive import (
    TableBillingModeExclusive,
)


@pytest.fixture(scope="module")
def rule():
    rule = TableBillingModeExclusive()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "BillingMode": "PAY_PER_REQUEST",
            },
            [],
        ),
        (
            [],  # wrong type
            [],
        ),
        (
            {
                "BillingMode": "PROVISIONED",
                "ProvisionedThroughput": {
                    "WriteCapacityUnits": 5,
                    "ReadCapacityUnits": 5,
                },
            },
            [],
        ),
        (
            {
                "BillingMode": "PAY_PER_REQUEST",
                "ProvisionedThroughput": {
                    "WriteCapacityUnits": 0,
                    "ReadCapacityUnits": 0,
                },
            },
            [],
        ),
        (
            {
                "BillingMode": "PAY_PER_REQUEST",
                "ProvisionedThroughput": {
                    "WriteCapacityUnits": 5,
                    "ReadCapacityUnits": 5,
                },
            },
            [
                ValidationError(
                    "0 was expected",
                    rule=TableBillingModeExclusive(),
                    path=deque(["ProvisionedThroughput", "ReadCapacityUnits"]),
                    validator="const",
                    schema_path=deque(
                        [
                            "then",
                            "properties",
                            "ProvisionedThroughput",
                            "properties",
                            "ReadCapacityUnits",
                            "const",
                        ]
                    ),
                ),
            ],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"


def _template(read_capacity_units):
    # AllowedValues fixes OnDemand, so one branch of each Fn::If is unreachable
    return {
        "Parameters": {
            "BillingMode": {
                "Type": "String",
                "Default": "PAY_PER_REQUEST",
                "AllowedValues": ["PAY_PER_REQUEST"],
            }
        },
        "Conditions": {
            "OnDemand": {"Fn::Equals": [{"Ref": "BillingMode"}, "PAY_PER_REQUEST"]}
        },
        "Resources": {
            "Table": {
                "Type": "AWS::DynamoDB::Table",
                "Properties": {
                    "KeySchema": [{"AttributeName": "pk", "KeyType": "HASH"}],
                    "AttributeDefinitions": [
                        {"AttributeName": "pk", "AttributeType": "S"}
                    ],
                    "BillingMode": {
                        "Fn::If": ["OnDemand", "PAY_PER_REQUEST", "PROVISIONED"]
                    },
                    "ProvisionedThroughput": {
                        "ReadCapacityUnits": read_capacity_units,
                        "WriteCapacityUnits": {"Fn::If": ["OnDemand", 0, 5]},
                    },
                },
            }
        },
    }


@pytest.mark.parametrize(
    "name,read_capacity_units,expected,w1028_count",
    [
        (
            "Unreachable Fn::If branches are only reported by W1028",
            {"Fn::If": ["OnDemand", 0, 5]},
            [],
            3,
        ),
        (
            "A reachable violation is still reported",
            5,
            ["0 was expected"],
            2,
        ),
    ],
)
def test_lint_with_conditions(name, read_capacity_units, expected, w1028_count):
    template = _template(read_capacity_units)
    matches = lint(json.dumps(template), regions=["us-east-1"])

    assert [
        match.message for match in matches if match.rule.id == "E3638"
    ] == expected, f"Test {name!r} failed with {matches!r}"
    assert [match.rule.id for match in matches].count("W1028") == w1028_count, (
        f"Test {name!r} failed with {matches!r}"
    )


def test_lint_informational_finding_is_not_relabelled():
    template = {
        "Parameters": {"Units": {"Type": "String", "Default": "0"}},
        "Resources": {
            "Table": {
                "Type": "AWS::DynamoDB::Table",
                "Properties": {
                    "KeySchema": [{"AttributeName": "pk", "KeyType": "HASH"}],
                    "AttributeDefinitions": [
                        {"AttributeName": "pk", "AttributeType": "S"}
                    ],
                    "BillingMode": "PAY_PER_REQUEST",
                    "ProvisionedThroughput": {
                        "ReadCapacityUnits": {"Fn::Join": ["", [{"Ref": "Units"}]]},
                        "WriteCapacityUnits": 0,
                    },
                },
            }
        },
    }
    matches = lint(json.dumps(template), regions=["us-east-1"])

    assert [match for match in matches if match.rule.id == "E3638"] == []
