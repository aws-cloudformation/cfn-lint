"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

_MONTHS = [
    "JAN",
    "FEB",
    "MAR",
    "APR",
    "MAY",
    "JUN",
    "JUL",
    "AUG",
    "SEP",
    "OCT",
    "NOV",
    "DEC",
]
_DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

# (field, minimum, maximum, names, wildcards) from
# https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-scheduled-rule-pattern.html
# EventBridge also accepts a Year before 1970 and '/' in Day-of-week,
# which the table leaves out.
_CRON_FIELDS = [
    ("Minutes", 0, 59, [], ",-*/"),
    ("Hours", 0, 23, [], ",-*/"),
    ("Day-of-month", 1, 31, [], ",-*?/LW"),
    ("Month", 1, 12, _MONTHS, ",-*/"),
    ("Day-of-week", 1, 7, _DAYS, ",-*?/L#"),
    ("Year", 0, 2199, [], ",-*/"),
]


class RuleScheduleExpression(CfnLintKeyword):
    """Validate AWS Events Schedule expression format"""

    id = "E3027"
    shortdesc = "Validate AWS Event ScheduleExpression format"
    description = "Validate the formation of the AWS::Event ScheduleExpression"
    source_url = "https://docs.aws.amazon.com/AmazonCloudWatch/latest/events/ScheduledEvents.html"
    tags = ["resources", "events"]

    def initialize(self, cfn):
        """Initialize the rule"""
        self.__init__(["Resources/AWS::Events::Rule/Properties/ScheduleExpression"])

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        # Value is either "cron()" or "rate()"
        if not validator.is_type(instance, "string"):
            return

        if instance.startswith("rate(") and instance.endswith(")"):
            yield from self._check_rate(instance)
        elif instance.startswith("cron(") and instance.endswith(")"):
            yield from self._check_cron(instance)
        else:
            yield ValidationError(f"{instance!r} has to be either 'cron()' or 'rate()'")

    def _check_rate(self, value):
        """Check Rate configuration"""
        # Extract the expression from rate(XXX)
        rate_expression = value[value.find("(") + 1 : value.find(")")]

        if not rate_expression:
            yield ValidationError(
                message=f"{rate_expression!r} is not of type 'string'",
            )
            return

        # Rate format: rate(Value Unit)
        items = rate_expression.split(" ")

        if len(items) != 2:
            yield ValidationError(
                f"{rate_expression!r} has to be of format rate(Value Unit)"
            )
            return

        # Check the Value
        if not items[0].isdigit():
            extra_args = {
                "actual_type": type(items[0]).__name__,
                "expected_type": int.__name__,
            }
            yield ValidationError(
                message=f"{items[0]!r} is not of type 'integer'",
                extra_args=extra_args,
            )
            return

        if float(items[0]) <= 0:
            yield ValidationError(f"{items[0]!r} is less than the minimum of {0!r}")

        if float(items[0]) <= 1:
            valid_periods = ["minute", "hour", "day"]
        elif float(items[0]) > 1:
            valid_periods = ["minutes", "hours", "days"]
        # Check the Unit
        if items[1] not in valid_periods:
            yield ValidationError(f"{items[1]!r} is not one of {valid_periods!r}")

    def _check_cron(self, value):
        """Check Cron configuration"""
        # Extract the expression from cron(XXX)
        cron_expression = value[value.find("(") + 1 : value.find(")")]

        if not cron_expression:
            yield ValidationError(
                message=f"{cron_expression!r} is not of type 'string'",
            )
            return
        else:
            # Rate format: cron(Minutes Hours Day-of-month Month Day-of-week Year)
            # EventBridge also accepts a comma after each field, as in
            # "cron(15, 16, *, *, ?, *)", so drop one trailing comma per
            # field.  A comma inside a field is a list separator and stays.
            items = [item.removesuffix(",") for item in cron_expression.split()]

            if len(items) != 6:
                yield ValidationError(
                    message=(
                        f"{cron_expression!r} is not of length {6!r}. "
                        "(Minutes Hours Day-of-month Month Day-of-week Year)"
                    ),
                )
                return

            _, _, day_of_month, _, day_of_week, _ = items
            if day_of_month != "?" and day_of_week != "?":
                yield ValidationError(
                    message=(
                        f"{cron_expression!r} specifies both "
                        "Day-of-month and Day-of-week. "
                        "(Minutes Hours Day-of-month Month Day-of-week Year)"
                    ),
                )

            for field, item in zip(_CRON_FIELDS, items):
                message = self._check_cron_field(field, item)
                if message:
                    yield ValidationError(f"{cron_expression!r} {message}")

    def _check_cron_field(self, field, value) -> str | None:
        """Return why one cron field is not valid, or None"""
        name, minimum, maximum, names, wildcards = field
        if value == "?":
            if "?" in wildcards:
                return None
            return f"has '?' in {name}, which only allows {wildcards!r}"

        if "#" in value and "," in value:
            return f"has more than one expression with '#' in {name}"

        if "W" in wildcards and "," in value and ("L" in value or "W" in value):
            return f"has 'L' or 'W' in a list in {name}"

        for item in value.split(","):
            if "/" in item:
                if "/" not in wildcards:
                    return f"has '/' in {name}, which only allows {wildcards!r}"
                item, step = item.split("/", 1)
                if not step.isdigit():
                    return f"has increment {step!r} in {name}, which is not a number"

            if item == "*" or (item == "L" and "L" in wildcards):
                continue
            if "W" in wildcards and item.startswith("L-"):
                if not item[2:].isdigit():
                    return (
                        f"has {item[2:]!r} after 'L-' in {name}, which is not a number"
                    )
                continue
            if "W" in wildcards and item.endswith("W"):
                item = item[:-1]
                if item == "L":
                    continue
            elif "#" in wildcards and item.endswith("L"):
                item = item[:-1]
            elif "#" in wildcards and "#" in item:
                item, nth = item.split("#", 1)
                if not nth.isdigit() or not 1 <= int(nth) <= 5:
                    return f"has {nth!r} after '#' in {name}, which is not one of 1-5"

            for part in item.split("-", 1):
                if part.isdigit():
                    if minimum <= int(part) <= maximum:
                        continue
                elif part.isalpha() and part[:3].upper() in names:
                    continue
                allowed = f"{minimum}-{maximum}"
                if names:
                    allowed += f" or {names[0]}-{names[-1]}"
                return f"has {part!r} in {name}, which is not one of {allowed}"

        return None
