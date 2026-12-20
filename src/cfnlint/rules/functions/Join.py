"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult
from cfnlint.jsonschema.protocols import Validator
from cfnlint.rules.functions._BaseFn import BaseFn


def _join_min_length(value: Any) -> int | None:
    """Return the shortest length the joined value can have.

    Literal items are always present in the resolved value, so they and the
    delimiters between them give a lower bound. Items that are functions may
    resolve to AWS::NoValue, which drops the item and its delimiter, so they
    are left out of both the item count and the delimiter count.
    """
    if not isinstance(value, list) or len(value) != 2:
        return None
    delimiter, items = value
    if not isinstance(delimiter, str) or not isinstance(items, list):
        return None
    literal_length = 0
    literal_items = 0
    for item in items:
        if isinstance(item, str):
            literal_length += len(item)
            literal_items += 1
        elif isinstance(item, (int, float, bool)):
            literal_length += len(str(item))
            literal_items += 1
    return literal_length + len(delimiter) * max(literal_items - 1, 0)


class Join(BaseFn):
    """Check if Join values are correct"""

    id = "E1022"
    shortdesc = "Join validation of parameters"
    description = "Making sure the join function is properly configured"
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-join.html"
    tags = ["functions", "join"]

    def __init__(self) -> None:
        super().__init__(
            "Fn::Join",
            ("string",),
            resolved_rule="W1032",
        )
        self.child_rules.update(
            {
                "I1022": None,
            }
        )

    def fn_join(
        self, validator: Validator, s: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        validator = validator.evolve(
            context=validator.context.evolve(strict_types=True)
        )
        errs = list(super().validate(validator, s, instance, schema))
        if errs:
            yield from iter(errs)
        else:
            # A partially resolvable Fn::Join still has a known lower bound
            # from the delimiter and literal items; enforce maxLength on it
            # instead of dropping the check when one item cannot be resolved.
            max_length = s.get("maxLength") if isinstance(s, dict) else None
            if isinstance(max_length, int) and not isinstance(max_length, bool):
                min_length = _join_min_length(instance.get("Fn::Join"))
                if min_length is not None and min_length > max_length:
                    err = ValidationError(
                        f"{instance!r} is longer than {max_length} "
                        "when 'Fn::Join' is resolved",
                        path=deque(["Fn::Join"]),
                        validator=self.fn.py,
                    )
                    if self.child_rules.get(self.resolved_rule):
                        err.rule = self.child_rules[self.resolved_rule]
                    yield err

        for rule in self.child_rules.values():
            if rule is None or not hasattr(rule, "validate"):
                continue

            yield from rule.validate(validator, s, instance, schema)
