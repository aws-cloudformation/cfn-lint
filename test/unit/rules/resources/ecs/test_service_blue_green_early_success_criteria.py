"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.rules.resources.ecs.ServiceBlueGreenEarlySuccessCriteria import (
    ServiceBlueGreenEarlySuccessCriteria,
)

_MESSAGE = (
    "'EarlySuccessCriteria' with 'Enable' true isn't supported when "
    "'Strategy' is 'BLUE_GREEN', 'LINEAR' or 'CANARY'"
)
_CRITERIA = {
    "Enable": True,
    "HealthyPercent": 100,
    "SourceServiceRevisionCleanup": "BLOCKING",
}


@pytest.fixture(scope="module")
def rule():
    return ServiceBlueGreenEarlySuccessCriteria()


@pytest.mark.parametrize(
    "instance,expected",
    [
        ({"Strategy": "BLUE_GREEN", "EarlySuccessCriteria": _CRITERIA}, [_MESSAGE]),
        (
            {"Strategy": "BLUE_GREEN", "EarlySuccessCriteria": {"Enable": "true"}},
            [_MESSAGE],
        ),
        (
            {"Strategy": "BLUE_GREEN", "EarlySuccessCriteria": {"Enable": False}},
            [],
        ),
        ({"Strategy": "BLUE_GREEN", "EarlySuccessCriteria": {}}, []),
        ({"Strategy": "BLUE_GREEN"}, []),
        ({"Strategy": "LINEAR", "EarlySuccessCriteria": _CRITERIA}, [_MESSAGE]),
        ({"Strategy": "CANARY", "EarlySuccessCriteria": _CRITERIA}, [_MESSAGE]),
        ({"Strategy": "ROLLING", "EarlySuccessCriteria": _CRITERIA}, []),
        ({"EarlySuccessCriteria": _CRITERIA}, []),
        ({"Strategy": {"Ref": "Strategy"}, "EarlySuccessCriteria": _CRITERIA}, []),
        (
            {
                "Strategy": "BLUE_GREEN",
                "EarlySuccessCriteria": {"Enable": {"Ref": "E"}},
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
        assert err.path == deque(["EarlySuccessCriteria"])
