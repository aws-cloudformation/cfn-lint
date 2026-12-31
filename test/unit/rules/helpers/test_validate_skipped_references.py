"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import pytest

from cfnlint import lint

_HEADER = """
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Env:
    Type: String
Conditions:
  IsUsWest2: !Equals [!Ref "AWS::Region", us-west-2]
  IsProd: !Equals [!Ref Env, prod]
Resources:
  Queue:
    Type: AWS::SQS::Queue
"""


@pytest.mark.parametrize(
    "name,properties,expected",
    [
        (
            "Values that are only wrong for the schema are not reported",
            "QueueName: !If [IsUsWest2, [a], ok]",
            [],
        ),
        (
            "A malformed Fn::If is reported",
            "QueueName: !If [IsUsWest2, !If [IsProd, a], ok]",
            [("E1028", "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::If")],
        ),
        (
            "Both branches of a nested Fn::If are checked",
            "QueueName: !If [IsUsWest2, !If [IsProd, !Ref A, !Ref B], ok]",
            [
                ("E1020", "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::If/1/Ref"),
                ("E1020", "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::If/2/Ref"),
            ],
        ),
        (
            "The branches of an Fn::If on an unknown condition are not checked",
            "QueueName: !If [IsUsWest2, !If [NoSuchCondition, !Ref A, b], ok]",
            [("E1028", "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::If/0")],
        ),
        (
            "An Fn::If on a null condition is reported once",
            "QueueName: !If [IsUsWest2, !If [null, a, b], ok]",
            [("E1028", "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::If/0")],
        ),
        (
            "The else branch can be the skipped one",
            "QueueName: !If [IsUsWest2, ok, !Ref A]",
            [("E1020", "Resources/Queue/Properties/QueueName/Fn::If/2/Ref")],
        ),
        (
            "A reference in the list form of Fn::Sub is checked",
            "QueueName: !If [IsUsWest2, !Sub ['${A}', {A: !GetAtt B.Arn}], ok]",
            [
                (
                    "E1019",
                    "Resources/Queue/Properties/QueueName/Fn::If/1/Fn::Sub/1/A/"
                    "Fn::GetAtt/0",
                )
            ],
        ),
        (
            "A branch the skipped branch rules out is not checked",
            "QueueName: !If [IsUsWest2, !If [IsUsWest2, a, !Ref A], ok]",
            [],
        ),
        (
            "A reference in a list in a nested Fn::If is checked",
            "Tags: !If [IsUsWest2, !If [IsProd, [{Key: a, Value: !Ref A}], []], []]",
            [
                (
                    "E1020",
                    "Resources/Queue/Properties/Tags/Fn::If/1/Fn::If/1/0/Value/Ref",
                ),
                (
                    "E3024",
                    "Resources/Queue/Properties/Tags/Fn::If/1/Fn::If/1/0/Value/Ref",
                ),
            ],
        ),
    ],
)
def test_validate_skipped_references(name, properties, expected):
    template = f"{_HEADER}    Properties:\n      {properties}\n"

    results = lint(template, regions=["us-east-1"])
    matches = sorted(
        (match.rule.id, match.path_string)
        for match in results
        if match.rule.id != "W8001"
    )

    assert matches == sorted(expected), f"{name!r} got {matches!r}"


@pytest.mark.parametrize(
    "name,resources,expected",
    [
        (
            "References inside Fn::ToJsonString and Fn::Length are checked",
            """
  Param:
    Type: AWS::SSM::Parameter
    Condition: IsUsWest2
    Properties:
      Type: String
      Value: !ToJsonString {topic: !Ref A}
  Param2:
    Type: AWS::SSM::Parameter
    Properties:
      Type: String
      Value: !If [IsUsWest2, !Select [!Length [!Ref A], [a, b]], ok]
""",
            [
                (
                    "E1031",
                    "Resources/Param/Properties/Value/Fn::ToJsonString/topic/Ref",
                ),
                (
                    "E1030",
                    "Resources/Param2/Properties/Value/Fn::If/1/Fn::Select/0/"
                    "Fn::Length/0/Ref",
                ),
            ],
        ),
    ],
)
def test_validate_skipped_references_language_extensions(name, resources, expected):
    template = (
        _HEADER.replace(
            'AWSTemplateFormatVersion: "2010-09-09"\n',
            'AWSTemplateFormatVersion: "2010-09-09"\n'
            "Transform: AWS::LanguageExtensions\n",
        )
        + "    Properties: {}\n"
        + resources
    )

    results = lint(template, regions=["us-east-1"])
    matches = sorted(
        (match.rule.id, match.path_string)
        for match in results
        if match.rule.id != "W8001"
    )

    assert matches == sorted(expected), f"{name!r} got {matches!r}"


@pytest.mark.parametrize(
    "name,template,regions,expected",
    [
        (
            "A function in a skipped branch does not hide a finding of a "
            "composite keyword",
            """
AWSTemplateFormatVersion: "2010-09-09"
Conditions:
  IsUsWest2: !Equals [!Ref "AWS::Region", us-west-2]
Resources:
  Eni:
    Type: AWS::EC2::NetworkInterface
    Properties:
      SubnetId: subnet-12345678
      Ipv6Addresses:
        - Ipv6Address: "2001:db8::1"
      Ipv6AddressCount: !If [IsUsWest2, 1, !Ref "AWS::NoValue"]
""",
            ["us-west-2"],
            [("E3002", "Resources/Eni/Properties")],
        ),
        (
            "The findings of a skipped resource are labelled as for any other resource",
            """
AWSTemplateFormatVersion: "2010-09-09"
Transform: AWS::Serverless-2016-10-31
Conditions:
  IsUsWest2: !Equals [!Ref "AWS::Region", us-west-2]
Resources:
  Table:
    Type: AWS::Serverless::SimpleTable
  Queue:
    Type: AWS::SQS::Queue
    Condition: IsUsWest2
    Properties:
      QueueName: !Ref MissingRef
""",
            ["us-east-1"],
            [
                ("E1020", "Resources/Queue/Properties/QueueName/Ref"),
                ("E3030", ""),
                ("E3031", ""),
            ],
        ),
    ],
)
def test_validate_skipped_references_templates(name, template, regions, expected):
    results = lint(template, regions=regions)
    matches = sorted(
        (match.rule.id, match.path_string)
        for match in results
        if match.rule.id != "W8001"
    )

    assert matches == sorted(expected), f"{name!r} got {matches!r}"
