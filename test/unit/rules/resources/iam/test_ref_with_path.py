"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.api import lint
from cfnlint.config import ManualArgs
from cfnlint.rules.resources.iam.RefWithPath import RefWithPath  # pylint: disable=E0401


class TestRefWithPath(BaseRuleTestCase):
    """Test IAM Policies"""

    def setUp(self):
        """Setup"""
        super(TestRefWithPath, self).setUp()
        self.collection.register(RefWithPath())
        self.success_templates = [
            "test/fixtures/templates/good/resources/iam/ref_with_path.yaml"
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/iam/ref_with_path.yaml", 1
        )


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/", set()),
        ("/team/", {"E3050"}),
        ("!Ref Path", set()),
        ("!If [IsRoot, /, /]", set()),
        ("!Sub '${Path}'", set()),
    ],
)
def test_path_values(path, expected):
    template = f"""
Parameters:
  Path: {{Type: String, Default: /}}
Conditions:
  IsRoot: !Equals [!Ref Path, /]
Resources:
  Role:
    Type: AWS::IAM::Role
    Properties:
      Path: {path}
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement:
          - Effect: Allow
            Principal: {{Service: codebuild.amazonaws.com}}
            Action: sts:AssumeRole
  Project:
    Type: AWS::CodeBuild::Project
    Properties:
      ServiceRole: !Ref Role
      Artifacts: {{Type: NO_ARTIFACTS}}
      Environment:
        ComputeType: BUILD_GENERAL1_SMALL
        Image: aws/codebuild/standard:7.0
        Type: LINUX_CONTAINER
      Source: {{Type: NO_SOURCE, BuildSpec: buildspec.yml}}
"""
    matches = lint(template, config=ManualArgs(regions=["us-east-1"]))
    assert {m.rule.id for m in matches} & {"E0002", "E3050"} == expected
