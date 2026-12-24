"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.functions.GetAttFormat import GetAttFormat


@pytest.fixture(scope="module")
def rule():
    rule = GetAttFormat()
    rule._exceptions = ["AWS::EC2::SecurityGroup.Id"]
    yield rule


@pytest.fixture
def template():
    return {
        "Resources": {
            "MyBucket": {"Type": "AWS::S3::Bucket"},
            "MyVpc": {"Type": "AWS::EC2::VPC"},
            "MySecurityGroup": {"Type": "AWS::EC2::SecurityGroup"},
            "MyCustomResource": {"Type": "Custom::CustomResource"},
            "MySubTemplate": {"Type": "AWS::CloudFormation::Stack"},
            "MyProvisionedProduct": {
                "Type": "AWS::ServiceCatalog::CloudFormationProvisionedProduct"
            },
            "MyServerlessApplication": {"Type": "AWS::Serverless::Application"},
            "MySSMParameter": {"Type": "AWS::SSM::Parameter"},
            "MyWebFunction": {"Type": "AWS::Serverless::WebFunction"},
        },
    }


@pytest.mark.parametrize(
    "name,instance,schema,expected",
    [
        (
            "Valid GetAtt on a SAM WebFunction resolves against the generated type",
            ["MyWebFunction", "FunctionArn"],
            {"format": "AWS::Lambda::Function.Arn"},
            [],
        ),
        (
            "Invalid GetAtt on a SAM WebFunction with a different format",
            ["MyWebFunction", "FunctionArn"],
            {"format": "AWS::EC2::Subnet.Id"},
            [
                ValidationError(
                    "{'Fn::GetAtt': ['MyWebFunction', 'FunctionArn']} with formats "
                    "['AWS::Lambda::Function.Arn'] does not match destination "
                    "format of 'AWS::EC2::Subnet.Id'",
                    rule=GetAttFormat(),
                ),
            ],
        ),
        (
            "Valid GetAtt with a good format",
            ["MyVpc", "VpcId"],
            {"format": "AWS::EC2::VPC.Id"},
            [],
        ),
        (
            "Valid GetAtt to a custom resource",
            ["MyCustomResource", "ImageId"],
            {"format": "AWS::EC2::VPC.Id"},
            [],
        ),
        (
            "Valid GetAtt to a sub template ",
            ["MySubTemplate", "Outputs.ImageId"],
            {"format": "AWS::EC2::VPC.Id"},
            [],
        ),
        (
            "Valid GetAtt to a provisioned product ",
            ["MyProvisionedProduct", "Outputs.VpcId"],
            {"format": "AWS::EC2::VPC.Id"},
            [],
        ),
        (
            "Valid GetAtt to a serverless application output",
            ["MyServerlessApplication", "Outputs.TopicArn"],
            {"format": "AWS::SNS::Topic.TopicArn"},
            [],
        ),
        (
            "Valid GetAtt because of exception",
            ["MyBucket", "Arn"],
            {"format": "AWS::EC2::SecurityGroup.Id"},
            [],
        ),
        (
            "Valid GetAtt because of exception with attribute",
            ["MySSMParameter", "Value"],
            {"format": "AWS::EC2::Image.Id"},
            [],
        ),
        (
            "Invalid GetAtt with a bad format",
            ["MyBucket", "Arn"],
            {"format": "AWS::EC2::VPC.Id"},
            [
                ValidationError(
                    "{'Fn::GetAtt': ['MyBucket', 'Arn']} "
                    "does not match destination format of 'AWS::EC2::VPC.Id'",
                    rule=GetAttFormat(),
                )
            ],
        ),
        (
            "Invalid GetAtt with a getatt and no format",
            ["MyBucket", "WebsiteURL"],
            {"format": "AWS::EC2::VPC.Id"},
            [
                ValidationError(
                    "{'Fn::GetAtt': ['MyBucket', 'WebsiteURL']} "
                    "with formats ['uri'] does not match "
                    "destination format of 'AWS::EC2::VPC.Id'",
                    rule=GetAttFormat(),
                )
            ],
        ),
        (
            "Valid GetAtt matching one format in an anyOf destination",
            ["MyVpc", "VpcId"],
            {
                "anyOf": [
                    {"format": "AWS::KMS::Key.Arn"},
                    {"format": "AWS::EC2::VPC.Id"},
                ]
            },
            [],
        ),
        (
            "Invalid GetAtt matching no format in an anyOf destination",
            ["MyBucket", "Arn"],
            {
                "anyOf": [
                    {"format": "AWS::KMS::Key.Arn"},
                    {"format": "AWS::KMS::Key.Id"},
                    {"format": "AWS::KMS::Alias.AliasName"},
                ]
            },
            [
                ValidationError(
                    "{'Fn::GetAtt': ['MyBucket', 'Arn']} "
                    "does not match destination format of "
                    "['AWS::KMS::Key.Arn', 'AWS::KMS::Key.Id', "
                    "'AWS::KMS::Alias.AliasName']",
                    rule=GetAttFormat(),
                )
            ],
        ),
        (
            "Valid GetAtt with no format anywhere in the destination",
            ["MyBucket", "Arn"],
            {"type": "string"},
            [],
        ),
        (
            "Valid GetAtt to a resource that is not in the template",
            ["MyModuleSubResource", "Arn"],
            {"type": "string"},
            [],
        ),
        (
            "Valid GetAtt to an attribute that does not exist",
            ["MyBucket", "Nope"],
            {"format": "AWS::EC2::VPC.Id"},
            [],
        ),
        (
            "Valid GetAtt with a non-string attribute name",
            ["MyBucket", {"Ref": "Attr"}],
            {"type": "string"},
            [],
        ),
        (
            "Valid GetAtt with a non-string resource name",
            [{"Ref": "Resource"}, "Arn"],
            {"type": "string"},
            [],
        ),
        (
            "Valid GetAtt to a SAM WebFunction with no format in the destination",
            ["MyWebFunction", "FunctionArn"],
            {"type": "string"},
            [],
        ),
        (
            "Valid GetAtt to a SAM WebFunction with a matching format",
            ["MyWebFunction", "FunctionArn"],
            {"format": "AWS::Lambda::Function.Arn"},
            [],
        ),
        (
            "Invalid GetAtt to a SAM WebFunction with a bad format",
            ["MyWebFunction", "FunctionArn"],
            {"format": "AWS::EC2::VPC.Id"},
            [
                ValidationError(
                    "{'Fn::GetAtt': ['MyWebFunction', 'FunctionArn']} "
                    "with formats ['AWS::Lambda::Function.Arn'] does not match "
                    "destination format of 'AWS::EC2::VPC.Id'",
                    rule=GetAttFormat(),
                )
            ],
        ),
    ],
)
def test_validate(name, instance, schema, expected, rule, validator):
    errs = list(rule.validate(validator, schema, instance, schema))
    assert errs == expected, f"Test {name!r} got {errs!r}"
