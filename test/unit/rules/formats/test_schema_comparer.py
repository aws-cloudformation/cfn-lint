"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.formats._schema_comparer import compare_schemas


@pytest.mark.parametrize(
    "name,source,destination,expected",
    [
        (
            "basic valid",
            {"format": "foo"},
            {"format": "foo"},
            None,
        ),
        (
            "basic invalid",
            {"format": "foo"},
            {"format": "bar"},
            ValidationError(
                "'foo' format is incompatible with formats ['bar']",
            ),
        ),
        (
            "basic invalid with no destination",
            {"format": "foo"},
            {},
            ValidationError(
                "'foo' format is incompatible",
            ),
        ),
        (
            "backwards compatibility",
            {"format": "AWS::EC2::SecurityGroup.GroupId"},
            {"format": "AWS::EC2::SecurityGroup.Id"},
            None,
        ),
        (
            "basic valid with anyOf source",
            {"anyOf": [{"format": "foo"}, {"format": "bar"}]},
            {"format": "foo"},
            None,
        ),
        (
            "invalid with anyOf source when destination matches none",
            {"anyOf": [{"format": "bar"}, {"format": "foobar"}]},
            {"format": "foo"},
            ValidationError(
                "['bar', 'foobar'] format is incompatible with formats ['foo']",
            ),
        ),
        (
            "valid with anyOf source matching the second format",
            {
                "anyOf": [
                    {"format": "AWS::Route53::AliasTarget.HostedZoneId"},
                    {"format": "AWS::Route53::HostedZone.Id"},
                ]
            },
            {"format": "AWS::Route53::HostedZone.Id"},
            None,
        ),
        (
            "invalid with anyOf source Route53 against a VPC id",
            {
                "anyOf": [
                    {"format": "AWS::Route53::AliasTarget.HostedZoneId"},
                    {"format": "AWS::Route53::HostedZone.Id"},
                ]
            },
            {"format": "AWS::EC2::VPC.Id"},
            ValidationError(
                "['AWS::Route53::AliasTarget.HostedZoneId', "
                "'AWS::Route53::HostedZone.Id'] format is incompatible "
                "with formats ['AWS::EC2::VPC.Id']",
            ),
        ),
        (
            "basic valid with anyOf destination",
            {"format": "foo"},
            {"anyOf": [{"format": "foo"}, {"format": "bar"}]},
            None,
        ),
        (
            "basic invalid with anyOf destination with many invalid",
            {"format": "foo"},
            {"anyOf": [{"format": "bar"}, {"format": "foobar"}]},
            ValidationError(
                "'foo' format is incompatible with formats ['bar', 'foobar']",
            ),
        ),
        (
            "KMS key ARN matches anyOf with Key.Arn, Key.Id, and Alias",
            {"format": "AWS::KMS::Key.Arn"},
            {
                "anyOf": [
                    {"format": "AWS::KMS::Key.Arn"},
                    {"format": "AWS::KMS::Key.Id"},
                    {"format": "AWS::KMS::Alias.AliasName"},
                ]
            },
            None,
        ),
        (
            "KMS alias matches anyOf with Key.Arn, Key.Id, and Alias",
            {"format": "AWS::KMS::Alias.AliasName"},
            {
                "anyOf": [
                    {"format": "AWS::KMS::Key.Arn"},
                    {"format": "AWS::KMS::Key.Id"},
                    {"format": "AWS::KMS::Alias.AliasName"},
                ]
            },
            None,
        ),
        (
            "IAM role ARN does not match KMS anyOf",
            {"format": "AWS::IAM::Role.Arn"},
            {
                "anyOf": [
                    {"format": "AWS::KMS::Key.Arn"},
                    {"format": "AWS::KMS::Key.Id"},
                    {"format": "AWS::KMS::Alias.AliasName"},
                ]
            },
            ValidationError(
                "'AWS::IAM::Role.Arn' format is incompatible "
                "with formats "
                "['AWS::KMS::Key.Arn', 'AWS::KMS::Key.Id', "
                "'AWS::KMS::Alias.AliasName']",
            ),
        ),
        (
            "anyOf source with no format keywords is not checked",
            {"anyOf": [{"type": "string"}, {"type": "object"}]},
            {"format": "foo"},
            None,
        ),
        (
            "anyOf source against a destination with no format",
            {"anyOf": [{"format": "foo"}, {"format": "bar"}]},
            {"type": "string"},
            ValidationError(
                "['foo', 'bar'] format is incompatible",
            ),
        ),
        (
            "strict ipv4 network matches non-strict destination",
            {"format": "ipv4-network"},
            {"format": "ipv4-network-non-strict"},
            None,
        ),
        (
            "strict ipv6 network matches non-strict anyOf destination",
            {"format": "ipv6-network"},
            {
                "anyOf": [
                    {"format": "ipv4-network-non-strict"},
                    {"format": "ipv6-network-non-strict"},
                ]
            },
            None,
        ),
        (
            "non-strict ipv4 network does not match strict destination",
            {"format": "ipv4-network-non-strict"},
            {"format": "ipv4-network"},
            ValidationError(
                "'ipv4-network-non-strict' format is incompatible "
                "with formats ['ipv4-network']",
            ),
        ),
    ],
)
def test_schema_comparer(name, source, destination, expected):
    result = compare_schemas(source, destination)

    assert result == expected, f"{name!r} got errors {result!r}"
