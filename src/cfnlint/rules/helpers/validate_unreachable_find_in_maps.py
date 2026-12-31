"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any, Iterable, Iterator

from cfnlint.helpers import FUNCTIONS, ToPy
from cfnlint.jsonschema import ValidationResult, Validator

# The pseudo parameters CloudFormation resolves as the top level key of
# a lookup on an Fn::If branch it does not select.
_PSEUDO_PARAMETER_KEYS = (
    "AWS::Region",
    "AWS::Partition",
    "AWS::AccountId",
    "AWS::URLSuffix",
)


def _is_pseudo_parameter(key: Any) -> bool:
    return (
        isinstance(key, dict)
        and len(key) == 1
        and key.get("Ref") in _PSEUDO_PARAMETER_KEYS
    )


def _lookups(
    instance: Any,
    pseudo_parameter_keys: bool,
    path: tuple[str | int, ...],
    fn: str | None = None,
) -> Iterator[tuple[tuple[str | int, ...], Any, str | None]]:
    """Yield the path and the value of each Fn::FindInMap to validate, and
    the outermost function it is written in, Fn::If aside.

    Objects, lists and the values of functions are walked.  The keys of
    an Fn::FindInMap are not, and neither is an object that Fn::Transform
    can replace."""
    children: Iterable[tuple[str | int, Any]]
    if isinstance(instance, list):
        children = enumerate(instance)
    elif isinstance(instance, dict):
        if "Fn::Transform" in instance:
            return
        if len(instance) == 1:
            fn_k, fn_v = next(iter(instance.items()))
            if fn_k == "Fn::FindInMap":
                if (
                    isinstance(fn_v, list)
                    and len(fn_v) == 3
                    and isinstance(fn_v[0], str)
                    and isinstance(fn_v[2], str)
                    and (
                        isinstance(fn_v[1], str)
                        or (pseudo_parameter_keys and _is_pseudo_parameter(fn_v[1]))
                    )
                ):
                    yield path, instance, fn
                return
            if fn is None and fn_k in FUNCTIONS and fn_k != "Fn::If":
                fn = fn_k
        children = instance.items()
    else:
        return

    for key, value in children:
        yield from _lookups(value, pseudo_parameter_keys, (*path, key), fn)


def validate_unreachable_find_in_maps(
    validator: Validator,
    instance: Any,
    path: str | int,
    pseudo_parameter_keys: bool = False,
) -> ValidationResult:
    """Validate the Fn::FindInMap lookups in a value that is not validated.

    ``instance`` is the value at ``path`` under the validator's path: the
    Properties of a resource or the Value of an output whose Condition is
    false, or the Fn::If branch that is not selected.

    CloudFormation resolves an Fn::FindInMap whose map name and keys are
    strings in all three, also inside another function, and rejects the
    template when Mappings has no such entry.  With
    ``pseudo_parameter_keys`` a lookup whose top level key is a Ref to
    AWS::Region, AWS::Partition, AWS::AccountId or AWS::URLSuffix is
    validated as well: CloudFormation resolves it on both branches of an
    Fn::If in a resource or an output it creates, and does not resolve
    it in one whose Condition is false.

    Each lookup is validated against a schema with no constraints, which
    reports a lookup that fails and nothing about the value it returns.
    A lookup inside another function is reported as that function's rule
    reports it in a value that is validated.
    """
    context = validator.context
    lookups = _lookups(instance, pseudo_parameter_keys, (path,))
    for (*parents, key), lookup, fn in lookups:
        lookup_validator = validator.evolve(
            context=context.evolve(
                functions=["Fn::FindInMap"],
                path=context.path.evolve(path=context.path.path + deque(parents)),
            )
        )
        for err in lookup_validator.descend(lookup, {}, path=key):
            # An unknown finding only tells an anyOf or oneOf that a
            # branch is undecided, so it is not reported.  A finding of
            # another rule is not about the lookup, W1054 aside: it is
            # what a value that is validated reports for a lookup with a
            # key written as the name of a pseudo parameter.
            if err.unknown or (err.rule is not None and err.rule.id != "W1054"):
                continue
            if fn:
                err.validator = ToPy(fn).py
            err.path.extendleft(reversed(parents))
            yield err
