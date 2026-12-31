"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.api import lint
from cfnlint.config import ManualArgs
from cfnlint.rules.resources.PreviousGenerationInstanceType import (  # pylint: disable=E0401
    PreviousGenerationInstanceType,
)


class TestPreviousGenerationInstanceType(BaseRuleTestCase):
    def setUp(self):
        super(TestPreviousGenerationInstanceType, self).setUp()
        self.collection.register(PreviousGenerationInstanceType())

    def test_file_positive(self):
        self.helper_file_positive()

    def test_file_negative(self):
        self.helper_file_negative(
            "test/fixtures/templates/bad/previous_generation_instances.yaml", 4
        )


def test_fleets():
    template = """
Resources:
  Fleet:
    Type: AWS::EC2::EC2Fleet
    Properties:
      TargetCapacitySpecification: {TotalTargetCapacity: 1}
      LaunchTemplateConfigs:
        - Overrides:
            - InstanceType: m5.large
            - InstanceType: m3.large
  SpotFleet:
    Type: AWS::EC2::SpotFleet
    Properties:
      SpotFleetRequestConfigData:
        IamFleetRole: arn:aws:iam::123456789012:role/fleet
        TargetCapacity: 1
        LaunchSpecifications:
          - {ImageId: ami-12345678, InstanceType: c3.large}
          - {ImageId: ami-12345678, InstanceType: c5.large}
        LaunchTemplateConfigs:
          - Overrides:
              - InstanceType: !If [Old, r3.large, r5.large]
              - InstanceType: t1.micro
Conditions:
  Old: !Equals [!Ref AWS::Region, us-east-1]
"""
    config = ManualArgs(regions=["us-east-1"], include_checks=["I"])
    matches = lint(template, config=config)
    assert not [m for m in matches if m.rule.id == "E3002"]
    config_path = ["Resources", "SpotFleet", "Properties", "SpotFleetRequestConfigData"]
    overrides = ["LaunchTemplateConfigs", 0, "Overrides", 1, "InstanceType"]
    assert sorted(
        [m.path for m in matches if m.rule.id == "I3100"], key=lambda path: str(path)
    ) == [
        ["Resources", "Fleet", "Properties", *overrides],
        [*config_path, "LaunchSpecifications", 0, "InstanceType"],
        [*config_path, *overrides],
    ]


@pytest.mark.parametrize(
    "properties",
    [
        "",
        "[t1.micro]",
        "{LaunchTemplateData: }",
        "{LaunchTemplateData: [t1.micro]}",
        "{LaunchTemplateData: {InstanceType: [t1.micro]}}",
    ],
)
def test_wrong_types(properties):
    template = f"""
Resources:
  Template:
    Type: AWS::EC2::LaunchTemplate
    Properties: {properties}
"""
    config = ManualArgs(regions=["us-east-1"], include_checks=["I"])
    rule_ids = {m.rule.id for m in lint(template, config=config)}
    assert rule_ids
    assert rule_ids.isdisjoint({"E0002", "I3100"})
