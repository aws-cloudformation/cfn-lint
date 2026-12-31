"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import cfnlint.accel as accel


def test_import_never_raises_either_way():
    # importing the shim never raises; a broken install is reported by build_info
    assert accel.is_available() in (True, False)


def test_unavailable_path_is_usable_and_explicit(monkeypatch):
    monkeypatch.setattr(accel, "_module", None)
    monkeypatch.setattr(accel, "unavailable_reason", "no native module for test")
    assert accel.is_available() is False
    assert accel.get("anything") is None
    info = accel.build_info()
    assert "missing" in info
    # the reason is reported rather than swallowed, unlike PyYAML and sympy
    assert "no native module for test" in info


def test_get_returns_none_for_unknown_name():
    assert accel.get("definitely_not_a_native_function") is None


def test_build_info_reports_whether_the_extension_loaded():
    info = accel.build_info()
    assert info.startswith("cfn-lint native extension: ")
    assert ("loaded" in info) == accel.is_available()


def test_log_build_info_emits_one_info_line(caplog):
    with caplog.at_level("INFO", logger="cfnlint.accel"):
        accel.log_build_info()
    assert len(caplog.records) == 1
    assert "native extension" in caplog.records[0].message
