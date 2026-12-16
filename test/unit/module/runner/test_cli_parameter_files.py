"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.config import ConfigMixIn
from cfnlint.runner import Runner

_TEMPLATE = """
Parameters:
  Cidr:
    Type: String
    Default: replace-me
Resources:
  V:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: !Ref Cidr
"""


@pytest.mark.parametrize(
    "parameter_file,expected",
    [
        ('[{"ParameterKey": "Cidr", "ParameterValue": "10.0.0.0/16"}]', 0),
        # no usable parameter file: the template is still linted once
        ("{{bad", 2),
    ],
)
def test_parameter_files_lint_once(tmp_path, parameter_file, expected):
    template = tmp_path / "template.yaml"
    template.write_text(_TEMPLATE)
    params = tmp_path / "params.json"
    params.write_text(parameter_file)

    config = ConfigMixIn(
        [str(template)], parameter_files=[str(params)], templates=[str(template)]
    )
    matches = list(Runner(config).run())

    assert len(matches) == expected


def test_two_parameter_files_lint_once(tmp_path):
    template = tmp_path / "template.yaml"
    template.write_text(_TEMPLATE)
    files = []
    for name in ("one.json", "two.json"):
        params = tmp_path / name
        params.write_text('[{"ParameterKey": "Cidr", "ParameterValue": "10.0.0.0/16"}]')
        files.append(str(params))

    config = ConfigMixIn(
        [str(template)], parameter_files=files, templates=[str(template)]
    )

    assert list(Runner(config).run()) == []
