"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import cfnlint.accel as accel


def test_import_never_raises_either_way():
    # the whole point of the shim: a source install with no toolchain still runs
    assert accel.is_available() in (True, False)


def test_unavailable_path_is_usable_and_explicit(monkeypatch):
    monkeypatch.setattr(accel, "_module", None)
    monkeypatch.setattr(accel, "unavailable_reason", "no native module for test")
    assert accel.is_available() is False
    assert accel.get("anything") is None
    info = accel.build_info()
    assert "unavailable" in info
    # the reason is reported rather than swallowed, unlike PyYAML and sympy
    assert "no native module for test" in info


def test_get_returns_none_for_unknown_name():
    assert accel.get("definitely_not_a_native_function") is None


def test_build_info_reports_which_path_is_in_use():
    info = accel.build_info()
    assert info.startswith("cfn-lint native acceleration: ")
    assert ("active" in info) == accel.is_available()


def test_log_build_info_emits_one_info_line(caplog):
    with caplog.at_level("INFO", logger="cfnlint.accel"):
        accel.log_build_info()
    assert len(caplog.records) == 1
    assert "native acceleration" in caplog.records[0].message
