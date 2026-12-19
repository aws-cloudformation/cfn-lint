"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import CfnTemplateValidator
from cfnlint.rules.conditions.EqualsIsUseful import EqualsIsUseful


@pytest.mark.parametrize(
    "name,instance,expected_messages",
    [
        (
            "Equal string and integer",
            [1, "1"],
            ["[1, '1'] will always return True"],
        ),
        (
            "Equal boolean and string (true)",
            [True, "true"],
            ["[True, 'true'] will always return True"],
        ),
        (
            "Equal string and boolean (true)",
            ["true", True],
            ["['true', True] will always return True"],
        ),
        (
            "Equal boolean and string (false)",
            [False, "false"],
            ["[False, 'false'] will always return True"],
        ),
        (
            "Equal string and boolean (false)",
            ["false", False],
            ["['false', False] will always return True"],
        ),
        (
            "Equal string and number",
            [1.0, "1.0"],
            ["[1.0, '1.0'] will always return True"],
        ),
        (
            "Not equal string and integer",
            [1, "1.1"],
            ["[1, '1.1'] will always return False"],
        ),
        (
            "Not equal boolean and capitalized string",
            [True, "True"],
            ["[True, 'True'] will always return False"],
        ),
        (
            "Not equal capitalized string and boolean",
            ["True", True],
            ["['True', True] will always return False"],
        ),
        (
            "Not equal string and opposite boolean",
            ["true", False],
            ["['true', False] will always return False"],
        ),
        (
            "Not equal opposite booleans",
            [False, True],
            ["[False, True] will always return False"],
        ),
        ("No error on bad type", {"true": True}, []),
        ("No error on bad length", ["a", "a", "a"], []),
        ("No with string and account id", ["A", {"Ref": "AWS::AccountId"}], []),
        ("No with string and account id", [{"Ref": "AWS::AccountId"}, "A"], []),
        ("No with ref and boolean", [{"Ref": "MyParam"}, True], []),
    ],
)
def test_names(name, instance, expected_messages):
    rule = EqualsIsUseful()
    validator = CfnTemplateValidator({})
    errors = list(rule.equals_is_useful(validator, {}, instance, {}))
    assert [e.message for e in errors] == expected_messages, (
        f"Expected {expected_messages} for {name} and {instance}, "
        f"got {[e.message for e in errors]}"
    )


def test_rules_section_string_then_boolean():
    template = """
AWSTemplateFormatVersion: "2010-09-09"
Rules:
  R:
    RuleCondition: !Equals ["true", true]
    Assertions:
      - Assert: !Equals ["false", false]
Resources:
  T:
    Type: AWS::SNS::Topic
"""
    matches = [m for m in lint(template) if m.rule.id == "W8003"]
    assert len(matches) == 2
    assert {m.message for m in matches} == {
        "['true', True] will always return True",
        "['false', False] will always return True",
    }
