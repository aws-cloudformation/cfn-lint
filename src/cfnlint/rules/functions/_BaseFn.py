"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any, Tuple

from cfnlint.helpers import ToPy, ensure_list, is_function, is_types_compatible
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails
from cfnlint.schema import OTHER_SCHEMA_MANAGER
from cfnlint.schema.resolver import RefResolver

all_types = ("array", "boolean", "integer", "number", "object", "string")
singular_types = ("boolean", "integer", "number", "string")

# Schema keywords that constrain the resolved value of a function.
# If a schema contains any of these keywords (at any level), resolution
# is needed to validate the resolved value against them.
_CONSTRAINING_SCHEMA_KEYS = frozenset(
    {
        "$ref",
        "enum",
        "const",
        "pattern",
        "minLength",
        "maxLength",
        "minimum",
        "maximum",
        "exclusiveMinimum",
        "exclusiveMaximum",
        "multipleOf",
        "format",
        "allOf",
        "anyOf",
        "oneOf",
        "not",
        "if",
    }
)


def _has_schema_constraints(schema: Any) -> bool:
    """Check if a schema has any keywords that constrain resolved values."""
    if not isinstance(schema, dict):
        return False
    if schema.keys() & _CONSTRAINING_SCHEMA_KEYS:
        return True
    for key in ("items", "properties", "patternProperties", "additionalProperties"):
        value = schema.get(key)
        if isinstance(value, dict):
            if key == "patternProperties":
                for v in value.values():
                    if _has_schema_constraints(v):
                        return True
            elif key == "properties":
                for v in value.values():
                    if _has_schema_constraints(v):
                        return True
            else:
                if _has_schema_constraints(value):
                    return True
    return False


