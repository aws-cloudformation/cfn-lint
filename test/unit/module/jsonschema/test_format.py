"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import unittest

from cfnlint.jsonschema._format import cfn_format_checker
from cfnlint.jsonschema.exceptions import FormatError


class TestFormat(unittest.TestCase):
    def test_format_checker(self):
        self.assertEqual(
            str(cfn_format_checker),
            "<FormatChecker checkers=['date', 'date-time',"
            " 'email', 'ipv4', 'ipv4-network',"
            " 'ipv4-network-non-strict', 'ipv6', 'ipv6-network',"
            " 'ipv6-network-non-strict', 'regex', 'time']>",
        )

        self.assertIsNone(cfn_format_checker.check("aws@amazon.com", "email"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "email"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "email")

        self.assertIsNone(cfn_format_checker.check("127.0.0.1", "ipv4"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "ipv4"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv4")

        self.assertIsNone(cfn_format_checker.check("10.0.0.0/24", "ipv4-network"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "ipv4-network"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv4-network")
        # ipv4-network is strict: host bits are not valid, because
        # properties such as PrefixList Entries[].Cidr reject them.
        with self.assertRaises(FormatError):
            cfn_format_checker.check("10.1.2.3/24", "ipv4-network")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("10.0.0.256/24", "ipv4-network")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("10.0.0.0/33", "ipv4-network")

        # EC2 canonicalises CIDRs with host bits set on properties
        # such as VPC CidrBlock, so the non-strict format accepts them.
        self.assertIsNone(
            cfn_format_checker.check("10.0.0.0/24", "ipv4-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check("10.1.2.3/24", "ipv4-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check("10.1.2.3/16", "ipv4-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check("100.68.0.18/18", "ipv4-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check({"foo": "bar"}, "ipv4-network-non-strict")
        )
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv4-network-non-strict")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("10.0.0.256/24", "ipv4-network-non-strict")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("10.0.0.0/33", "ipv4-network-non-strict")

        self.assertIsNone(
            cfn_format_checker.check("0000:0000:0000:0000:0000:0000:0000:0000", "ipv6")
        )
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "ipv6"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv6")

        self.assertIsNone(cfn_format_checker.check("fd00:10:0:2::/64", "ipv6-network"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "ipv6-network"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv6-network")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("fd00:10:0:2::1/64", "ipv6-network")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("fd00::/129", "ipv6-network")

        # Host bits set are canonicalised by EC2, as with IPv4.
        self.assertIsNone(
            cfn_format_checker.check("fd00:10:0:2::/64", "ipv6-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check("fd00:10:0:2::1/64", "ipv6-network-non-strict")
        )
        self.assertIsNone(
            cfn_format_checker.check({"foo": "bar"}, "ipv6-network-non-strict")
        )
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "ipv6-network-non-strict")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("fd00::/129", "ipv6-network-non-strict")

        self.assertIsNone(cfn_format_checker.check("1970-01-01", "date"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "date"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "date")

        self.assertIsNone(
            cfn_format_checker.check("1970-01-01T00:00:00.000Z", "date-time")
        )
        self.assertIsNone(
            cfn_format_checker.check("1970-01-01T00:00:00+00:00", "date-time")
        )
        self.assertIsNone(
            cfn_format_checker.check("1970-01-01T00:00:00-05:00", "date-time")
        )
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "date-time"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "date-time")
        with self.assertRaises(FormatError):
            cfn_format_checker.check("1970-01-01T00:00:00++00:00", "date-time")

        self.assertIsNone(cfn_format_checker.check("00:00:00.000Z", "time"))
        self.assertIsNone(cfn_format_checker.check("00:00:00+01:00", "time"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "time"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("foo", "time")

        self.assertIsNone(cfn_format_checker.check("^$", "regex"))
        self.assertIsNone(cfn_format_checker.check({"foo": "bar"}, "regex"))
        with self.assertRaises(FormatError):
            cfn_format_checker.check("[a-", "regex")
