"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any, Iterable

from cfnlint.context.conditions.exceptions import Unsatisfiable
from cfnlint.helpers import FUNCTIONS, ToPy
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator

# CloudFormation checks references and condition names in every region,
# including in an Fn::If branch or a resource that only another region uses.
_REFERENCE_KEYWORDS = frozenset(["fn_getatt", "fn_if", "fn_sub", "ref"])
_FUNCTION_KEYWORDS = frozenset(ToPy(fn).py for fn in FUNCTIONS)


def _innermost_function(err: ValidationError) -> str | None:
    """Return the keyword of the innermost function an error comes from"""
    keyword = None
    for key in err.schema_path:
        if key in _FUNCTION_KEYWORDS:
            keyword = key
    return keyword


def _is_reference_error(err: ValidationError) -> bool:
    # Imported here to avoid a circular import: cfnlint.jsonschema imports
    # cfnlint.rules.helpers.
    from cfnlint.rules.functions._BaseFn import BaseFn

    # An unknown error only tells an anyOf, oneOf or not that a function
    # cannot be resolved; the skipped value has no say in those.
    if err.unknown:
        return False
    # A rule that is not a function's, such as I1022, sets its own errors.
    # Fn::ToJsonString and Fn::Length set theirs on the errors inside them.
    if err.rule is not None and not isinstance(err.rule, BaseFn):
        return False
    return _innermost_function(err) in _REFERENCE_KEYWORDS


def _validate_fn_if(validator: Validator, instance: Any) -> ValidationResult:
    """Validate an Fn::If and the references on the branches it can take"""
    value = instance["Fn::If"]
    if not (isinstance(value, list) and len(value) == 3):
        yield from filter(_is_reference_error, validator.descend(instance, {}))
        return

    # The branches are walked below, so they are left out here and only the
    # structure and the condition name of the Fn::If are validated.
    errs = list(
        filter(
            _is_reference_error,
            validator.descend({"Fn::If": [value[0], None, None]}, {}),
        )
    )
    if errs:
        yield from errs
        return

    condition = value[0]
    for i in (1, 2):
        try:
            conditions = validator.context.conditions.evolve({condition: i == 1})
        except Unsatisfiable:
            # CloudFormation never uses this branch
            continue
        branch_validator = validator.evolve(
            context=validator.context.evolve(
                conditions=conditions,
                path=validator.context.path.descend(path="Fn::If").descend(path=i),
            ),
        )
        for err in _validate(branch_validator, value[i]):
            err.path.appendleft(i)
            err.path.appendleft("Fn::If")
            yield err


def _validate(validator: Validator, instance: Any) -> ValidationResult:
    children: Iterable[tuple[str | int, Any]]
    if isinstance(instance, list):
        children = enumerate(instance)
    elif isinstance(instance, dict):
        if len(instance) == 1:
            fn_k = next(iter(instance))
            if fn_k == "Fn::If":
                yield from _validate_fn_if(validator, instance)
                return
            if fn_k in FUNCTIONS:
                for err in validator.descend(instance, {}):
                    if _is_reference_error(err):
                        yield err
                return
        children = instance.items()
    else:
        return

    for key, value in children:
        child_validator = validator.evolve(
            context=validator.context.evolve(
                path=validator.context.path.descend(path=key),
            ),
        )
        for err in _validate(child_validator, value):
            err.path.appendleft(key)
            yield err


def validate_skipped_references(
    validator: Validator, instance: Any, path: str | int
) -> ValidationResult:
    """Validate the references in a value skipped for the linted regions.

    ``instance`` is the value at ``path`` under the validator's path.  Only
    the reference and condition checks run on it; the checks of the value
    itself are left to the regions that use it.
    """
    validator = validator.evolve(
        # The value is not validated against a schema, so no rule for its
        # location runs on it.
        function_filter=validator.function_filter.evolve(
            add_cfn_lint_keyword=False,
        ),
        context=validator.context.evolve(
            path=validator.context.path.descend(path=path),
        ),
    )
    for err in _validate(validator, instance):
        err.path.appendleft(path)
        yield err
