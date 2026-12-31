"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from test.unit.rules import BaseRuleTestCase

from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.resources.Configuration import Configuration


class TestResourceConfiguration(BaseRuleTestCase):
    """Test AWS Types"""

    def setUp(self):
        """Setup"""
        super(TestResourceConfiguration, self).setUp()
        self.rule = Configuration()

    def test_configurations(self):
        validator = CfnTemplateValidator({})
        errors = list(
            self.rule.validate(validator, "cfnResources", {"foo": {"Type": "bar"}}, {})
        )
        self.assertListEqual(
            errors,
            [],
            errors,
        )

        errors = list(self.rule.validate(validator, "cfnResources", {"foo": []}, {}))

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "[] is not of type 'object'",
                    rule=Configuration(),
                    path=deque(["foo"]),
                    schema_path=deque(["patternProperties", "^[a-zA-Z0-9]+$", "type"]),
                    validator="type",
                    validator_value="object",
                    instance=[],
                ),
            ],
            errors,
        )

    def test_serverless_additional_properties_are_warnings(self):
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": "AWS::Serverless::Function",
                        "Handler": "Wrong level",
                        "Properties": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "W3001")
        self.assertEqual(
            errors[0].message,
            "Additional resource properties are ignored by the SAM transform "
            "('Handler' was unexpected)",
        )

    def test_standard_resource_additional_properties_are_errors(self):
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Bucket": {
                        "Type": "AWS::S3::Bucket",
                        "Comment": "Wrong level",
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "E3001")

        errors = list(
            self.rule.validate(validator, "cfnResources", {"foo": {"Type": []}}, {})
        )

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "[] is not of type 'string'",
                    rule=Configuration(),
                    path=deque(["foo", "Type"]),
                    schema_path=deque(
                        [
                            "patternProperties",
                            "^[a-zA-Z0-9]+$",
                            "properties",
                            "Type",
                            "type",
                        ]
                    ),
                    validator="type",
                    validator_value="string",
                    instance=[],
                ),
            ],
            errors,
        )

    def test_invalid_logical_name_serverless_stays_e3001(self):
        """Invalid logical name (my-func) with Serverless Type stays E3001.

        Covers the len(err.path) < 2 guard - a top-level additionalProperties
        violation (path length 1) must stay E3001, not become W3001.
        """
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "my-func": {
                        "Type": "AWS::Serverless::Function",
                        "Properties": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "E3001")
        self.assertEqual(errors[0].validator, "additionalProperties")
        self.assertEqual(len(errors[0].path), 1)
        self.assertIn("my-func", errors[0].message)

    def test_non_dict_error_instance_passes_through(self):
        """Non-dict error instance does not crash the serverless check.

        Covers the isinstance(err.instance, dict) guard: a forbidden
        property with a scalar value (TargetType lambda with Port)
        yields an additionalProperties error whose instance is the
        scalar value, not a dict. Without the guard this raised
        AttributeError, surfacing as E1101 instead of the E3681
        finding. The error must pass through untouched.
        """
        err = ValidationError(
            "Additional properties are not allowed ('Port' was unexpected)",
            validator="additionalProperties",
            path=deque(["TargetGroup", "Properties", "Port"]),
            instance=443,
        )

        self.assertFalse(self.rule._is_serverless_additional_property(err))

    def test_non_additional_properties_error_passes_through(self):
        """Non-additionalProperties error on Serverless resource passes through.

        Covers the err.validator != "additionalProperties" guard.
        """
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": ["AWS::Serverless::Function"],
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "E3001")
        self.assertEqual(errors[0].validator, "type")
        self.assertIn("is not of type 'string'", errors[0].message)

    def test_multiple_unknown_attrs_multiple_w3001(self):
        """Multiple unknown resource-level attrs produce multiple W3001 findings."""
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": "AWS::Serverless::Function",
                        "Timeout": 3,
                        "Handler": "Also wrong level",
                        "Runtime": "python3.12",
                        "Properties": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 3)
        for error in errors:
            self.assertEqual(error.rule.id, "W3001")
            self.assertIn(
                "Additional resource properties are ignored by the SAM transform",
                error.message,
            )

    def test_other_sam_types_w3001(self):
        """Other SAM types beyond Function with stray resource-level attr get W3001."""
        validator = CfnTemplateValidator({})

        # AWS::Serverless::Api
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Api": {
                        "Type": "AWS::Serverless::Api",
                        "Name": "Wrong level",
                        "Properties": {
                            "StageName": "prod",
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "W3001")

        # AWS::Serverless::StateMachine
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "StateMachine": {
                        "Type": "AWS::Serverless::StateMachine",
                        "Name": "Wrong level",
                        "Properties": {
                            "Definition": {},
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "W3001")

        # AWS::Serverless::SimpleTable
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Table": {
                        "Type": "AWS::Serverless::SimpleTable",
                        "Name": "Wrong level",
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "W3001")

    def test_valid_sam_resource_no_w3001(self):
        """Valid SAM resource with only allowed attrs produces no W3001."""
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": "AWS::Serverless::Function",
                        "Condition": "IsProduction",
                        "DependsOn": "AnotherResource",
                        "Metadata": {"key": "value"},
                        "Properties": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        w3001_errors = [e for e in errors if e.rule.id == "W3001"]
        self.assertEqual(len(w3001_errors), 0)

    def test_did_you_mean_message_variant_w3001(self):
        """Stray key close to a valid one gets rewritten W3001 with 'Did you mean'."""
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": "AWS::Serverless::Function",
                        "Propertiez": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "W3001")
        self.assertIn(
            "Additional resource properties are ignored by the SAM transform",
            errors[0].message,
        )
        self.assertIn("Did you mean", errors[0].message)

    def test_resource_level_description(self):
        """A string resource-level Description is accepted, anything else is E3001."""
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Handle": {
                        "Type": "AWS::CloudFormation::WaitConditionHandle",
                        "Description": "resource level description",
                    },
                    "Topic": {
                        "Type": "AWS::SNS::Topic",
                        "Description": "resource level description",
                        "Properties": {},
                    },
                },
                {},
            )
        )

        self.assertListEqual(errors, [], errors)

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Topic": {
                        "Type": "AWS::SNS::Topic",
                        "Description": ["resource level description"],
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "E3001")
        self.assertEqual(errors[0].validator, "type")
        self.assertEqual(list(errors[0].path), ["Topic", "Description"])

    def test_resource_level_version(self):
        """A string resource-level Version is accepted on non-custom resources.

        CloudFormation accepts, type-checks and then discards a string
        resource-level Version on every resource type, the same as
        Description, so it is valid CloudFormation and E3001 must not
        fire. A non-string Version on a non-custom resource is still
        rejected, and custom resources keep accepting Version.
        """
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Topic": {
                        "Type": "AWS::SNS::Topic",
                        "Version": "1.0",
                        "Properties": {},
                    },
                    "Policy": {
                        "Type": "AWS::S3::BucketPolicy",
                        "Version": "1.0",
                        "Properties": {},
                    },
                },
                {},
            )
        )

        self.assertListEqual(errors, [], errors)

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Topic": {
                        "Type": "AWS::SNS::Topic",
                        "Version": 1,
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].rule.id, "E3001")
        self.assertEqual(errors[0].validator, "not")
        self.assertEqual(list(errors[0].path), ["Topic"])

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Custom": {
                        "Type": "Custom::Thing",
                        "Version": 1,
                        "Properties": {},
                    }
                },
                {},
            )
        )

        self.assertListEqual(errors, [], errors)

    def test_serverless_resource_level_description_no_warning(self):
        """A string resource-level Description on a SAM resource must not warn.

        W3001 exists for resource-level keys that only deploy because the SAM
        transform strips them. Description is not one of those: CloudFormation
        itself accepts, type-checks and then discards a resource-level
        Description on every resource type, so it is valid CloudFormation and
        neither W3001 nor E3001 applies.
        """
        validator = CfnTemplateValidator({})

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {
                    "Function": {
                        "Type": "AWS::Serverless::Function",
                        "Description": "resource level description",
                        "Properties": {
                            "CodeUri": "src/",
                            "Handler": "app.handler",
                            "Runtime": "python3.12",
                        },
                    }
                },
                {},
            )
        )

        self.assertListEqual(errors, [], errors)
