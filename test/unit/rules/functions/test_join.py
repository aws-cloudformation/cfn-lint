"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.functions.Join import Join


@pytest.fixture(scope="module")
def rule():
    rule = Join()
    yield rule


@pytest.mark.parametrize(
    "name,instance,schema,expected",
    [
        (
            "Valid Fn::Join with array",
            {"Fn::Join": ["foo", ["bar"]]},
            {"type": "string"},
            [],
        ),
        (
            "Invalid Fn::Join with wrong output type",
            {"Fn::Join": ["foo", ["bar"]]},
            {"type": "array"},
            [
                ValidationError(
                    "{'Fn::Join': ['foo', ['bar']]} is not of type 'array'",
                    path=deque([]),
                    schema_path=deque([]),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Invalid Fn::Join is NOT a array",
            {"Fn::Join": "foo"},
            {"type": "string"},
            [
                ValidationError(
                    "'foo' is not of type 'array'",
                    path=deque(["Fn::Join"]),
                    schema_path=deque(["cfnContext", "schema", "type"]),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Invalid Fn::Join using a function for delimiter",
            {"Fn::Join": [{"Ref": "MyResource"}, ["bar"]]},
            {"type": "string"},
            [
                ValidationError(
                    "{'Ref': 'MyResource'} is not of type 'string'",
                    path=deque(["Fn::Join", 0]),
                    schema_path=deque(
                        [
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            0,
                            "cfnContext",
                            "schema",
                            "type",
                        ]
                    ),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Invalid Fn::Join using an invalid function",
            {"Fn::Join": ["-", {"foo": "bar"}]},
            {"type": "string"},
            [
                ValidationError(
                    "{'foo': 'bar'} is not of type 'array'",
                    path=deque(["Fn::Join", 1]),
                    schema_path=deque(
                        [
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            1,
                            "cfnContext",
                            "schema",
                            "type",
                        ]
                    ),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Invalid Fn::Join using an invalid CFN function",
            {"Fn::Join": ["-", {"Fn::Join": ["-", "bar"]}]},
            {"type": "string"},
            [
                ValidationError(
                    "{'Fn::Join': ['-', 'bar']} is not of type 'array'",
                    path=deque(["Fn::Join", 1]),
                    schema_path=deque(
                        [
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            1,
                            "cfnContext",
                            "schema",
                            "type",
                        ]
                    ),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Valid Fn::Join with a valid function",
            {"Fn::Join": ["-", {"Fn::Split": ["-", "bar"]}]},
            {"type": "string"},
            [],
        ),
        (
            "Valid Fn::Join with Fn::GetAZs",
            {"Fn::Join": [",", {"Fn::GetAZs": ""}]},
            {"type": "string"},
            [],
        ),
        (
            "Valid Fn::Join with a valid item function",
            {"Fn::Join": ["-", [{"Fn::Sub": "bar"}]]},
            {"type": "string"},
            [],
        ),
        (
            "Valid Fn::Join with Fn::ToJsonString item",
            {
                "Fn::Join": [
                    "",
                    [
                        "config=",
                        {
                            "Fn::ToJsonString": {
                                "region": {"Ref": "AWS::Region"},
                            }
                        },
                    ],
                ]
            },
            {"type": "string"},
            [],
        ),
        (
            "Invalid Fn::Join with a non string item",
            {"Fn::Join": ["-", [{"Fn::GetAZs": ""}]]},
            {"type": "string"},
            [
                ValidationError(
                    "{'Fn::GetAZs': ''} is not of type 'string'",
                    path=deque(["Fn::Join", 1, 0]),
                    schema_path=deque(
                        [
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            1,
                            "cfnContext",
                            "schema",
                            "items",
                            "cfnContext",
                            "schema",
                            "type",
                        ]
                    ),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Invalid Fn::Join with an invalid function",
            {"Fn::Join": ["-", [{"Fn::Split": ["-", {"Ref": "MyResource"}]}]]},
            {"type": "string"},
            [
                ValidationError(
                    "{'Fn::Split': ['-', {'Ref': 'MyResource'}]} "
                    "is not of type 'string'",
                    path=deque(["Fn::Join", 1, 0]),
                    schema_path=deque(
                        [
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            1,
                            "cfnContext",
                            "schema",
                            "items",
                            "cfnContext",
                            "schema",
                            "type",
                        ]
                    ),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Fn::Join longer than maxLength with an unresolved item",
            {"Fn::Join": ["", ["abcd", {"Ref": "MyResource"}]]},
            {"type": "string", "maxLength": 3},
            [
                ValidationError(
                    "{'Fn::Join': ['', ['abcd', {'Ref': 'MyResource'}]]} "
                    "is longer than 3 when 'Fn::Join' is resolved",
                    path=deque(["Fn::Join"]),
                    schema_path=deque([]),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Fn::Join within maxLength with an unresolved item",
            {"Fn::Join": ["", ["abcd", {"Ref": "MyResource"}]]},
            {"type": "string", "maxLength": 4},
            [],
        ),
        (
            "Fn::Join delimiters count towards maxLength",
            {"Fn::Join": ["--", ["ab", {"Ref": "MyResource"}, "cd"]]},
            {"type": "string", "maxLength": 5},
            [
                ValidationError(
                    "{'Fn::Join': ['--', ['ab', {'Ref': 'MyResource'}, 'cd']]} "
                    "is longer than 5 when 'Fn::Join' is resolved",
                    path=deque(["Fn::Join"]),
                    schema_path=deque([]),
                    validator="fn_join",
                ),
            ],
        ),
        (
            "Fn::Join function item can drop its delimiter with AWS::NoValue",
            {"Fn::Join": ["------", ["a" * 252, {"Fn::If": ["C", {"Ref": "R"}, {"Ref": "AWS::NoValue"}]}]]},
            {"type": "string", "maxLength": 256},
            [],
        ),
    ],
)
def test_validate(name, instance, schema, expected, rule, validator):
    errs = list(rule.fn_join(validator, schema, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


def test_join_tojsonstring_item_in_template():
    # Fn::ToJsonString as a Fn::Join item is valid both under
    # Fn::Base64 (E1021) and as a property value (E1022)
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Transform": "AWS::LanguageExtensions",
        "Resources": {
            "LaunchTemplate": {
                "Type": "AWS::EC2::LaunchTemplate",
                "Properties": {
                    "LaunchTemplateData": {
                        "UserData": {
                            "Fn::Base64": {
                                "Fn::Join": [
                                    "",
                                    [
                                        "#!/bin/bash\n",
                                        {
                                            "Fn::ToJsonString": {
                                                "name": "example",
                                                "paths": ["/var/log", "/tmp"],
                                            }
                                        },
                                        "\n",
                                    ],
                                ]
                            }
                        }
                    }
                },
            },
            "JoinParameter": {
                "Type": "AWS::SSM::Parameter",
                "Properties": {
                    "Type": "String",
                    "Value": {
                        "Fn::Join": [
                            "",
                            [
                                "config=",
                                {
                                    "Fn::ToJsonString": {
                                        "region": {"Ref": "AWS::Region"},
                                        "launchTemplate": {"Ref": "LaunchTemplate"},
                                    }
                                },
                            ],
                        ]
                    },
                },
            },
        },
    }
    matches = lint(json.dumps(template), regions=["us-east-1"])
    assert [m.rule.id for m in matches if m.rule.id in ("E1021", "E1022")] == []


@pytest.mark.parametrize(
    "bad_join",
    [
        [],
        [""],
        None,
        123,
    ],
)
def test_join_malformed_with_sub_not_join_child_rule(bad_join, validator):
    from cfnlint.rules.functions.SubNotJoin import SubNotJoin

    join_rule = Join()
    join_rule.child_rules["I1022"] = SubNotJoin()
    errs = list(
        join_rule.fn_join(validator, {"type": "string"}, {"Fn::Join": bad_join}, {})
    )
    assert len(errs) >= 1
    assert all(e.rule is None or e.rule.id != "I1022" for e in errs)
