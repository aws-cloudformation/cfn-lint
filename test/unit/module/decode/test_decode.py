"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
import logging
import os
import tempfile
import unittest
from test.testlib.testcase import BaseTestCase
from unittest.mock import patch

import yaml
from yaml.scanner import ScannerError

import cfnlint.decode.cfn_json
import cfnlint.decode.cfn_yaml
import cfnlint.decode.decode


class TestDecode(BaseTestCase):
    def tearDown(self) -> None:
        super().tearDown()
        logger = logging.getLogger("cfnlint.decode.decode")
        logger.disabled = False

    def setUp(self):
        """Setup"""
        logger = logging.getLogger("cfnlint.decode.decode")
        logger.disabled = True

    @patch("cfnlint.decode.cfn_yaml.load")
    def test_decode_permission_error(self, mock_cfn_yaml):
        mock_cfn_yaml.side_effect = OSError(13, "Permission denied")
        _, matches = cfnlint.decode.decode(filename="test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")

    @patch("cfnlint.decode.cfn_yaml.load")
    def test_decode_unicode_error(self, mock_cfn_yaml):
        mock_cfn_yaml.side_effect = UnicodeDecodeError("", b"\x00\x00", 0, 0, "reason")
        _, matches = cfnlint.decode.decode(filename="test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(matches[0].message, "Cannot read file contents: test")

    @patch("cfnlint.decode.cfn_yaml.load")
    def test_decode_other_os_error(self, mock_cfn_yaml):
        # e.g. ENOTDIR when a path component is a regular file: this used to
        # return (None, []) so the template silently produced no matches
        mock_cfn_yaml.side_effect = OSError(20, "Not a directory")
        template, matches = cfnlint.decode.decode(filename="test")
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertIn("test", matches[0].message)

    @patch("cfnlint.decode.cfn_yaml.load")
    def test_decode_scanner_error_other(self, mock_cfn_yaml):
        mock_cfn_yaml.side_effect = ScannerError(
            problem="foo", problem_mark=yaml.Mark("test", 0, 0, 0, "", 0)
        )
        _, matches = cfnlint.decode.decode(filename="test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(matches[0].message, "foo")

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_scanner_error_tab(self, mock_cfn_json, mock_cfn_yaml):
        mock_cfn_json.return_value = {}
        mock_cfn_yaml.side_effect = ScannerError(
            problem="found character '\\t' that cannot start any token"
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertListEqual(matches, [])
        mock_cfn_json.assert_called_once()

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_json_decoder_no_json_error(self, mock_cfn_json, mock_cfn_yaml):
        mock_cfn_json.side_effect = json.JSONDecodeError(
            "No JSON object could be decoded", "", 0
        )
        mock_cfn_yaml.side_effect = ScannerError(
            problem="found character '\\t' that cannot start any token",
            problem_mark=yaml.Mark("test", 0, 0, 0, "", 0),
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_json_decoder_exception_error(self, mock_cfn_json, mock_cfn_yaml):
        mock_cfn_json.side_effect = Exception("foo")
        mock_cfn_yaml.side_effect = ScannerError(
            problem="found character '\\t' that cannot start any token",
            problem_mark=yaml.Mark("test", 0, 0, 0, "", 0),
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(
            matches[0].message, "Tried to parse test as JSON but got error: foo"
        )

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_json_decoder_expecting_value_error(
        self, mock_cfn_json, mock_cfn_yaml
    ):
        mock_cfn_json.side_effect = json.JSONDecodeError("Expecting value", "", 0)
        mock_cfn_yaml.side_effect = ScannerError(
            problem="found character '\\t' that cannot start any token",
            problem_mark=yaml.Mark("test", 0, 99, 0, "", 0),
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(matches[0].linenumber, 100)

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_json_decoder_error(self, mock_cfn_json, mock_cfn_yaml):
        err_msg = "Foo"
        mock_cfn_json.side_effect = json.JSONDecodeError(err_msg, "", 0)
        mock_cfn_yaml.side_effect = ScannerError(
            problem="found character '\\t' that cannot start any token"
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(matches[0].message, "Foo")

    @patch("cfnlint.decode.cfn_yaml.load")
    def test_decode_yaml_error(self, mock_cfn_yaml):
        err_msg = "Foo"
        mock_cfn_yaml.side_effect = yaml.YAMLError(err_msg)
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertEqual(matches[0].message, err_msg)

    def test_decode_yaml_null_key(self):
        err_msg = "Null key 'null' not supported (line 3)"
        with self.assertRaises(cfnlint.decode.cfn_yaml.CfnParseError) as e:
            cfnlint.decode.cfn_yaml.loads(
                """
                Parameters:
                    null: test
            """
            )
        self.assertEqual(str(e.exception), err_msg)

    def test_decode_yaml_empty(self):
        template = cfnlint.decode.cfn_yaml.loads("")
        self.assertEqual(template, {})


class TestDecodeRawControlCharacters(BaseTestCase):
    """Raw C1 control characters are valid in JSON, but not in YAML"""

    json_template = (
        '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic",'
        ' "Properties": {"DisplayName": "price%s"}}}}'
    )
    yaml_template = (
        "Resources:\n  Topic:\n    Type: AWS::SNS::Topic\n"
        "    Properties:\n      DisplayName: 'price%s'\n"
    )

    def test_json_raw_c1_characters(self):
        for char in ["\x7f", "\x80", "\x9f"]:
            with self.subTest(char=repr(char)):
                template, matches = cfnlint.decode.decode_str(self.json_template % char)
                self.assertEqual(matches, [])
                self.assertEqual(
                    template["Resources"]["Topic"]["Properties"]["DisplayName"],
                    f"price{char}",
                )

    def test_json_raw_c1_character_file(self):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", encoding="utf-8", delete=False
        ) as f:
            f.write(self.json_template % "\x80")
        try:
            template, matches = cfnlint.decode.decode(f.name)
        finally:
            os.remove(f.name)
        self.assertEqual(matches, [])
        self.assertIsNotNone(template)

    def test_yaml_raw_c1_character(self):
        template, matches = cfnlint.decode.decode_str(self.yaml_template % "\x80")
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")

    def test_invalid_json_with_raw_c1_character(self):
        template, matches = cfnlint.decode.decode_str('{"a": "\x80"')
        self.assertIsNone(template)
        self.assertEqual(matches[0].rule.id, "E0000")

    def test_json_noncharacters_rejected(self):
        for char in ["\ufffe", "\uffff"]:
            with self.subTest(char=repr(char)):
                template, matches = cfnlint.decode.decode_str(self.json_template % char)
                self.assertIsNone(template)
                self.assertEqual(matches[0].rule.id, "E0000")


@unittest.skipIf(
    cfnlint.decode.cfn_yaml.FastLoader is yaml.SafeLoader,
    "the pure Python YAML scanner accepts surrogate escapes",
)
class TestDecodeSurrogateEscapes(BaseTestCase):
    """JSON writes characters above U+FFFF as a pair of \\uXXXX escapes"""

    json_template = (
        '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic",'
        ' "Properties": {"DisplayName": "orders%salerts"}}}}'
    )
    yaml_template = (
        "Resources:\n  Topic:\n    Type: AWS::SNS::Topic\n"
        '    Properties:\n      DisplayName: "orders%salerts"\n'
    )

    def test_json_surrogate_pair_escapes(self):
        for escape, char in [
            ("\\ud800\\udc00", "\U00010000"),
            ("\\uD83D\\uDE00", "\U0001f600"),
            ("\\udbff\\udfff", "\U0010ffff"),
        ]:
            with self.subTest(escape=escape):
                template, matches = cfnlint.decode.decode_str(
                    self.json_template % escape
                )
                self.assertEqual(matches, [])
                self.assertEqual(
                    template["Resources"]["Topic"]["Properties"]["DisplayName"],
                    f"orders{char}alerts",
                )

    def test_json_surrogate_pair_escape_file(self):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", encoding="utf-8", delete=False
        ) as f:
            f.write(self.json_template % "\\ud83d\\ude00")
        try:
            template, matches = cfnlint.decode.decode(f.name)
        finally:
            os.remove(f.name)
        self.assertEqual(matches, [])
        self.assertEqual(
            template["Resources"]["Topic"]["Properties"]["DisplayName"],
            "orders\U0001f600alerts",
        )

    def test_json_lone_surrogate_escape(self):
        for escape in ["\\ud800", "\\udfff", "\\ude00\\ud83d"]:
            with self.subTest(escape=escape):
                template, matches = cfnlint.decode.decode_str(
                    self.json_template % escape
                )
                self.assertIsNone(template)
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0].rule.id, "E0000")
                self.assertEqual(
                    matches[0].message, "found invalid Unicode character escape code"
                )

    def test_yaml_surrogate_escape(self):
        for template_string, linenumber in [
            (self.yaml_template % "\\ud83d\\ude00", 5),
            # Starts like JSON, so the JSON decoder reports an error too
            (
                '"Resources":\n  "Topic":\n    "Type": "AWS::SNS::Topic"\n'
                '    "Properties":\n      "DisplayName": "orders\\ud800alerts"\n',
                5,
            ),
        ]:
            with self.subTest(template=template_string):
                template, matches = cfnlint.decode.decode_str(template_string)
                self.assertIsNone(template)
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0].rule.id, "E0000")
                self.assertEqual(
                    matches[0].message, "found invalid Unicode character escape code"
                )
                self.assertEqual(matches[0].linenumber, linenumber)
