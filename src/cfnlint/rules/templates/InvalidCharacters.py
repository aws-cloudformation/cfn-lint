"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from typing import Any

from cfnlint._typing import RuleMatches
from cfnlint.rules import CloudFormationLintRule, RuleMatch
from cfnlint.template import Template

# Matches a character outside the XML 1.0 Char production
# (https://www.w3.org/TR/xml/#charsets): a control character other than tab,
# line feed and carriage return, U+FFFE, U+FFFF, or a surrogate that is not
# half of a pair. CloudFormation rejects a template string that holds one.
# PyYAML without LibYAML decodes a "\uD83D\uDE00" escape to two code units,
# so a high surrogate followed by a low surrogate is valid.
_INVALID_CHARACTER = re.compile(
    "[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]"
    "|[\ud800-\udbff](?![\udc00-\udfff])"
    "|(?<![\ud800-\udbff])[\udc00-\udfff]"
)


class InvalidCharacters(CloudFormationLintRule):
    """Check that template strings only hold characters CloudFormation accepts"""

    id = "E1006"
    shortdesc = "Validate that template strings hold only valid characters"
    description = (
        "Check that no key or string value in the template holds a character "
        "that CloudFormation rejects, such as a control character other than "
        "tab, line feed or carriage return"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-formats.html"
    tags = ["base"]

    def _check_string(self, value: str, path: list[str | int]) -> RuleMatches:
        invalid = _INVALID_CHARACTER.search(value)
        if not invalid:
            return []
        return [
            RuleMatch(
                path,
                f"Character U+{ord(invalid.group()):04X} is not valid in a "
                "CloudFormation template",
            )
        ]

    def _check(self, value: Any, path: list[str | int]) -> RuleMatches:
        if isinstance(value, str):
            return self._check_string(value, path)
        matches: RuleMatches = []
        if isinstance(value, dict):
            for k, v in value.items():
                if isinstance(k, str):
                    matches.extend(self._check_string(k, path + [k]))
                matches.extend(self._check(v, path + [k]))
        elif isinstance(value, list):
            for i, v in enumerate(value):
                matches.extend(self._check(v, path + [i]))
        return matches

    def match(self, cfn: Template) -> RuleMatches:
        return self._check(cfn.template, [])
