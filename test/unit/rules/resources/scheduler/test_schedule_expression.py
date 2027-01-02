"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import lint
from cfnlint.config import ManualArgs
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.scheduler.ScheduleExpression import ScheduleExpression


@pytest.fixture(scope="module")
def rule():
    rule = ScheduleExpression()
    yield rule


@pytest.mark.parametrize(
    "instance",
    [
        "rate(5 minutes)",
        "rate(1 minute)",
        "rate(1 hour)",
        "rate(7 days)",
        "rate( 5 minutes )",
        "cron(15 10 ? * 6L 2022-2023)",
        "cron(0 8 1 * ? *)",
        "cron(0/5 8-17 ? * MON-FRI *)",
        "cron(0 9 ? * 3#2 *)",
        "cron(15, 16, *, *, ?, *)",
        # Not covered by the documentation, so not reported
        "cron(0 8 1 * MON *)",
        "at(2022-11-20T13:00:00)",
        "at(2028-02-29T00:00:00)",
        {"Ref": "Expression"},
        [],
    ],
)
def test_valid(instance, rule, validator):
    assert list(rule.validate(validator, "", instance, {})) == []


@pytest.mark.parametrize(
    "instance,message",
    [
        (
            "every 5 minutes",
            "'every 5 minutes' has to be either 'rate()', 'cron()' or 'at()'",
        ),
        (
            "0 12 * * ? *",
            "'0 12 * * ? *' has to be either 'rate()', 'cron()' or 'at()'",
        ),
        ("rate()", "'' has to be of format rate(value unit)"),
        ("rate(5)", "'5' has to be of format rate(value unit)"),
        ("rate(0 minutes)", "'0' is not a positive number"),
        ("rate(-5 minutes)", "'-5' is not a positive number"),
        ("rate(five minutes)", "'five' is not a positive number"),
        (
            "rate(2 weeks)",
            (
                "'weeks' is not one of "
                "['minute', 'minutes', 'hour', 'hours', 'day', 'days']"
            ),
        ),
        (
            "cron(0 12 * * ?)",
            (
                "'0 12 * * ?' has 5 fields instead of 6 "
                "(minutes hours day-of-month month day-of-week year)"
            ),
        ),
        (
            "cron()",
            (
                "'' has 0 fields instead of 6 "
                "(minutes hours day-of-month month day-of-week year)"
            ),
        ),
        (
            "cron(0 12 * * * *)",
            (
                "'0 12 * * * *' has to use '?' in day-of-month or day-of-week "
                "when the other one is '*'"
            ),
        ),
        (
            "cron(0 12 * * MON *)",
            (
                "'0 12 * * MON *' has to use '?' in day-of-month or day-of-week "
                "when the other one is '*'"
            ),
        ),
        (
            "at(2022-11-20)",
            (
                "'2022-11-20' is not a valid date and time of format "
                "at(yyyy-mm-ddThh:mm:ss)"
            ),
        ),
        (
            "at(2022-02-30T13:00:00)",
            (
                "'2022-02-30T13:00:00' is not a valid date and time of format "
                "at(yyyy-mm-ddThh:mm:ss)"
            ),
        ),
    ],
)
def test_invalid(instance, message, rule, validator):
    assert list(rule.validate(validator, "", instance, {})) == [
        ValidationError(message)
    ]


_TEMPLATE = """
Parameters:
  Minutes:
    Type: String
    Default: 5
Resources:
  Schedule:
    Type: AWS::Scheduler::Schedule
    Properties:
      Description: !Ref Minutes
      FlexibleTimeWindow:
        Mode: "OFF"
      ScheduleExpression: {expression}
      Target:
        Arn: arn:aws:sqs:us-east-1:123456789012:queue
        RoleArn: arn:aws:iam::123456789012:role/role
"""


@pytest.mark.parametrize(
    "expression,expected",
    [
        ("rate(5 minutes)", []),
        ("!Sub 'rate(${Minutes} minutes)'", []),
        ("every 5 minutes", ["E3739"]),
    ],
)
def test_template(expression, expected):
    matches = lint(
        _TEMPLATE.format(expression=expression),
        config=ManualArgs(regions=["us-east-1"]),
    )
    assert [match.rule.id for match in matches] == expected
