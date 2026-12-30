"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.properties.ImageId import ImageId


@pytest.fixture(scope="module")
def rule():
    rule = ImageId()
    yield rule


@pytest.fixture
def template():
    return {
        "Parameters": {
            "MyImageId": {
                "Type": "AWS::EC2::Image::Id",
            },
            "MyString": {
                "Type": "String",
            },
            "MySsmPattern": {
                "Type": "String",
                "AllowedPattern": r"resolve:ssm:.+|ami-\p{XDigit}+",
            },
            "MySsmDefault": {
                "Type": "String",
                "Default": (
                    "resolve:ssm:/aws/service/ami-amazon-linux-latest/"
                    "al2023-ami-kernel-default-x86_64"
                ),
            },
            "MySsmAllowedValues": {
                "Type": "String",
                "AllowedValues": [
                    "resolve:ssm:/aws/service/ami-amazon-linux-latest/"
                    "al2023-ami-kernel-default-x86_64",
                    "ami-12345678",
                ],
            },
            "MyAmiPattern": {
                "Type": "String",
                "AllowedPattern": r"ami-\p{XDigit}+",
            },
            "MyOrgSsmPattern": {
                "Type": "String",
                "AllowedPattern": r"^resolve:ssm:/myorg/ami/.+$",
            },
        },
        "Resources": {},
    }


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            "Valid Ref to a paraemter",
            "MyImageId",
            [],
        ),
        (
            "Valid Ref to a Pseudo-Parameter",
            "AWS::Region",
            [],
        ),
        (
            "Invalid Ref to a parameter of the wrong type",
            "MyString",
            [
                ValidationError(
                    "'String' is not one of ['AWS::EC2::Image::Id'"
                    ", 'AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>']",
                    path=deque([]),
                    schema_path=deque(["enum"]),
                    validator="enum",
                    rule=ImageId(),
                    path_override=deque(["Parameters", "MyString", "Type"]),
                ),
            ],
        ),
        (
            "Valid String parameter whose AllowedPattern accepts resolve:ssm:",
            "MySsmPattern",
            [],
        ),
        (
            "Valid String parameter whose Default is a resolve:ssm: reference",
            "MySsmDefault",
            [],
        ),
        (
            "Valid String parameter whose AllowedValues include resolve:ssm:",
            "MySsmAllowedValues",
            [],
        ),
        (
            "Valid String parameter whose AllowedPattern accepts resolve:ssm: "
            "outside /aws/service/",
            "MyOrgSsmPattern",
            [],
        ),
        (
            "Invalid String parameter whose AllowedPattern only accepts AMI ids",
            "MyAmiPattern",
            [
                ValidationError(
                    "'String' is not one of ['AWS::EC2::Image::Id'"
                    ", 'AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>']",
                    path=deque([]),
                    schema_path=deque(["enum"]),
                    validator="enum",
                    rule=ImageId(),
                    path_override=deque(["Parameters", "MyAmiPattern", "Type"]),
                ),
            ],
        ),
    ],
)
def test_validate(name, instance, expected, rule, validator):
    errs = list(rule.validate(validator, {}, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


_SSM_PARAMETER = """
Parameters:
  ImageId:
    Type: String
    AllowedPattern: 'resolve:ssm:.+|ami-\\p{XDigit}+'
"""

_PLAIN_PARAMETER = """
Parameters:
  ImageId:
    Type: String
"""

_RESOURCES = {
    "AutoScaling LaunchConfiguration": """
Resources:
  LaunchConfiguration:
    Type: AWS::AutoScaling::LaunchConfiguration
    Properties:
      ImageId:
        Ref: ImageId
      InstanceType: t3.micro
""",
    "Batch ComputeEnvironment": """
Resources:
  ComputeEnvironment:
    Type: AWS::Batch::ComputeEnvironment
    Properties:
      Type: MANAGED
      ComputeResources:
        Type: EC2
        ImageId:
          Ref: ImageId
        InstanceTypes:
          - optimal
        MaxvCpus: 256
        Subnets:
          - subnet-12345678
""",
    "Cloud9 EnvironmentEC2": """
Resources:
  Environment:
    Type: AWS::Cloud9::EnvironmentEC2
    Properties:
      ImageId:
        Ref: ImageId
      InstanceType: t3.micro
""",
    "EC2 Instance": """
Resources:
  Instance:
    Type: AWS::EC2::Instance
    Properties:
      ImageId:
        Ref: ImageId
      InstanceType: t3.micro
""",
    "EC2 LaunchTemplate": """
Resources:
  LaunchTemplate:
    Type: AWS::EC2::LaunchTemplate
    Properties:
      LaunchTemplateData:
        ImageId:
          Ref: ImageId
""",
    "EC2 SpotFleet": """
Resources:
  SpotFleet:
    Type: AWS::EC2::SpotFleet
    Properties:
      SpotFleetRequestConfigData:
        IamFleetRole: arn:aws:iam::123456789012:role/fleet
        TargetCapacity: 1
        LaunchSpecifications:
          - ImageId:
              Ref: ImageId
            InstanceType: t3.micro
""",
    "ImageBuilder Image": """
Resources:
  Image:
    Type: AWS::ImageBuilder::Image
    Properties:
      ImageRecipeArn: >-
        arn:aws:imagebuilder:us-east-1:123456789012:image-recipe/test/1.0.0
      ImageId:
        Ref: ImageId
""",
}


@pytest.mark.parametrize("resource", _RESOURCES.values(), ids=_RESOURCES.keys())
def test_resolve_ssm_string_parameter_all_paths(resource):
    """A String parameter constrained to resolve:ssm: values must not
    trigger W2506 on any of the seven ImageId paths."""
    template = "AWSTemplateFormatVersion: 2010-09-09\n" + _SSM_PARAMETER + resource
    matches = [m for m in lint(template) if m.rule.id == "W2506"]
    assert matches == []


@pytest.mark.parametrize("resource", _RESOURCES.values(), ids=_RESOURCES.keys())
def test_plain_string_parameter_all_paths(resource):
    """A plain String parameter still triggers W2506 on every path."""
    template = "AWSTemplateFormatVersion: 2010-09-09\n" + _PLAIN_PARAMETER + resource
    matches = [m for m in lint(template) if m.rule.id == "W2506"]
    assert len(matches) == 1
