"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.ecs.ServiceLaunchTypeCapacityProviderStrategy import (
    ServiceLaunchTypeCapacityProviderStrategy,
)


@pytest.fixture(scope="module")
def rule():
    rule = ServiceLaunchTypeCapacityProviderStrategy()
    yield rule


def _error():
    return ValidationError(
        "'LaunchType' and 'CapacityProviderStrategy' are mutually "
        "exclusive, specify only one of them",
        path=deque(["CapacityProviderStrategy"]),
    )


_STRATEGY = [{"CapacityProvider": "FARGATE", "Weight": 1}]


@pytest.mark.parametrize(
    "instance,expected",
    [
        # Either property on its own is fine.
        ({"LaunchType": "FARGATE"}, []),
        ({"LaunchType": "EC2"}, []),
        ({"CapacityProviderStrategy": _STRATEGY}, []),
        ({}, []),
        ([], []),
        # An empty strategy list has its own documented meaning
        # (removing capacity providers) and is not flagged.
        (
            {"LaunchType": "FARGATE", "CapacityProviderStrategy": []},
            [],
        ),
        # Values behind intrinsic functions cannot be resolved here.
        (
            {
                "LaunchType": {"Ref": "LaunchTypeParam"},
                "CapacityProviderStrategy": _STRATEGY,
            },
            [],
        ),
        (
            {
                "LaunchType": "FARGATE",
                "CapacityProviderStrategy": {"Ref": "StrategyParam"},
            },
            [],
        ),
        (
            {
                "LaunchType": {
                    "Fn::If": ["UseFargate", "FARGATE", {"Ref": "AWS::NoValue"}]
                },
                "CapacityProviderStrategy": _STRATEGY,
            },
            [],
        ),
        (
            {
                "LaunchType": "FARGATE",
                "CapacityProviderStrategy": {
                    "Fn::If": ["UseStrategy", _STRATEGY, {"Ref": "AWS::NoValue"}]
                },
            },
            [],
        ),
        # Both specified literally is rejected by ECS at create time.
        (
            {"LaunchType": "FARGATE", "CapacityProviderStrategy": _STRATEGY},
            [_error()],
        ),
        (
            {
                "LaunchType": "EC2",
                "CapacityProviderStrategy": [
                    {"CapacityProvider": "my-provider", "Base": 1, "Weight": 1},
                    {"CapacityProvider": "FARGATE_SPOT", "Weight": 1},
                ],
            },
            [_error()],
        ),
    ],
)
def test_service_launch_type_capacity_provider_strategy(
    instance, expected, rule, validator
):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
