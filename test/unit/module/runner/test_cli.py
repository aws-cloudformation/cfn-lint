"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
import logging
import os
import subprocess
import sys
import tempfile
from io import StringIO
from test.testlib.testcase import BaseTestCase
from unittest.mock import patch

import cfnlint.exceptions
import cfnlint.runner
from cfnlint import ConfigMixIn
from cfnlint.exceptions import CfnLintExitException, TemplatesNotFoundError
from cfnlint.helpers import format_json_string
from cfnlint.runner import Runner

LOGGER = logging.getLogger("cfnlint")


class TestCli(BaseTestCase):
    """Test CLI with config"""

    def tearDown(self):
        """Setup"""
        for handler in LOGGER.handlers:
            LOGGER.removeHandler(handler)

    @patch("cfnlint.maintenance.update_documentation")
    def test_update_documentation(self, mock_maintenance):
        config = ConfigMixIn(["--update-documentation"])

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)
        mock_maintenance.assert_called_once()

    @patch("cfnlint.maintenance.update_resource_specs")
    def test_update_specs(self, mock_maintenance):
        mock_maintenance.return_value = 0
        config = ConfigMixIn(["--update-specs"])

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)
        mock_maintenance.assert_called_once_with(False)

    @patch("cfnlint.maintenance.update_iam_policies")
    def test_update_iam_policies(self, mock_maintenance):
        config = ConfigMixIn(["--update-iam-policies"])

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)
        mock_maintenance.assert_called_once()

    def test_list_rules(self):
        config = ConfigMixIn(["--list-rules"])

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)

    @patch("argparse.ArgumentParser.print_help")
    @patch("sys.stdin.isatty")
    def test_print_help(self, mock_isatty, mock_print_help):
        config = ConfigMixIn([])

        runner = Runner(config)
        mock_isatty.return_value = True
        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()
        # isatty should be called at least once
        self.assertTrue(mock_isatty.call_count >= 1)
        # self.assertEqual(mock_isatty.call_count, 2)

    @patch("argparse.ArgumentParser.print_help")
    @patch("sys.stdin.isatty")
    def test_no_templates_no_deployment_files(self, mock_isatty, mock_print_help):
        """Test that help is printed when no templates or deployment
        files are provided and stdin is a tty"""
        # Create a config with no templates or deployment files
        config = ConfigMixIn([])

        # Ensure templates and deployment_files are empty or None
        self.assertTrue(not config.templates or config.templates == [])
        self.assertTrue(not config.deployment_files or config.deployment_files == [])

        runner = Runner(config)
        mock_isatty.return_value = True

        # Should exit with code 1 and print help
        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()
        # isatty should be called at least once
        self.assertTrue(mock_isatty.call_count >= 1)

    @patch("argparse.ArgumentParser.print_help")
    @patch("sys.stdin.isatty")
    @patch("cfnlint.runner.Runner._cli_output")
    def test_no_templates_no_deployment_files_with_stdin(
        self, mock_cli_output, mock_isatty, mock_print_help
    ):
        """Test that when no templates or deployment files are
        provided but stdin is not a tty, the program continues
        execution without printing help"""
        # Create a config with no templates or deployment files
        config = ConfigMixIn([])

        # Ensure templates and deployment_files are empty or None
        self.assertTrue(not config.templates or config.templates == [])
        self.assertTrue(not config.deployment_files or config.deployment_files == [])

        # Mock _cli_output to avoid actual processing
        mock_cli_output.return_value = None

        runner = Runner(config)
        mock_isatty.return_value = False

        # Should not exit and not print help
        runner.cli()

        # Help should not be printed
        mock_print_help.assert_not_called()
        # isatty should be called at least once
        self.assertTrue(mock_isatty.call_count >= 1)
        # _cli_output should be called once
        mock_cli_output.assert_called_once()

    def test_bad_regions(self):
        config = ConfigMixIn(
            [
                "--regions",
                "us-north-5",
                "--template",
                "test/fixtures/templates/good/generic.yaml",
            ]
        )

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 32)

    @patch("argparse.ArgumentParser.print_help")
    def test_templates_with_deployment_files(self, mock_print_help):
        config = ConfigMixIn(
            [
                "--template",
                "test/fixtures/templates/good/generic.yaml",
            ],
            deployment_files=[
                "test/fixtures/templates/good/generic.yaml",
            ],
        )

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()

    @patch("argparse.ArgumentParser.print_help")
    def test_templates_with_parameters_and_parameter_files(self, mock_print_help):
        config = ConfigMixIn(
            [
                "--template",
                "test/fixtures/templates/good/generic.yaml",
            ],
            parameters=[
                {"foo": "bar"},
            ],
            parameter_files=["test/fixtures/parameter_files/*.json"],
        )

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()

    @patch("argparse.ArgumentParser.print_help")
    def test_templates_with_deployment_files_and_parameters(self, mock_print_help):
        config = ConfigMixIn(
            [],
            parameters=[
                {"foo": "bar"},
            ],
            deployment_files=["test/fixtures/parameter_files/*.json"],
        )

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()

    @patch("argparse.ArgumentParser.print_help")
    def test_templates_with_parameters_and_multiple_templates(self, mock_print_help):
        config = ConfigMixIn(
            [
                "--template",
                "test/fixtures/templates/good/generic.yaml",
                "test/fixtures/templates/good/generic.yaml",
            ],
            parameters=[
                {"foo": "bar"},
            ],
        )

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 1)
        mock_print_help.assert_called_once()

    @patch("fileinput.input")
    @patch("sys.stdin.isatty")
    def test_templates_with_stdin(self, mock_isatty, mock_fileinput):
        template = {
            "Resources": {
                "Bucket": {
                    "Type": "AWS::S3::Bucket",
                }
            }
        }

        mock_fileinput.return_value = StringIO(format_json_string(template))
        mock_isatty.return_value = False

        config = ConfigMixIn()

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)

    @patch("fileinput.input")
    @patch("sys.stdin.isatty")
    def test_templates_with_stdin_dash(self, mock_isatty, mock_fileinput):
        template = {"Resources": {"Bucket": {"Type": "AWS::S3::Bucket"}}}

        mock_fileinput.return_value = StringIO(format_json_string(template))
        mock_isatty.return_value = False

        self.assertIsNone(ConfigMixIn(["-"]).templates)

        runner = Runner(ConfigMixIn(["-"]))

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 0)

    @patch("fileinput.input")
    @patch("sys.stdin.isatty")
    def test_templates_with_stdin_with_bad_syntax(self, mock_isatty, mock_fileinput):
        template = "{"

        mock_fileinput.return_value = StringIO(template)
        mock_isatty.return_value = False

        config = ConfigMixIn()

        runner = Runner(config)

        with self.assertRaises(SystemExit) as e:
            runner.cli()

        self.assertEqual(e.exception.code, 2)

    @patch("cfnlint.runner.cli.ConfigMixIn")
    def test_main_config_file_error_none_config(self, mock_config):
        from cfnlint.exceptions import ConfigFileError
        from cfnlint.runner.cli import main

        mock_config.side_effect = ConfigFileError("Invalid key 'bad'", None)

        with patch("sys.exit", side_effect=SystemExit(1)):
            with patch("builtins.print") as mock_print:
                with self.assertRaises(SystemExit):
                    main()
                mock_print.assert_called_once_with("Invalid key 'bad'")

    def test_output_file_is_written_as_utf8(self):
        # The locale encoding is ASCII on Linux and the ANSI code page on
        # Windows here, so the output file must not depend on it.
        with tempfile.TemporaryDirectory() as tmp:
            template = os.path.join(tmp, "template.yaml")
            output = os.path.join(tmp, "output.txt")
            with open(template, "w", encoding="utf-8") as f:
                f.write(
                    "Resources:\n"
                    "  Bucket:\n"
                    "    Type: AWS::S3::Bucket\n"
                    "    Properties:\n"
                    "      BucketName: \u4e2d\u6587\U0001f680\n"
                )
            env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "from cfnlint.runner import main; main()",
                    "--format",
                    "parseable",
                    "--output-file",
                    output,
                    template,
                ],
                capture_output=True,
                env=env,
                check=False,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            with open(output, encoding="utf-8") as f:
                self.assertIn("'\u4e2d\u6587\U0001f680' does not match", f.read())

    def test_output_file_created_when_no_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "output.txt")
            config = ConfigMixIn(["--output-file", output])
            runner = Runner(config)

            with self.assertRaises(SystemExit) as e:
                runner._cli_output([])

            self.assertEqual(e.exception.code, 0)
            self.assertTrue(os.path.exists(output))
            with open(output, encoding="utf-8") as f:
                self.assertEqual(f.read(), "")

    def test_output_file_truncated_when_no_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "output.txt")
            with open(output, "w", encoding="utf-8") as f:
                f.write("stale output\n")
            config = ConfigMixIn(["--output-file", output])
            runner = Runner(config)

            with self.assertRaises(SystemExit) as e:
                runner._cli_output([])

            self.assertEqual(e.exception.code, 0)
            with open(output, encoding="utf-8") as f:
                self.assertEqual(f.read(), "")


