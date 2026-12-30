"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class UrlTargetFunctionNameLength(CfnLintKeyword):
    id = "W3711"
    shortdesc = "Lambda function URL target function name is too long"
    description = (
        "The function name in a Lambda function URL TargetFunctionArn "
        "can be at most 64 characters long."
    )
    source_url = (
        "https://docs.aws.amazon.com/lambda/latest/api/"
        "API_CreateFunctionUrlConfig.html#lambda-CreateFunctionUrlConfig-request-FunctionName"
    )
    tags = ["resources", "lambda"]
    max_length = 64

    def __init__(self) -> None:
        super().__init__(["Resources/AWS::Lambda::Url/Properties/TargetFunctionArn"])

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, str):
            return

        name = self._function_name(instance)
        if name is not None and len(name) > self.max_length:
            yield ValidationError(
                f"{instance!r} has a function name longer than "
                f"{self.max_length} characters",
                rule=self,
            )

    def _function_name(self, value: str) -> str | None:
        # TargetFunctionArn is a function name, a partial ARN
        # (123456789012:function:name) or a full ARN, each with an
        # optional qualifier after the name.
        parts = value.split(":")
        if parts[0] == "arn":
            # arn:partition:lambda[:region][:account]:function:name[:qualifier]
            for index in range(3, min(len(parts) - 1, 6)):
                if parts[index] == "function":
                    return parts[index + 1]
            return None
        if len(parts) >= 3 and parts[1] == "function":
            return parts[2]
        return parts[0]
