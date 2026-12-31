"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_ecs_service
from cfnlint.jsonschema import ValidationResult
from cfnlint.jsonschema.protocols import Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class ServiceBlueGreenEarlySuccessCriteria(CfnLintJsonSchema):
    id = "W3715"
    shortdesc = (
        "ECS service EarlySuccessCriteria is only supported with the rolling strategy"
    )
    description = (
        "When an ECS service deployment 'Strategy' is 'BLUE_GREEN', 'LINEAR' or "
        "'CANARY', Amazon ECS rejects 'EarlySuccessCriteria' with 'Enable' set to "
        "true. The deployment "
        "strategy options are still rolling out, so this is a warning."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-properties-ecs-service-deploymentconfiguration.html#cfn-ecs-service-deploymentconfiguration-earlysuccesscriteria"
    tags = ["properties", "ecs", "service"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::ECS::Service/Properties/DeploymentConfiguration"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_ecs_service,
                filename="blue_green_early_success.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        for err in super().validate(validator, keywords, instance, schema):
            err.message = (
                "'EarlySuccessCriteria' with 'Enable' true isn't supported when "
                "'Strategy' is 'BLUE_GREEN', 'LINEAR' or 'CANARY'"
            )
            err.path = deque(["EarlySuccessCriteria"])
            yield err
