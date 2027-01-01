"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

from cfnlint.context.conditions.exceptions import Unsatisfiable
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.functions._BaseFn import BaseFn, all_types
from cfnlint.rules.helpers import validate_skipped_references


class If(BaseFn):
    """Check if Condition exists"""

    id = "E1028"
    shortdesc = "Check Fn::If structure for validity"
    description = "Check Fn::If to make sure its valid.  Condition has to be a string."
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-conditions.html#intrinsic-function-reference-conditions-if"
    tags = ["functions", "if"]

    def __init__(self) -> None:
        super().__init__(
            "Fn::If",
            all_types,
        )
        self.child_rules["W1028"] = None

    def fn_if(
        self, validator: Validator, s: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        # validate this function will return the correct type
        errs = list(self.validate_fn_output_types(validator, s, instance))

        key, value = self.key_value(instance)

        errs.extend(
            list(
                self.fix_errors(
                    self.validator(validator, schema).descend(
                        value,
                        self.schema(validator, instance),
                        path=key,
                    )
                )
            )
        )

        if errs:
            yield from iter(errs)
            return

        for i in [1, 2]:
            # we pass through the functions for the paths down
            # the second and third element of the if
            try:
                element_validator = validator.evolve(
                    context=validator.context.evolve(
                        path=validator.context.path.descend(
                            path=key,
                        ),
                        conditions=validator.context.conditions.evolve(
                            {value[0]: True if i == 1 else False}
                        ),
                    )
                )
                for err in element_validator.descend(
                    instance=value[i], schema=s, path=i
                ):
                    err.path.appendleft(key)
                    yield err
            except Unsatisfiable as e:
                # The branch could not be evolved under the current conditions.
                # Only report it as unreachable when the condition truly cannot
                # take this value given the forced facts (resource/output
                # Condition, an enclosing Fn::If, parameter and condition
                # definitions).  When the condition was merely pinned by
                # condition-scenario enumeration (e.g. a schema if/then that
                # walks this subtree once per scenario), the other value is
                # still reachable in its own scenario, so reporting it would be
                # a tautology rather than a reachability finding.
                # See https://github.com/aws-cloudformation/cfn-lint/issues/4673
                if not validator.context.conditions.is_reachable(
                    value[0], True if i == 1 else False
                ):
                    yield ValidationError(
                        f"{[key, i]!r} is not reachable. {e.message}",
                        path=deque([key, i]),
                        rule=self.child_rules["W1028"],
                    )
                    # The branch can never be chosen: its condition is
                    # provably constant (for example an Fn::Equals of two
                    # unequal literals, already reported as W8003, or a
                    # comparison against a value outside a parameter's
                    # AllowedValues) or it contradicts a forced fact.
                    # CloudFormation never passes this branch's value to
                    # the resource, so validating it only produces findings
                    # about a value that cannot occur (for example E1151
                    # on the dead branch of an Fn::If).  Do not descend
                    # into it.  When the branch is merely pinned by
                    # condition-scenario enumeration it stays reachable in
                    # its own scenario, so it is still validated below.
                    continue
                if not validator.context.conditions.is_reachable(
                    value[0], True if i == 1 else False, regional=True
                ):
                    # The branch is only chosen in regions other than the
                    # ones being validated, so only its references are
                    # validated, as they are in the regions that choose it.
                    try:
                        conditions = validator.context.conditions.evolve_regions(
                            ()
                        ).evolve({value[0]: True if i == 1 else False})
                    except Unsatisfiable:
                        continue
                    for err in validate_skipped_references(
                        validator.evolve(
                            context=validator.context.evolve(
                                conditions=conditions,
                                path=validator.context.path.descend(path=key),
                            ),
                        ),
                        value[i],
                        i,
                    ):
                        err.path.appendleft(key)
                        yield err
                    continue
                element_validator = validator.evolve(
                    context=validator.context.evolve(
                        path=validator.context.path.descend(
                            path=key,
                        ),
                    )
                )
                for err in element_validator.descend(
                    instance=value[i], schema=s, path=i
                ):
                    err.path.appendleft(key)
                    yield err
