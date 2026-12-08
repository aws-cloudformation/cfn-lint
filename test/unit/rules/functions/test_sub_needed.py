"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint import ConfigMixIn
from cfnlint.rules.functions.SubNeeded import SubNeeded  # pylint: disable=E0401
from cfnlint.template import Template


class TestSubNeeded(BaseRuleTestCase):
    """Test Rules Get Att"""

    def setUp(self):
        """Setup"""
        super(TestSubNeeded, self).setUp()
        self.collection.register(SubNeeded())
        self.success_templates = [
            "test/fixtures/templates/good/functions/sub.yaml",
            "test/fixtures/templates/good/functions/sub_needed.yaml",
            "test/fixtures/templates/good/functions/sub_needed_transform.yaml",
            "test/fixtures/templates/good/functions/sub_needed_not_evaluated.yaml",
            "test/fixtures/templates/good/transform/sub_needed_sam_api.yaml",
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_template_config(self):
        """Test custom excludes configuration"""
        self.helper_file_positive_template(
            "test/fixtures/templates/good/functions/sub_needed_custom_excludes.yaml",
            ConfigMixIn(
                [],
                configure_rules={
                    "E1029": {"custom_excludes": "^\\$\\{Stage\\}$"},
                },
            ),
        )
        self.helper_file_positive_template(
            "test/fixtures/templates/good/functions/sub_needed_custom_excludes.yaml",
            ConfigMixIn(
                [],
                configure_rules={
                    "E1029": {"custom_excludes": "^\\$\\{Stage\\}$"},
                },
            ),
        )
        self.helper_file_negative(
            "test/fixtures/templates/good/functions/sub_needed_custom_excludes.yaml",
            1,
            ConfigMixIn([]),
        )

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/functions/sub_needed.yaml", 15
        )

    def test_is_apigateway_body_non_dict_resource(self):
        """A non-dict resource entry is not an API Gateway body"""
        cfn = Template(
            "",
            {"Resources": {"MyApi": "not-a-dict"}},
            regions=["us-east-1"],
        )
        self.assertFalse(
            SubNeeded()._is_apigateway_body(
                ["Resources", "MyApi", "Properties", "Body", "${AWS::Region}"],
                cfn,
            )
        )

    def test_is_apigateway_body_only_fn_if_markers(self):
        """A Body with only Fn::If markers and no key after them is not a body"""
        cfn = Template(
            "",
            {
                "Resources": {
                    "MyApi": {
                        "Type": "AWS::ApiGateway::RestApi",
                        "Properties": {"Body": {}},
                    }
                }
            },
            regions=["us-east-1"],
        )
        self.assertFalse(
            SubNeeded()._is_apigateway_body(
                ["Resources", "MyApi", "Properties", "Fn::If", 1, "${AWS::Region}"],
                cfn,
            )
        )
