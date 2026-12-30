"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from pathlib import Path

import pytest

from cfnlint.api import lint
from cfnlint.rules.resources.lmbd.UrlQualifierLatest import UrlQualifierLatest


@pytest.fixture(scope="module")
def rule():
    rule = UrlQualifierLatest()
    yield rule


@pytest.mark.parametrize(
    "instance,expected_count,expected_message",
    [
        # Valid: an alias name
        ("live", 0, None),
        # Valid: names that only contain LATEST
        ("LATEST", 0, None),
        ("$LATEST-alias", 0, None),
        # Valid: unresolvable values are left to other rules
        ({"Ref": "Qualifier"}, 0, None),
        ({"Fn::GetAtt": ["Alias", "Name"]}, 0, None),
        ([], 0, None),
        # Invalid: the unpublished version
        (
            "$LATEST",
            1,
            "'$LATEST' is not a valid Qualifier for a function URL. Use an alias name",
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
        ("test/fixtures/templates/good/resources/lambda/url_qualifier.yaml", []),
        (
            "test/fixtures/templates/bad/resources/lambda/url_qualifier.yaml",
            [("W3710", 25), ("W3710", 31), ("W1030", 37), ("W1031", 43)],
        ),
    ],
)
def test_template(filename, expected):
    matches = lint(Path(filename).read_text(), regions=["us-east-1"])
    assert [
        (match.rule.id, match.linenumber)
        for match in matches
        if match.rule.id in ("W3710", "W1030", "W1031")
    ] == expected
