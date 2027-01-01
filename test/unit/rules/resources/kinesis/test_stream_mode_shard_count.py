"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.rules.resources.kinesis.StreamModeShardCount import (
    StreamModeShardCount,
)

_MESSAGE = (
    "'ShardCount' can only be specified when 'StreamMode' is 'PROVISIONED', "
    "not when it is 'ON_DEMAND'"
)
_ON_DEMAND = {"StreamModeDetails": {"StreamMode": "ON_DEMAND"}}
_PROVISIONED = {"StreamModeDetails": {"StreamMode": "PROVISIONED"}}


@pytest.fixture(scope="module")
def rule():
    return StreamModeShardCount()


@pytest.mark.parametrize(
    "instance,expected",
    [
        ({**_ON_DEMAND, "ShardCount": 2}, [_MESSAGE]),
        ({**_ON_DEMAND, "ShardCount": {"Ref": "Shards"}}, [_MESSAGE]),
        (_ON_DEMAND, []),
        ({**_PROVISIONED, "ShardCount": 2}, []),
        (_PROVISIONED, []),
        ({"ShardCount": 2}, []),
        ({}, []),
        (
            {
                "StreamModeDetails": {"StreamMode": {"Ref": "Mode"}},
                "ShardCount": 2,
            },
            [],
        ),
        (
            {"StreamModeDetails": {"Ref": "ModeDetails"}, "ShardCount": 2},
            [],
        ),
        ([], []),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))
    assert [e.message for e in errs] == expected
    for err in errs:
        assert err.path == deque(["ShardCount"])
