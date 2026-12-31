"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.rules.resources.ecs.TaskDefinitionIsolatedSandboxAttestation import (
    TaskDefinitionIsolatedSandboxAttestation,
)

_MESSAGE = (
    "'AttestationPolicy' isn't supported when "
    "'TrustedExecutionConfiguration.IsolationMode' is 'ISOLATED_SANDBOX'"
)


@pytest.fixture(scope="module")
def rule():
    return TaskDefinitionIsolatedSandboxAttestation()


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "TrustedExecutionConfiguration": {
                    "IsolationMode": "ISOLATED_SANDBOX",
                    "AttestationPolicy": "abc",
                },
            },
            [_MESSAGE],
        ),
        (
            {
                "TrustedExecutionConfiguration": {
                    "IsolationMode": "ISOLATED_SANDBOX",
                    "AttestationPolicy": {"Ref": "Policy"},
                },
            },
            [_MESSAGE],
        ),
        (
            {"TrustedExecutionConfiguration": {"IsolationMode": "ISOLATED_SANDBOX"}},
            [],
        ),
        (
            {
                "TrustedExecutionConfiguration": {
                    "IsolationMode": "CONFIDENTIAL_SANDBOX",
                    "AttestationPolicy": "abc",
                },
            },
            [],
        ),
        (
            {
                "TrustedExecutionConfiguration": {
                    "IsolationMode": {"Ref": "Mode"},
                    "AttestationPolicy": "abc",
                },
            },
            [],
        ),
        ({"TrustedExecutionConfiguration": {"AttestationPolicy": "abc"}}, []),
        ({}, []),
        ([], []),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))
    assert [e.message for e in errs] == expected
    for err in errs:
        assert err.path == deque(["TrustedExecutionConfiguration", "AttestationPolicy"])
