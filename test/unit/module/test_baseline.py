"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from unittest import TestCase

from cfnlint import lint, lint_file
from cfnlint.baseline import (
    BASELINE_FORMAT_VERSION,
    DEFAULT_BASELINE_FILE,
    apply_baseline,
    filter_matches,
    load_baseline,
    write_baseline,
)
from cfnlint.config import ConfigMixIn, ManualArgs
from cfnlint.core import get_rules
from cfnlint.exceptions import CfnLintExitException
from cfnlint.rules import CloudFormationLintRule, Match, RuleMatch
from cfnlint.runner import Runner


def _make_match(
    filename: str | None = "template.yaml",
    rule_id: str = "W2001",
    message: str = "Parameter UnusedParam not used.",
    path: list[str | int] | None = None,
    linenumber: int = 10,
) -> Match:
    rule = CloudFormationLintRule()
    rule.id = rule_id
    return Match(
        message=message,
        rule=rule,
        filename=filename,
        linenumber=linenumber,
        columnnumber=3,
        rulematch_obj=RuleMatch(path=path, message=message)
        if path is not None
        else None,
    )


def _template(
    params: str = "  UnusedParam:\n    Type: String\n", prefix: str = ""
) -> str:
    return (
        "AWSTemplateFormatVersion: '2010-09-09'\n"
        f"{prefix}"
        f"Parameters:\n{params}"
        "Resources:\n  MyBucket:\n    Type: AWS::S3::Bucket\n"
    )


_TWO_PARAMS = "  UnusedParam:\n    Type: String\n  SecondParam:\n    Type: String\n"


@contextmanager
def _in_tempdir():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        prev = Path.cwd()
        os.chdir(tmp)
        try:
            yield tmp
        finally:
            os.chdir(prev)