class BaseFn(CfnLintJsonSchema):
    def __init__(
        self,
        name: str = "",
        types: Tuple[str, ...] | None = None,
        functions: Tuple[str, ...] | None = None,
        resolved_rule: str = "",
        schema_details: SchemaDetails | None = None,
    ) -> None:
        super().__init__(schema_details=schema_details)
        self.fn = ToPy(name)
        self.types = types or tuple([])
        self.functions = functions or tuple([])
        self.resolved_rule = resolved_rule
        self.child_rules[self.resolved_rule] = None
        if name:
            self._schema = OTHER_SCHEMA_MANAGER.get_schema(
                f"other.functions.{name.replace('Fn::', '').lower()}"
            )

    def key_value(self, instance: dict[str, Any]) -> Tuple[str, Any]:
        return list(instance.keys())[0], instance.get(self.fn.name)

    def fix_errors(self, errs: ValidationResult) -> ValidationResult:
        for err in errs:
            if err.validator not in ["ref"]:  # fix the list to all validators
                err.validator = self.fn.py
            yield err

    def schema(self, validator: Validator, instance: Any) -> dict[str, Any]:
        return self._schema

    def validator(self, validator: Validator, schema: dict[str, Any]) -> Validator:
        return validator.evolve(
            context=validator.context.evolve(
                strict_types=False,
            ),
            function_filter=validator.function_filter.evolve(
                add_cfn_lint_keyword=False,
            ),
            resolver=RefResolver.from_schema(schema=schema),
        )

    def _clean_resolve_errors(
        self, err: ValidationError, value: Any, instance: Any, validator: Validator
    ) -> ValidationError:
        if len(err.path) > 1:
            err.path = deque([err.path[0]])
        err.message = err.message.replace(f"{value!r}", f"{instance!r}")
        if err.path_override and len(err.path_override) > 0:
            usage_path = "/".join(str(p) for p in validator.context.path.path)
            err.message = (
                f"{err.message} when {self.fn.name!r} is resolved at {usage_path!r}"
            )
        else:
            err.message = f"{err.message} when {self.fn.name!r} is resolved"
        if validator.context.parameter_sets:
            k, v = is_function(instance)
            if k == "Ref":
                if v in validator.context.parameters:
                    deployment_files = []
                    for parameter_set in validator.context.parameter_sets:
                        if (
                            v in parameter_set.parameters
                            and value == parameter_set.parameters[v]
                        ):
                            if parameter_set.source:
                                deployment_files.append(parameter_set.source)
                            else:
                                err.message = f"{err.message} to {value!r}"
                                break
                    else:
                        err.message = (
                            f"{err.message} to {value!r} from {deployment_files!r}"
                        )
        if self.child_rules[self.resolved_rule]:
            err.rule = self.child_rules[self.resolved_rule]
            for i, err_ctx in enumerate(err.context):
                err.context[i] = self._clean_resolve_errors(
                    err_ctx, value, instance, validator
                )
        return err

    def resolve(
        self,
        validator: Validator,
        s: Any,
        instance: Any,
        schema: Any,
    ) -> ValidationResult:
        if not self.resolved_rule:
            return

        # Skip resolution if the schema has no keywords that would
        # constrain the resolved value. Type checking is already
        # handled by validate_fn_output_types.
        if not _has_schema_constraints(s):
            return

        key, _ = self.key_value(instance)

        validator = validator.evolve(
            context=validator.context.evolve(
                strict_types=False,
            ),
        )
        all_errs = []
        for value, v, resolve_err in validator.resolve_value(instance):
            if resolve_err:
                # A resolution error against a value that only exists because
                # of a parameter's Default (which a deployer can override at
                # deployment time) is not a definite failure, so we don't
                # report it. Hardcoded values are still validated.
                if v.context.is_resolved_from_parameters:
                    continue
                yield from self.fix_errors(iter([resolve_err]))
                continue
            errs = list(
                self.fix_errors(
                    v.descend(
                        instance=value,
                        schema=s,
                        path=key,
                    )
                )
            )

            if not errs and not v.context.is_resolved_from_parameters:
                return

            for err in errs:
                all_errs.append(
                    self._clean_resolve_errors(err, value, instance, validator)
                )

        yield from iter(all_errs)

    def _resolve_ref(self, validator, schema) -> Any:
        resolve = getattr(validator.resolver, "resolve", None)
        ref = schema["$ref"]
        if resolve is None:
            resolved = validator.resolver.resolving(ref)
        else:
            _, resolved = validator.resolver.resolve(ref)

        return resolved

    def resolve_type(self, validator, schema) -> list[str]:
        if "type" in schema:
            return ensure_list(schema["type"])  # type: ignore

        if "$ref" in schema:
            resolved = self._resolve_ref(validator, schema)

            return self.resolve_type(validator, resolved)

        return []

    def validate_fn_output_types(
        self, validator: Validator, s: Any, instance: Any
    ) -> ValidationResult:
        tS = self.resolve_type(validator, s)
        if tS:
            if not is_types_compatible(self.types, tS):
                reprs = ", ".join(repr(type) for type in tS)
                yield ValidationError(f"{instance!r} is not of type {reprs}")

    def validate(
        self,
        validator: Validator,
        s: Any,
        instance: Any,
        schema: Any,
    ) -> ValidationResult:
        # Validate this function will return the correct type. An
        # output type mismatch only fails the schema branch being
        # checked, so it is kept apart from argument errors below.
        output_errs = list(
            self.fix_errors(self.validate_fn_output_types(validator, s, instance))
        )

        key, value = self.key_value(instance)
        fn_schema = self.schema(validator, instance)
        argument_errs = list(
            self.fix_errors(
                self.validator(validator, fn_schema).descend(
                    value,
                    fn_schema,
                    path=key,
                )
            )
        )

        errs = output_errs + argument_errs
        if errs:
            # BaseFn rules bypass CfnLintJsonSchema._iter_errors, so a
            # message() override on a rule would otherwise never run.
            # Apply it only when the rule overrides message(); the base
            # implementation returns the short description, which would
            # clobber the schema messages of every other function rule.
            if type(self).message is not CfnLintJsonSchema.message:
                for err in errs:
                    err.message = self.message(instance, err)

        if not validator.context.unresolvable_function_mode:
            if errs:
                yield from iter(errs)
                return
            yield from self.resolve(validator, s, instance, schema)
            return

        # Inside composite keywords (anyOf/oneOf/if/not) the resolved
        # value cannot be checked, but errors about the function's
        # argument itself are determinate: a Ref to a name that does
        # not exist is wrong no matter which branch is taken. Mark
        # those so composite keywords surface them without treating
        # them as a branch failure, which would also fail every other
        # branch and report the branches themselves. The unknown
        # result still stands for the resolved value, unless the
        # output type already fails this branch outright.
        yield from iter(output_errs)
        for err in argument_errs:
            if not err.unknown:
                err.function_argument_error = True
                yield err
        if not output_errs:
            yield ValidationError(
                f"Cannot resolve {self.fn.name} in composite validation",
                unknown=True,
            )
