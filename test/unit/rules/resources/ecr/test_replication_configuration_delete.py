"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import pytest

from cfnlint.api import lint
from cfnlint.schema import PROVIDER_SCHEMA_MANAGER, ResourceNotFoundError

_RESOURCE_TYPE = "AWS::ECR::ReplicationConfiguration"
_REGION = "us-east-1"
_FIXTURES = Path(__file__).resolve().parents[4] / "fixtures" / "templates"
_GOOD_TEMPLATE = (
    _FIXTURES / "good" / "resources" / "ecr" / ("replication_configuration_delete.yaml")
)
_BAD_TEMPLATE = (
    _FIXTURES / "bad" / "resources" / "ecr" / ("replication_configuration_delete.yaml")
)
_PROPERTY_RULES = {"E3002", "E3003", "E3012"}


def _replication_schema() -> dict[str, Any] | None:
    try:
        schema = PROVIDER_SCHEMA_MANAGER.get_resource_schema(
            _REGION, _RESOURCE_TYPE
        ).schema
    except ResourceNotFoundError:
        return None
    return cast(dict[str, Any], schema)


pytestmark = pytest.mark.skipif(
    _replication_schema() is None,
    reason=(
        "AWS::ECR::ReplicationConfiguration schema is unavailable; "
        "run cfn-lint --update-specs"
    ),
)


def _rule_ids(matches) -> list[str]:
    return [match.rule.id for match in matches if match.rule.id in _PROPERTY_RULES]


def _replication_template(rule: dict) -> str:
    return json.dumps(
        {
            "Resources": {
                "ReplicationConfiguration": {
                    "Type": _RESOURCE_TYPE,
                    "Properties": {
                        "ReplicationConfiguration": {
                            "Rules": [rule],
                        }
                    },
                }
            }
        }
    )


def test_schema_includes_delete_replication():
    schema = _replication_schema()
    assert schema is not None

    replication_rule = schema["definitions"]["ReplicationRule"]
    assert "DeleteReplication" in replication_rule["properties"]
    assert "DeleteReplication" not in replication_rule.get("required", [])

    delete_replication = schema["definitions"]["DeleteReplication"]
    assert delete_replication["type"] == "object"
    assert delete_replication["additionalProperties"] is False
    assert delete_replication["required"] == ["Enabled"]
    assert delete_replication["properties"]["Enabled"]["type"] == "boolean"


@pytest.mark.parametrize(
    "name,rule,expected",
    [
        (
            "Issue 5098 repro is valid",
            {
                "DeleteReplication": {"Enabled": True},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            [],
        ),
        (
            "Enabled false is valid",
            {
                "DeleteReplication": {"Enabled": False},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            [],
        ),
        (
            "DeleteReplication omitted is valid",
            {
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            [],
        ),
        (
            "Enabled Ref is valid",
            {
                "DeleteReplication": {"Enabled": {"Ref": "EnableDeleteReplication"}},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            [],
        ),
        (
            "Enabled Fn::If is valid",
            {
                "DeleteReplication": {
                    "Enabled": {"Fn::If": ["EnableDeletes", True, False]}
                },
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            [],
        ),
        (
            "Missing Enabled is invalid",
            {
                "DeleteReplication": {},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            ["E3003"],
        ),
        (
            "Enabled wrong type is invalid",
            {
                "DeleteReplication": {"Enabled": "yes"},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            ["E3012"],
        ),
        (
            "Unexpected DeleteReplication property is invalid",
            {
                "DeleteReplication": {"Enabled": True, "Extra": True},
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            ["E3002"],
        ),
        (
            "DeleteReplication wrong type is invalid",
            {
                "DeleteReplication": True,
                "Destinations": [{"Region": "us-east-1", "RegistryId": "123456789012"}],
            },
            ["E3012"],
        ),
    ],
)
def test_delete_replication(name, rule, expected):
    template = json.loads(_replication_template(rule))
    template["Parameters"] = {
        "EnableDeleteReplication": {
            "Type": "String",
            "AllowedValues": ["true", "false"],
            "Default": "true",
        }
    }
    template["Conditions"] = {
        "EnableDeletes": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}
    }

    matches = lint(json.dumps(template), regions=[_REGION])

    assert _rule_ids(matches) == expected, f"Test {name!r} got {matches!r}"


def test_good_template_is_silent():
    matches = lint(_GOOD_TEMPLATE.read_text(encoding="utf-8"), regions=[_REGION])
    assert matches == [], matches


def test_bad_template_reports_property_errors():
    matches = lint(_BAD_TEMPLATE.read_text(encoding="utf-8"), regions=[_REGION])
    assert _rule_ids(matches) == ["E3003", "E3012", "E3002", "E3012"], matches
