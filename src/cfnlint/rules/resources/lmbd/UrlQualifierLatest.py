"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class UrlQualifierLatest(CfnLintKeyword):
    id = "W3710"
    shortdesc = "Lambda function URL Qualifier should not be $LATEST"
    description = (
        "A Lambda function URL Qualifier must be an alias name. "
        "Lambda rejects '$LATEST' as the qualifier for a function URL."
    )
    source_url = (
        "https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/"
        "aws-resource-lambda-url.html#cfn-lambda-url-qualifier"
    )
    tags = ["resources", "lambda"]

    def __init__(self) -> None:
        super().__init__(["Resources/AWS::Lambda::Url/Properties/Qualifier"])

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if instance == "$LATEST":
            yield ValidationError(
                f"{instance!r} is not a valid Qualifier for a function URL. "
                "Use an alias name",
                rule=self,
            )
