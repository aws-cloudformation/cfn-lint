"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.dynamodb.TableBillingModeProvisioned import (
    TableBillingModeProvisioned,
)


@pytest.fixture(scope="module")
def rule():
    rule = TableBillingModeProvisioned()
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
                "BillingMode": "PROVISIONED",
            },
            [
                ValidationError(
                    "'ProvisionedThroughput' is a required property",
                    rule=TableBillingModeProvisioned(),
                    path=deque([]),
                    validator="required",
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            # BillingMode omitted defaults to PROVISIONED
            {
                "TableName": "foo",
            },
            [
                ValidationError(
                    "'ProvisionedThroughput' is a required property",
                    rule=TableBillingModeProvisioned(),
                    path=deque([]),
                    validator="required",
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "ProvisionedThroughput": {
                    "WriteCapacityUnits": 5,
                    "ReadCapacityUnits": 5,
                },
            },
            [],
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
                "Default": "PROVISIONED",
                "AllowedValues": ["PROVISIONED"],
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
            0,
            ["0 is less than the minimum of 1"],
            2,
        ),
    ],
)
def test_lint_with_conditions(name, read_capacity_units, expected, w1028_count):
    template = _template(read_capacity_units)
    matches = lint(json.dumps(template), regions=["us-east-1"])

    assert [
        match.message for match in matches if match.rule.id == "E3639"
    ] == expected, f"Test {name!r} failed with {matches!r}"
    assert [match.rule.id for match in matches].count("W1028") == w1028_count, (
        f"Test {name!r} failed with {matches!r}"
    )
