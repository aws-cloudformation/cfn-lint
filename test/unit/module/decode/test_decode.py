"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
import logging
from io import StringIO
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

    def test_decode_json_raw_c1_character(self):
        """JSON allows U+007F and U+0080 to U+009F raw in strings (#5101)."""
        for codepoint in (0x7F, 0x80, 0x9F):
            with self.subTest(codepoint=codepoint):
                template, matches = cfnlint.decode.decode_str(
                    '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic", '
                    '"Properties": {"DisplayName": "price' + chr(codepoint) + '"}}}}'
                )
                self.assertEqual(matches, [])
                self.assertEqual(
                    template["Resources"]["Topic"]["Properties"]["DisplayName"],
                    "price" + chr(codepoint),
                )

    def test_decode_yaml_raw_c1_character_still_errors(self):
        """A YAML template with a raw C1 character is still E0000 (#5101)."""
        template, matches = cfnlint.decode.decode_str(
            "Resources:\n"
            "  Topic:\n"
            "    Type: AWS::SNS::Topic\n"
            "    Properties:\n"
            "      DisplayName: price" + chr(0x80) + "\n"
        )
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")

    def test_decode_json_fffe_still_errors(self):
        """U+FFFE stays rejected, matching CloudFormation (#5101)."""
        template, matches = cfnlint.decode.decode_str(
            '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic", '
            '"Properties": {"DisplayName": "price' + chr(0xFFFE) + '"}}}}'
        )
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_reader_error_json_fallback(self, mock_cfn_json, mock_cfn_yaml):
        mock_cfn_json.return_value = {}
        mock_cfn_yaml.side_effect = yaml.reader.ReaderError(
            "<unicode string>", 8, 0x80, "utf-8", "control characters are not allowed"
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertListEqual(matches, [])
        mock_cfn_json.assert_called_once()

    @patch("cfnlint.decode.cfn_yaml.load")
    @patch("cfnlint.decode.cfn_json.load")
    def test_decode_reader_error_not_json(self, mock_cfn_json, mock_cfn_yaml):
        mock_cfn_json.side_effect = json.JSONDecodeError("Expecting value", "", 0)
        mock_cfn_yaml.side_effect = yaml.reader.ReaderError(
            "<unicode string>", 8, 0x80, "utf-8", "control characters are not allowed"
        )
        _, matches = cfnlint.decode.decode("test")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0000")
        self.assertIn("Template could not be parsed", matches[0].message)

    def test_yaml_loads_reader_error_bubbles_for_json_characters(self):
        with self.assertRaises(yaml.reader.ReaderError):
            cfnlint.decode.cfn_yaml.loads('{"a": "x' + chr(0x80) + '"}')

    def test_yaml_loads_fffe_is_parse_error(self):
        with self.assertRaises(cfnlint.decode.cfn_yaml.CfnParseError):
            cfnlint.decode.cfn_yaml.loads('{"a": "x' + chr(0xFFFE) + '"}')

    def test_decode_json_c1_before_fffe_still_errors(self):
        """U+FFFE anywhere stays rejected, even after a C1 character (#5101).

        The YAML reader stops at the first rejected character, so a
        template with U+0080 before U+FFFE used to slip through the JSON
        fallback while CloudFormation rejects it.
        """
        for codepoint in (0xFFFE, 0xFFFF):
            with self.subTest(codepoint=codepoint):
                template, matches = cfnlint.decode.decode_str(
                    '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic", '
                    '"Properties": {"DisplayName": "a'
                    + chr(0x80)
                    + "b"
                    + chr(codepoint)
                    + '"}}}}'
                )
                self.assertIsNone(template)
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0].rule.id, "E0000")

    def test_decode_json_fffe_before_c1_still_errors(self):
        """U+FFFE before a C1 character stays rejected (#5101)."""
        for codepoint in (0xFFFE, 0xFFFF):
            with self.subTest(codepoint=codepoint):
                template, matches = cfnlint.decode.decode_str(
                    '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic", '
                    '"Properties": {"DisplayName": "a'
                    + chr(codepoint)
                    + "b"
                    + chr(0x80)
                    + '"}}}}'
                )
                self.assertIsNone(template)
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0].rule.id, "E0000")

    def test_decode_stdin_json_raw_c1_character(self):
        """JSON with a raw C1 character piped through stdin parses (#5101).

        cfn_yaml.load(None) has already read stdin by the time the reader
        error arrives, so the JSON retry must parse the text already read
        instead of reading the exhausted stream again.
        """
        text = (
            '{"Resources": {"Topic": {"Type": "AWS::SNS::Topic", '
            '"Properties": {"DisplayName": "price' + chr(0x80) + '"}}}}'
        )
        with patch("sys.stdin", StringIO(text)):
            template, matches = cfnlint.decode.decode(None)
        self.assertEqual(matches, [])
        self.assertEqual(
            template["Resources"]["Topic"]["Properties"]["DisplayName"],
            "price" + chr(0x80),
        )

    def test_yaml_loads_reader_error_keeps_text(self):
        """The bubbled ReaderError keeps the text it was given (#5101)."""
        text = '{"a": "x' + chr(0x80) + '"}'
        with self.assertRaises(yaml.reader.ReaderError) as ctx:
            cfnlint.decode.cfn_yaml.loads(text)
        self.assertEqual(getattr(ctx.exception, "cfn_yaml_text", None), text)

    def test_yaml_loads_c1_before_fffe_is_parse_error(self):
        """U+0080 before U+FFFE does not bubble up for the JSON retry (#5101)."""
        for codepoint in (0xFFFE, 0xFFFF):
            with self.subTest(codepoint=codepoint):
                with self.assertRaises(cfnlint.decode.cfn_yaml.CfnParseError):
                    cfnlint.decode.cfn_yaml.loads(
                        '{"a": "x' + chr(0x80) + "y" + chr(codepoint) + '"}'
                    )
