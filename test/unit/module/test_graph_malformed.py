"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import lint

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
