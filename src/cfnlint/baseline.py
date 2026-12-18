"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import json
import posixpath
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, Any, Iterable, Iterator, Sequence, Tuple

from cfnlint.exceptions import CfnLintExitException

if TYPE_CHECKING:
    from cfnlint.match import Match

BASELINE_FORMAT_VERSION = 1
DEFAULT_BASELINE_FILE = "cfn-lint-baseline.json"

BaselineKey = Tuple[str, str, Tuple[str | int, ...] | None, str]


def _normalize_filename(filename: str | None) -> str:
    """Normalize match filenames across POSIX and Windows path separators."""
    if not filename:
        return ""
    normalized = posixpath.normpath(filename.replace("\\", "/"))
    return "" if normalized == "." else normalized


def _normalize_path(path: Any) -> list[str | int] | None:
    """Normalize a CloudFormation structure path into JSON-serializable parts."""
    if path is None:
        return None
    if not isinstance(path, (list, tuple)):
        try:
            path = list(path)
        except TypeError:
            return [str(path)]
    return [item if isinstance(item, (str, int)) else str(item) for item in path]


def _match_to_entry(match: Match) -> dict[str, Any]:
    """Convert a Match into a line-independent baseline dictionary."""
    return {
        "filename": _normalize_filename(match.filename),
        "message": match.message,
        "path": _normalize_path(getattr(match, "path", None)),
        "rule_id": match.rule.id,
    }


def _entry_key(entry: dict[str, Any]) -> BaselineKey:
    """Build a hashable multiset key from a normalized baseline entry."""
    raw_path = entry.get("path")
    path_key: Tuple[str | int, ...] | None = (
        tuple(raw_path) if isinstance(raw_path, list) else None
    )
    return (
        _normalize_filename(entry.get("filename")),
        entry["rule_id"],
        path_key,
        entry["message"],
    )


def _match_key(match: Match) -> BaselineKey:
    """Build a hashable multiset key for a lint Match."""
    return _entry_key(_match_to_entry(match))


def _entry_sort_key(entry: dict[str, Any]) -> tuple[str, str, str, str]:
    path_repr = json.dumps(entry["path"]) if entry["path"] is not None else ""
    return (
        entry["filename"],
        entry["rule_id"],
        path_repr,
        entry["message"],
    )


def load_baseline(baseline_path: str | Path) -> Counter[BaselineKey]:
    """Load baseline entries from JSON and return a multiset counter of findings."""
    path = Path(baseline_path)
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as err:
        raise CfnLintExitException(
            f"Unable to read baseline file {baseline_path}: {err}", 1
        ) from err

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as err:
        raise CfnLintExitException(
            f"Invalid JSON in baseline file {baseline_path}: {err}", 1
        ) from err

    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise CfnLintExitException(
            f"Invalid baseline file {baseline_path}: expected JSON object "
            "with a 'results' list",
            1,
        )

    version = data.get("version")
    if version is not None and version != BASELINE_FORMAT_VERSION:
        raise CfnLintExitException(
            f"Unsupported baseline version {version!r} in {baseline_path}", 1
        )

    counts: Counter[BaselineKey] = Counter()
    for idx, entry in enumerate(data["results"]):
        if not isinstance(entry, dict):
            raise CfnLintExitException(
                f"Invalid baseline entry at index {idx} in {baseline_path}", 1
            )
        rule_id = entry.get("rule_id")
        message = entry.get("message")
        filename = entry.get("filename", "")
        raw_path = entry.get("path")
        if (
            not isinstance(rule_id, str)
            or not isinstance(message, str)
            or (filename is not None and not isinstance(filename, str))
            or (
                raw_path is not None
                and (
                    not isinstance(raw_path, list)
                    or not all(isinstance(p, (str, int)) for p in raw_path)
                )
            )
        ):
            raise CfnLintExitException(
                f"Invalid baseline entry fields at index {idx} in {baseline_path}",
                1,
            )
        counts[_entry_key(entry)] += 1

    return counts


def filter_matches(
    matches: Iterable[Match], baseline_counts: Counter[BaselineKey]
) -> Iterator[Match]:
    """Yield only matches that are not suppressed by baseline_counts."""
    remaining = baseline_counts.copy()
    for match in matches:
        key = _match_key(match)
        if remaining[key] > 0:
            remaining[key] -= 1
            continue
        yield match


def apply_baseline(
    matches: Iterable[Match],
    baseline_file: str | Path | None,
    generate_baseline: bool = False,
) -> Iterator[Match]:
    """Filter matches using baseline_file unless generating a new baseline."""
    if baseline_file and not generate_baseline:
        baseline_counts = load_baseline(baseline_file)
        yield from filter_matches(matches, baseline_counts)
        return

    yield from matches


def write_baseline(baseline_path: str | Path, matches: Sequence[Match]) -> Path:
    """Serialize matches deterministically to a baseline JSON file."""
    target = Path(baseline_path)
    entries = sorted((_match_to_entry(match) for match in matches), key=_entry_sort_key)
    payload = {
        "version": BASELINE_FORMAT_VERSION,
        "results": entries,
    }
    serialized = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    try:
        if target.parent and str(target.parent) != ".":
            target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(serialized, encoding="utf-8")
    except OSError as err:
        raise CfnLintExitException(
            f"Unable to write baseline file {baseline_path}: {err}", 1
        ) from err
    return target
