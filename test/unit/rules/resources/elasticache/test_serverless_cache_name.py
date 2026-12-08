"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json

import pytest

from cfnlint.api import lint


def _name_warnings(properties):
    template = {
        "Parameters": {"EnvironmentName": {"Type": "String"}},
        "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "EnvironmentName"}, "prod"]}},
        "Resources": {
            "Cache": {
                "Type": "AWS::ElastiCache::ServerlessCache",
                "Properties": properties,
            },
        },
    }
    return [match for match in lint(json.dumps(template)) if match.rule.id == "W3706"]


@pytest.mark.parametrize(
    "name, warns",
    [
        ("dev-cache", False),
        ("dev-Cache", True),
        ({"Ref": "EnvironmentName"}, False),
        ({"Fn::Sub": "${EnvironmentName}-cache"}, False),
        ({"Fn::Sub": "${EnvironmentName}-Cache"}, True),
        ({"Fn::Sub": ["${Prefix}-cache", {"Prefix": "dev"}]}, False),
        ({"Fn::Sub": ["${Prefix}-cache", {"Prefix": "Dev"}]}, True),
        ({"Fn::Join": ["-", [{"Ref": "EnvironmentName"}, "Cache"]]}, True),
        ({"Fn::Join": ["X", ["dev", "cache"]]}, True),
        ({"Fn::Join": ["X", ["cache"]]}, False),
        ({"Fn::Join": ["-", {"Fn::If": ["IsProd", ["prod", "Cache"], ["dev"]]}]}, True),
        ({"Fn::Join": ["X", {"Fn::If": ["IsProd", ["prod"], ["dev", "cache"]]}]}, True),
        ({"Fn::Join": ["X", {"Fn::If": ["IsProd", ["prod"], ["dev"]]}]}, False),
        ({"Fn::If": ["IsProd", "Prod", "dev"]}, True),
        ({"Fn::If": ["IsProd", "prod", {"Fn::Sub": "${EnvironmentName}-Dev"}]}, True),
        ({"Fn::If": ["IsProd", "prod", {"Ref": "AWS::NoValue"}]}, False),
    ],
)
def test_serverless_cache_name(name, warns):
    warnings = _name_warnings({"Engine": "valkey", "ServerlessCacheName": name})

    assert len(warnings) == int(warns)
    if warns:
        assert warnings[0].path == [
            "Resources",
            "Cache",
            "Properties",
            "ServerlessCacheName",
        ]


@pytest.mark.parametrize(
    "prod, dev, warning_branches",
    [
        ("prod-Cache", "dev-cache", [1]),
        ("prod-cache", "dev-Cache", [2]),
        ("prod-cache", "dev-cache", []),
    ],
)
def test_serverless_cache_name_in_conditional_properties(prod, dev, warning_branches):
    warnings = _name_warnings(
        {
            "Fn::If": [
                "IsProd",
                {"Engine": "valkey", "ServerlessCacheName": prod},
                {"Engine": "valkey", "ServerlessCacheName": dev},
            ]
        }
    )

    assert [warning.path for warning in warnings] == [
        ["Resources", "Cache", "Properties", "Fn::If", branch, "ServerlessCacheName"]
        for branch in warning_branches
    ]
