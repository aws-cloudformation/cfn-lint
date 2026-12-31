"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.metadata.InterfaceParameterInGroup import InterfaceParameterInGroup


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
            "Group without Parameters",
            {"ParameterGroups": [{"Label": {"default": "Net"}}]},
            ("VpcId", "SubnetId"),
        ),
        (
            "Non-list group Parameters",
            {"ParameterGroups": [{"Parameters": "VpcId"}]},
            (),
        ),
        (
            "Fn::If group Parameters",
            {
                "ParameterGroups": [
                    {"Parameters": {"Fn::If": ["C", ["VpcId"], ["SubnetId"]]}}
                ]
            },
            (),
        ),
        (
            "Non-string entry in Parameters",
            {"ParameterGroups": [{"Parameters": [{"Ref": "VpcId"}, "SubnetId"]}]},
            (),
        ),
        (
            "Fn::If entry in Parameters",
            {
                "ParameterGroups": [
                    {"Parameters": ["VpcId", {"Fn::If": ["C", "SubnetId", "VpcId"]}]}
                ]
            },
            (),
        ),
        (
            "Boolean entry in Parameters",
            {"ParameterGroups": [{"Parameters": [True, "VpcId", "SubnetId"]}]},
            (),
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


@pytest.mark.parametrize(
    "template",
    [{"Parameters": {"123": {"Type": "String"}, "VpcId": {"Type": "String"}}}],
    indirect=True,
)
def test_validate_numeric_parameter_name(rule, validator):
    # YAML reads the group entry 123 as an int
    instance = {"ParameterGroups": [{"Parameters": [123, "VpcId"]}]}
    assert list(rule.validate(validator, "", instance, {})) == []

    instance = {"ParameterGroups": [{"Parameters": ["VpcId"]}]}
    assert list(rule.validate(validator, "", instance, {})) == [_err("123", rule)]
