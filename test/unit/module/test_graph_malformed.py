"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json

import pytest

from cfnlint.api import lint
from cfnlint.graph import Graph
from cfnlint.template import Template

_PREFIX = "Transform: AWS::LanguageExtensions\n"


@pytest.mark.parametrize(
    "template",
    [
        'Resources:\n  MyResource:\n    Type: "${a}"\n',
        'Parameters:\n  MyParameter:\n    Type: "${a}"\nResources: {}\n',
        'Resources: {}\nOutputs:\n  "{a}":\n    Value: b\n',
        "Resources:\n  MyTopic:\n    Type: AWS::SNS::Topic\n    Properties:\n"
        '      TopicName: !Sub ["${a}", 1]\n',
    ],
    ids=["resource-type", "parameter-type", "output-name", "sub-variables"],
)
def test_graph_does_not_crash(template):
    lint(_PREFIX + template)


def test_sam_globals_with_non_string_type():
    lint(
        "Transform: AWS::Serverless-2016-10-31\n"
        "Globals:\n  Function:\n    Timeout: 3\n"
        "Resources:\n  MyResource:\n    Type: !Sub a\n"
    )


_bucket = {"Type": "AWS::S3::Bucket", "Condition": "IsProd"}
_topic = {
    "Type": "AWS::SNS::Topic",
    "Properties": {"TopicName": {"Ref": "MyBucket"}},
}

_RESOURCE_TEMPLATE = """
Conditions:
  IsProd: !Equals [!Ref AWS::Region, us-east-1]
Resources:
  MyBucket:
    Condition: IsProd
    Type: {bucket_type}
  MyTopic:
    Type: {topic_type}
    Properties:
      TopicName: !Ref MyBucket
"""


@pytest.mark.parametrize(
    "bucket_type,topic_type",
    [
        ("", "AWS::SNS::Topic"),
        ("[AWS::S3::Bucket]", "AWS::SNS::Topic"),
        ("AWS::S3::Bucket", ""),
    ],
    ids=["target-type-is-null", "target-type-is-a-list", "source-type-is-null"],
)
def test_resource_with_non_string_type(bucket_type, topic_type):
    matches = lint(
        _RESOURCE_TEMPLATE.format(bucket_type=bucket_type, topic_type=topic_type)
    )

    assert "E0002" not in [match.rule.id for match in matches]
    assert [match.message for match in matches if match.rule.id == "W1001"] == [
        "Ref to resource 'MyBucket' that may not be available when condition "
        "'IsProd' is False at Resources/MyTopic/Properties/TopicName"
    ]


@pytest.mark.parametrize(
    "resources",
    [
        {"MyBucket": "foo", "MyTopic": _topic},
        {"MyBucket": _bucket, "MyTopic": [{"Ref": "MyBucket"}]},
    ],
    ids=["target-is-a-string", "source-is-a-list"],
)
def test_resource_is_not_an_object(resources):
    template = {
        "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "AWS::Region"}, "a"]}},
        "Resources": resources,
    }

    matches = lint(json.dumps(template))

    assert not [match for match in matches if match.rule.id in ["E0002", "W1001"]]


@pytest.mark.parametrize(
    "resources",
    [
        {"MyBucket": {"Type": None}, "MyTopic": _topic},
        {"MyBucket": "foo", "MyTopic": _topic},
        {"MyBucket": _bucket, "MyTopic": [{"Ref": "MyBucket"}]},
    ],
    ids=["type-is-null", "target-is-a-string", "source-is-a-list"],
)
def test_drawing_malformed_resources(resources):
    pytest.importorskip("networkx")
    pytest.importorskip("pydot")

    dot = Graph(Template("", {"Resources": resources})).to_dot_string()

    assert dot.startswith('digraph "template"')
