"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any, Sequence

import regex as re

from cfnlint.helpers import ensure_list, is_types_compatible
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.functions._BaseFn import BaseFn, all_types
from cfnlint.schema import PROVIDER_SCHEMA_MANAGER
from cfnlint.schema.resolver import RefResolutionError


class GetAtt(BaseFn):
    """Check if GetAtt values are correct"""

    id = "E1010"
    shortdesc = "GetAtt validation of parameters"
    description = (
        "Validates that GetAtt parameters are to valid resources and properties of"
        " those resources"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-getatt.html"
    tags = ["functions", "getatt"]

    def __init__(self) -> None:
        super().__init__(
            "Fn::GetAtt",
            all_types,
        )

    def _resolve_getatt(
        self,
        validator: Validator,
        key: str,
        value: Any,
        instance: Any,
        s: Any,
        paths: Sequence[Any],
    ) -> ValidationResult:
        for resource_name, resource_name_validator, _ in validator.resolve_value(
            value[0]
        ):
            # Module sub-resources (e.g. MyModuleBucket for MyModule of
            # type ::MODULE) can't be validated — skip them.
            if any(
                resource_name.startswith(m) and resource_name != m
                for m in validator.context.module_names
            ):
                continue

            for err in self.fix_errors(
                resource_name_validator.descend(
                    resource_name,
                    {"enum": list(validator.context.resources.keys())},
                    path=key,
                )
            ):
                err.path.append(paths[0])
                if err.instance != value[0]:
                    err.message = err.message + f" when {value[0]!r} is resolved"
                yield err
                break
            else:
                t = validator.context.resources[resource_name].attributes_type
                for (
                    regions,
                    schema,
                ) in PROVIDER_SCHEMA_MANAGER.get_resource_schemas_by_regions(
                    t, validator.context.regions
                ):
                    region = regions[0]
                    for attribute_name, _, _ in validator.resolve_value(value[1]):
                        if all(
                            not (bool(re.fullmatch(each, attribute_name)))
                            for each in validator.context.resources[
                                resource_name
                            ].get_atts(region)
                        ):
                            err = ValidationError(
                                f"{attribute_name!r} is not one of "
                                f"{validator.context.resources[resource_name].get_atts(region)!r}"
                                f" in {regions!r}",
                                validator=self.fn.py,
                                path=deque([self.fn.name, 1]),
                            )
                            if attribute_name != value[1]:
                                err.message = (
                                    err.message + f" when {value[1]!r} is resolved"
                                )
                            yield err
                            continue

                        evolved = validator.evolve(schema=s)  # type: ignore
                        evolved.validators = {  # type: ignore
                            "type": validator.validators.get("type"),  # type: ignore
                        }

                        getatts = validator.cfn.get_valid_getatts()
                        t = validator.context.resources[resource_name].type
                        pointer = getatts.match(region, [resource_name, attribute_name])

                        try:
                            getatt_schema = schema.resolver.resolve_cfn_pointer(pointer)
                        except RefResolutionError:
                            continue
                        # there is one exception we need to handle.  The resource type
                        # has a mix of types the input is integer and the output
                        # is string.  Since this is the only occurence
                        # we are putting in an exception to it.
                        if (
                            validator.context.resources[resource_name].type
                            == "AWS::DocDB::DBCluster"
                            and attribute_name == "Port"
                        ):
                            getatt_schema = {"type": "string"}

                        if not getatt_schema.get("type") or not s.get("type"):
                            continue

                        schema_types = ensure_list(getatt_schema.get("type"))
                        types = ensure_list(s.get("type"))

                        # GetAtt type checking is strict.
                        # It must match in all cases
                        if any(t in ["boolean", "integer", "boolean"] for t in types):
                            # this should be switched to validate the value of the
                            # property if it was available
                            continue
                        if is_types_compatible(types, schema_types, True):
                            continue

                        reprs = ", ".join(repr(type) for type in types)
                        yield ValidationError(
                            f"{instance!r} is not of type {reprs}",
                            validator=self.fn.py,
                            path=deque([self.fn.name]),
                            schema_path=deque(["type"]),
                        )

    def _run_format_rule(
        self, validator: Validator, s: Any, value: Any
    ) -> ValidationResult:
        rule = self.child_rules.get("E1040")
        if rule is None:
            return
        keyword = validator.context.path.cfn_path_string
        if keyword in rule.keywords or "*" in rule.keywords:  # type: ignore
            yield from rule.validate(validator, s, value, s)  # type: ignore

    def _resolve_sam_getatt(self, value: list[Any], validator: Validator) -> list[Any]:
        # A GetAtt is split on the first "." into [logical id, attribute],
        # either by the decoder (``!GetAtt Foo.Bar``) or below (JSON string
        # form). SAM generated resources (a function's ``Version``/``Alias``,
        # for example) are modeled as synthetic resources whose logical id
        # itself contains a "." (``MyFn.Version``). Re-associate the longest
        # logical-id prefix that matches a known resource so
        # ``!GetAtt MyFn.Version.FunctionArn`` resolves against the synthetic
        # ``MyFn.Version`` resource instead of the function itself.
        if len(value) != 2 or not all(validator.is_type(v, "string") for v in value):
            return value
        parts = ".".join(value).split(".")
        for i in range(len(parts) - 1, 1, -1):
            name = ".".join(parts[:i])
            if name in validator.context.resources:
                return [name, ".".join(parts[i:])]
        return value

    def fn_getatt(
        self, validator: Validator, s: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        errs = list(super().validate(validator, s, instance, schema))

        key, value = self.key_value(instance)
        paths: list[int | None] = [0, 1]
        if validator.is_type(value, "string"):
            paths = [None, None]
            value = value.split(".", 1)

        if validator.is_type(value, "array"):
            value = self._resolve_sam_getatt(value, validator)

            # The string form (``{"Fn::GetAtt": "MyResource"}``) is split on
            # the first ".". The schema's ``minItems``/``maxItems`` and the
            # string ``pattern`` reject a missing attribute, but resolve it
            # cleanly here too so a malformed value can never reach the
            # ``value[1]`` indexing in ``_resolve_getatt`` and crash with an
            # IndexError.
            if len(value) < 2:
                yield ValidationError(
                    f"{instance!r} is not a valid GetAtt. It must specify a "
                    "resource and an attribute name",
                    validator=self.fn.py,
                    path=deque([self.fn.name]),
                )
                return

        if errs:
            if any(getattr(e, "unknown", False) for e in errs):
                # The value of a GetAtt isn't known in composite validation,
                # but a wrong resource or attribute name fails every branch.
                # Rules with their own schema (validate_dynamic_references is
                # False) leave this to the validation of the resource schema.
                if (
                    validator.function_filter.validate_dynamic_references
                    and validator.is_type(value, "array")
                    and all(validator.is_type(v, "string") for v in value)
                ):
                    name_errs = list(
                        self._resolve_getatt(
                            self.validator(validator, schema),
                            key,
                            value,
                            instance,
                            {},
                            paths,
                        )
                    )
                    if name_errs:
                        yield from iter(name_errs)
                        return

                format_errs = list(self._run_format_rule(validator, s, value))
                if format_errs:
                    yield from iter(format_errs)
                else:
                    for e in errs:
                        yield e
            else:
                yield from iter(errs)
            return

        errs = list(
            self._resolve_getatt(
                self.validator(validator, schema), key, value, instance, s, paths
            )
        )
        if errs:
            yield from iter(errs)
            return

        keyword = validator.context.path.cfn_path_string
        for rule in self.child_rules.values():
            if rule is None:
                continue
            if keyword in rule.keywords or "*" in rule.keywords:  # type: ignore
                yield from rule.validate(validator, s, value, s)  # type: ignore
