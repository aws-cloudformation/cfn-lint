"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class ServiceLaunchTypeCapacityProviderStrategy(CfnLintKeyword):
    id = "E3742"
    shortdesc = (
        "LaunchType and CapacityProviderStrategy are mutually exclusive "
        "on an ECS service"
    )
    description = (
        "If a 'CapacityProviderStrategy' is specified, the 'LaunchType' "
        "parameter must be omitted, and if a 'LaunchType' is specified, "
        "'CapacityProviderStrategy' must be omitted. Specifying both is "
        "rejected by Amazon ECS when the service is created. The same "
        "applies to the 'EcsParameters' of an EventBridge rule target. "
        "An empty 'CapacityProviderStrategy' list and values that cannot "
        "be resolved are not checked."
    )
    source_url = (
        "https://docs.aws.amazon.com/AWSCloudFormation/latest/"
        "TemplateReference/aws-resource-ecs-service.html"
    )
    tags = ["resources", "ecs"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::ECS::Service/Properties",
                "Resources/AWS::Events::Rule/Properties/Targets/*/EcsParameters",
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        # Only literal values can be checked. Intrinsic functions such
        # as Ref and Fn::If cannot be resolved here, and an empty
        # CapacityProviderStrategy list is explicitly supported for
        # removing capacity providers from a service.
        launch_type = instance.get("LaunchType")
        strategy = instance.get("CapacityProviderStrategy")
        if not isinstance(launch_type, str) or not launch_type:
            return
        if not isinstance(strategy, list) or not strategy:
            return

        yield ValidationError(
            "'LaunchType' and 'CapacityProviderStrategy' are mutually "
            "exclusive, specify only one of them",
            path=["CapacityProviderStrategy"],
        )
