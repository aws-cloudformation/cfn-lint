"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import logging
from typing import Any

LOGGER = logging.getLogger(__name__)

#: The native module. The extension is required; None only if the import failed,
#: which means a broken install (see `unavailable_reason`).
_module: Any = None

#: Why the native module is unavailable. None when it loaded.
unavailable_reason: str | None = None

try:
    from cfnlint import _cfn_lint_rs as _native  # type: ignore[attr-defined]

    _module = _native
except ImportError as e:  # pragma: no cover - depends on how the wheel was built
    unavailable_reason = str(e)


def is_available() -> bool:
    """Whether the native module loaded. False means a broken install."""
    return _module is not None


def get(name: str) -> Any | None:
    """Return a native function, or None when it or the module is absent."""
    return getattr(_module, name, None) if _module is not None else None


def build_info() -> str:
    """One line for `--info`, so a user can tell which path is in use.

    Report whether the required native module loaded, and why not if it did
    not, instead of leaving a broken install to fail somewhere else.
    """
    if _module is None:
        return f"cfn-lint native acceleration: unavailable ({unavailable_reason})"
    version, abi = _module.build_info()
    return f"cfn-lint native acceleration: active (cfn-lint-rs {version}, {abi})"


def log_build_info() -> None:
    LOGGER.info(build_info())
