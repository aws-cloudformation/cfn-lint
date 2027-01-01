"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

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
            "test/fixtures/templates/bad/functions/sub_needed.yaml", 21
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

    def test_api_exceptions_stage_variables_outside_body(self):
        """stageVariables outside an API body still needs Fn::Sub"""
        cfn = Template(
            "",
            {
                "Resources": {
                    "stageVariables": {"Type": "AWS::SNS::Topic"},
                    "Parameter": {
                        "Type": "AWS::SSM::Parameter",
                        "Properties": {
                            "Type": "String",
                            "Value": "${stageVariables.TopicArn}",
                        },
                    },
                }
            },
            regions=["us-east-1"],
        )
        self.assertFalse(
            SubNeeded()._api_exceptions(
                "${stageVariables.TopicArn}",
                [
                    "Resources",
                    "Parameter",
                    "Properties",
                    "Value",
                    "${stageVariables.TopicArn}",
                ],
                cfn,
            )
        )

    def test_api_exceptions_stage_variables_inside_body(self):
        """stageVariables inside an API body is resolved by API Gateway"""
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
        self.assertTrue(
            SubNeeded()._api_exceptions(
                "${stageVariables.LambdaAlias}",
                [
                    "Resources",
                    "MyApi",
                    "Properties",
                    "Body",
                    "paths",
                    "${stageVariables.LambdaAlias}",
                ],
                cfn,
            )
        )

    def test_is_apigateway_body_sam_http_api(self):
        """DefinitionBody on AWS::Serverless::HttpApi is an API body"""
        cfn = Template(
            "",
            {
                "Resources": {
                    "HttpApi": {
                        "Type": "AWS::Serverless::HttpApi",
                        "Properties": {"DefinitionBody": {}},
                    }
                }
            },
            regions=["us-east-1"],
        )
        self.assertTrue(
            SubNeeded()._is_apigateway_body(
                [
                    "Resources",
                    "HttpApi",
                    "Properties",
                    "DefinitionBody",
                    "paths",
                    "${AWS::Region}",
                ],
                cfn,
            )
        )

    def test_is_apigateway_body_no_type_resource(self):
        """A resource with no Type is not an API Gateway body"""
        cfn = Template(
            "",
            {"Resources": {"MyApi": {"Properties": {"Body": {}}}}},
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


@pytest.mark.parametrize(
    "name,template,expected",
    [
        (
            "Resource is a string",
            {
                "Resources": {
                    "Foo": "bar",
                    "Bucket": {
                        "Type": "AWS::S3::Bucket",
                        "Properties": {"BucketName": "${Bucket}"},
                    },
                }
            },
            1,
        ),
        (
            "Parameters is a list",
            {
                "Parameters": ["Env"],
                "Resources": {
                    "Bucket": {
                        "Type": "AWS::S3::Bucket",
                        "Properties": {"BucketName": "${Bucket}"},
                    },
                },
            },
            1,
        ),
        (
            "Resources is a list",
            {"Resources": ["Bucket"]},
            0,
        ),
        (
            "Resources is a list with Properties Body AWS variable",
            {
                "Resources": [
                    {
                        "Type": "AWS::ApiGateway::RestApi",
                        "Properties": {"Body": "${AWS::Region}"},
                    }
                ]
            },
            1,
        ),
        (
            "Resources is a list with Properties Body stageVariables",
            {
                "Resources": [
                    {
                        "Type": "AWS::ApiGateway::RestApi",
                        "Properties": {"Body": "${stageVariables.Alias}"},
                    }
                ]
            },
            0,
        ),
        (
            "StepFunctions Properties Fn::If with matching DefinitionSubstitutions",
            {
                "Conditions": {"IsProd": {"Fn::Equals": ["a", "a"]}},
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "Fn::If": [
                                "IsProd",
                                {
                                    "DefinitionString": '{"Resource": "${MyVar}"}',
                                    "DefinitionSubstitutions": {"MyVar": "val"},
                                },
                                {
                                    "DefinitionString": '{"Resource": "${MyVar}"}',
                                    "DefinitionSubstitutions": {"MyVar": "val2"},
                                },
                            ]
                        },
                    }
                },
            },
            0,
        ),
        (
            "StepFunctions Properties Fn::If without matching DefinitionSubstitutions",
            {
                "Conditions": {"IsProd": {"Fn::Equals": ["a", "a"]}},
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "Fn::If": [
                                "IsProd",
                                {
                                    "DefinitionString": '{"Resource": "${Missing}"}',
                                },
                                {
                                    "DefinitionString": "{}",
                                },
                            ]
                        },
                    }
                },
            },
            1,
        ),
        (
            "StepFunctions Properties Fn::If with Definition and matching substitution",
            {
                "Conditions": {"IsProd": {"Fn::Equals": ["a", "a"]}},
                "Parameters": {"MyVar": {"Type": "String"}},
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "Fn::If": [
                                "IsProd",
                                {
                                    "Definition": {"Resource": "${MyVar}"},
                                    "DefinitionSubstitutions": {"MyVar": "val"},
                                },
                                {
                                    "Definition": {"Resource": "ok"},
                                },
                            ]
                        },
                    }
                },
            },
            0,
        ),
        (
            "StepFunctions non-dict DefinitionSubstitutions (None)",
            {
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "DefinitionString": '{"Resource": "${MyVar}"}',
                            "DefinitionSubstitutions": None,
                        },
                    }
                }
            },
            1,
        ),
        (
            "StepFunctions non-dict DefinitionSubstitutions (list)",
            {
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "DefinitionString": '{"Resource": "${MyVar}"}',
                            "DefinitionSubstitutions": ["MyVar"],
                        },
                    }
                }
            },
            1,
        ),
        (
            "StepFunctions falsy DefinitionSubstitutions values in DefinitionString",
            {
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "DefinitionString": (
                                '{"a": "${EmptyStr}", "b": "${Zero}", "c": "${Flag}"}'
                            ),
                            "DefinitionSubstitutions": {
                                "EmptyStr": "",
                                "Zero": 0,
                                "Flag": False,
                            },
                        },
                    }
                }
            },
            0,
        ),
        (
            "StepFunctions falsy DefinitionSubstitutions values in Definition",
            {
                "Parameters": {
                    "EmptyStr": {"Type": "String"},
                    "Zero": {"Type": "String"},
                    "Flag": {"Type": "String"},
                },
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "Definition": {
                                "a": "${EmptyStr}",
                                "b": "${Zero}",
                                "c": "${Flag}",
                            },
                            "DefinitionSubstitutions": {
                                "EmptyStr": "",
                                "Zero": 0,
                                "Flag": False,
                            },
                        },
                    }
                },
            },
            0,
        ),
        (
            "StepFunctions empty DefinitionSubstitutions still flags missing variable",
            {
                "Resources": {
                    "StateMachine": {
                        "Type": "AWS::StepFunctions::StateMachine",
                        "Properties": {
                            "DefinitionString": '{"Resource": "${MyVar}"}',
                            "DefinitionSubstitutions": {},
                        },
                    }
                }
            },
            1,
        ),
    ],
    indirect=["template"],
)
def test_non_mapping_sections(name, template, expected, cfn):
    errs = SubNeeded().match(cfn)

    assert len(errs) == expected, f"Test {name!r} got {errs!r}"
