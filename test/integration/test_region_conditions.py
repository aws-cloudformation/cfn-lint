"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from pathlib import Path

import pytest

from cfnlint import lint


@pytest.mark.parametrize(
    "fixture,regions,rule,expected",
    [
        ("b", ["ca-west-1"], "E3628", 0),
        ("b", ["us-east-1", "ca-west-1"], "E3628", 0),
        ("c", ["ca-west-1"], "E3628", 0),
        ("c", ["ca-west-1", "us-east-1"], "E3628", 0),
        ("d", ["us-east-1"], "E3684", 0),
        # An empty Matcher is allowed on a TCP health check (#5001)
        ("d", ["cn-north-1", "us-east-1"], "E3684", 0),
        ("e", ["us-east-1"], "E3502", 0),
        ("e", ["us-west-2"], "E3502", 3),
        ("e", ["us-east-1", "us-west-2"], "E3502", 3),
    ],
)
def test_region_conditions(fixture, regions, rule, expected):
    template = Path(
        f"test/fixtures/templates/issues/region_conditions_{fixture}.yaml"
    ).read_text()

    results = lint(template, regions=regions)
    matches = [match for match in results if match.rule.id == rule]

    assert len(matches) == expected, matches
    assert all("Exception" not in match.message for match in results)
    assert not any(match.rule.id == "W1028" for match in results)


_DEFAULT_CACHE_BEHAVIOR = "Resources/CloudFront2/Properties/DistributionConfig"
_IF_FALSE_BRANCH = f"{_DEFAULT_CACHE_BEHAVIOR}/DefaultCacheBehavior/Fn::If/2"


@pytest.mark.parametrize(
    "regions,expected",
    [
        (
            ["us-east-1"],
            [
                ("Resources/IamRole1/Properties/Tags/3", "'Key'"),
                (_DEFAULT_CACHE_BEHAVIOR, "'DefaultCacheBehavior'"),
            ],
        ),
        (
            ["us-west-2"],
            [
                ("Resources/IamRole1/Properties/Tags/3", "'Key'"),
                (_IF_FALSE_BRANCH, "'TargetOriginId'"),
                (_IF_FALSE_BRANCH, "'ViewerProtocolPolicy'"),
            ],
        ),
        (
            ["us-east-1", "us-west-2"],
            [
                ("Resources/IamRole1/Properties/Tags/3", "'Key'"),
                (_DEFAULT_CACHE_BEHAVIOR, "'DefaultCacheBehavior'"),
                (_IF_FALSE_BRANCH, "'TargetOriginId'"),
                (_IF_FALSE_BRANCH, "'ViewerProtocolPolicy'"),
            ],
        ),
    ],
)
def test_required_property_in_region_fn_if_branch(regions, expected):
    template = Path("test/fixtures/templates/integration/ref-no-value.yaml").read_text()

    results = lint(template, regions=regions)
    matches = sorted(
        (match.path_string, match.message.split(" ")[0])
        for match in results
        if match.rule.id == "E3003"
    )

    assert matches == sorted(expected), matches
