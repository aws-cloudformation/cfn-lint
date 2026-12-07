"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.ectwo.PrefixListMaxEntries import PrefixListMaxEntries


@pytest.fixture(scope="module")
def rule():
    rule = PrefixListMaxEntries()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "MaxEntries": 3,
                "Entries": [{"Cidr": "10.0.0.0/24"}],
            },
            [],
        ),
        (
            {
                "MaxEntries": 2,
                "Entries": [{"Cidr": "10.0.0.0/24"}, {"Cidr": "10.0.1.0/24"}],
            },
            [],
        ),
        (
            {
                "MaxEntries": "2",
                "Entries": [{"Cidr": "10.0.0.0/24"}, {"Cidr": "10.0.1.0/24"}],
            },
            [],
        ),
        (
            {"Entries": [{"Cidr": "10.0.0.0/24"}]},
            [],
        ),
        (
            {"MaxEntries": 2},
            [],
        ),
        (
            {
                "MaxEntries": {"Ref": "MaxEntriesParam"},
                "Entries": [
                    {"Cidr": "10.0.0.0/24"},
                    {"Cidr": "10.0.1.0/24"},
                    {"Cidr": "10.0.2.0/24"},
                ],
            },
            [],
        ),
        (
            {
                "MaxEntries": 1,
                "Entries": {"Ref": "EntriesParam"},
            },
            [],
        ),
        (
            [],
            [],
        ),
        (
            {
                "MaxEntries": 2,
                "Entries": [
                    {"Cidr": "10.0.0.0/24"},
                    {"Cidr": "10.0.1.0/24"},
                    {"Cidr": "10.0.2.0/24"},
                ],
            },
            [
                ValidationError(
                    "'Entries' has 3 entries which exceeds 'MaxEntries' of 2",
                    path=deque(["Entries"]),
                )
            ],
        ),
        (
            {
                "MaxEntries": "1",
                "Entries": [{"Cidr": "10.0.0.0/24"}, {"Cidr": "10.0.1.0/24"}],
            },
            [
                ValidationError(
                    "'Entries' has 2 entries which exceeds 'MaxEntries' of 1",
                    path=deque(["Entries"]),
                )
            ],
        ),
    ],
)
def test_prefix_list_max_entries(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
