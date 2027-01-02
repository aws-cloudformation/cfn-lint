"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from typing import Any

import cfnlint.data.schemas.extensions.aws_ec2_instance
from cfnlint.jsonschema import ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import SchemaDetails
from cfnlint.rules.jsonschema.CfnLintJsonSchemaRegional import CfnLintJsonSchemaRegional


class InstanceInstanceTypeEnum(CfnLintJsonSchemaRegional):
    id = "E3628"
    shortdesc = "Validate EC2 instance types based on region"
    description = (
        "Validates the EC2 instance types based on region "
        "and data gathered from the pricing APIs"
    )
    tags = ["resources"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::EC2::Instance/Properties/InstanceType",
                "Resources/AWS::EC2::LaunchTemplate/Properties/LaunchTemplateData/InstanceType",
                "Resources/AWS::EC2::EC2Fleet/Properties/LaunchTemplateConfigs/*/Overrides/*/InstanceType",
                "Resources/AWS::EC2::CapacityReservationFleet/Properties/InstanceTypeSpecifications/*/InstanceType",
                "Resources/AWS::GameLift::GameServerGroup/Properties/InstanceDefinitions/*/InstanceType",
            ],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_ec2_instance,
                filename="instancetype_enum.json",
            ),
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        path = validator.context.path.path
        if "LaunchTemplateData" in path and _is_overridden(
            validator.cfn.template, str(path[1])
        ):
            return
        yield from super().validate(validator, keywords, instance, schema)


def _is_overridden(template: Any, name: str) -> bool:
    """
    True when the launch template is used, and only by Auto Scaling groups
    whose Overrides all pick their own instance types
    """
    resources = template.get("Resources", {})
    lt_name = resources[name].get("Properties", {}).get("LaunchTemplateName")

    specs = []
    for resource in resources.values():
        if (
            not isinstance(resource, dict)
            or resource.get("Type") != "AWS::AutoScaling::AutoScalingGroup"
        ):
            continue
        value: Any = resource
        for key in ("Properties", "MixedInstancesPolicy", "LaunchTemplate"):
            value = value.get(key) if isinstance(value, dict) else None
        if not isinstance(value, dict):
            continue
        overrides = value.get("Overrides")
        if (
            isinstance(overrides, list)
            and overrides
            and all(
                isinstance(o, dict)
                and ("InstanceType" in o or "InstanceRequirements" in o)
                for o in overrides
            )
        ):
            specs.append(value.get("LaunchTemplateSpecification"))

    overridden = _count_uses(specs, name, lt_name)
    return overridden > 0 and overridden == _count_uses(template, name, lt_name)


def _count_uses(item: Any, name: str, lt_name: Any) -> int:
    """Count the references to a launch template by logical ID or by name"""
    if isinstance(item, str):
        return len(re.findall(rf"\$\{{{name}[.}}]", item))
    if isinstance(item, list):
        return sum(_count_uses(i, name, lt_name) for i in item)
    if not isinstance(item, dict):
        return 0

    get_att = item.get("Fn::GetAtt")
    if isinstance(get_att, str):
        get_att = get_att.split(".")
    if item.get("Ref") == name or (get_att and get_att[0] == name):
        return 1

    uses = 0
    for key, value in item.items():
        if key == "LaunchTemplateName" and lt_name and value == lt_name:
            # the launch template's own LaunchTemplateName is not a use
            uses += "LaunchTemplateData" not in item
        else:
            uses += _count_uses(value, name, lt_name)
    return uses
