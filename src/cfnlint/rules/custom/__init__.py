"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

# pylint: disable=cyclic-import
import json
import re

import cfnlint.rules.custom.Operators

_LEVEL = re.compile(r"\s+(?P<level>WARN|ERROR)(?:\s+(?P<message>.*))?$")


# pylint: disable=too-many-return-statements
def make_rule(line, lineNumber):
    """Object Maker Function"""

    def get_value(value):
        raw_value = value.strip()
        try:
            return json.loads(raw_value)
        except ValueError:
            return raw_value

    def set_arguments(argument, level_match):
        raw_value = argument[: level_match.start()]
        if operator in ("IN", "NOT_IN"):
            value = process_sets(raw_value)
        else:
            value = raw_value
        error_message = (level_match.group("message") or "").strip().strip('"')
        return value, error_message

    def process_sets(raw_value):
        raw_value = raw_value.strip()
        if len(raw_value) > 1 and raw_value[0] == "[" and raw_value[-1] == "]":
            return [
                element.strip().strip("\"'") for element in raw_value[1:-1].split(",")
            ]

        return raw_value

    line = line.rstrip()
    # check line is not a comment or empty line
    if not line.startswith("#") and line != "":
        rule_id = lineNumber + 9000
        line = line.split(" ", 3)
        error_level = "E"
        if len(line) >= 3 and line[2] == "LIST_CONTAINS":
            # Decode the object first: WARN and ERROR can occur in JSON strings.
            argument = line[3].lstrip() if len(line) == 4 else ""
            try:
                value, end = json.JSONDecoder().raw_decode(argument)
            except ValueError:
                value, end = None, 0
            level_match = _LEVEL.match(argument, end)
            if not isinstance(value, dict) or (end < len(argument) and not level_match):
                return cfnlint.rules.custom.Operators.CreateInvalidRule(
                    "E" + str(rule_id), line[2], "LIST_CONTAINS requires a JSON object"
                )
            error_message = None
            if level_match:
                error_level = "W" if level_match.group("level") == "WARN" else "E"
                error_message = (level_match.group("message") or "").strip().strip('"')
            return cfnlint.rules.custom.Operators.CreateListContainsRule(
                error_level + str(rule_id), line[0], line[1], value, error_message
            )

        if len(line) == 4:
            resourceType = line[0]
            prop = line[1]
            operator = line[2]
            value = None
            error_message = None
            # the level is a separate word after a non-empty value
            level_match = _LEVEL.search(line[3])
            if level_match:
                error_level = "W" if level_match.group("level") == "WARN" else "E"
                value, error_message = set_arguments(line[3], level_match)
            else:
                if operator in ("IN", "NOT_IN"):
                    value = process_sets(line[3])
                else:
                    value = get_value(line[3])

            if isinstance(value, str):
                value = value.strip().strip('"')

            if operator in ["EQUALS", "=="]:
                return cfnlint.rules.custom.Operators.CreateEqualsRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator in ["NOT_EQUALS", "!="]:
                return cfnlint.rules.custom.Operators.CreateNotEqualsRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "REGEX_MATCH":
                return cfnlint.rules.custom.Operators.CreateRegexMatchRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "IN":
                return cfnlint.rules.custom.Operators.CreateInSetRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "NOT_IN":
                return cfnlint.rules.custom.Operators.CreateNotInSetRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == ">":
                return cfnlint.rules.custom.Operators.CreateGreaterRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == ">=":
                return cfnlint.rules.custom.Operators.CreateGreaterEqualRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "<":
                return cfnlint.rules.custom.Operators.CreateLesserRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "<=":
                return cfnlint.rules.custom.Operators.CreateLesserEqualRule(
                    error_level + str(rule_id), resourceType, prop, value, error_message
                )
            if operator == "IS":
                if value in ["DEFINED", "NOT_DEFINED"]:
                    return cfnlint.rules.custom.Operators.CreateCustomIsDefinedRule(
                        error_level + str(rule_id),
                        resourceType,
                        prop,
                        value,
                        error_message,
                    )
                return cfnlint.rules.custom.Operators.CreateInvalidRule(
                    "E" + str(rule_id), f"{operator} {value}"
                )

        return cfnlint.rules.custom.Operators.CreateInvalidRule(
            "E" + str(rule_id), operator
        )
