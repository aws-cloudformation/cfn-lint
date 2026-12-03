"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class PrefixListMaxEntries(CfnLintKeyword):
    id = "E3732"
    shortdesc = "Prefix list entries exceed MaxEntries"
    description = (
        "Check that the number of literal Entries in an "
        "AWS::EC2::PrefixList does not exceed the literal MaxEntries. "
        "CloudFormation rejects the resource at create time when the "
        "entries exceed the maximum."
    )
    source_url = (
        "https://docs.aws.amazon.com/AWSCloudFormation/latest/"
        "TemplateReference/aws-resource-ec2-prefixlist.html"
    )
    tags = ["resources", "ec2", "prefixlist"]

    def __init__(self) -> None:
        super().__init__(
            [
                "Resources/AWS::EC2::PrefixList/Properties",
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        entries = instance.get("Entries")
        if not isinstance(entries, list):
            return

        max_entries = instance.get("MaxEntries")
        # bool is a subclass of int and is never a valid MaxEntries
        if isinstance(max_entries, bool):
            return
        if isinstance(max_entries, str) and max_entries.isdigit():
            max_entries = int(max_entries)
        if not isinstance(max_entries, int):
            return

        if len(entries) > max_entries:
            yield ValidationError(
                f"'Entries' has {len(entries)} entries which exceeds "
                f"'MaxEntries' of {max_entries}",
                path=["Entries"],
            )
