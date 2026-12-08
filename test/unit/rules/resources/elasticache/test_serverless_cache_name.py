"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json

import pytest

from cfnlint.api import lint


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
        ({"Fn::If": ["IsProd", "Prod", "dev"]}, True),
        ({"Fn::If": ["IsProd", "prod", {"Fn::Sub": "${EnvironmentName}-Dev"}]}, True),
        ({"Fn::If": ["IsProd", "prod", {"Ref": "AWS::NoValue"}]}, False),
    ],
)
def test_serverless_cache_name(name, warns):
    template = {
        "Parameters": {"EnvironmentName": {"Type": "String"}},
        "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "EnvironmentName"}, "prod"]}},
        "Resources": {
            "Cache": {
                "Type": "AWS::ElastiCache::ServerlessCache",
                "Properties": {"Engine": "valkey", "ServerlessCacheName": name},
            },
        },
    }

    warnings = [
        match for match in lint(json.dumps(template)) if match.rule.id == "W3706"
    ]

    assert len(warnings) == int(warns)
    if warns:
        assert warnings[0].path == [
            "Resources",
            "Cache",
            "Properties",
            "ServerlessCacheName",
        ]
