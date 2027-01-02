"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import regex as re

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

_EXPRESSION = re.compile(r"^(rate|cron|at)\((.*)\)$")
_AT_FORMAT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
_POSITIVE_NUMBER = re.compile(r"^(?=.*[1-9])\d+(\.\d+)?$")


class ScheduleExpression(CfnLintKeyword):
    id = "E3739"
    shortdesc = "Validate EventBridge Scheduler ScheduleExpression format"
    description = (
        "The 'ScheduleExpression' of an AWS::Scheduler::Schedule has to be "
        "'rate(value unit)', 'cron(minutes hours day-of-month month "
        "day-of-week year)' or 'at(yyyy-mm-ddThh:mm:ss)'"
    )
    source_url = (
        "https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html"
    )
    tags = ["resources", "scheduler"]

    _rate_units = ["minute", "minutes", "hour", "hours", "day", "days"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::Scheduler::Schedule/Properties/ScheduleExpression"
            ],
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "string"):
            return

        match = _EXPRESSION.match(instance)
        if not match:
            yield ValidationError(
                f"{instance!r} has to be either 'rate()', 'cron()' or 'at()'"
            )
            return

        kind, expression = match.groups()
        if kind == "rate":
            yield from self._validate_rate(expression)
        elif kind == "cron":
            yield from self._validate_cron(expression)
        else:
            yield from self._validate_at(expression)

    def _validate_rate(self, expression: str) -> ValidationResult:
        items = expression.split()
        if len(items) != 2:
            yield ValidationError(
                f"{expression!r} has to be of format rate(value unit)"
            )
            return

        value, unit = items
        if not _POSITIVE_NUMBER.match(value):
            yield ValidationError(f"{value!r} is not a positive number")
        if unit not in self._rate_units:
            yield ValidationError(f"{unit!r} is not one of {self._rate_units!r}")

    def _validate_cron(self, expression: str) -> ValidationResult:
        # Like EventBridge rules (E3027), allow a comma after each field
        items = [item.removesuffix(",") for item in expression.split()]
        if len(items) != 6:
            yield ValidationError(
                f"{expression!r} has {len(items)} fields instead of 6 "
                "(minutes hours day-of-month month day-of-week year)"
            )
            return

        days = {items[2], items[4]}
        if "*" in days and "?" not in days:
            yield ValidationError(
                f"{expression!r} has to use '?' in day-of-month or day-of-week "
                "when the other one is '*'"
            )

    def _validate_at(self, expression: str) -> ValidationResult:
        value = expression.strip()
        if _AT_FORMAT.match(value):
            try:
                datetime.strptime(value, "%Y-%m-%dT%H:%M:%S")
                return
            except ValueError:
                pass
        yield ValidationError(
            f"{expression!r} is not a valid date and time of format "
            "at(yyyy-mm-ddThh:mm:ss)"
        )
