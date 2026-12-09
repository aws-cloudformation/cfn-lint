"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.decode import decode_str
from cfnlint.rules.functions.SubNeeded import SubNeeded
from cfnlint.rules.parameters.Used import Used
from cfnlint.rules.resources.properties.Password import Password
from cfnlint.rules.resources.UniqueNames import UniqueNames
from cfnlint.template import Template


@pytest.mark.parametrize("rule", [Used, SubNeeded, Password, UniqueNames])
@pytest.mark.parametrize("parameters", ["", "MyBucket", "[MyBucket]"])
def test_parameters_section_not_an_object(rule, parameters):
    template, matches = decode_str(f"""
Parameters: {parameters}
Resources:
  MyBucket:
    Type: AWS::S3::Bucket
""")
    assert matches == []

    # E2001 reports the section itself; these rules have nothing to add
    assert rule().match(Template("test.yaml", template, ["us-east-1"])) == []
