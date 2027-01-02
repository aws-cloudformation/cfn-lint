"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.api import lint
from cfnlint.rules.resources.dynamodb.AttributeMismatch import (
    AttributeMismatch,  # pylint: disable=E0401
)


class TestAttributeMismatch(BaseRuleTestCase):
    """Test AttributeMisMatch"""

    def setUp(self):
        """Setup"""
        super(TestAttributeMismatch, self).setUp()
        self.collection.register(AttributeMismatch())
        self.success_templates = [
            "test/fixtures/templates/good/resources/dynamodb/attributes.yaml",
            "test/fixtures/templates/good/resources/dynamodb/attributes_vector_index.yaml",
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative_unused_1(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/dynamodb/unused_attribute_definition_1.yaml",
            1,
        )

    def test_file_negative_unused_2(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/dynamodb/unused_attribute_definition_2.yaml",
            1,
        )

    def test_file_negative_undefined(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/dynamodb/undefined_attribute_definition.yaml",
            1,
        )

    def test_file_positive_transform(self):
        """Test no crash when Fn::Transform is used at list property positions"""
        self.helper_file_positive_template(
            "test/fixtures/templates/good/resources/dynamodb/attributes_transform.yaml"
        )

    def test_file_negative_undefined_search_schema(self):
        """Test failure when a SearchSchema attribute is not defined"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/dynamodb/undefined_search_schema_attribute.yaml",
            1,
        )

    def test_vector_index_attributes_ignores_invalid_values(self):
        """Test non-list and non-dict vector index values are ignored"""
        rule = AttributeMismatch()
        self.assertEqual(rule._get_vector_index_attributes({"a": "b"}), set())
        self.assertEqual(rule._get_vector_index_attributes(["a", None]), set())


_TEMPLATE = """
Resources:
  Table:
    Type: AWS::DynamoDB::Table
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions: {attributes}
      KeySchema: {keys}
"""

_ATTRIBUTES = "[{AttributeName: id, AttributeType: S}]"
_KEYS = "[{AttributeName: id, KeyType: HASH}]"


@pytest.mark.parametrize(
    "attributes,keys",
    [
        ("[id]", _KEYS),
        (_ATTRIBUTES, "[id]"),
        (_ATTRIBUTES, f"{_KEYS}\n      GlobalSecondaryIndexes: [id]"),
        (_ATTRIBUTES, f"{_KEYS}\n      LocalSecondaryIndexes: [{{KeySchema: [id]}}]"),
    ],
    ids=["attribute", "key", "index", "key of an index"],
)
def test_wrong_types(attributes, keys):
    template = _TEMPLATE.replace("{attributes}", attributes).replace("{keys}", keys)
    rule_ids = {m.rule.id for m in lint(template, regions=["us-east-1"])}
    # the wrong type is reported, without a crash or a mismatch on top
    assert "E3012" in rule_ids
    assert rule_ids.isdisjoint({"E0002", "E3039"})


@pytest.mark.parametrize(
    "keys",
    [
        "[{AttributeName: !Ref AWS::StackName, KeyType: HASH}]",
        "[{AttributeName: !If [C, id, id], KeyType: HASH}]",
        f"{_KEYS}\n      GlobalSecondaryIndexes:"
        " [{KeySchema: [{AttributeName: !Ref AWS::StackName}]}]",
    ],
    ids=["ref", "if", "ref in an index"],
)
def test_unknown_key_names(keys):
    attributes = (
        "[{AttributeName: id, AttributeType: S}, {AttributeName: b, AttributeType: S}]"
    )
    template = _TEMPLATE.replace("{attributes}", attributes).replace("{keys}", keys)
    template += "Conditions:\n  C: !Equals [!Ref AWS::Region, us-east-1]\n"
    assert not [
        m for m in lint(template, regions=["us-east-1"]) if m.rule.id == "E3039"
    ]
