"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.testlib.testcase import BaseTestCase

from cfnlint.helpers import RegexDict


class TestRegexDict(BaseTestCase):
    """Test Regex Dict"""

    def test_getitem(self):
        """Test success run"""

        obj = RegexDict()
        obj["^Value$"] = True

        with self.assertRaises(KeyError):
            obj["NotExist"]

    def test_get(self):
        obj = RegexDict()
        obj["^Value$"] = True

        self.assertEqual(obj.get("NotExist", "Default"), "Default")

    def test_return_longest(self):
        obj = RegexDict()
        obj["^Test"] = False
        obj["^TestLonger.*"] = True

        self.assertTrue(obj["TestLongerObject"])

    def test_contains_object(self):
        obj = RegexDict()
        obj["^Test"] = False
        obj["^TestLonger.*"] = True

        self.assertTrue("TestLongerObject" in obj)
        self.assertFalse("NotIn" in obj)
        self.assertFalse({"a": "b"} in obj)

    def test_patterns_compiled_once_per_key(self):
        """Repeated lookups reuse the compiled pattern cached for each key"""

        obj = RegexDict()
        obj["^Test"] = False
        obj["^TestLonger.*"] = True

        self.assertTrue("TestLongerObject" in obj)
        self.assertEqual(len(obj._patterns), 2)
        cached = dict(obj._patterns)

        self.assertTrue(obj["TestLongerObject"])
        self.assertFalse("NotIn" in obj)
        self.assertEqual(len(obj._patterns), 2)
        for key, pattern in cached.items():
            self.assertIs(obj._patterns[key], pattern)

    def test_key_added_after_lookup(self):
        """A key added after earlier lookups is matched on later lookups"""

        obj = RegexDict()
        obj["^Test"] = False

        self.assertFalse("Other" in obj)

        obj["^Other.*"] = True

        self.assertTrue("OtherThing" in obj)
        self.assertTrue(obj["OtherThing"])

    def test_deleted_key_no_longer_matches(self):
        """Deleting a key removes its cached pattern and stops matching"""

        obj = RegexDict()
        obj["^Test"] = False
        obj["^TestLonger.*"] = True

        self.assertTrue("TestLongerObject" in obj)

        del obj["^TestLonger.*"]

        self.assertNotIn("^TestLonger.*", obj._patterns)
        with self.assertRaises(KeyError):
            obj["TestLongerObject"]

    def test_many_keys_stay_correct(self):
        """Lookups stay correct with more keys than the regex module cache"""

        obj = RegexDict()
        for i in range(600):
            obj[f"Resource{i:04d}"] = i
        obj["Module.*"] = "module"

        for _ in range(3):
            self.assertEqual(obj["Resource0000"], 0)
            self.assertEqual(obj["Resource0599"], 599)
            self.assertEqual(obj["Module.Output"], "module")
            self.assertTrue("Resource0300" in obj)
            self.assertFalse("NotARef" in obj)
            self.assertEqual(obj.get("NotARef", "Default"), "Default")

    def test_clear_empties_cache(self):
        """clear() drops the keys and the cached patterns"""

        obj = RegexDict()
        obj["^Test"] = False
        self.assertTrue("Test" in obj)
        self.assertEqual(len(obj._patterns), 1)

        obj.clear()

        self.assertEqual(len(obj), 0)
        self.assertEqual(len(obj._patterns), 0)
        self.assertFalse("Test" in obj)
