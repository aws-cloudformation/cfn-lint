"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class RecordSetName(CfnLintKeyword):
    """Check if a Route53 Resoruce Records Name is valid with a HostedZoneName"""

    id = "E3041"
    shortdesc = "RecordSet HostedZoneName is a superdomain of or equal to Name"
    description = (
        "In a RecordSet, the HostedZoneName must be a superdomain of or equal to"
        " the Name being validated"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-properties-route53-recordset.html#cfn-route53-recordset-name"
    tags = ["resource", "properties", "route53"]

    def __init__(self):
        """Init"""
        super().__init__(
            [
                "Resources/AWS::Route53::RecordSet/Properties",
                "Resources/AWS::Route53::RecordSetGroup/Properties",
            ]
        )

    def _normalize(self, name: str) -> str:
        # The trailing dot is optional in Name, and Route 53 stores
        # names in lowercase however they are specified
        return f"{name.rstrip('.')}.".lower()

    def _validate_zone(self, hz_name: str, path: deque) -> ValidationResult:
        if not hz_name.endswith("."):
            yield ValidationError(
                f"{hz_name!r} must end in a dot",
                path=path,
                instance=hz_name,
            )

    def _validate_name(self, name: str, hz_name: str, path: deque) -> ValidationResult:
        normalized_name = self._normalize(name)
        normalized_hz_name = self._normalize(hz_name)

        if normalized_name != normalized_hz_name and not normalized_name.endswith(
            f".{normalized_hz_name}"
        ):
            yield ValidationError(
                f"{name!r} must be a subdomain of or equal to {hz_name!r}",
                path=path,
                instance=name,
            )

    def _validate_record_set(
        self, validator: Validator, instance: Any
    ) -> ValidationResult:
        for property_set in validator.cfn.get_object_without_conditions(
            instance, ["Name", "HostedZoneName"]
        ):
            props = property_set.get("Object")
            name = props.get("Name", None)
            hz_name = props.get("HostedZoneName", None)
            if isinstance(name, str) and isinstance(hz_name, str):
                yield from self._validate_zone(hz_name, deque(["HostedZoneName"]))
                yield from self._validate_name(name, hz_name, deque(["Name"]))

    def _validate_record_set_group(
        self, validator: Validator, instance: Any
    ) -> ValidationResult:
        # HostedZoneName applies to every record set in the group
        start = len(validator.context.path.path)
        for hz_name, hz_validator in get_value_from_path(
            validator, instance, deque(["HostedZoneName"])
        ):
            if not isinstance(hz_name, str):
                continue
            yield from self._validate_zone(
                hz_name, deque(list(hz_validator.context.path.path)[start:])
            )

            # The names are read from the group, so keep the conditions
            # of the hosted zone name but not its path
            names_validator = validator.evolve(
                context=validator.context.evolve(
                    conditions=hz_validator.context.conditions
                )
            )
            for record_set, record_set_validator in get_value_from_path(
                names_validator, instance, deque(["RecordSets", "*"])
            ):
                # A record set can name its own hosted zone
                if not validator.is_type(record_set, "object") or any(
                    key in record_set for key in ["HostedZoneId", "HostedZoneName"]
                ):
                    continue
                for name, name_validator in get_value_from_path(
                    record_set_validator, record_set, deque(["Name"])
                ):
                    if not isinstance(name, str):
                        continue
                    yield from self._validate_name(
                        name,
                        hz_name,
                        deque(list(name_validator.context.path.path)[start:]),
                    )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        if "RecordSets" in instance:
            yield from self._validate_record_set_group(validator, instance)
        else:
            yield from self._validate_record_set(validator, instance)
