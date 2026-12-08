"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque

import pytest

from cfnlint.context import Context
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules import CloudFormationLintRule
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema

_schema = {
    "type": "object",
    "properties": {
        "a": {
            "type": "string",
        },
        "b": {"type": "object", "properties": {"1": {"type": "string"}}},
        "c": {
            "type": "string",
            "pattern": "^foo$",
        },
    },
}


class _Error(CfnLintJsonSchema):
    id = "EXXXX"
    shortdesc = "Rule to create errors"
    description = "Rule to create errors"

    def __init__(self) -> None:
        super().__init__([], None, True)


class _BestError(CfnLintJsonSchema):
    id = "EXXXX"
    shortdesc = "Rule that returns the best error"
    description = "A longer description"

    def __init__(self) -> None:
        super().__init__([], None, False)


@pytest.mark.parametrize(
    "name,rule,instance,expected_errs",
    [
        (
            "All matches returned",
            _Error(),
            {"a": [], "b": []},
            [
                ValidationError(
                    message="[] is not of type 'string'",
                    rule=_Error(),
                    validator="type",
                    path=deque(["a"]),
                    schema_path=deque(["properties", "a", "type"]),
                ),
                ValidationError(
                    message="[] is not of type 'object'",
                    rule=_Error(),
                    validator="type",
                    path=deque(["b"]),
                    schema_path=deque(["properties", "b", "type"]),
                ),
            ],
        ),
        (
            "Best match",
            _BestError(),
            {"a": [], "b": []},
            [
                ValidationError(
                    message="Rule that returns the best error",
                    validator="type",
                    path=deque(["a"]),
                    rule=_BestError(),
                    schema_path=deque(["properties", "a", "type"]),
                ),
            ],
        ),
        (
            "Validation error with dynamic reference",
            _BestError(),
            {"c": "{{resolve:ssm:/SQS_Queue/SQS_ARN}}"},
            [
                ValidationError(
                    message="Rule that returns the best error",
                    validator="pattern",
                    path=deque(["c"]),
                    rule=_BestError(),
                    schema_path=deque(["properties", "c", "pattern"]),
                ),
            ],
        ),
    ],
)
def test_cfn_schema(name, rule, instance, expected_errs):
    context = Context(regions=["us-east-1"])
    validator = CfnTemplateValidator(schema=_schema, context=context)

    errs = list(rule.validate(validator, {}, instance, _schema))
    assert errs == expected_errs


class _UnreachableBranch(CloudFormationLintRule):
    id = "W1028"
    shortdesc = "Check Fn::If has a path that cannot be reached"
    description = "Check Fn::If path can be reached"


class _PseudoParameterString(CloudFormationLintRule):
    id = "W1054"
    shortdesc = "Pseudo parameter used as a string"
    description = "Pseudo parameter used as a string"


class _PreferSub(CloudFormationLintRule):
    id = "I1022"
    shortdesc = "Prefer Fn::Sub over Fn::Join"
    description = "Prefer Fn::Sub over Fn::Join"


class _FormatRule(CloudFormationLintRule):
    id = "E1040"
    shortdesc = "Check GetAtt formats"
    description = "Check GetAtt formats"


class _StubValidator:
    def __init__(self, errs):
        self.errs = errs

    def iter_errors(self, instance):
        return iter(self.errs)


def _unreachable():
    return ValidationError("Unreachable", rule=_UnreachableBranch(), path=deque(["a"]))


def _own():
    return ValidationError("Own error", validator="type", path=deque(["b", "c"]))


def _pseudo_parameter_string():
    return ValidationError(
        "Pseudo parameter", rule=_PseudoParameterString(), path=deque(["a"])
    )


def _prefer_sub():
    return ValidationError("Prefer Sub", rule=_PreferSub(), path=deque(["a"]))


def _format():
    return ValidationError(
        "Format", rule=_FormatRule(), validator="fn_getatt", path=deque(["a"])
    )


@pytest.mark.parametrize(
    "name,make_errs,expected_errs",
    [
        (
            "Unreachable branch errors are not relabelled",
            [_unreachable, _own],
            [
                ValidationError(
                    "Rule that returns the best error",
                    rule=_BestError(),
                    validator="type",
                    path=deque(["b", "c"]),
                ),
            ],
        ),
        (
            "Only unreachable branch errors",
            [_unreachable],
            [],
        ),
        (
            "Only warnings and informational findings from other rules",
            [_pseudo_parameter_string, _prefer_sub],
            [],
        ),
        (
            "Other rule-bearing errors are still relabelled",
            [_format],
            [
                ValidationError(
                    "Rule that returns the best error",
                    rule=_BestError(),
                    validator="fn_getatt",
                    path=deque(["a"]),
                ),
            ],
        ),
    ],
)
def test_best_match_ignores_other_rules_warnings(name, make_errs, expected_errs):
    rule = _BestError()
    validator = _StubValidator([make() for make in make_errs])

    assert list(rule._iter_errors(validator, {})) == expected_errs, name
