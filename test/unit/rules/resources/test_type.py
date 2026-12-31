"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from test.unit.rules import BaseRuleTestCase
from unittest.mock import Mock, patch

from cfnlint.context import create_context_for_template
from cfnlint.decode import decode_str
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.resources.ResourceType import ResourceType
from cfnlint.template import Template


class TestType(BaseRuleTestCase):
    """Test AWS Types"""

    def setUp(self):
        """Setup"""
        super(TestType, self).setUp()
        self.rule = ResourceType()

    def test_property_names(self):
        validator = CfnTemplateValidator({})
        errors = list(
            self.rule.validate(
                validator, "cfnResourceType", {"Type": "AWS::S3::Bucket"}, {}
            )
        )
        self.assertListEqual(
            errors,
            [],
            errors,
        )

    @patch("cfnlint.template.Template", autospec=True)
    def test_types_with_conditions(self, cfn):
        cfn = Mock()
        cfn.conditions = Mock()
        cfn.conditions.build_scenerios_on_region.return_value = [True]
        validator = CfnTemplateValidator({}).evolve(cfn=cfn)
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {"Type": "Foo::Bar::Type", "Condition": "IsUsEast1"},
                {},
            )
        )

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "Resource type 'Foo::Bar::Type' does not exist in 'us-east-1'",
                    path=deque(["Type"]),
                    schema_path=deque([]),
                    rule=ResourceType(),
                ),
            ],
            errors,
        )

    @patch("cfnlint.template.Template", autospec=True)
    def test_types_with_conditions_false(self, cfn):
        cfn = Mock()
        cfn.conditions = Mock()
        cfn.conditions.build_scenerios_on_region.return_value = [False]
        validator = CfnTemplateValidator({}).evolve(cfn=cfn)
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {"Type": "Foo::Bar::Type", "Condition": "IsUsEast1"},
                {},
            )
        )

        self.assertListEqual(errors, [], errors)

    @patch("cfnlint.template.Template", autospec=True)
    def test_types_with_conditions_false_and_true(self, cfn):
        cfn = Mock()
        cfn.conditions = Mock()
        cfn.conditions.build_scenerios_on_region.return_value = [True, False]
        validator = CfnTemplateValidator({}).evolve(cfn=cfn)
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {"Type": "Foo::Bar::Type", "Condition": "IsUsEast1"},
                {},
            )
        )

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "Resource type 'Foo::Bar::Type' does not exist in 'us-east-1'",
                    path=deque(["Type"]),
                    schema_path=deque([]),
                    rule=ResourceType(),
                ),
            ],
            errors,
        )

    def test_types_with_partition_conditions(self):
        template = decode_str(
            """
        Conditions:
          IsChina: !Equals [!Ref AWS::Partition, "aws-cn"]
        Resources:
          ChinaOnly:
            Type: Foo::Bar::Type
            Condition: IsChina
        """
        )[0]
        cfn = Template("", template, ["us-east-1", "cn-north-1"])
        validator = CfnTemplateValidator({}).evolve(
            cfn=cfn, context=create_context_for_template(cfn)
        )
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {"Type": "Foo::Bar::Type", "Condition": "IsChina"},
                {},
            )
        )

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    "Resource type 'Foo::Bar::Type' does not exist in 'cn-north-1'",
                    path=deque(["Type"]),
                    schema_path=deque([]),
                    rule=ResourceType(),
                ),
            ],
            errors,
        )

    def test_types_with_condition_false_in_region(self):
        """E3006 skips a type whose Condition is false in the region

        The condition is decided without comparing Ref AWS::Region to a
        literal: an Equals of two different literals, and an Equals on a
        Fn::FindInMap keyed by Ref AWS::Region.  A condition that is true
        in the region, one that depends on a parameter, and one whose
        mapping has no entry for the region are still reported.
        """
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
        Mappings:
          RegionSettings:
            us-east-1:
              ProfilerAvailable: "true"
            us-west-1:
              ProfilerAvailable: "false"
          PartialSettings:
            us-east-1:
              ProfilerAvailable: "true"
        Conditions:
          LiteralFalse: !Equals ["us-west-1", "us-east-1"]
          LiteralTrue: !Equals ["us-west-1", "us-west-1"]
          MappingAvailable: !Equals
            - !FindInMap [RegionSettings, !Ref AWS::Region, ProfilerAvailable]
            - "true"
          MappingMissing: !Equals
            - !FindInMap [PartialSettings, !Ref AWS::Region, ProfilerAvailable]
            - "true"
          IsProd: !Equals [!Ref Environment, "prod"]
        Resources:
          LiteralFalseResource:
            Type: Foo::Bar::Type
            Condition: LiteralFalse
          MappingResource:
            Type: Foo::Bar::Type
            Condition: MappingAvailable
          LiteralTrueResource:
            Type: Foo::Bar::Type
            Condition: LiteralTrue
          MappingMissingResource:
            Type: Foo::Bar::Type
            Condition: MappingMissing
          UnknownResource:
            Type: Foo::Bar::Type
            Condition: IsProd
        """
        )[0]
        cfn = Template("", template, ["us-west-1"])
        validator = CfnTemplateValidator({}).evolve(
            cfn=cfn, context=create_context_for_template(cfn)
        )

        reported = {
            name
            for name, resource in template["Resources"].items()
            if list(self.rule.validate(validator, "cfnResources", resource, {}))
        }

        self.assertSetEqual(
            reported,
            {"LiteralTrueResource", "MappingMissingResource", "UnknownResource"},
        )

    def test_types_with_ssm_parameter_condition(self):
        """E3006 still reports a type gated on an SSM parameter value

        AllowedValues on an AWS::SSM::Parameter::Value<String>
        parameter constrain the SSM path, not the value Ref returns,
        so the condition can be true in us-west-1 (where the type does
        not exist) even though "prod" is not an AllowedValue.
        """
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: AWS::SSM::Parameter::Value<String>
            Default: /environment
            AllowedValues:
              - /environment
        Conditions:
          CreateProfilingGroup: !Equals [!Ref Environment, prod]
        Resources:
          ProfilingGroup:
            Type: AWS::CodeGuruProfiler::ProfilingGroup
            Condition: CreateProfilingGroup
            Properties:
              ProfilingGroupName: profiling-group
        """
        )[0]
        cfn = Template("", template, ["us-west-1"])
        validator = CfnTemplateValidator({}).evolve(
            cfn=cfn, context=create_context_for_template(cfn)
        )

        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                template["Resources"]["ProfilingGroup"],
                {},
            )
        )

        self.assertEqual(len(errors), 1, errors)
        self.assertIn("us-west-1", errors[0].message)

    @patch("cfnlint.template.Template", autospec=True)
    def test_types_bad_sam_types(self, cfn):
        cfn = Mock()
        cfn.conditions = Mock()
        cfn.conditions.build_scenerios_on_region.return_value = [False]
        validator = CfnTemplateValidator({}).evolve(cfn=cfn)
        errors = list(
            self.rule.validate(
                validator,
                "cfnResources",
                {"Type": "AWS::Serverless::Foo"},
                {},
            )
        )

        self.assertListEqual(
            errors,
            [
                ValidationError(
                    (
                        "Resource type 'AWS::Serverless::Foo' "
                        "does not exist in 'us-east-1'"
                    ),
                    path=deque(["Type"]),
                    schema_path=deque([]),
                    rule=ResourceType(),
                ),
            ],
            errors,
        )
