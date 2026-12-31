"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from pathlib import Path

import pytest

from cfnlint import lint


@pytest.mark.parametrize(
    "regions,expected",
    [
        (["us-east-1"], 0),
        (["us-west-2"], 2),
        (["us-east-1", "us-west-2"], 2),
        (["us-west-2", "us-east-1"], 2),
    ],
)
def test_region_conditions_primary_identifiers(regions, expected):
    template = Path(
        "test/fixtures/templates/issues/region_conditions_a.yaml"
    ).read_text()

    results = lint(template, regions=regions)
    matches = [match for match in results if match.rule.id == "E3019"]

    assert len(matches) == expected, matches
    assert all("Exception" not in match.message for match in results)
    assert not any(match.rule.id == "W1028" for match in results)
