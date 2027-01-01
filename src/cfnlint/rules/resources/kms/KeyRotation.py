"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class KeyRotation(CfnLintKeyword):
    id = "E3741"
    shortdesc = "EnableKeyRotation is only supported for symmetric encryption KMS keys"
    description = (
        "Automatic rotation of key material is only supported for "
        "symmetric encryption KMS keys (KeySpec 'SYMMETRIC_DEFAULT'). "
        "For asymmetric KMS keys, HMAC KMS keys, and KMS keys with "
        "Origin 'EXTERNAL', 'EnableKeyRotation' must be omitted or set "
        "to false, otherwise AWS KMS rejects the key at create time. "
        "Values that cannot be resolved are not checked."
    )
    source_url = (
        "https://docs.aws.amazon.com/AWSCloudFormation/latest/"
        "TemplateReference/aws-resource-kms-key.html"
    )
    tags = ["resources", "kms"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::KMS::Key/Properties",
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        # Only a literal true can be checked. CloudFormation also
        # accepts the string form. Intrinsic functions such as Ref,
        # Fn::GetAtt and Fn::If cannot be resolved here, and an
        # absent KeySpec defaults to a symmetric encryption key.
        enable_key_rotation = instance.get("EnableKeyRotation")
        if enable_key_rotation is not True and enable_key_rotation != "true":
            return

        key_spec = instance.get("KeySpec")
        if isinstance(key_spec, str) and key_spec != "SYMMETRIC_DEFAULT":
            yield ValidationError(
                "'EnableKeyRotation' cannot be true when 'KeySpec' is "
                f"'{key_spec}', automatic rotation is only supported for "
                "symmetric encryption keys (KeySpec 'SYMMETRIC_DEFAULT')",
                path=["EnableKeyRotation"],
            )

        if instance.get("Origin") == "EXTERNAL":
            yield ValidationError(
                "'EnableKeyRotation' cannot be true when 'Origin' is "
                "'EXTERNAL', automatic rotation is only supported for "
                "symmetric encryption keys (KeySpec 'SYMMETRIC_DEFAULT')",
                path=["EnableKeyRotation"],
            )
