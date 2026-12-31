"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_ecs_taskdefinition
from cfnlint.jsonschema import ValidationResult
from cfnlint.jsonschema.protocols import Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class TaskDefinitionIsolatedSandboxCompatibilities(CfnLintJsonSchema):
    id = "W3713"
    shortdesc = (
        "ECS ISOLATED_SANDBOX isolation mode requires only MANAGED_INSTANCES "
        "compatibility"
    )
    description = (
        "When a task definition sets 'TrustedExecutionConfiguration.IsolationMode' "
        "to 'ISOLATED_SANDBOX', Amazon ECS requires 'RequiresCompatibilities' to "
        "contain only 'MANAGED_INSTANCES'. Support for this feature is still "
        "rolling out, so this is a warning."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-properties-ecs-taskdefinition-trustedexecutionconfiguration.html"
    tags = ["properties", "ecs", "taskdefinition"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::ECS::TaskDefinition/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_ecs_taskdefinition,
                filename="isolated_sandbox_compatibilities.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        for err in super().validate(validator, keywords, instance, schema):
            err.message = (
                "'RequiresCompatibilities' must contain only 'MANAGED_INSTANCES' "
                "when 'TrustedExecutionConfiguration.IsolationMode' is "
                "'ISOLATED_SANDBOX'"
            )
            err.path = deque(["RequiresCompatibilities"])
            yield err
            return
