"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.events.RuleScheduleExpression import RuleScheduleExpression


@pytest.fixture(scope="module")
def rule():
    rule = RuleScheduleExpression()
    yield rule


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            "wrong format",
            [],
            [],
        ),
        (
            "10:15 AM (UTC) every day",
            "cron(15 10 * * ? *)",
            [],
        ),
        (
            "6:00 PM Monday through Friday",
            "cron(0 18 ? * MON-FRI *)",
            [],
        ),
        (
            "8:00 AM on the first day of the month",
            "cron(0 8 1 * ? *)",
            [],
        ),
        (
            "Every 10 min on weekdays",
            "cron(0/10 * ? * MON-FRI *)",
            [],
        ),
        (
            "Every 5 minutes between 8:00 AM and 5:55 PM weekdays",
            "cron(0/5 8-17 ? * MON-FRI *)",
            [],
        ),
        (
            "9:00 AM on the first Monday of each month",
            "cron(0 9 ? * 2#1 *)",
            [],
        ),
        (
            "Comma and space between cron fields",
            "cron(15, 16, *, *, ?, *)",
            [],
        ),
        (
            "Comma and space between cron fields from zero",
            "cron(0, 12, *, *, ?, *)",
            [],
        ),
        (
            "Comma list inside a cron field",
            "cron(0 12 ? * MON,WED *)",
            [],
        ),
        (
            "Every 30 minutes from 8:00 PM to 2:00 AM weekdays",
            "cron(0/30 20-2 ? * MON-FRI *)",
            [],
        ),
        (
            "2:05 PM and 2:35 PM every day",
            "cron(5,35 14 * * ? *)",
            [],
        ),
        (
            "10:15 AM on the last Friday of each month, 2019 to 2022",
            "cron(15 10 ? * 6L 2019-2022)",
            [],
        ),
        (
            "Last day of the month",
            "cron(0 0 L JAN,jun ? */2)",
            [],
        ),
        (
            "Nearest weekday to the 15th",
            "cron(0 0 15W * ? *)",
            [],
        ),
        (
            "Third day before the last day of the month",
            "cron(0 0 L-3 * ? *)",
            [],
        ),
        (
            "Full month name",
            "cron(0 0 1 JANUARY ? *)",
            [],
        ),
        (
            "Year before 1970",
            "cron(0 0 1 * ? 1969)",
            [],
        ),
        (
            "Increment in Day-of-week",
            "cron(0 0 ? * 1/2 *)",
            [],
        ),
        (
            "Increment of 0",
            "cron(0/0 * * * ? *)",
            [],
        ),
        (
            "Last weekday of the month",
            "cron(0 0 LW * ? *)",
            [],
        ),
        (
            "Last day of the week",
            "cron(0 0 ? 1-12/3 L 1970-2199)",
            [],
        ),
        (
            "Every 5 minutes",
            "rate(5 minutes)",
            [],
        ),
        (
            "Every hour",
            "rate(1 hour)",
            [],
        ),
        (
            "Every seven days",
            "rate(7 days)",
            [],
        ),
        (
            "has to be cron() or rate()",
            "daily",
            [
                ValidationError(
                    "'daily' has to be either 'cron()' or 'rate()'",
                )
            ],
        ),
        (
            "Empty cron",
            "cron()",
            [
                ValidationError(
                    "'' is not of type 'string'",
                )
            ],
        ),
        (
            "Empty rate",
            "rate()",
            [
                ValidationError(
                    "'' is not of type 'string'",
                )
            ],
        ),
        (
            "Not enough values",
            "rate(5)",
            [
                ValidationError(
                    "'5' has to be of format rate(Value Unit)",
                )
            ],
        ),
        (
            "Value has to be a digit",
            "rate(five minutes)",
            [
                ValidationError(
                    "'five' is not of type 'integer'",
                )
            ],
        ),
        (
            "Not enough values",
            "cron(0 */1 * * WED)",
            [
                ValidationError(
                    "'0 */1 * * WED' is not of length 6. (Minutes Hours "
                    "Day-of-month Month Day-of-week Year)",
                )
            ],
        ),
        (
            (
                "Specify the Day-of-month and Day-of-week "
                "fields in the same cron expression"
            ),
            "cron(* 1 * * * *)",
            [
                ValidationError(
                    "'* 1 * * * *' specifies both Day-of-month and "
                    "Day-of-week. (Minutes Hours "
                    "Day-of-month Month Day-of-week Year)",
                )
            ],
        ),
        (
            ("Specify both fields with a comma and space between cron fields"),
            "cron(0, 12, *, *, *, *)",
            [
                ValidationError(
                    "'0, 12, *, *, *, *' specifies both Day-of-month and "
                    "Day-of-week. (Minutes Hours "
                    "Day-of-month Month Day-of-week Year)",
                )
            ],
        ),
        (
            "Minutes out of range",
            "cron(60 10 * * ? *)",
            [
                ValidationError(
                    "'60 10 * * ? *' has '60' in Minutes, which is not one of 0-59",
                )
            ],
        ),
        (
            "Hours out of range in a range",
            "cron(0 8-24 * * ? *)",
            [
                ValidationError(
                    "'0 8-24 * * ? *' has '24' in Hours, which is not one of 0-23",
                )
            ],
        ),
        (
            "Hours of 25 with a comma and space between cron fields",
            "cron(0, 25, *, *, ?, *)",
            [
                ValidationError(
                    "'0, 25, *, *, ?, *' has '25' in Hours, which is not one of 0-23",
                )
            ],
        ),
        (
            "Day-of-month of 0",
            "cron(0 0 0 * ? *)",
            [
                ValidationError(
                    "'0 0 0 * ? *' has '0' in Day-of-month, which is not one of 1-31",
                )
            ],
        ),
        (
            "Nearest weekday to day 32",
            "cron(0 0 32W * ? *)",
            [
                ValidationError(
                    "'0 0 32W * ? *' has '32' in Day-of-month, "
                    "which is not one of 1-31",
                )
            ],
        ),
        (
            "Day-of-week of 0",
            "cron(0 0 ? * 0 *)",
            [
                ValidationError(
                    "'0 0 ? * 0 *' has '0' in Day-of-week, "
                    "which is not one of 1-7 or SUN-SAT",
                )
            ],
        ),
        (
            "Unknown day name in a list",
            "cron(0 0 ? * MON,FUN *)",
            [
                ValidationError(
                    "'0 0 ? * MON,FUN *' has 'FUN' in Day-of-week, "
                    "which is not one of 1-7 or SUN-SAT",
                )
            ],
        ),
        (
            "More than one expression with #",
            "cron(0 0 ? * 3#1,6#3 *)",
            [
                ValidationError(
                    "'0 0 ? * 3#1,6#3 *' has more than one expression "
                    "with '#' in Day-of-week",
                )
            ],
        ),
        (
            "Day after # is not a number",
            "cron(0 0 ? * 3#x *)",
            [
                ValidationError(
                    "'0 0 ? * 3#x *' has 'x' after '#' in Day-of-week, "
                    "which is not one of 1-5",
                )
            ],
        ),
        (
            "Sixth day of the week in the month",
            "cron(0 0 ? * 3#6 *)",
            [
                ValidationError(
                    "'0 0 ? * 3#6 *' has '6' after '#' in Day-of-week, "
                    "which is not one of 1-5",
                )
            ],
        ),
        (
            "Last day and nearest weekday in a list",
            "cron(0 0 L,15W * ? *)",
            [
                ValidationError(
                    "'0 0 L,15W * ? *' has 'L' or 'W' in a list in Day-of-month",
                )
            ],
        ),
        (
            "Offset from the last day is not a number",
            "cron(0 0 L-x * ? *)",
            [
                ValidationError(
                    "'0 0 L-x * ? *' has 'x' after 'L-' in Day-of-month, "
                    "which is not a number",
                )
            ],
        ),
        (
            "Question mark outside the day fields",
            "cron(? 0 1 * ? *)",
            [
                ValidationError(
                    "'? 0 1 * ? *' has '?' in Minutes, which only allows ',-*/'",
                )
            ],
        ),
        (
            "L in Hours",
            "cron(0 L * * ? *)",
            [
                ValidationError(
                    "'0 L * * ? *' has 'L' in Hours, which is not one of 0-23",
                )
            ],
        ),
        (
            "Value of 1 should be singular. 'minute' not 'minutes'",
            "rate(1 minutes)",
            [
                ValidationError(
                    "'minutes' is not one of ['minute', 'hour', 'day']",
                )
            ],
        ),
        (
            "Value has to be greater than 0",
            "rate(0 hour)",
            [
                ValidationError(
                    "'0' is less than the minimum of 0",
                )
            ],
        ),
    ],
)
def test_validate(name, instance, expected, rule, validator):
    errs = list(rule.validate(validator, {}, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"
