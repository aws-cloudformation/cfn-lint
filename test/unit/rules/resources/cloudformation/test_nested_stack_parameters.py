"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import logging
import os
from test.unit.rules import BaseRuleTestCase

from cfnlint.rules.resources.cloudformation.NestedStackParameters import (
    NestedStackParameters,
)


class TestNestedStackParameters(BaseRuleTestCase):
    """Test CloudFormation Nested stack parameters"""

    def tearDown(self) -> None:
        super().tearDown()
        logger = logging.getLogger("cfnlint.decode.decode")
        logger.disabled = False

    def setUp(self):
        """Setup"""
        super(TestNestedStackParameters, self).setUp()
        self.collection.register(NestedStackParameters())
        logger = logging.getLogger("cfnlint.decode.decode")
        logger.disabled = True
        self.success_templates = [
            "test/fixtures/templates/good/resources/cloudformation/stacks.yaml",
            "test/fixtures/templates/good/resources/cloudformation/nested_stack_dynamic.yaml",
            "test/fixtures/templates/good/resources/cloudformation/sam_stacks.yaml",
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        err_count = 8
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/cloudformation/stacks.yaml",
            err_count,
        )

    def test_file_negative_sam_application(self):
        """Test failure for Serverless::Application with bad parameters"""
        # Expected errors:
        # AppUnknownParam: UnknownParam unknown, Environment missing = 2
        # AppMissingRequired: AppName missing, Environment missing = 2
        # AppMultipleUnknown: BadParam1, BadParam2 = 2 unknown
        # AppConditionalBad: 3 scenarios × (1 unknown + 1 missing) = 6
        # Total: 2 + 2 + 2 + 6 = 12
        err_count = 12
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/cloudformation/sam_stacks.yaml",
            err_count,
        )


class TestNestedStackParametersPathScope(BaseRuleTestCase):
    """Test that nested templates are only read from the working directory"""

    def setUp(self):
        super().setUp()
        self.collection.register(NestedStackParameters())

    def _write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def _run(self, tmp_path, template_url, cwd):
        parent = (
            "Resources:\n"
            "  Stack:\n"
            "    Type: AWS::CloudFormation::Stack\n"
            "    Properties:\n"
            f"      TemplateURL: {template_url}\n"
            "      Parameters:\n"
            "        Unknown: value\n"
        )
        self._write(tmp_path / "work" / "parent.yaml", parent)
        self._write(
            tmp_path / "other" / "child.yaml",
            "Parameters:\n  Required:\n    Type: String\n"
            "Resources:\n  Topic:\n    Type: AWS::SNS::Topic\n",
        )
        self._write(
            tmp_path / "work" / "child.yaml",
            "Parameters:\n  Required:\n    Type: String\n"
            "Resources:\n  Topic:\n    Type: AWS::SNS::Topic\n",
        )
        (tmp_path / "work" / "link").symlink_to(tmp_path / "other")
        old = os.getcwd()
        os.chdir(cwd)
        try:
            return self.run_module_rules(
                self.collection, str(tmp_path / "work" / "parent.yaml")
            )
        finally:
            os.chdir(old)

    def run_module_rules(self, collection, filename):
        from cfnlint.config import ConfigMixIn
        from cfnlint.decode import decode
        from cfnlint.template import Template

        template, _ = decode(filename)
        return list(
            collection.run(
                filename, Template(filename, template, ["us-east-1"]), ConfigMixIn([])
            )
        )

    def test_inside_working_directory(self):
        import pathlib
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            matches = self._run(tmp_path, "child.yaml", tmp_path)
        self.assertEqual(len(matches), 2)

    def test_relative_path_outside_working_directory(self):
        import pathlib
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            matches = self._run(tmp_path, "../other/child.yaml", tmp_path / "work")
        self.assertEqual(len(matches), 0)

    def test_symlink_outside_working_directory(self):
        import pathlib
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            matches = self._run(tmp_path, "link/child.yaml", tmp_path / "work")
        self.assertEqual(len(matches), 0)
