"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import pytest

from cfnlint.api import ManualArgs, lint
from cfnlint.rules.templates.InvalidCharacters import InvalidCharacters
from cfnlint.template import Template


@pytest.fixture(scope="module")
def rule():
    yield InvalidCharacters()


def _template(display_name):
    return {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Resources": {
            "Topic": {
                "Type": "AWS::SNS::Topic",
                "Properties": {"DisplayName": display_name},
            }
        },
    }


def _message(code_point):
    return f"Character {code_point} is not valid in a CloudFormation template"


@pytest.mark.parametrize(
    "name,template,expected",
    [
        (
            "Printable ASCII",
            _template("orders alerts"),
            [],
        ),
        (
            "Tab, line feed and carriage return",
            _template("orders\t\n\ralerts"),
            [],
        ),
        (
            "C1 control characters and DEL",
            _template("orders\x7f\x80\x85\x9falerts"),
            [],
        ),
        (
            "Last characters before and after the surrogate range",
            _template("orders\ud7ff\ue000alerts"),
            [],
        ),
        (
            "U+FFFD and characters above U+FFFF",
            _template("orders\ufffd\U00010000\U0001f600\U0010ffffalerts"),
            [],
        ),
        (
            "Surrogate pair",
            _template("orders\ud83d\ude00alerts"),
            [],
        ),
        (
            "Intrinsic function with valid strings",
            _template({"Fn::Join": ["-", ["orders", {"Ref": "AWS::Region"}]]}),
            [],
        ),
        (
            "Non-string values",
            {
                "Resources": {
                    "Queue": {
                        "Type": "AWS::SQS::Queue",
                        "Properties": {"DelaySeconds": 5, "FifoQueue": True},
                    }
                }
            },
            [],
        ),
        (
            "Unresolvable values",
            _template(
                {
                    "Fn::If": [
                        "IsProd",
                        {"Fn::GetAtt": ["Other", "Name"]},
                        {"Ref": "AWS::NoValue"},
                    ]
                }
            ),
            [],
        ),
        (
            "Empty, null and numeric values and a non-string key",
            {
                "Metadata": {
                    1: "one",
                    "Empty": [],
                    "Map": {},
                    "Null": None,
                    "Ratio": 1.5,
                },
                "Resources": {"Topic": {"Type": "AWS::SNS::Topic"}},
            },
            [],
        ),
        (
            "Resource without properties",
            {"Resources": {"Topic": {"Type": "AWS::SNS::Topic"}}},
            [],
        ),
        (
            "Empty template",
            {},
            [],
        ),
        (
            "Key and value of the same entry",
            {
                "Metadata": {"a\x01b": "c\x02d"},
                "Resources": {"Topic": {"Type": "AWS::SNS::Topic"}},
            },
            [
                (["Metadata", "a\x01b"], "U+0001"),
                (["Metadata", "a\x01b"], "U+0002"),
            ],
        ),
        (
            "U+0000",
            _template("orders\x00alerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+0000")],
        ),
        (
            "U+0001",
            _template("orders\x01alerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+0001")],
        ),
        (
            "U+0008",
            _template("orders\x08alerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+0008")],
        ),
        (
            "U+000C",
            _template("orders\x0calerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+000C")],
        ),
        (
            "U+000E",
            _template("orders\x0ealerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+000E")],
        ),
        (
            "U+001F",
            _template("orders\x1falerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+001F")],
        ),
        (
            "U+FFFE",
            _template("orders\ufffealerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+FFFE")],
        ),
        (
            "U+FFFF",
            _template("orders\uffffalerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+FFFF")],
        ),
        (
            "Lone surrogate",
            _template("orders\ud800alerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+D800")],
        ),
        (
            "Lone low surrogate",
            _template("orders\udfffalerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+DFFF")],
        ),
        (
            "Surrogates in the wrong order",
            _template("orders\ude00\ud83dalerts"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+DE00")],
        ),
        (
            "First invalid character of a string is reported",
            _template("\x0bord\x0cers"),
            [(["Resources", "Topic", "Properties", "DisplayName"], "U+000B")],
        ),
        (
            "Fn::Join delimiter",
            _template({"Fn::Join": ["\x01", ["orders", "alerts"]]}),
            [
                (
                    ["Resources", "Topic", "Properties", "DisplayName", "Fn::Join", 0],
                    "U+0001",
                )
            ],
        ),
        (
            "Key of a map entry",
            {
                "Resources": {
                    "Database": {
                        "Type": "AWS::Glue::Database",
                        "Properties": {
                            "CatalogId": {"Ref": "AWS::AccountId"},
                            "DatabaseInput": {
                                "Name": "example_database",
                                "Parameters": {"field\x01delim": ","},
                            },
                        },
                    }
                }
            },
            [
                (
                    [
                        "Resources",
                        "Database",
                        "Properties",
                        "DatabaseInput",
                        "Parameters",
                        "field\x01delim",
                    ],
                    "U+0001",
                )
            ],
        ),
        (
            "Sections outside resource properties",
            {
                "AWSTemplateFormatVersion": "2010-09-09",
                "Description": "orders\x01alerts",
                "Metadata": {"Note": "orders\x02alerts"},
                "Parameters": {
                    "Name": {"Type": "String", "Default": "orders\x03alerts"}
                },
                "Mappings": {"Names": {"Topic": {"Display": "orders\x04alerts"}}},
                "Resources": {"Topic": {"Type": "AWS::SNS::Topic"}},
                "Outputs": {"Name": {"Value": "orders\x05alerts"}},
            },
            [
                (["Description"], "U+0001"),
                (["Metadata", "Note"], "U+0002"),
                (["Parameters", "Name", "Default"], "U+0003"),
                (["Mappings", "Names", "Topic", "Display"], "U+0004"),
                (["Outputs", "Name", "Value"], "U+0005"),
            ],
        ),
    ],
)
def test_invalid_characters(name, template, expected, rule):
    results = rule.match(Template("", template, ["us-east-1"]))

    assert [(r.path, r.message) for r in results] == [
        (path, _message(code_point)) for path, code_point in expected
    ], f"Test {name!r} got {results!r}"


