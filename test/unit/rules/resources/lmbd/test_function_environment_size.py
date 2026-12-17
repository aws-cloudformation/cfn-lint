"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.lmbd.FunctionEnvironmentSize import FunctionEnvironmentSize


@pytest.fixture(scope="module")
def rule():
    rule = FunctionEnvironmentSize()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {"FOO": "bar"},
            [],
        ),
        (
            {},
            [],
        ),
        (
            # 4096 bytes of key and value, but 4103 as compact JSON
            {"A" * 2048: "B" * 2048},
            [
                ValidationError(
                    "Lambda environment variables total size (4103) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            {"A" * 2048: "B" * 2049},
            [
                ValidationError(
                    "Lambda environment variables total size (4104) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            # Exactly 4096 bytes as compact JSON stays silent
            {"K" * 2044: "V" * 2045},
            [],
        ),
        (
            # One byte over the limit as compact JSON
            {"K" * 2044: "V" * 2046},
            [
                ValidationError(
                    "Lambda environment variables total size (4097) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            # 100 variables: 3500 bytes of key and value, 4101 as
            # compact JSON (the 6n + 1 structural overhead matters)
            {f"V{i:03d}": "a" * 31 for i in range(100)},
            [
                ValidationError(
                    "Lambda environment variables total size (4101) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            {f"KEY{i}": "x" * 100 for i in range(50)},
            [
                ValidationError(
                    "Lambda environment variables total size (5541) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            # Non-ASCII values count as UTF-8 bytes, not escape sequences
            {"K": "é"},
            [],
        ),
        (
            # JSON escaping (quotes) counts toward the limit
            {"K": 'a"b'},
            [],
        ),
        (
            "not-an-object",
            [],
        ),
        (
            {"KEY": 12345},
            [],
        ),
        (
            {"KEY": ["a", "b"]},
            [],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "LambdaRuntime", instance, {}))
    assert errs == expected, f"Expected {expected} got {errs}"


@pytest.mark.parametrize(
    "name,instance,template,expected",
    [
        (
            "Fn::Join under limit",
            {
                **{f"V{i}": "a" * 700 for i in range(1, 5)},
                "V5": {"Fn::Join": ["", ["a" * 700]]},
            },
            {},
            [],
        ),
        (
            "Fn::Join literal over limit",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {"Fn::Join": ["", ["a" * 1000]]},
            },
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Join multi-byte UTF-8 over limit",
            {"K": {"Fn::Join": ["", ["é" * 2100]]}},
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (4208) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Join mixing literal and unresolved Ref",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {"Fn::Join": ["", ["a" * 1000, {"Ref": "UnboundParam"}]]},
            },
            {"Parameters": {"UnboundParam": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Sub literal over limit",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {"Fn::Sub": "a" * 1000},
            },
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Sub with literal escape and unresolved param over limit",
            {
                "BIG": {
                    "Fn::Sub": ("prefix-${!Escaped}-${UnboundParam}-" + ("a" * 4080))
                },
            },
            {"Parameters": {"UnboundParam": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (4109) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Sub with mapping parameter over limit",
            {
                "BIG": {"Fn::Sub": ["${Part}", {"Part": "a" * 4100}]},
            },
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (4110) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Ref entries with empty Default still count keys and JSON overhead",
            {f"{'K' * 50}{i:03d}": {"Ref": "P"} for i in range(100)},
            {"Parameters": {"P": {"Type": "String", "Default": ""}}},
            [
                ValidationError(
                    "Lambda environment variables total size (5901) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Ref entries without Default count keys and JSON overhead",
            {f"{'K' * 50}{i:03d}": {"Ref": "P"} for i in range(100)},
            {"Parameters": {"P": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (5901) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Unresolvable Fn::GetAtt entries count keys and JSON overhead",
            {f"{'K' * 50}{i:03d}": {"Fn::GetAtt": ["Role", "Arn"]} for i in range(100)},
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (5901) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::If both branches over limit reports single error",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {"Fn::If": ["Cond", "a" * 1000, "a" * 1000]},
            },
            {
                "Parameters": {"Env": {"Type": "String"}},
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::If mutually exclusive branches stay under limit",
            {
                "V1": {"Fn::If": ["Cond", "a" * 3000, "b"]},
                "V2": {"Fn::If": ["Cond", "b", "a" * 3000]},
            },
            {
                "Parameters": {"Env": {"Type": "String"}},
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [],
        ),
        (
            "Fn::If with one oversized branch catches excess",
            {
                **{f"V{i}": "a" * 800 for i in range(1, 5)},
                "V5": {"Fn::If": ["Cond", "ok", "a" * 1000]},
            },
            {
                "Parameters": {"Env": {"Type": "String"}},
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (4241) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Ref AWS::NoValue omits entry from size calculation",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {"Fn::If": ["Cond", {"Ref": "AWS::NoValue"}, "a" * 1000]},
                "V6": {"Ref": "AWS::NoValue"},
            },
            {
                "Parameters": {"Env": {"Type": "String"}},
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If inside Fn::Join resolves branches",
            {
                **{f"V{i}": "a" * 1000 for i in range(1, 5)},
                "V5": {
                    "Fn::Join": [
                        "",
                        [{"Fn::If": ["Cond", "a" * 1000, "a" * 1000]}],
                    ]
                },
            },
            {
                "Parameters": {"Env": {"Type": "String"}},
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (5041) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Sub list mapping with escape, local map, dot attr, unbound param",
            {
                "BIG": {
                    "Fn::Sub": [
                        "${!Literal}-${Part}-${Role.Arn}-${UnboundParam}",
                        {"Part": "a" * 4085, "Num": 12},
                    ]
                },
            },
            {"Parameters": {"UnboundParam": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (4108) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If with unresolvable branches picks worst-case branch bound",
            {
                "K": {
                    "Fn::Join": [
                        "",
                        [
                            {
                                "Fn::If": [
                                    "Cond",
                                    {
                                        "Fn::Sub": [
                                            "${Part}-${UnboundParam}",
                                            {"Part": "a" * 4100},
                                        ]
                                    },
                                    {
                                        "Fn::Sub": [
                                            "${Part}-${UnboundParam}",
                                            {"Part": "b" * 4095},
                                        ]
                                    },
                                ]
                            }
                        ],
                    ]
                },
            },
            {
                "Parameters": {
                    "Env": {"Type": "String"},
                    "UnboundParam": {"Type": "String"},
                },
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (4109) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If reuses outer condition and skips unsatisfiable branch",
            {
                "Fn::If": [
                    "Cond",
                    {
                        "K": {
                            "Fn::Join": [
                                "",
                                [
                                    {
                                        "Fn::If": [
                                            "Cond",
                                            {
                                                "Fn::Sub": [
                                                    "${Part}-${UnboundParam}",
                                                    {"Part": "a" * 4100},
                                                ]
                                            },
                                            "ok",
                                        ]
                                    }
                                ],
                            ]
                        }
                    },
                    {"Ref": "AWS::NoValue"},
                ],
            },
            {
                "Parameters": {
                    "Env": {"Type": "String"},
                    "UnboundParam": {"Type": "String"},
                },
                "Conditions": {"Cond": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (4109) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If with non-string condition evaluates both branches",
            {
                "K": {
                    "Fn::Join": [
                        "",
                        [
                            {
                                "Fn::If": [
                                    123,
                                    {
                                        "Fn::Sub": [
                                            "${Part}-${UnboundParam}",
                                            {"Part": "a" * 4100},
                                        ]
                                    },
                                    {
                                        "Fn::Sub": [
                                            "${Part}-${UnboundParam}",
                                            {"Part": "b" * 4095},
                                        ]
                                    },
                                ]
                            }
                        ],
                    ]
                },
            },
            {"Parameters": {"UnboundParam": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (4104) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Fn::Join dynamic delimiter and non-scalar/malformed intrinsics",
            {
                "JOIN_DELIM_FN": {
                    "Fn::Join": [
                        {"Fn::Sub": ["${D}-${UnboundParam}", {"D": "-"}]},
                        ["a" * 2048, "b" * 2048, None],
                    ]
                },
                "JOIN_DELIM_BAD": {"Fn::Join": [123, ["x", "y"]]},
                "JOIN_BAD_SHAPE": {"Fn::Join": [","]},
                "JOIN_BAD_VALUES": {"Fn::Join": [",", "not-a-list"]},
                "SUB_BAD": {"Fn::Sub": ["only-one"]},
                "IF_BAD": {"Fn::If": ["Cond", "a"]},
                "IF_NON_STR_COND": {"Fn::If": [123, "a", "b"]},
                123: "non-string-key-ignored",
            },
            {"Parameters": {"UnboundParam": {"Type": "String"}}},
            [
                ValidationError(
                    "Lambda environment variables total size (4230) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If inside Fn::Join with one oversized branch reports E3697",
            {
                "FILLER": "a" * 4000,
                "CONFIG": {
                    "Fn::Join": [
                        "",
                        [{"Fn::If": ["IsProd", "a" * 100, "b"]}],
                    ]
                },
            },
            {
                "Parameters": {"Env": {"Type": "String", "Default": "dev"}},
                "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (4125) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Nested Fn::If inside Fn::Sub map with one oversized branch reports E3697",
            {
                "FILLER": "a" * 4000,
                "CONFIG": {
                    "Fn::Sub": [
                        "${Val}",
                        {"Val": {"Fn::If": ["IsProd", "a" * 100, "b"]}},
                    ]
                },
            },
            {
                "Parameters": {"Env": {"Type": "String", "Default": "dev"}},
                "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
            },
            [
                ValidationError(
                    "Lambda environment variables total size (4125) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "AWS::StackName uses minimum 1-char lower bound near limit",
            {
                "TABLE_NAME": {"Fn::Sub": "${AWS::StackName}-table"},
                "QUEUE_NAME": {"Fn::Sub": "${AWS::StackName}-queue"},
                "BUCKET_NAME": {"Fn::Sub": "${AWS::StackName}-bucket"},
                "FILLER": "a" * 4000,
            },
            {},
            [],
        ),
        (
            "AWS::StackName shadowed by Fn::Sub local variable resolves local value",
            {
                "V": {
                    "Fn::Sub": [
                        "${AWS::StackName}",
                        {"AWS::StackName": "a" * 4100},
                    ]
                },
            },
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (4108) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Ref AWS::StackId uses 1-char stack name bound instead of teststack",
            {
                "STACK_ID": {"Ref": "AWS::StackId"},
                "FILLER": "a" * 4000,
            },
            {},
            [
                ValidationError(
                    "Lambda environment variables total size (4117) "
                    "exceeds the 4 KB (4096 bytes) limit",
                    rule=FunctionEnvironmentSize(),
                ),
            ],
        ),
        (
            "Ref AWS::StackName directly under 4 KB with 1-char bound stays clean",
            {
                "S1": {"Ref": "AWS::StackName"},
                "S2": {"Ref": "AWS::StackName"},
                "S3": {"Ref": "AWS::StackName"},
                "FILLER": "a" * 4050,
            },
            {},
            [],
        ),
    ],
)
def test_validate_intrinsics(name, instance, template, expected, rule, validator):
    errs = list(rule.validate(validator, "LambdaRuntime", instance, {}))
    assert errs == expected, f"{name}: expected {expected} got {errs}"


def test_lint_end_to_end_intrinsics():
    a = "a" * 1000
    tmpl = f"""AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  P:
    Type: String
    Default: ""
Resources:
  Role:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement:
          - Effect: Allow
            Principal: {{Service: lambda.amazonaws.com}}
            Action: sts:AssumeRole
  FnJoin:
    Type: AWS::Lambda::Function
    Properties:
      Role: !GetAtt Role.Arn
      Code: {{ZipFile: "x"}}
      Handler: index.handler
      Runtime: python3.12
      Environment:
        Variables:
          V1: {a}
          V2: {a}
          V3: {a}
          V4: {a}
          V5: !Join ["", ["{a}"]]
  FnRefs:
    Type: AWS::Lambda::Function
    Properties:
      Role: !GetAtt Role.Arn
      Code: {{ZipFile: "x"}}
      Handler: index.handler
      Runtime: python3.12
      Environment:
        Variables:
""" + "".join(f"          {'K' * 50}{i:03d}: !Ref P\n" for i in range(100))

    matches = sorted((m.message for m in lint(tmpl) if m.rule.id == "E3697"))
    assert matches == [
        (
            "Lambda environment variables total size (5041) "
            "exceeds the 4 KB (4096 bytes) limit"
        ),
        (
            "Lambda environment variables total size (5901) "
            "exceeds the 4 KB (4096 bytes) limit"
        ),
    ]
