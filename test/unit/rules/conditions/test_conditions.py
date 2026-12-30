"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from test.unit.rules import BaseRuleTestCase

from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.conditions.Configuration import Configuration


class TestConfiguration(BaseRuleTestCase):
    def test_condition(self):
        rule = Configuration()
        validator = CfnTemplateValidator({})

        errors = list(rule.validate(validator, {}, {"foo": True}, []))
        self.assertListEqual(
            errors,
            [],
        )

        errors = list(rule.validate(validator, {}, {"bar": "bad"}, []))
        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "'bad' is not of type 'boolean'",
                    path=deque(["bar"]),
                    rule=Configuration(),
                    schema_path=deque(["additionalProperties", "type"]),
                    validator="type",
                    validator_value="boolean",
                    instance="bad",
                ),
            ],
        )

    def test_condition_names_accepted_by_cloudformation(self):
        # Regression test for https://github.com/aws-cloudformation/cfn-lint/issues/4770
        # CloudFormation places no character set or length limit on condition
        # logical IDs (all of these were deployed successfully), so E8001 must
        # not flag the names.  The value type check still applies.
        rule = Configuration()
        validator = CfnTemplateValidator({})

        names = [
            "us-east-1",
            "HasDDB-SSE",
            "gamma-eu-west-2",
            "Has.Dot",
            "Has:Colon",
            "Has Space",
            "Has/Slash",
            "IsProd?",
            "X" * 256,
        ]
        instance = {name: {"Fn::Equals": ["a", "b"]} for name in names}
        errors = list(rule.validate(validator, {}, instance, []))
        self.assertListEqual(errors, [])

    def test_condition_non_string_names_rejected(self):
        # Regression test for https://github.com/aws-cloudformation/cfn-lint/issues/4813
        # A non-string condition logical ID (e.g. an unquoted YAML integer key)
        # must be reported by E8001, matching the CloudFormation rejection of
        # non-string condition names.
        rule = Configuration()
        validator = CfnTemplateValidator({})

        errors = list(
            rule.validate(validator, {}, {123: {"Fn::Equals": ["a", "b"]}}, [])
        )
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].message, "123 is not of type 'string'")
        self.assertEqual(errors[0].rule.id, "E8001")

    def test_condition_fn_transform_not_reported(self):
        # Regression test for https://github.com/aws-cloudformation/cfn-lint/issues/5103
        # CloudFormation runs macros before it evaluates conditions, so a
        # condition body of Fn::Transform cannot be checked statically and
        # E8001 must stay silent, as it does for Fn::Transform elsewhere.
        rule = Configuration()
        validator = CfnTemplateValidator({})

        transform = {"Fn::Transform": {"Name": "M", "Parameters": {"K": "v"}}}
        for instance in (
            {"A": transform},
            {"A": {"Fn::Transform": [{"Name": "M"}]}},
            {"A": {"Fn::And": [transform, {"Condition": "B"}]}},
            {"A": {"Fn::Not": [transform]}},
        ):
            errors = list(rule.validate(validator, {}, instance, []))
            self.assertListEqual(errors, [])

        # A transform next to another function key is still not a single
        # condition expression, so it stays reported.
        errors = list(
            rule.validate(
                validator,
                {},
                {"A": {"Fn::Transform": {"Name": "M"}, "Fn::Equals": ["a", "b"]}},
                [],
            )
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("is not of type 'boolean'", errors[0].message)

    def test_condition_invalid_values_still_reported(self):
        # The value type check from #4770 stays: a condition with two function
        # keys and a list-valued condition are both rejected by CreateStack.
        rule = Configuration()
        validator = CfnTemplateValidator({})

        errors = list(
            rule.validate(
                validator,
                {},
                {"Bad": {"Fn::Equals": ["a", "b"], "Fn::Not": [{"Condition": "X"}]}},
                [],
            )
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("is not of type 'boolean'", errors[0].message)

        errors = list(rule.validate(validator, {}, {"Bad": ["Fn::Equals"]}, []))
        self.assertEqual(len(errors), 1)
        self.assertIn("is not of type 'boolean'", errors[0].message)