class TestBaseline(TestCase):
    """Tests for baseline generation, loading, filtering, and CLI/API wiring."""

    def _run_cli(self, *args: str) -> int | str | None:
        with self.assertRaises(SystemExit) as cm:
            Runner(ConfigMixIn(list(args))).cli()
        return cm.exception.code

    def test_write_and_load_baseline_deterministic_and_normalized(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            baseline_path = Path(tmpdir) / "nested" / "baseline.json"
            matches = [
                _make_match(
                    ".\\templates\\z.yaml",
                    "W3002",
                    "Z message",
                    ["Resources", "Z", 0],
                    99,
                ),
                _make_match(
                    "templates/a.yaml", "E1001", "A message", ["Resources", "A"], 4
                ),
            ]
            self.assertEqual(write_baseline(baseline_path, matches), baseline_path)
            raw_text = baseline_path.read_text(encoding="utf-8")
            self.assertTrue(raw_text.endswith("\n"))
            data = json.loads(raw_text)
            self.assertEqual(data["version"], BASELINE_FORMAT_VERSION)
            self.assertEqual(
                data["results"],
                [
                    {
                        "filename": "templates/a.yaml",
                        "message": "A message",
                        "path": ["Resources", "A"],
                        "rule_id": "E1001",
                    },
                    {
                        "filename": "templates/z.yaml",
                        "message": "Z message",
                        "path": ["Resources", "Z", 0],
                        "rule_id": "W3002",
                    },
                ],
            )
            self.assertEqual(sum(load_baseline(baseline_path).values()), 2)

    def test_filter_matches_normalization_and_multiset_counts(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            baseline_path = Path(tmpdir) / "baseline.json"
            write_baseline(
                baseline_path,
                [_make_match("infra/stack.yaml", path=["Parameters", "UnusedParam"])],
            )
            counts = load_baseline(baseline_path)

            shifted = _make_match(
                ".\\infra\\stack.yaml",
                path=["Parameters", "UnusedParam"],
                linenumber=42,
            )
            dup = _make_match(
                "infra/stack.yaml", path=["Parameters", "UnusedParam"], linenumber=99
            )
            new_match = _make_match(
                "infra/stack.yaml", message="Other", path=["Parameters", "Other"]
            )
            self.assertEqual(
                list(filter_matches([shifted, dup, new_match], counts)),
                [dup, new_match],
            )

            matches = [_make_match()]
            self.assertEqual(
                list(
                    apply_baseline(
                        matches, "does-not-exist.json", generate_baseline=True
                    )
                ),
                matches,
            )

    def test_load_baseline_error_cases(self):
        cases = [
            ("missing.json", None),
            ("bad.json", "{not-json"),
            ("bad_root.json", '["not-an-object"]'),
            ("bad_version.json", json.dumps({"version": 99, "results": []})),
            (
                "bad_entry.json",
                json.dumps(
                    {
                        "version": BASELINE_FORMAT_VERSION,
                        "results": [{"rule_id": 123, "message": "oops"}],
                    }
                ),
            ),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            for name, body in cases:
                p = Path(tmpdir) / name
                if body is not None:
                    p.write_text(body, encoding="utf-8")
                with self.assertRaises(CfnLintExitException) as exc:
                    load_baseline(p)
                self.assertEqual(exc.exception.exit_code, 1)

    def test_config_precedence_and_template_metadata_blocked(self):
        with _in_tempdir() as tmp:
            (tmp / ".cfnlintrc").write_text(
                "baseline_file: from-rc.json\n", encoding="utf-8"
            )
            from_rc = ConfigMixIn([])
            self.assertEqual(from_rc.baseline_file, "from-rc.json")
            self.assertFalse(from_rc.generate_baseline)
            cli_override = ConfigMixIn(["--baseline-file", "from-cli.json"])
            self.assertEqual(cli_override.baseline_file, "from-cli.json")
            self.assertNotEqual(from_rc, cli_override)
            self.assertEqual(
                from_rc.evolve(baseline_file="evolved.json").baseline_file,
                "evolved.json",
            )

        cfg = ConfigMixIn([])
        cfg.template_args = {
            "Metadata": {"cfn-lint": {"config": {"baseline_file": "evil.json"}}}
        }
        self.assertIsNone(cfg.baseline_file)

    def test_end_to_end_api_lint_and_lint_file_with_baseline(self):
        with _in_tempdir() as tmp:
            tpl = tmp / "template.yaml"
            baseline = tmp / "baseline.json"
            tpl.write_text(_template(), encoding="utf-8")

            initial = lint_file(Path("template.yaml"))
            self.assertEqual([m.rule.id for m in initial], ["W2001"])
            write_baseline(baseline, initial)
            cfg = ManualArgs(baseline_file=str(baseline))
            self.assertEqual(lint_file(Path("template.yaml"), config=cfg), [])

            tpl.write_text(
                _template(prefix="# header1\n# header2\n\n"), encoding="utf-8"
            )
            self.assertEqual(lint_file(Path("template.yaml"), config=cfg), [])

            tpl.write_text(_template(_TWO_PARAMS), encoding="utf-8")
            extra = lint_file(Path("template.yaml"), config=cfg)
            self.assertEqual(len(extra), 1)
            self.assertIn("SecondParam", extra[0].message)

            rules = get_rules([], [], [])
            str_baseline = tmp / "string-baseline.json"
            write_baseline(str_baseline, lint(_template(), rules=rules))
            self.assertEqual(
                lint(
                    _template(prefix="# shifted\n"),
                    rules=rules,
                    config=ManualArgs(baseline_file=str(str_baseline)),
                ),
                [],
            )

    def test_runner_cli_and_subprocess_lifecycle(self):
        with _in_tempdir() as tmp:
            tpl = tmp / "template.yaml"
            tpl.write_text(_template(), encoding="utf-8")

            self.assertEqual(self._run_cli("--generate-baseline", "template.yaml"), 0)
            baseline_file = tmp / DEFAULT_BASELINE_FILE
            self.assertTrue(baseline_file.is_file())
            self.assertEqual(
                self._run_cli(
                    "--baseline-file", DEFAULT_BASELINE_FILE, "template.yaml"
                ),
                0,
            )

            tpl.write_text(_template(prefix="# line shift\n"), encoding="utf-8")
            self.assertEqual(
                self._run_cli(
                    "--baseline-file", DEFAULT_BASELINE_FILE, "template.yaml"
                ),
                0,
            )

            tpl.write_text(_template(_TWO_PARAMS), encoding="utf-8")
            self.assertNotEqual(
                self._run_cli(
                    "--baseline-file", DEFAULT_BASELINE_FILE, "template.yaml"
                ),
                0,
            )

            self.assertEqual(
                self._run_cli(
                    "--generate-baseline",
                    "--baseline-file",
                    DEFAULT_BASELINE_FILE,
                    "template.yaml",
                ),
                0,
            )
            self.assertEqual(
                len(json.loads(baseline_file.read_text(encoding="utf-8"))["results"]), 2
            )
            self.assertEqual(
                self._run_cli(
                    "--baseline-file", DEFAULT_BASELINE_FILE, "template.yaml"
                ),
                0,
            )
            self.assertEqual(
                self._run_cli("--baseline-file", "missing.json", "template.yaml"), 1
            )

            (tmp / ".cfnlintrc").write_text(
                f"baseline_file: {DEFAULT_BASELINE_FILE}\n", encoding="utf-8"
            )
            res = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import cfnlint.runner; cfnlint.runner.main()",
                    "template.yaml",
                ],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(res.stdout.strip(), "")
