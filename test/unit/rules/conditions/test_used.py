"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.rules.conditions.Used import Used  # pylint: disable=E0401


class TestUsedConditions(BaseRuleTestCase):
    """Test template mapping configurations"""

    def setUp(self):
        """Setup"""
        super(TestUsedConditions, self).setUp()
        self.collection.register(Used())

    success_templates = [
        "test/fixtures/templates/good/generic.yaml",
    ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative("test/fixtures/templates/bad/conditions.yaml", 5)


@pytest.fixture(scope="module")
def rule():
    rule = Used()
    yield rule


_condition = {"IsProd": {"Fn::Equals": ["a", "b"]}}


@pytest.mark.parametrize(
    "name,template,expected",
    [
        (
            "Conditions is a list",
            {"Conditions": [_condition], "Resources": {}},
            [],
        ),
        (
            "Conditions is a string",
            {"Conditions": "IsProd", "Resources": {}},
            [],
        ),
        (
            "Outputs is a list",
            {"Conditions": _condition, "Outputs": ["IsProd"], "Resources": {}},
            ["Condition IsProd not used"],
        ),
        (
            "Output is a string containing Condition",
            {
                "Conditions": _condition,
                "Outputs": {"Output": "MyCondition"},
                "Resources": {},
            },
            ["Condition IsProd not used"],
        ),
        (
            "Output is null",
            {"Conditions": _condition, "Outputs": {"Output": None}, "Resources": {}},
            ["Condition IsProd not used"],
        ),
        (
            "Output uses the condition",
            {
                "Conditions": _condition,
                "Outputs": {"Output": {"Condition": "IsProd", "Value": "foo"}},
                "Resources": {},
            },
            [],
        ),
        (
            "Fn::If is an empty list",
            {
                "Conditions": _condition,
                "Resources": {
                    "MyBucket": {
                        "Type": "AWS::S3::Bucket",
                        "Properties": {"BucketName": {"Fn::If": []}},
                    }
                },
            },
            ["Condition IsProd not used"],
        ),
    ],
    indirect=["template"],
)
def test_non_mapping_sections(name, template, expected, rule, cfn):
    errs = rule.match(cfn)

    assert [err.message for err in errs] == expected, f"Test {name!r} got {errs!r}"
