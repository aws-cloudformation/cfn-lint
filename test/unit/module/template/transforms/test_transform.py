"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import pytest

from cfnlint.api import lint
from cfnlint.template import Template
from cfnlint.template.transforms.transform import Transform


class TestTransform:
    def test_language_extensions_runs_before_sam_globals(self):
        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Transform": [
                "AWS::LanguageExtensions",
                "AWS::Serverless-2016-10-31",
            ],
            "Globals": {
                "Function": {
                    "Runtime": "python3.12",
                    "Timeout": 30,
                }
            },
            "Resources": {
                "Fn::ForEach::Functions": [
                    "Name",
                    ["Alpha", "Beta"],
                    {
                        "${Name}Fn": {
                            "Type": "AWS::Serverless::Function",
                            "Properties": {
                                "Handler": "index.handler",
                                "InlineCode": "def handler(e, c): pass",
                            },
                        }
                    },
                ]
            },
        }
        cfn = Template("", template, regions=["us-east-1"])
        matches = Transform().transform(cfn)
        assert matches == []
        for fn_name in ("AlphaFn", "BetaFn"):
            props = cfn.template["Resources"][fn_name]["Properties"]
            assert props["Runtime"] == "python3.12"
            assert props["Timeout"] == 30
            assert props["Handler"] == "index.handler"

    def test_duplicate_sam_transform_merges_globals_once(self):
        layer_arn = "arn:aws:lambda:us-east-1:123456789012:layer:my-layer:1"
        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Transform": [
                "AWS::Serverless-2016-10-31",
                "AWS::Serverless-2016-10-31",
            ],
            "Globals": {
                "Function": {
                    "Layers": [layer_arn],
                }
            },
            "Resources": {
                "MyFn": {
                    "Type": "AWS::Serverless::Function",
                    "Properties": {
                        "Runtime": "python3.12",
                        "Handler": "index.handler",
                        "InlineCode": "def handler(e, c): pass",
                    },
                }
            },
        }
        cfn = Template("", template, regions=["us-east-1"])
        matches = Transform().transform(cfn)
        assert matches == []
        props = cfn.template["Resources"]["MyFn"]["Properties"]
        assert props["Layers"] == [layer_arn]


@pytest.mark.parametrize("section", ["", "[]"])
def test_sam_parameters_section_not_an_object(section):
    matches = lint(f"""
Transform: AWS::Serverless-2016-10-31
Parameters: {section}
Resources:
  MyTable:
    Type: AWS::Serverless::SimpleTable
""")

    assert [match.rule.id for match in matches] == ["E2001"]


@pytest.mark.parametrize("section", ["", "[]"])
def test_sam_resources_section_not_an_object(section):
    matches = lint(f"""
Transform: AWS::Serverless-2016-10-31
Resources: {section}
Outputs:
  TableName:
    Value: !Ref MyTable
""")

    rules = {match.rule.id for match in matches}
    assert "E3001" in rules
