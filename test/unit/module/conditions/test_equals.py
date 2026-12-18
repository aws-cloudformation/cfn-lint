"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from unittest import TestCase

from cfnlint.api import lint
from cfnlint.conditions._equals import Equal
from cfnlint.conditions._utils import get_hash
from cfnlint.context import Context
from cfnlint.context.context import Parameter


class TestEquals(TestCase):
    """Test Equals"""

    def setUp(self) -> None:
        self.equals = {"Ref": "AWS::Region"}
        self.equals_h = get_hash(self.equals)

        self.parameter_region = {"Ref": "Region"}
        self.parameter_region_h = get_hash(self.parameter_region)

        self.parameter_env = {"Ref": "Environment"}
        self.parameter_env_h = get_hash(self.parameter_env)

        return super().setUp()

    def test_equals_error_test(self):
        """Test equals scenarios condition"""
        equal = Equal([self.equals, "us-east-1"])

        with self.assertRaises(ValueError):
            equal.test({"foo": "bar"})

    def test_equals_left_test(self):
        """Test equals scenarios condition"""
        equal = Equal([self.equals, "us-east-1"])

        self.assertTrue(equal.test({self.equals_h: "us-east-1"}))
        self.assertFalse(equal.test({self.equals_h: "us-west-2"}))

        equal = Equal([self.equals, self.parameter_region])
        self.assertTrue(
            equal.test(
                {
                    self.equals_h: self.parameter_region_h,
                    self.parameter_region_h: self.equals_h,
                }
            )
        )
        self.assertFalse(equal.test({self.equals_h: self.parameter_env_h}))

    def test_equals_left_right(self):
        """Test equals scenarios condition"""
        equal = Equal(["us-east-1", self.equals])

        self.assertTrue(equal.test({self.equals_h: "us-east-1"}))
        self.assertFalse(equal.test({self.equals_h: "us-west-2"}))

        equal = Equal([self.parameter_region, self.equals])
        self.assertTrue(
            equal.test(
                {
                    self.equals_h: self.parameter_region_h,
                    self.parameter_region_h: self.equals_h,
                }
            )
        )
        self.assertFalse(equal.test({self.equals_h: self.parameter_env_h}))

    def test_equal_string_test(self):
        """Test equals scenarios condition"""
        equal = Equal(["us-west-2", "us-east-1"])

        self.assertFalse(equal.test({"foo": "bar"}))

    def test_equals_is_partition(self):
        """Test Equals against Ref AWS::Partition"""
        equal = Equal([{"Ref": "AWS::Partition"}, "aws-iso"])
        self.assertEqual(equal.is_partition, (True, "aws-iso"))
        self.assertEqual(equal.is_region, (False, ""))

        equal = Equal(["aws-cn", {"Ref": "AWS::Partition"}])
        self.assertEqual(equal.is_partition, (True, "aws-cn"))

        equal = Equal([self.equals, "us-east-1"])
        self.assertEqual(equal.is_partition, (False, ""))
        self.assertEqual(equal.is_region, (True, "us-east-1"))

        equal = Equal([self.parameter_env, "prod"])
        self.assertEqual(equal.is_partition, (False, ""))

    def test_equals_bool_string_static(self):
        """Test Fn::Equals compares booleans as lowercase strings"""
        self.assertIs(Equal([True, "true"]).is_static, True)
        self.assertIs(Equal([True, "True"]).is_static, False)
        self.assertIs(Equal([False, "false"]).is_static, True)
        self.assertIs(Equal([False, "False"]).is_static, False)
        self.assertIs(Equal([1, "1"]).is_static, True)
        self.assertIs(Equal(["false", False]).is_static, True)
        self.assertIs(Equal([True, True]).is_static, True)
        self.assertIs(Equal([True, False]).is_static, False)

    def test_equals_bool_string_rules_w1001_e3005(self):
        """Test W1001 and E3005 with boolean/string Fn::Equals"""
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Conditions:
  IsEnabled: !Equals [true, "{val}"]
Resources:
  Topic:
    Type: AWS::SNS::Topic
    Condition: IsEnabled
  Parameter:
    Type: AWS::SSM::Parameter
    Properties:
      Type: String
      Value: !GetAtt Topic.TopicName
  Queue:
    Type: AWS::SQS::Queue
    DependsOn: Topic
Outputs:
  TopicArn:
    Value: !Ref Topic
"""
        matches_true = lint(template.format(val="true"), regions=["us-east-1"])
        rule_ids_true = {m.rule.id for m in matches_true}
        self.assertNotIn("W1001", rule_ids_true)
        self.assertNotIn("E3005", rule_ids_true)

        matches_false = lint(template.format(val="True"), regions=["us-east-1"])
        rule_ids_false = {m.rule.id for m in matches_false}
        self.assertIn("W1001", rule_ids_false)
        self.assertIn("E3005", rule_ids_false)

    def test_equals_bool_string_rule_e3019(self):
        """Test E3019 with boolean/string Fn::Equals"""
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Conditions:
  IsEnabled: !Equals [true, "{val}"]
Resources:
  BucketA:
    Type: AWS::S3::Bucket
    Condition: IsEnabled
    Properties:
      BucketName: example-bucket-name
  BucketB:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: example-bucket-name
"""
        matches_true = lint(template.format(val="true"), regions=["us-east-1"])
        rule_ids_true = {m.rule.id for m in matches_true}
        self.assertIn("E3019", rule_ids_true)

        matches_false = lint(template.format(val="True"), regions=["us-east-1"])
        rule_ids_false = {m.rule.id for m in matches_false}
        self.assertNotIn("E3019", rule_ids_false)

    def test_equals_bool_allowed_values_e3019(self):
        """Test E3019 with boolean AllowedValues compared to boolean literal"""
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Enabled:
    Type: String
    AllowedValues: [true, false]
Conditions:
  IsEnabled: !Equals [!Ref Enabled, true]
Resources:
  BucketA:
    Type: AWS::S3::Bucket
    Condition: IsEnabled
    Properties:
      BucketName: example-bucket-name
  BucketB:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: example-bucket-name
"""
        matches = lint(template, regions=["us-east-1"])
        rule_ids = {m.rule.id for m in matches}
        self.assertIn("E3019", rule_ids)

    def test_equals_bool_allowed_values_w1001(self):
        """Test W1001 with boolean AllowedValues exhaustive conditions"""
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Enabled:
    Type: String
    AllowedValues: [true, false]
Conditions:
  IsEnabled: !Equals [!Ref Enabled, true]
  IsDisabled: !Equals [!Ref Enabled, false]
Resources:
  TopicOn:
    Type: AWS::SNS::Topic
    Condition: IsEnabled
  TopicOff:
    Type: AWS::SNS::Topic
    Condition: IsDisabled
Outputs:
  TopicArn:
    Value: !If [IsEnabled, !Ref TopicOn, !Ref TopicOff]
"""
        matches = lint(template, regions=["us-east-1"])
        rule_ids = {m.rule.id for m in matches}
        self.assertNotIn("W1001", rule_ids)

    def test_parameter_ref_value_bool(self):
        """Test Parameter.ref_value and default_value stringify booleans as lowercase"""
        context = Context(["us-east-1"])
        param_allowed = Parameter({"Type": "String", "AllowedValues": [True, False]})
        self.assertEqual(
            list(param_allowed.ref_value(context)),
            [
                ("true", deque(["AllowedValues", 0])),
                ("false", deque(["AllowedValues", 1])),
            ],
        )
        param_default = Parameter({"Type": "String", "Default": True})
        self.assertEqual(
            list(param_default.ref_value(context)),
            [("true", deque(["Default"]))],
        )
