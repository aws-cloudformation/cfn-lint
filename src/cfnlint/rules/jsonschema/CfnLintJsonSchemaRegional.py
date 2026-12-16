"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any, Sequence

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import (
    CfnLintJsonSchema,
    SchemaDetails,
)

# Keys in the regional schema files that are not regions: "description"
# documents how the file was generated and "all" is a pricing placeholder
# (see scripts/update_schemas_from_aws_api.py), so neither holds values
# that are valid in any region.
_NON_REGION_KEYS = frozenset({"all", "description"})


def _union_schema(left: Any, right: Any) -> Any:
    """Merge two regional schemas into one that accepts either's values.

    Most regional schemas are a plain {"enum": [...]}, so this is mostly an
    enum union. The RDS instance class schemas are allOf lists of if/then
    pairs keyed by engine, so list items with an identical "if" are merged
    (unioning the enum in their "then") and items whose condition appears
    in only one schema are kept as they are. A schema may repeat the same
    "if" item (the RDS files do, once per engine and license model pair),
    so every matching item on both sides is merged: merging into only the
    first match would leave the later duplicates holding just the first
    region's enum, and allOf would then reject values that are valid in
    other regions.
    """
    if left == right:
        return left
    if isinstance(left, dict) and isinstance(right, dict):
        merged: dict[str, Any] = {}
        for key in left.keys() | right.keys():
            if key not in left:
                merged[key] = right[key]
            elif key not in right:
                merged[key] = left[key]
            elif key == "enum":
                merged[key] = sorted(set(left[key]) | set(right[key]))
            elif key == "required":
                # A property required by only one region must not become
                # required in the merged schema.
                merged[key] = [name for name in left[key] if name in right[key]]
            else:
                merged[key] = _union_schema(left[key], right[key])
        return merged
    if isinstance(left, list) and isinstance(right, list):
        merged_list = list(left)
        for item in right:
            matched = False
            for index, existing in enumerate(merged_list):
                if (
                    isinstance(existing, dict)
                    and isinstance(item, dict)
                    and "if" in existing
                    and existing.get("if") == item.get("if")
                ):
                    merged_list[index] = _union_schema(existing, item)
                    matched = True
            if not matched and item not in merged_list:
                merged_list.append(item)
        # Repeated "if" items that received the same union are now exact
        # duplicates; keeping one copy preserves the meaning and avoids
        # reporting the same error once per duplicate.
        deduped: list[Any] = []
        for item in merged_list:
            if item not in deduped:
                deduped.append(item)
        return deduped
    return left


class CfnLintJsonSchemaRegional(CfnLintJsonSchema):
    def __init__(
        self,
        keywords: Sequence[str] | None = None,
        schema_details: SchemaDetails | None = None,
        all_matches: bool = False,
    ) -> None:
        super().__init__(keywords, schema_details, all_matches)
        self._fallback_schema: Any = None

    def message(self, instance: Any, err: ValidationError) -> str:
        return err.message

    def _missing_region_schema(self) -> Any:
        """Schema to validate against when a region has no data.

        Some regions in cfnlint.helpers.REGIONS (for example the us-iso,
        us-isob and us-isof partitions) have no entry in the regional
        schema files because the generators cannot reach those partitions.
        Falling back to True would silently accept any value there, so
        instead validate against the union of the values known in any
        region: a value that exists nowhere is still an error, while a
        value that is valid in at least one known region passes. The only
        values this can wrongly flag are ones offered exclusively in a
        region with no data, which the error message calls out.
        """
        if self._fallback_schema is None:
            regional = [
                schema
                for region, schema in self.schema.items()
                if region not in _NON_REGION_KEYS and isinstance(schema, dict)
            ]
            if not regional:
                self._fallback_schema = True
            else:
                fallback = regional[0]
                for schema in regional[1:]:
                    fallback = _union_schema(fallback, schema)
                self._fallback_schema = fallback
        return self._fallback_schema

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        for region in validator.context.regions:
            region_schema = self.schema.get(region)
            if region_schema is None:
                region_schema = self._missing_region_schema()
                suffix = (
                    f" in any region with data for this check (no data for {region!r})"
                )
            else:
                suffix = f" in {region!r}"
            region_validator = validator.evolve(
                context=validator.context.evolve(regions=[region]),
                schema=region_schema,
            )
            for err in super()._iter_errors(region_validator, instance):
                err.message = err.message + suffix
                yield err