@pytest.mark.parametrize(
    "name,template,expected_lines",
    [
        (
            "YAML escapes for valid characters",
            (
                'AWSTemplateFormatVersion: "2010-09-09"\n'
                "Resources:\n"
                "  Topic:\n"
                "    Type: AWS::SNS::Topic\n"
                "    Properties:\n"
                '      DisplayName: "orders\\t\\x85\\u00e9alerts"\n'
            ),
            [],
        ),
        (
            "YAML escape for U+0001 in a property",
            (
                'AWSTemplateFormatVersion: "2010-09-09"\n'
                "Resources:\n"
                "  Topic:\n"
                "    Type: AWS::SNS::Topic\n"
                "    Properties:\n"
                '      DisplayName: "orders\\x01alerts"\n'
            ),
            [6],
        ),
        (
            "YAML escape for U+0001 in a Fn::Sub string",
            (
                'AWSTemplateFormatVersion: "2010-09-09"\n'
                "Resources:\n"
                "  Topic:\n"
                "    Type: AWS::SNS::Topic\n"
                "    Properties:\n"
                '      DisplayName: !Sub "orders\\x01${AWS::Region}"\n'
            ),
            [6],
        ),
        (
            "YAML escape for U+0001 in a key and its value",
            (
                'AWSTemplateFormatVersion: "2010-09-09"\n'
                "Metadata:\n"
                '  "a\\x01b": "c\\x01d"\n'
                "Resources:\n"
                "  Topic:\n"
                "    Type: AWS::SNS::Topic\n"
            ),
            [3],
        ),
        (
            "JSON escapes for a surrogate pair",
            (
                '{"AWSTemplateFormatVersion": "2010-09-09",\n'
                ' "Metadata": {"Valid": "\\ud83d\\ude00"},\n'
                ' "Resources": {"Topic": {"Type": "AWS::SNS::Topic"}}}\n'
            ),
            [],
        ),
        (
            "JSON raw C1 character before a raw U+FFFE",
            (
                '{"AWSTemplateFormatVersion": "2010-09-09",\n'
                ' "Metadata": {"Note": "orders\x80\ufffealerts"},\n'
                ' "Resources": {"Topic": {"Type": "AWS::SNS::Topic"}}}\n'
            ),
            [2],
        ),
    ],
)
def test_invalid_characters_lint(name, template, expected_lines):
    matches = [
        m
        for m in lint(template, config=ManualArgs(regions=["us-east-1"]))
        if m.rule.id == "E1006"
    ]

    assert [m.linenumber for m in matches] == expected_lines, (
        f"Test {name!r} got {matches!r}"
    )
