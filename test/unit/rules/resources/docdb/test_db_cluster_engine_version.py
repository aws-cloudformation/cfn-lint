"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from pathlib import Path

import pytest

from cfnlint.api import lint
from cfnlint.rules.resources.docdb.DBClusterEngineVersion import DBClusterEngineVersion


@pytest.mark.parametrize(
    "filename,expected_lines",
    [
        ("good/resources/docdb/cluster_engine_version.yaml", []),
        ("bad/resources/docdb/cluster_engine_version.yaml", [12, 17, 21]),
    ],
)
def test_templates(filename, expected_lines):
    path = Path("test/fixtures/templates") / filename
    matches = lint(path.read_text(encoding="utf-8"))
    lines = [m.linenumber for m in matches if m.rule.id == "W3716"]
    assert lines == expected_lines, f"Got {matches}"


@pytest.mark.parametrize(
    "instance,expected_paths",
    [
        ({}, []),
        ({"EngineVersion": ""}, []),
        ({"EngineVersion": "8.0.3"}, []),
        ({"EngineVersion": "8.0"}, []),
        ({"EngineVersion": "5.0"}, []),
        ({"EngineVersion": 5.0}, []),
        ({"EngineVersion": {"Ref": "Version"}}, []),
        ({"EngineVersion": "9.9.9"}, [deque(["EngineVersion"])]),
        ({"EngineVersion": "8"}, [deque(["EngineVersion"])]),
    ],
)
def test_validate(instance, expected_paths, validator):
    errs = list(DBClusterEngineVersion().validate(validator, "", instance, {}))
    assert [err.path for err in errs] == expected_paths, f"Got {errs}"
    assert all(err.validator == "enum" for err in errs)
    assert all(err.rule.id == "W3716" for err in errs)
