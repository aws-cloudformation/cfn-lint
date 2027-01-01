"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.eks.NodegroupScalingConfig import NodegroupScalingConfig


@pytest.fixture(scope="module")
def rule():
    rule = NodegroupScalingConfig()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {"MinSize": 1, "DesiredSize": 2, "MaxSize": 3},
            [],
        ),
        (
            {"MinSize": 2, "DesiredSize": 2, "MaxSize": 2},
            [],
        ),
        (
            {"MinSize": "1", "DesiredSize": "2", "MaxSize": "3"},
            [],
        ),
        (
            {"MinSize": 0, "DesiredSize": 0, "MaxSize": 1},
            [],
        ),
        (
            {},
            [],
        ),
        (
            {"MinSize": 1},
            [],
        ),
        (
            {
                "MinSize": {"Ref": "MinSizeParam"},
                "DesiredSize": 2,
                "MaxSize": 3,
            },
            [],
        ),
        (
            {
                "MinSize": 5,
                "DesiredSize": {"Ref": "DesiredSizeParam"},
                "MaxSize": 3,
            },
            [
                ValidationError(
                    "'MinSize' of 5 cannot be greater than 'MaxSize' of 3",
                    path=deque(["MinSize"]),
                )
            ],
        ),
        (
            [],
            [],
        ),
        (
            {"MinSize": 5, "DesiredSize": 2, "MaxSize": 10},
            [
                ValidationError(
                    "'MinSize' of 5 cannot be greater than 'DesiredSize' of 2",
                    path=deque(["MinSize"]),
                )
            ],
        ),
        (
            {"MinSize": 1, "DesiredSize": 5, "MaxSize": 3},
            [
                ValidationError(
                    "'DesiredSize' of 5 cannot be greater than 'MaxSize' of 3",
                    path=deque(["DesiredSize"]),
                )
            ],
        ),
        (
            {"MinSize": "5", "DesiredSize": "2", "MaxSize": "3"},
            [
                ValidationError(
                    "'MinSize' of 5 cannot be greater than 'DesiredSize' of 2",
                    path=deque(["MinSize"]),
                ),
                ValidationError(
                    "'MinSize' of 5 cannot be greater than 'MaxSize' of 3",
                    path=deque(["MinSize"]),
                ),
            ],
        ),
        (
            {"MinSize": True, "DesiredSize": 0, "MaxSize": 1},
            [],
        ),
    ],
)
def test_nodegroup_scaling_config(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
