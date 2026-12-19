"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint.rules.conditions.Used import Used  # pylint: disable=E0401
from cfnlint.template import Template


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

    def test_non_object_conditions(self):
        """Test non-object Conditions section does not raise"""
        rule = Used()
        for bad_conditions in ("invalid", ["a", "b"], 123, True, None):
            cfn = Template(
                "",
                {
                    "AWSTemplateFormatVersion": "2010-09-09",
                    "Conditions": bad_conditions,
                    "Resources": {},
                },
            )
            self.assertEqual(rule.match(cfn), [])

    def test_non_object_outputs(self):
        """Test non-object Outputs section does not raise"""
        rule = Used()
        for bad_outputs in ("invalid", ["a", "b"], 123, True, None):
            cfn = Template(
                "",
                {
                    "AWSTemplateFormatVersion": "2010-09-09",
                    "Conditions": {"UnusedCond": {"Fn::Equals": ["a", "b"]}},
                    "Resources": {},
                    "Outputs": bad_outputs,
                },
            )
            self.assertEqual(len(rule.match(cfn)), 1)

    def test_non_object_output_values(self):
        """Test non-object output entries in Outputs do not raise"""
        rule = Used()
        for bad_output_value in (None, "Condition", ["a"], 123, True):
            cfn = Template(
                "",
                {
                    "AWSTemplateFormatVersion": "2010-09-09",
                    "Conditions": {"UnusedCond": {"Fn::Equals": ["a", "b"]}},
                    "Resources": {},
                    "Outputs": {"Out1": bad_output_value},
                },
            )
            self.assertEqual(len(rule.match(cfn)), 1)
