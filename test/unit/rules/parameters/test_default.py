"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint.rules.parameters.Default import Default  # pylint: disable=E0401
from cfnlint.template import Template


class TestDefault(BaseRuleTestCase):
    """Test template parameter configurations"""

    def setUp(self):
        """Setup"""
        super(TestDefault, self).setUp()
        self.collection.register(Default())

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_parameters_success(self):
        self.helper_file_positive_template(
            "test/fixtures/templates/good/parameters/default.yaml"
        )

    def test_parameters_success_json(self):
        self.helper_file_positive_template(
            "test/fixtures/templates/good/parameters/default.json"
        )

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/parameters/default.yaml", 20
        )

    def test_malformed_constraints_do_not_crash(self):
        """Malformed constraint types are reported by E2001, not by a crash"""
        rule = Default()
        for constraint in (
            {"AllowedValues": True},
            {"AllowedValues": 5},
            {"AllowedValues": "abc"},
            {"AllowedPattern": 5},
            {"AllowedPattern": ["a"]},
        ):
            with self.subTest(constraint=constraint):
                template = Template(
                    "",
                    {
                        "Parameters": {
                            "P": {"Type": "String", "Default": "a", **constraint}
                        },
                        "Resources": {},
                    },
                )
                self.assertEqual(rule.match(template), [])

    def test_numeric_checks_skip_non_numeric_operands(self):
        """Booleans and non-numeric values are not compared as numbers"""
        rule = Default()
        path = ["Parameters", "P", "Default"]
        # A boolean Default used to compare as 1/0 against MinValue
        self.assertEqual(rule.check_min_value(True, 2, path), [])
        self.assertEqual(rule.check_max_value(False, -1, path), [])
        self.assertEqual(rule.check_min_value("abc", 10, path), [])
        self.assertEqual(rule.check_min_value(5, "abc", path), [])
        self.assertEqual(rule.check_max_value("1,000", 10, path), [])
        self.assertEqual(rule.check_min_value("", 10, path), [])
        self.assertEqual(rule.check_min_length("ab", "abc", path), [])
        self.assertEqual(rule.check_max_length("abcdef", 2.5, path), [])

    def test_numeric_checks_skip_unparseable_values(self):
        """Lists and non-finite numbers are not compared as numbers"""
        rule = Default()
        path = ["Parameters", "P", "Default"]
        self.assertEqual(rule.check_min_value(["1"], 10, path), [])
        self.assertEqual(rule.check_min_value("NaN", 10, path), [])
        self.assertEqual(rule.check_max_value("Infinity", 10, path), [])

    def test_allowed_pattern_invalid_regex(self):
        """An AllowedPattern Python cannot compile is skipped"""
        rule = Default()
        path = ["Parameters", "P", "Default"]
        self.assertEqual(rule.check_allowed_pattern("abc", "(", path), [])

    def test_match_default_value_without_default(self):
        """A parameter with no Default has nothing to check"""
        rule = Default()
        self.assertEqual(rule.match_default_value("P", {"MinValue": 1}, None), [])
