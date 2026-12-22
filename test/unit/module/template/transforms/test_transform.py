"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import lint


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
