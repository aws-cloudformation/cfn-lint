"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from pathlib import Path

import pytest

from cfnlint.api import lint
from cfnlint.schema import PROVIDER_SCHEMA_MANAGER, ResourceNotFoundError

_RESOURCE_TYPE = "AWS::ECR::ReplicationConfiguration"
_REGION = "us-east-1"
_FIXTURES = Path(__file__).resolve().parents[4] / "fixtures" / "templates"
_GOOD_TEMPLATE = (
    _FIXTURES / "good" / "resources" / "ecr" / "replication_configuration_delete.yaml"
)
_BAD_TEMPLATE = (
    _FIXTURES / "bad" / "resources" / "ecr" / "replication_configuration_delete.yaml"
)
_PROPERTY_RULES = {"E3002", "E3003", "E3012"}


def _has_replication_schema() -> bool:
    try:
        PROVIDER_SCHEMA_MANAGER.get_resource_schema(_REGION, _RESOURCE_TYPE)
    except ResourceNotFoundError:
        return False
    return True


pytestmark = pytest.mark.skipif(
    not _has_replication_schema(),
    reason=(
        "AWS::ECR::ReplicationConfiguration schema is unavailable; "
        "run cfn-lint --update-specs"
    ),
)


def _rule_ids(matches) -> list[str]:
    return [match.rule.id for match in matches if match.rule.id in _PROPERTY_RULES]


def test_delete_replication_templates():
    good_matches = lint(_GOOD_TEMPLATE.read_text(encoding="utf-8"), regions=[_REGION])
    assert _rule_ids(good_matches) == [], good_matches

    bad_matches = lint(_BAD_TEMPLATE.read_text(encoding="utf-8"), regions=[_REGION])
    assert _rule_ids(bad_matches) == ["E3003", "E3012", "E3002", "E3012"], bad_matches
