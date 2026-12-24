"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.rules.custom import make_rule

_PREFIX = "AWS::Lambda::Function LoggingConfig.ApplicationLogLevel"


@pytest.mark.parametrize(
    "tail,rule_id,value,message",
    [
        ("NOT_EQUALS ERROR", "E9001", "ERROR", None),
        ("EQUALS WARN", "E9001", "WARN", None),
        ("IN [INFO, ERROR]", "E9001", ["INFO", "ERROR"], None),
        ("NOT_IN [ERROR, WARN]", "E9001", ["ERROR", "WARN"], None),
        ("REGEX_MATCH ^(ERROR|WARN)$ WARN m", "W9001", "^(ERROR|WARN)$", "m"),
        ("NOT_EQUALS ERROR ERROR", "E9001", "ERROR", ""),
        ("NOT_EQUALS ERROR WARN not allowed", "W9001", "ERROR", "not allowed"),
        ("EQUALS INFO ERROR", "E9001", "INFO", ""),
        ('EQUALS "root" WARN "a message"', "W9001", "root", "a message"),
        ("IN [a,b] ERROR msg", "E9001", ["a", "b"], "msg"),
    ],
)
def test_level_is_read_after_value(tail, rule_id, value, message):
    rule = make_rule(f"{_PREFIX} {tail}", 1)
    assert rule.id == rule_id
    assert rule.property_value == value
    assert rule.error_message == message
