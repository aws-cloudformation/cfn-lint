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
