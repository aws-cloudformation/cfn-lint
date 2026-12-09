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


def _err(param: str, rule: InterfaceParameterInGroup) -> ValidationError:
    return ValidationError(
        f"Parameter {param!r} is not listed in any "
        "Metadata AWS::CloudFormation::Interface ParameterGroup",
        path=deque(["ParameterGroups"]),
        rule=rule,
    )


@pytest.mark.parametrize(
    "name,instance,expected_params",
    [
        (
            "All parameters listed",
            {
                "ParameterGroups": [
                    {"Label": {"default": "Net"}, "Parameters": ["VpcId", "SubnetId"]}
                ]
            },
            (),
        ),
        (
            "One parameter missing",
            {
                "ParameterGroups": [
                    {"Label": {"default": "Net"}, "Parameters": ["VpcId"]}
                ]
            },
            ("SubnetId",),
        ),
        (
            "All parameters missing",
            {"ParameterGroups": [{"Label": {"default": "Empty"}, "Parameters": []}]},
            ("VpcId", "SubnetId"),
        ),
        (
            "ParameterLabels only",
            {"ParameterLabels": {"VpcId": {"default": "VPC ID"}}},
            (),
        ),
        ("Empty Interface metadata", {}, ()),
        ("Empty ParameterGroups list", {"ParameterGroups": []}, ()),
        ("Non-list ParameterGroups", {"ParameterGroups": "invalid"}, ()),
        (
            "Multiple groups",
            {
                "ParameterGroups": [
                    {"Parameters": ["VpcId"]},
                    {"Parameters": ["SubnetId"]},
                ]
            },
            (),
        ),
        ("Non-dict instance", "invalid", ()),
        (
            "Non-dict ParameterGroups entry",
            {"ParameterGroups": ["bad", {"Parameters": ["VpcId", "SubnetId"]}]},
            (),
        ),
        (
            "Non-list group Parameters",
            {"ParameterGroups": [{"Parameters": "VpcId"}]},
            ("VpcId", "SubnetId"),
        ),
        (
            "Non-string entry in Parameters",
            {"ParameterGroups": [{"Parameters": [{"Ref": "VpcId"}, "SubnetId"]}]},
            ("VpcId",),
        ),
    ],
)
def test_validate(name, instance, expected_params, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))
    assert errs == [_err(p, rule) for p in expected_params], (
        f"Test {name!r} got {errs!r}"
    )


@pytest.mark.parametrize("template", [{"Parameters": {}}, {}], indirect=True)
def test_validate_no_parameters(rule, validator):
    instance = {
        "ParameterGroups": [{"Label": {"default": "Network"}, "Parameters": []}]
    }
    assert list(rule.validate(validator, "", instance, {})) == []
