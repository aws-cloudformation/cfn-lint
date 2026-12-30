"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from pathlib import Path

import pytest

from cfnlint.api import lint
from cfnlint.rules.resources.lmbd.UrlTargetFunctionNameLength import (
    UrlTargetFunctionNameLength,
)

_NAME_64 = "a" * 64
_NAME_65 = "a" * 65
_ARN = "arn:aws:lambda:us-east-1:123456789012:function:"


@pytest.fixture(scope="module")
def rule():
    rule = UrlTargetFunctionNameLength()
    yield rule


@pytest.mark.parametrize(
    "instance,expected_count,expected_message",
    [
        # Valid: names at the 64 character limit, in every form
        (_NAME_64, 0, None),
        (f"{_NAME_64}:live", 0, None),
        (f"123456789012:function:{_NAME_64}", 0, None),
        (f"{_ARN}{_NAME_64}", 0, None),
        (f"{_ARN}{_NAME_64}:live", 0, None),
        # Valid: a long qualifier does not count toward the name
        (f"{_ARN}my-function:{_NAME_65}", 0, None),
        (f"function:{_NAME_65}", 0, None),
        # Valid: an ARN that is not a function ARN is left to other rules
        (f"arn:aws:lambda:us-east-1:123456789012:{_NAME_65}", 0, None),
        (f"{_ARN}", 0, None),
        # Valid: unresolvable values are left to other rules
        ({"Ref": "Function"}, 0, None),
        ({"Fn::GetAtt": ["Function", "Arn"]}, 0, None),
        ([], 0, None),
        # Invalid: names one past the limit, in every form
        (_NAME_65, 1, f"'{_NAME_65}' has a function name longer than 64 characters"),
        (
            f"{_NAME_65}:live",
            1,
            f"'{_NAME_65}:live' has a function name longer than 64 characters",
        ),
        (
            f"123456789012:function:{_NAME_65}",
            1,
            f"'123456789012:function:{_NAME_65}' has a function name longer "
            "than 64 characters",
        ),
        (
            f"{_ARN}{_NAME_65}:live",
            1,
            f"'{_ARN}{_NAME_65}:live' has a function name longer than 64 characters",
        ),
        # Invalid: a qualifier named function is not the ARN marker
        (
            f"{_NAME_65}:function",
            1,
            f"'{_NAME_65}:function' has a function name longer than 64 characters",
        ),
        # Invalid: an ARN without the optional Region and account
        (
            f"arn:aws:lambda:function:{_NAME_65}",
            1,
            f"'arn:aws:lambda:function:{_NAME_65}' has a function name longer "
            "than 64 characters",
        ),
    ],
)
def test_validate(instance, expected_count, expected_message, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert len(errs) == expected_count, (
        f"Expected {expected_count} errors got {len(errs)}"
    )
    if expected_message:
        assert errs[0].message == expected_message
        assert errs[0].rule == rule


@pytest.mark.parametrize(
    "filename,expected",
    [
        (
            "test/fixtures/templates/good/resources/lambda/url_target_function_arn.yaml",
            [],
        ),
        (
            "test/fixtures/templates/bad/resources/lambda/url_target_function_arn.yaml",
            [("W3711", 16), ("W3711", 21), ("W3711", 26), ("W1030", 31), ("W1031", 36)],
        ),
    ],
)
def test_template(filename, expected):
    matches = lint(Path(filename).read_text(), regions=["us-east-1"])
    assert [
        (match.rule.id, match.linenumber)
        for match in matches
        if match.rule.id in ("W3711", "W1030", "W1031")
    ] == expected
