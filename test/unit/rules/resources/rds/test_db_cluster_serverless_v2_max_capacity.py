"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.resources.rds.DbClusterServerlessV2MaxCapacity import (
    DbClusterServerlessV2MaxCapacity,
    _ceiling,
)

_path = deque(["Resources", "Cluster", "Properties"])
_max_path: deque[str | int] = deque(
    [
        "Resources",
        "Cluster",
        "Properties",
        "ServerlessV2ScalingConfiguration",
        "MaxCapacity",
    ]
)


@pytest.fixture
def rule():
    rule = DbClusterServerlessV2MaxCapacity()
    yield rule


def _template(properties, conditions=None):
    template = {
        "Parameters": {
            "Version": {"Type": "String"},
            "Max": {"Type": "Number"},
        },
        "Resources": {
            "Cluster": {
                "Type": "AWS::RDS::DBCluster",
                "Properties": properties,
            }
        },
    }
    if conditions:
        template["Conditions"] = conditions
    return template


_is_east = {"IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}}


def _cluster(engine, version, max_capacity):
    properties = {
        "Engine": engine,
        "ServerlessV2ScalingConfiguration": {
            "MinCapacity": 0.5,
            "MaxCapacity": max_capacity,
        },
    }
    if version is not None:
        properties["EngineVersion"] = version
    return properties


@pytest.mark.parametrize(
    "name,template,expected",
    [
        (
            "Ceiling of the engine version",
            _template(_cluster("aurora-postgresql", "17.9", 256)),
            [],
        ),
        (
            "384 on a version that supports it",
            _template(_cluster("aurora-postgresql", "17.10", 384)),
            [],
        ),
        (
            "384 on Aurora MySQL 3.14.0",
            _template(_cluster("aurora-mysql", "8.0.mysql_aurora.3.14.0", 384)),
            [],
        ),
        (
            "384 on Aurora MySQL 8.4.10",
            _template(_cluster("aurora-mysql", "8.4.mysql_aurora.8.4.10", 384)),
            [],
        ),
        (
            "No engine version",
            _template(_cluster("aurora-mysql", None, 384)),
            [],
        ),
        (
            "Major engine version only",
            _template(_cluster("aurora-postgresql", "16", 384)),
            [],
        ),
        (
            "Unknown engine version line",
            _template(_cluster("aurora-postgresql", "19.1", 384)),
            [],
        ),
        (
            "Version older than Aurora Serverless v2",
            _template(_cluster("aurora-postgresql", "12.22", 384)),
            [],
        ),
        (
            "Not an Aurora engine",
            _template(_cluster("mysql", "8.0.40", 400)),
            [],
        ),
        (
            "Engine is not a string",
            _template(_cluster({"Ref": "Version"}, "17.9", 400)),
            [],
        ),
        (
            "Ref to parameters",
            _template(
                _cluster("aurora-postgresql", {"Ref": "Version"}, {"Ref": "Max"})
            ),
            [],
        ),
        (
            "MaxCapacity is a boolean",
            _template(_cluster("aurora-postgresql", "17.9", True)),
            [],
        ),
        (
            "MaxCapacity is not a number",
            _template(_cluster("aurora-postgresql", "17.9", "lots")),
            [],
        ),
        (
            "No ServerlessV2ScalingConfiguration",
            _template({"Engine": "aurora-postgresql", "EngineVersion": "17.9"}),
            [],
        ),
        (
            "Above 384",
            _template(_cluster("aurora-postgresql", "17.10", 385)),
            [
                ValidationError(
                    "385 is greater than the maximum of 384 ACUs",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Above 384 with no engine version",
            _template(_cluster("aurora-mysql", None, "400")),
            [
                ValidationError(
                    "'400' is greater than the maximum of 384 ACUs",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Above 256 on Aurora PostgreSQL 17.9",
            _template(_cluster("aurora-postgresql", "17.9", 384)),
            [
                ValidationError(
                    "384 is greater than the maximum of 256 ACUs for "
                    "'aurora-postgresql' version '17.9'",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Above 256 on Aurora MySQL 3.10.3, engine in upper case",
            _template(_cluster("Aurora-MySQL", "8.0.mysql_aurora.3.10.3", 300)),
            [
                ValidationError(
                    "300 is greater than the maximum of 256 ACUs for "
                    "'aurora-mysql' version '8.0.mysql_aurora.3.10.3'",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Above 128 on an older Aurora MySQL",
            _template(_cluster("aurora-mysql", "8.0.mysql_aurora.3.05.2", 200)),
            [
                ValidationError(
                    "200 is greater than the maximum of 128 ACUs for "
                    "'aurora-mysql' version '8.0.mysql_aurora.3.05.2'",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Fn::If on EngineVersion",
            _template(
                _cluster(
                    "aurora-postgresql",
                    {"Fn::If": ["IsUsEast1", "17.10", "17.9"]},
                    384,
                ),
                _is_east,
            ),
            [
                ValidationError(
                    "384 is greater than the maximum of 256 ACUs for "
                    "'aurora-postgresql' version '17.9'",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path,
                )
            ],
        ),
        (
            "Fn::If on MaxCapacity",
            _template(
                _cluster(
                    "aurora-postgresql",
                    "16.13",
                    {"Fn::If": ["IsUsEast1", 256, 384]},
                ),
                _is_east,
            ),
            [
                ValidationError(
                    "384 is greater than the maximum of 256 ACUs for "
                    "'aurora-postgresql' version '16.13'",
                    validator="maximum",
                    rule=DbClusterServerlessV2MaxCapacity(),
                    path_override=_max_path + deque(["Fn::If", 2]),
                )
            ],
        ),
        (
            "Fn::If on MaxCapacity and EngineVersion with the same condition",
            _template(
                _cluster(
                    "aurora-postgresql",
                    {"Fn::If": ["IsUsEast1", "17.10", "17.9"]},
                    {"Fn::If": ["IsUsEast1", 384, 256]},
                ),
                _is_east,
            ),
            [],
        ),
    ],
    indirect=["template"],
)
def test_validate(name, template, expected, rule, validator):
    for instance, instance_validator in get_value_from_path(
        validator, template, _path.copy()
    ):
        errs = list(rule.validate(instance_validator, "", instance, {}))
        assert errs == expected, f"{name}: expected {expected} got {errs}"


@pytest.mark.parametrize(
    "engine,version,expected",
    [
        ("aurora-mysql", "8.0.mysql_aurora.3.02.0", 128.0),
        ("aurora-mysql", "8.0.mysql_aurora.3.06.0", 256.0),
        ("aurora-mysql", "8.0.mysql_aurora.3.13.0", 256.0),
        ("aurora-mysql", "8.0.mysql_aurora.3.14.0", 384.0),
        ("aurora-mysql", "8.4.mysql_aurora.8.4.8", 256.0),
        ("aurora-mysql", "8.4.mysql_aurora.8.4.12", 384.0),
        ("aurora-mysql", "5.7.mysql_aurora.2.12.0", None),
        ("aurora-mysql", "8.0.mysql_aurora.3.01.0", None),
        ("aurora-mysql", "8.0", None),
        ("aurora-postgresql", "13.6", 128.0),
        ("aurora-postgresql", "13.23", 256.0),
        ("aurora-postgresql", "14.22", 256.0),
        ("aurora-postgresql", "14.23", 384.0),
        ("aurora-postgresql", "15.18", 384.0),
        ("aurora-postgresql", "16.13", 256.0),
        ("aurora-postgresql", "16.14", 384.0),
        ("aurora-postgresql", "16.9-limitless", None),
        ("aurora-postgresql", "17.3", None),
        ("aurora-postgresql", "17.4", 256.0),
        ("aurora-postgresql", "18.2", None),
        ("aurora-postgresql", "18.3", 256.0),
        ("aurora-postgresql", "18.4", 384.0),
        ("aurora-postgresql", "13.5", None),
        ("aurora-postgresql", 17, None),
    ],
)
def test_ceiling(engine, version, expected):
    assert _ceiling(engine, version) == expected
