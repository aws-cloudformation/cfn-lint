"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import namedtuple
from typing import Any, Sequence

from cfnlint.helpers import load_resource
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.jsonschema._keywords_cfn import cfn_type
from cfnlint.jsonschema.exceptions import best_match
from cfnlint.rules.jsonschema.Base import BaseJsonSchema

SchemaDetails = namedtuple("SchemaDetails", ["module", "filename"])


def _is_warning_or_info(err: ValidationError) -> bool:
    return err.rule is not None and not err.rule.id.startswith("E")


class CfnLintJsonSchema(BaseJsonSchema):
    def __init__(
        self,
        keywords: Sequence[str] | None = None,
        schema_details: SchemaDetails | None = None,
        all_matches: bool = False,
    ) -> None:
        super().__init__()
        self.keywords = keywords or []
        self.parent_rules = ["E1101"]
        self.all_matches = all_matches
        self._use_schema_arg = True
        self._schema: dict[str, Any] = {}

        if schema_details:
            self._schema = load_resource(
                schema_details.module,
                filename=schema_details.filename,
            )
            self._use_schema_arg = False

    @property
    def schema(self):
        return self._schema

    def message(self, instance: Any, err: ValidationError) -> str:
        return self.shortdesc

    def _iter_errors(self, validator, instance):
        errs = [err for err in validator.iter_errors(instance) if not err.unknown]
        context = getattr(validator, "context", None)
        if getattr(context, "unresolvable_function_mode", False):
            # Inside composite validation the resolved value of a function
            # cannot be checked, but errors about the function's argument
            # itself (for example a Ref to a name that does not exist)
            # are determinate and surface here. Those errors belong to
            # the function rules and are reported on the main validation
            # path; an extension schema rule must not claim them as its
            # own finding (a Ref to an undefined name inside an Ebs Iops
            # value is E1020, not E3671 "Iops is required"). Errors that
            # already carry a rule (for example a GetAtt format mismatch
            # owned by E1040) are deliberate findings of that rule and
            # are kept.
            errs = [
                err
                for err in errs
                if err.rule is not None
                or (
                    not getattr(err, "function_argument_error", False)
                    and err.validator != "ref"
                    and not (
                        isinstance(err.validator, str)
                        and err.validator.startswith("fn_")
                    )
                )
            ]
        if not self.all_matches:
            # As in anyOf, warnings and informational findings from other
            # rules (for example W1028 for an unreachable Fn::If branch) are
            # not this rule's finding; the resource schema validation reports
            # them under their own rule. Errors from other rules can be how
            # this rule's keywords fail, such as E1040 from a GetAtt format.
            err = best_match([e for e in errs if not _is_warning_or_info(e)])
            if err is not None:
                err.message = self.message(instance, err)
                err.context = []
                err.rule = self
                yield err
            return

        for err in errs:
            yield self._clean_error(err)

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        # if the schema has a description will only replace the message with that
        # description and use the best error for the location information
        if not self._use_schema_arg:
            schema = self._schema

        cfn_validator = self.extend_validator(
            validator=validator.evolve(
                function_filter=validator.function_filter.evolve(
                    validate_dynamic_references=False,
                    add_cfn_lint_keyword=False,
                )
            ),
            schema=schema,
            context=validator.context.evolve(
                unresolvable_function_mode=True,
            ),
            validators={"type": cfn_type},
        )

        for err in self._iter_errors(cfn_validator, instance):
            if not getattr(err, "unknown", False):
                yield err
