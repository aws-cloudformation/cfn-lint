"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.sqs.QueueProperties import QueueProperties


@pytest.fixture(scope="module")
def rule():
    rule = QueueProperties()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "FifoQueue": True,
            },
            [],
        ),
        (
            {
                "FifoQueue": True,
                "QueueName": "test.fifo",
            },
            [],
        ),
        (
            {
                "FifoQueue": True,
                "QueueName": "test",
            },
            [
                ValidationError(
                    "'test' does not match '^.*\\\\.fifo$'",
                    rule=QueueProperties(),
                    path=deque(["QueueName"]),
                    validator="pattern",
                    schema_path=deque(
                        [
                            "allOf",
                            0,
                            "then",
                            "then",
                            "properties",
                            "QueueName",
                            "pattern",
                        ]
                    ),
                )
            ],
        ),
        (
            {
                "ContentBasedDeduplication": True,
            },
            [
                ValidationError(
                    "Additional properties are not allowed "
                    "('ContentBasedDeduplication' was unexpected)",
                    rule=QueueProperties(),
                    path=deque(["ContentBasedDeduplication"]),
                    validator=None,
                    schema_path=deque(
                        ["allOf", 1, "then", "properties", "ContentBasedDeduplication"]
                    ),
                )
            ],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"


@pytest.mark.parametrize(
    "instance,expected_count",
    [
        # Valid object forms, including the range boundaries and the
        # omitted maxReceiveCount (SQS defaults it to 10)
        ({"RedrivePolicy": {"deadLetterTargetArn": "arn", "maxReceiveCount": 1}}, 0),
        (
            {"RedrivePolicy": {"deadLetterTargetArn": "arn", "maxReceiveCount": 1000}},
            0,
        ),
        ({"RedrivePolicy": {"deadLetterTargetArn": "arn"}}, 0),
        # Intrinsic values cannot be checked statically
        (
            {
                "RedrivePolicy": {
                    "deadLetterTargetArn": {"Fn::GetAtt": "DLQ.Arn"},
                    "maxReceiveCount": {"Ref": "MaxReceiveCount"},
                }
            },
            0,
        ),
        ({"RedrivePolicy": {"Fn::If": ["Cond", {}, {}]}}, 0),
        ({"RedrivePolicy": {"Ref": "RedrivePolicy"}}, 0),
        # maxReceiveCount must be between 1 and 1000
        ({"RedrivePolicy": {"deadLetterTargetArn": "arn", "maxReceiveCount": 0}}, 1),
        (
            {"RedrivePolicy": {"deadLetterTargetArn": "arn", "maxReceiveCount": 1001}},
            1,
        ),
        # deadLetterTargetArn is required when RedrivePolicy is set
        ({"RedrivePolicy": {"maxReceiveCount": 5}}, 1),
        ({"RedrivePolicy": {}}, 1),
        # JSON string form
        (
            {"RedrivePolicy": ('{"deadLetterTargetArn": "arn", "maxReceiveCount": 5}')},
            0,
        ),
        (
            {
                "RedrivePolicy": (
                    '{"deadLetterTargetArn": "arn", "maxReceiveCount": "5"}'
                )
            },
            0,
        ),
        (
            {"RedrivePolicy": ('{"deadLetterTargetArn": "arn", "maxReceiveCount": 0}')},
            1,
        ),
        (
            {
                "RedrivePolicy": (
                    '{"deadLetterTargetArn": "arn", "maxReceiveCount": 1001}'
                )
            },
            1,
        ),
        ({"RedrivePolicy": '{"maxReceiveCount": 5}'}, 1),
        # Unparseable or non-object strings are left to other checks
        ({"RedrivePolicy": "not json"}, 0),
    ],
)
def test_validate_redrive_policy(instance, expected_count, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert len(errs) == expected_count, f"Expected {expected_count} got {errs}"