class TestMainOverrideSpec(BaseTestCase):
    """main() turns a bad override spec into an exit code, not a traceback"""

    @patch(
        "sys.argv",
        [
            "cfn-lint",
            "--override-spec",
            "/nonexistent/spec.json",
            "-t",
            "test/fixtures/templates/good/generic.yaml",
        ],
    )
    def test_missing_override_spec_exits_one(self):
        from cfnlint.runner.cli import main
        from cfnlint.schema import _patch

        _patch.reset()
        try:
            with self.assertLogs("cfnlint.runner.cli", level="ERROR") as logs:
                with self.assertRaises(SystemExit) as e:
                    main()
            self.assertEqual(e.exception.code, 1)
            self.assertIn("Override spec file not found", logs.output[0])
        finally:
            _patch.reset()


class TestRunnerTemplatesNotFound(BaseTestCase):
    """Runner construction records an unresolvable template glob
    instead of exiting the process"""

    glob = "test/fixtures/templates/this-glob-matches-nothing/*.yaml"

    def test_init_does_not_exit(self):
        # a SystemExit from the constructor fails this test
        runner = Runner(ConfigMixIn(["--template", self.glob]))

        self.assertIsInstance(runner, Runner)

    def test_run_raises_a_catchable_exception(self):
        runner = Runner(ConfigMixIn(["--template", self.glob]))

        with self.assertRaises(Exception) as e:
            list(runner.run())

        self.assertIsInstance(e.exception, TemplatesNotFoundError)
        self.assertIsInstance(e.exception, CfnLintExitException)
        self.assertEqual(e.exception.exit_code, 2)
        self.assertEqual(
            str(e.exception), f"{self.glob} could not be processed by glob.glob"
        )

    def test_cli_exits_two_with_a_formatted_match(self):
        runner = Runner(ConfigMixIn(["--template", self.glob, "--format", "json"]))

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            with self.assertRaises(SystemExit) as e:
                runner.cli()

        self.assertEqual(e.exception.code, 2)
        report = json.loads(mock_stdout.getvalue())
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["Rule"]["Id"], "E0003")
        self.assertEqual(
            report[0]["Message"], f"{self.glob} could not be processed by glob.glob"
        )

    def test_cli_pretty_exits_two_with_a_formatted_match(self):
        # The pretty footer re-reads config.templates, which raises again
        # for an unresolvable glob. That must not turn the E0003 report
        # into an uncaught traceback (see issue #4967).
        runner = Runner(ConfigMixIn(["--template", self.glob, "--format", "pretty"]))

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            with self.assertRaises(SystemExit) as e:
                runner.cli()

        self.assertEqual(e.exception.code, 2)
        output = mock_stdout.getvalue()
        self.assertIn("E0003", output)
        self.assertIn(f"{self.glob} could not be processed by glob.glob", output)
        self.assertIn("Cfn-lint scanned 0 templates", output)

    def test_cli_honors_non_zero_exit_code_none(self):
        runner = Runner(
            ConfigMixIn(["--template", self.glob, "--non-zero-exit-code", "none"])
        )

        with patch("sys.stdout", new_callable=StringIO):
            with self.assertRaises(SystemExit) as e:
                runner.cli()

        self.assertEqual(e.exception.code, 0)


class TestRunnerExceptionExports(BaseTestCase):
    """Every CfnLintExitException subclass is exported from cfnlint.runner"""

    def test_all_subclasses_are_exported(self):
        subclasses = {
            name
            for name, obj in vars(cfnlint.exceptions).items()
            if isinstance(obj, type)
            and issubclass(obj, CfnLintExitException)
            and obj is not CfnLintExitException
        }

        self.assertEqual(
            subclasses - set(cfnlint.runner.__all__),
            set(),
            "CfnLintExitException subclasses missing from cfnlint.runner.__all__",
        )

    def test_known_exceptions_are_importable(self):
        for name in (
            "CfnLintExitException",
            "ConfigFileError",
            "DuplicateRuleError",
            "InvalidRegionException",
            "SchemaPatchError",
            "TemplatesNotFoundError",
            "UnexpectedRuleException",
        ):
            with self.subTest(name=name):
                self.assertIn(name, cfnlint.runner.__all__)
                self.assertTrue(hasattr(cfnlint.runner, name))
