"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class InterfaceParameterInGroup(CfnLintKeyword):
    """Check that all Parameters are listed in Metadata Interface ParameterGroups"""

    id = "W4002"
    shortdesc = "Parameter not listed in Metadata Interface ParameterGroups"
    description = (
        "All parameters should be listed in at least one "
        "Metadata AWS::CloudFormation::Interface ParameterGroup so they appear "
        "in the CloudFormation Console UI"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-cloudformation-interface.html"
    tags = ["metadata"]

    def __init__(self) -> None:
        super().__init__(keywords=["Metadata/AWS::CloudFormation::Interface"])

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        """Warn when declared parameters are missing from ParameterGroups."""
        if not isinstance(instance, dict):
            return

        parameter_groups = instance.get("ParameterGroups")
        if not isinstance(parameter_groups, list) or not parameter_groups:
            return

        grouped: set[str] = set()
        for group in parameter_groups:
            if not isinstance(group, dict):
                continue
            params = group.get("Parameters")
            if params is None:
                continue
            if not isinstance(params, list):
                # Can't tell what is grouped (e.g. Fn::If), stay silent
                return
            for param in params:
                # YAML reads a parameter named 123 as an int; W4001 accepts it
                if isinstance(param, bool) or not isinstance(param, (str, int, float)):
                    return
                grouped.add(str(param))

        for param_name in validator.context.parameters:
            if param_name not in grouped:
                yield ValidationError(
                    f"Parameter {param_name!r} is not listed in any "
                    "Metadata AWS::CloudFormation::Interface ParameterGroup",
                    path=deque(["ParameterGroups"]),
                    rule=self,
                )
