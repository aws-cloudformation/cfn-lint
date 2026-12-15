"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from typing import Any

import regex as re

from cfnlint.context.context import Parameter
from cfnlint.helpers import FUNCTIONS
from cfnlint.jsonschema import Validator
from cfnlint.rules.jsonschema import CfnLintKeyword

# A representative SSM dynamic reference. EC2 resolves a `resolve:ssm:`
# value to an AMI at launch (see the EC2 User Guide on using an SSM
# parameter instead of an AMI ID), so a String parameter constrained to
# accept such values is a documented pattern, not a type mistake.
_RESOLVE_SSM_SAMPLE = (
    "resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
)


def _accepts_resolve_ssm(parameter: Parameter) -> bool:
    """Return True when the parameter is constrained to accept
    `resolve:ssm:` values via its Default, AllowedValues, or
    AllowedPattern."""
    default = parameter.default
    if isinstance(default, str) and default.startswith("resolve:ssm:"):
        return True

    for allowed_value in parameter.allowed_values or []:
        if isinstance(allowed_value, str) and allowed_value.startswith("resolve:ssm:"):
            return True

    if parameter.allowed_pattern:
        try:
            if re.fullmatch(parameter.allowed_pattern, _RESOLVE_SSM_SAMPLE):
                return True
        except re.error:
            pass

    return False


class ImageId(CfnLintKeyword):
    id = "W2506"
    shortdesc = "Check if ImageId Parameters have the correct type"
    description = (
        "See if there are any refs for ImageId to a parameter "
        + "of inappropriate type. Appropriate Types are "
        + "[AWS::EC2::Image::Id, AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>]. "
        + "A String parameter constrained to accept resolve:ssm: values "
        + "(via Default, AllowedValues, or AllowedPattern) is also accepted, "
        + "since EC2 resolves those references to an AMI at launch."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/best-practices.html#parmtypes"
    tags = ["parameters", "ec2", "imageid"]

    def __init__(self):
        super().__init__(
            keywords=[
                "Resources/AWS::AutoScaling::LaunchConfiguration/Properties/ImageId",
                "Resources/AWS::Batch::ComputeEnvironment/Properties/ComputeResources/ImageId",
                "Resources/AWS::Cloud9::EnvironmentEC2/Properties/ImageId",
                "Resources/AWS::EC2::Instance/Properties/ImageId",
                "Resources/AWS::EC2::LaunchTemplate/Properties/LaunchTemplateData/ImageId",
                "Resources/AWS::EC2::SpotFleet/Properties/SpotFleetRequestConfigData/LaunchSpecifications/*/ImageId",
                "Resources/AWS::ImageBuilder::Image/Properties/ImageId",
            ]
        )
        self.parent_rules = ["E1020"]

    def validate(self, validator: Validator, _, instance: Any, schema: Any):
        if any(fn in validator.context.path.path for fn in FUNCTIONS):
            return

        if instance not in validator.context.parameters:
            return

        parameter = validator.context.parameters[instance]
        parameter_type = parameter.type

        # A String parameter that only accepts resolve:ssm: values (or
        # AMI ids alongside them) is intentional: neither Image::Id
        # parameter type can carry a resolve:ssm: reference.
        if parameter_type == "String" and _accepts_resolve_ssm(parameter):
            return

        for err in validator.descend(
            instance=parameter_type,
            schema={
                "enum": [
                    "AWS::EC2::Image::Id",
                    "AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>",
                ]
            },
        ):
            err.rule = self
            err.path_override = deque(["Parameters", instance, "Type"])
            yield err
