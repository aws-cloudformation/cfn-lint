"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.route53.RecordSetName import RecordSetName


@pytest.fixture(scope="module")
def rule():
    rule = RecordSetName()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "HostedZoneName": "bar.",
                "Name": "foo.bar",
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "Name": "bar",
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "Name": {"Ref": "pName"},
            },
            [],
        ),
        (
            {
                "HostedZoneName": {"Ref": "pHostedZoneName"},
                "Name": "foo.bar",
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar",
                "Name": "foo.bar.",
            },
            [
                ValidationError(
                    "'bar' must end in a dot",
                    path=deque(["HostedZoneName"]),
                )
            ],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "Name": "bar.foo.",
            },
            [
                ValidationError(
                    "'bar.foo.' must be a subdomain of or equal to 'bar.'",
                    path=deque(["Name"]),
                )
            ],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "Name": "foobar.",
            },
            [
                ValidationError(
                    "'foobar.' must be a subdomain of or equal to 'bar.'",
                    path=deque(["Name"]),
                )
            ],
        ),
        (
            {
                "HostedZoneName": "Example.com.",
                "Name": "WWW.example.COM",
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "RecordSets": [
                    {"Name": "bar"},
                    {"Name": "foo.bar."},
                    {"Name": "*.bar"},
                    {"Name": {"Ref": "pName"}},
                    {"Type": "A"},
                ],
            },
            [],
        ),
        (
            {
                "HostedZoneName": {"Ref": "pHostedZoneName"},
                "RecordSets": [{"Name": "foo.bar"}],
            },
            [],
        ),
        (
            {
                "HostedZoneId": "Z123",
                "RecordSets": [{"Name": "foo.bar"}],
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "RecordSets": [
                    {"Name": "bar.foo", "HostedZoneName": "foo."},
                    {"Name": "bar.foo", "HostedZoneId": "Z123"},
                ],
            },
            [],
        ),
        (
            {
                "HostedZoneName": "bar.",
                "RecordSets": "foo",
            },
            [],
        ),
        (
            [],
            [],
        ),
        (
            {
                "HostedZoneName": "bar",
                "RecordSets": [{"Name": "foo.bar"}, {"Name": "bar.foo"}],
            },
            [
                ValidationError(
                    "'bar' must end in a dot",
                    path=deque(["HostedZoneName"]),
                ),
                ValidationError(
                    "'bar.foo' must be a subdomain of or equal to 'bar'",
                    path=deque(["RecordSets", 1, "Name"]),
                ),
            ],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"


@pytest.mark.parametrize(
    "template",
    [
        {
            "Parameters": {"pEnv": {"Type": "String"}},
            "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "pEnv"}, "prod"]}},
        }
    ],
    indirect=True,
)
def test_validate_group_with_conditions(rule, validator):
    instance = {
        "HostedZoneName": {"Fn::If": ["IsProd", "prod.com.", "dev.com."]},
        "RecordSets": [
            {"Name": {"Fn::If": ["IsProd", "www.prod.com", "www.dev.com"]}},
            {"Fn::If": ["IsProd", {"Name": "a.prod.com"}, {"Ref": "AWS::NoValue"}]},
            {"Fn::If": ["IsProd", {"Name": "a.dev.com"}, {"Ref": "AWS::NoValue"}]},
        ],
    }

    assert list(rule.validate(validator, "", instance, {})) == [
        ValidationError(
            "'a.dev.com' must be a subdomain of or equal to 'prod.com.'",
            path=deque(["RecordSets", 2, "Fn::If", 1, "Name"]),
        )
    ]
