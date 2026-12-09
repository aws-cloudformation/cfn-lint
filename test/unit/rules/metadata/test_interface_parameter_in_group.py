"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.metadata.InterfaceParameterInGroup import (
    InterfaceParameterInGroup,
)


@pytest.fixture(scope="module")
def rule():
    return InterfaceParameterInGroup()


@pytest.fixture
def template(request):
    if hasattr(request, "param"):
        return request.param
    return {
        "Parameters": {
            "VpcId": {"Type": "String"},
            "SubnetId": {"Type": "String"},
        },
    }


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            "All parameters listed in ParameterGroups",
            {
                "ParameterGroups": [
                    {
                        "Label": {"default": "Network"},
                        "Parameters": ["VpcId", "SubnetId"],
                    }
                ]
            },
            [],
        ),
        (
            "One parameter missing from ParameterGroups",
            {
                "ParameterGroups": [
                    {
                        "Label": {"default": "Network"},
                        "Parameters": ["VpcId"],
                    }
                ]
            },
            [
                ValidationError(
                    "Parameter 'SubnetId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                )
            ],
        ),
        (
            "All parameters missing from ParameterGroups",
            {
                "ParameterGroups": [
                    {
                        "Label": {"default": "Empty"},
                        "Parameters": [],
                    }
                ]
            },
            [
                ValidationError(
                    "Parameter 'VpcId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                ),
                ValidationError(
                    "Parameter 'SubnetId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                ),
            ],
        ),
        (
            "No ParameterGroups defined (ParameterLabels only)",
            {
                "ParameterLabels": {
                    "VpcId": {"default": "VPC ID"},
                }
            },
            [],
        ),
        (
            "Empty Interface metadata",
            {},
            [],
        ),
        (
            "Empty ParameterGroups list",
            {"ParameterGroups": []},
            [],
        ),
        (
            "Non-list ParameterGroups is skipped",
            {"ParameterGroups": "invalid"},
            [],
        ),
        (
            "Parameters spread across multiple groups",
            {
                "ParameterGroups": [
                    {"Label": {"default": "Group A"}, "Parameters": ["VpcId"]},
                    {"Label": {"default": "Group B"}, "Parameters": ["SubnetId"]},
                ]
            },
            [],
        ),
        (
            "Non-dict instance is skipped",
            "invalid",
            [],
        ),
        (
            "Non-dict entries in ParameterGroups are skipped",
            {
                "ParameterGroups": [
                    "not-a-dict",
                    {"Parameters": ["VpcId", "SubnetId"]},
                ]
            },
            [],
        ),
        (
            "Non-list Parameters in ParameterGroups entry flags missing",
            {
                "ParameterGroups": [
                    {"Parameters": "VpcId"},
                ]
            },
            [
                ValidationError(
                    "Parameter 'VpcId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                ),
                ValidationError(
                    "Parameter 'SubnetId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                ),
            ],
        ),
        (
            "Non-string entries in Parameters are skipped",
            {
                "ParameterGroups": [
                    {"Parameters": [{"Ref": "VpcId"}, "SubnetId"]},
                ]
            },
            [
                ValidationError(
                    "Parameter 'VpcId' is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=InterfaceParameterInGroup(),
                )
            ],
        ),
    ],
)
def test_validate(name, instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


@pytest.mark.parametrize(
    "template",
    [
        {"Parameters": {}},
        {},
    ],
    indirect=True,
)
def test_validate_no_parameters(rule, validator):
    instance = {
        "ParameterGroups": [
            {
                "Label": {"default": "Network"},
                "Parameters": [],
            }
        ]
    }
    assert list(rule.validate(validator, "", instance, {})) == []
