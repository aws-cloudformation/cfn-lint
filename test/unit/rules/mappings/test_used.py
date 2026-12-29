"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint.rules.mappings.Used import Used  # pylint: disable=E0401
from cfnlint.template import Template


class TestUsedMappings(BaseRuleTestCase):
    """Test template mapping configurations"""

    def setUp(self):
        """Setup"""
        super(TestUsedMappings, self).setUp()
        self.collection.register(Used())

    success_templates = [
        "test/fixtures/templates/good/functions_findinmap.yaml",
        "test/fixtures/templates/good/mappings/used.yaml",
    ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative("test/fixtures/templates/bad/mappings/used.yaml", 1)

    def test_non_object_mappings(self):
        """Test non-object Mappings section does not raise"""
        rule = Used()
        for bad_mappings in ("invalid", ["a", "b"], 123, True, None):
            cfn = Template(
                "",
                {
                    "AWSTemplateFormatVersion": "2010-09-09",
                    "Mappings": bad_mappings,
                    "Resources": {},
                },
            )
            self.assertEqual(rule.match(cfn), [])

    def test_empty_findinmap_list(self):
        """Test empty Fn::FindInMap list does not raise"""
        rule = Used()
        cfn = Template(
            "",
            {
                "AWSTemplateFormatVersion": "2010-09-09",
                "Mappings": {"MyMap": {"Key": {"SubKey": "Value"}}},
                "Resources": {
                    "MyResource": {
                        "Type": "AWS::S3::Bucket",
                        "Properties": {"BucketName": {"Fn::FindInMap": []}},
                    }
                },
            },
        )
        matches = rule.match(cfn)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].path, ["Mappings", "MyMap"])
