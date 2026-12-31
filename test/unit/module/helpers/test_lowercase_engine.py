"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from copy import deepcopy

import pytest

from cfnlint.helpers import lowercase_engine


@pytest.mark.parametrize(
    "instance,expected",
    [
        ({"Engine": "MySQL", "Port": 1}, {"Engine": "mysql", "Port": 1}),
        ({"Engine": "mysql"}, {"Engine": "mysql"}),
        ({"Engine": {"Ref": "Engine"}}, {"Engine": {"Ref": "Engine"}}),
        (
            {"Engine": {"Fn::If": ["Old", "MySQL", {"Fn::If": ["C", "A", "b"]}]}},
            {"Engine": {"Fn::If": ["Old", "mysql", {"Fn::If": ["C", "a", "b"]}]}},
        ),
        (
            {"Engine": {"Fn::If": ["Old", "MySQL"]}},
            {"Engine": {"Fn::If": ["Old", "MySQL"]}},
        ),
        ({"Port": 1}, {"Port": 1}),
        ([], []),
        ("MySQL", "MySQL"),
    ],
)
def test_lowercase_engine(instance, expected):
    original = deepcopy(instance)

    assert lowercase_engine(instance) == expected
    assert instance == original
