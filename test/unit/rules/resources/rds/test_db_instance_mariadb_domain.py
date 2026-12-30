"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.rds.DbInstanceMariadbDomain import DbInstanceMariadbDomain


@pytest.fixture(scope="module")
def rule():
    rule = DbInstanceMariadbDomain()
    yield rule


def _err(name):
    return ValidationError(
        f"{name!r} is not supported when 'Engine' is 'mariadb'",
        rule=DbInstanceMariadbDomain(),
        path=deque([name]),
        schema_path=deque(["then", "properties", name]),
        validator=None,
    )


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {"Engine": "mariadb"},
            [],
        ),
        (
            {"Engine": "mariadb", "DomainIAMRoleName": "role"},
            [],
        ),
        (
            {
                "Engine": "mysql",
                "Domain": "d-1234567890",
                "DomainIAMRoleName": "role",
            },
            [],
        ),
        (
            {
                "Engine": "sqlserver-se",
                "DomainFqdn": "corp.example.com",
                "DomainOu": "OU=RDS,DC=corp,DC=example,DC=com",
                "DomainAuthSecretArn": (
                    "arn:aws:secretsmanager:us-east-1:123456789012:secret:ad"
                ),
                "DomainDnsIps": ["10.0.0.10", "10.0.0.11"],
            },
            [],
        ),
        (
            {"Domain": "d-1234567890"},
            [],
        ),
        (
            {"Engine": {"Ref": "Engine"}, "Domain": "d-1234567890"},
            [],
        ),
        (
            "not a dict",
            [],
        ),
        (
            {"Engine": "mariadb", "Domain": ""},
            [],
        ),
        (
            {"Engine": "mariadb", "Domain": {"Ref": "Domain"}},
            [],
        ),
        (
            {
                "Engine": "mariadb",
                "Domain": {"Fn::GetAtt": ["Directory", "Id"]},
                "DomainDnsIps": {"Fn::Split": [",", {"Ref": "DnsIps"}]},
            },
            [],
        ),
        (
            {"Engine": "mariadb", "DomainDnsIps": []},
            [_err("DomainDnsIps")],
        ),
        (
            {
                "Engine": "mariadb",
                "Domain": "d-1234567890",
                "DomainIAMRoleName": "role",
            },
            [_err("Domain")],
        ),
        (
            {
                "Engine": "MariaDB",
                "Domain": "d-1234567890",
            },
            [_err("Domain")],
        ),
        (
            {
                "Engine": "mariadb",
                "DomainFqdn": "corp.example.com",
                "DomainOu": "OU=RDS,DC=corp,DC=example,DC=com",
                "DomainAuthSecretArn": (
                    "arn:aws:secretsmanager:us-east-1:123456789012:secret:ad"
                ),
                "DomainDnsIps": ["10.0.0.10", "10.0.0.11"],
            },
            [
                _err("DomainAuthSecretArn"),
                _err("DomainDnsIps"),
                _err("DomainFqdn"),
                _err("DomainOu"),
            ],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert sorted(errs, key=lambda e: e.path[0]) == expected, (
        f"Expected {expected} got {errs}"
    )


_conditions = {"IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}}


@pytest.mark.parametrize(
    "template,path,expected",
    [
        (
            {
                "Conditions": _conditions,
                "Resources": {
                    "Db": {
                        "Type": "AWS::RDS::DBInstance",
                        "Properties": {
                            "Engine": {"Fn::If": ["IsUsEast1", "mariadb", "mysql"]},
                            "Domain": "d-1234567890",
                        },
                    }
                },
            },
            {"path": deque(["Resources", "Db", "Properties"])},
            [deque(["Domain"])],
        ),
        (
            {
                "Conditions": _conditions,
                "Resources": {
                    "Db": {
                        "Type": "AWS::RDS::DBInstance",
                        "Properties": {
                            "Engine": "mariadb",
                            "Domain": {
                                "Fn::If": [
                                    "IsUsEast1",
                                    "d-1234567890",
                                    {"Ref": "AWS::NoValue"},
                                ]
                            },
                        },
                    }
                },
            },
            {"path": deque(["Resources", "Db", "Properties"])},
            [deque(["Domain"])],
        ),
        (
            {
                "Conditions": _conditions,
                "Resources": {
                    "Db": {
                        "Type": "AWS::RDS::DBInstance",
                        "Properties": {
                            "Engine": "mariadb",
                            "Domain": {"Ref": "AWS::NoValue"},
                        },
                    }
                },
            },
            {"path": deque(["Resources", "Db", "Properties"])},
            [],
        ),
    ],
    indirect=["template", "path"],
)
def test_validate_template(template, path, expected, rule, validator):
    instance = template["Resources"]["Db"]["Properties"]
    errs = list(rule.validate(validator, "", instance, {}))

    assert [err.path for err in errs] == expected, f"got {errs}"
