"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from cfnlint.api import lint_all


def test_webfunction_getatt_end_to_end():
    """GetAtt on a SAM WebFunction resolves against the generated type:
    no rule exception, a format mismatch is E1040 and an unknown
    attribute is E1010."""
    with open(
        "test/fixtures/templates/bad/functions/"
        "getatt_serverless_webfunction_format.yaml"
    ) as f:
        matches = lint_all(f.read())

    errors = sorted(
        (m.rule.id, m.linenumber) for m in matches if m.rule.id.startswith("E")
    )
    assert errors == [("E1010", 16), ("E1040", 14)]
    assert all("Unresolvable" not in m.message for m in matches)
