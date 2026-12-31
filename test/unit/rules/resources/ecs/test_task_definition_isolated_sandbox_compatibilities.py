"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.rules.resources.ecs.TaskDefinitionIsolatedSandboxCompatibilities import (  # noqa: E501
    TaskDefinitionIsolatedSandboxCompatibilities,
)

_MESSAGE = (
    "'RequiresCompatibilities' must contain only 'MANAGED_INSTANCES' "
    "when 'TrustedExecutionConfiguration.IsolationMode' is 'ISOLATED_SANDBOX'"
)


@pytest.fixture(scope="module")
def rule():
    return TaskDefinitionIsolatedSandboxCompatibilities()


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "RequiresCompatibilities": ["MANAGED_INSTANCES"],
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [],
        ),
        (
            {
                "RequiresCompatibilities": ["FARGATE"],
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [_MESSAGE],
        ),
        (
            {
                "RequiresCompatibilities": ["MANAGED_INSTANCES", "EC2"],
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [_MESSAGE],
        ),
        (
            {
                "RequiresCompatibilities": ["FARGATE", "EC2"],
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [_MESSAGE],
        ),
        (
            {
                "RequiresCompatibilities": ["FARGATE"],
                "TrustedExecutionConfiguration": {"IsolationMode": "SHARED"},
            },
            [],
        ),
        (
            {
                "RequiresCompatibilities": ["FARGATE"],
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [_MESSAGE],
        ),
        # not set or not resolvable: nothing is reported
        ({"TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"}}, []),
        ({"RequiresCompatibilities": ["FARGATE"]}, []),
        ({"RequiresCompatibilities": [], "TrustedExecutionConfiguration": {}}, []),
        (
            {
                "RequiresCompatibilities": {"Ref": "Compat"},
                "TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"},
            },
            [],
        ),
        (
            {
                "RequiresCompatibilities": ["FARGATE"],
                "TrustedExecutionConfiguration": {"IsolationMode": {"Ref": "Mode"}},
            },
            [],
        ),
        ([], []),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))
    assert [e.message for e in errs] == expected
    for err in errs:
        assert err.path == deque(["RequiresCompatibilities"])
