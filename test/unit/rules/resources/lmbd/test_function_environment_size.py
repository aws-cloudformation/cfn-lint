"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.api import ManualArgs, lint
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


def _lambda_template(
    env_vars: dict,
    *,
    parameters: dict | None = None,
    conditions: dict | None = None,
    mappings: dict | None = None,
) -> str:
    import json

    tmpl: dict = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Resources": {
            "Role": {
                "Type": "AWS::IAM::Role",
                "Properties": {
                    "AssumeRolePolicyDocument": {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Effect": "Allow",
                                "Principal": {"Service": "lambda.amazonaws.com"},
                                "Action": "sts:AssumeRole",
                            }
                        ],
                    }
                },
            },
            "Fn": {
                "Type": "AWS::Lambda::Function",
                "Properties": {
                    "Role": {"Fn::GetAtt": ["Role", "Arn"]},
                    "Code": {"ZipFile": "x"},
                    "Handler": "index.handler",
                    "Runtime": "python3.12",
                    "Environment": {"Variables": env_vars},
                },
            },
        },
    }
    if parameters:
        tmpl["Parameters"] = parameters
    if conditions:
        tmpl["Conditions"] = conditions
    if mappings:
        tmpl["Mappings"] = mappings
    return json.dumps(tmpl)


def _e3697_messages(template_str: str, regions: list[str] | None = None) -> list[str]:
    cfg = ManualArgs(regions=regions) if regions else None
    return [m.message for m in lint(template_str, config=cfg) if m.rule.id == "E3697"]


def test_numeric_and_boolean_values_counted():
    env_vars = {f"VARIABLE_NUMBER_{i:04d}": 12345678 for i in range(1, 151)}
    assert _e3697_messages(_lambda_template(env_vars)) == [
        "Lambda environment variables total size (5101) "
        "exceeds the 4 KB (4096 bytes) limit"
    ]

    # Boolean values serialize as lowercase "true"/"false" (4/5 chars),
    # not Python's "True"/"False".
    bool_vars = {"FILLER": "a" * 4070, "FLAG_F": False, "FLAG_T": True}
    # {"FILLER":"a*4070","FLAG_F":"false","FLAG_T":"true"} -> 4116 bytes
    assert _e3697_messages(_lambda_template(bool_vars)) == [
        "Lambda environment variables total size (4116) "
        "exceeds the 4 KB (4096 bytes) limit"
    ]


@pytest.mark.parametrize(
    "regions,expected",
    [
        (["us-east-1"], []),
        (
            ["eu-west-1"],
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
        (
            ["us-east-1", "eu-west-1"],
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
    ],
)
def test_find_in_map_scoped_to_configured_regions(regions, expected):
    tmpl = _lambda_template(
        {"X": {"Fn::FindInMap": ["M", {"Ref": "AWS::Region"}, "v"]}},
        mappings={
            "M": {
                "us-east-1": {"v": "s"},
                "eu-west-1": {"v": "x" * 4200},
            }
        },
    )
    assert _e3697_messages(tmpl, regions=regions) == expected


def test_region_condition_prunes_unsatisfiable_branch():
    tmpl = _lambda_template(
        {
            "X": {
                "Fn::If": [
                    "IsUsEast1",
                    {"Fn::FindInMap": ["M", {"Ref": "AWS::Region"}, "v"]},
                    "s",
                ]
            }
        },
        conditions={"IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}},
        mappings={
            "M": {
                "us-east-1": {"v": "s"},
                "eu-west-1": {"v": "x" * 4200},
            }
        },
    )
    assert _e3697_messages(tmpl, regions=["us-east-1"]) == []
    assert _e3697_messages(tmpl, regions=["eu-west-1"]) == []


@pytest.mark.parametrize(
    "param_def,env_vars,expected",
    [
        (
            {"Type": "String", "Default": "x" * 4200},
            {"X": {"Ref": "Cfg"}},
            [],
        ),
        (
            {"Type": "String", "Default": "x" * 4200},
            {"X": {"Fn::Sub": "${Cfg}"}},
            [],
        ),
        (
            {
                "Type": "String",
                "Default": "x" * 4200,
                "AllowedValues": ["ok", "x" * 4200],
            },
            {"X": {"Ref": "Cfg"}},
            [],
        ),
        (
            {"Type": "String", "AllowedValues": ["x" * 4200, "y" * 4300]},
            {"X": {"Ref": "Cfg"}},
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
    ],
)
def test_parameter_defaults_and_allowed_values(param_def, env_vars, expected):
    tmpl = _lambda_template(env_vars, parameters={"Cfg": param_def})
    assert _e3697_messages(tmpl) == expected


def test_many_conditions_fast_path_and_capped_determinism():
    parameters = {f"P{i}": {"Type": "String"} for i in range(12)}
    conditions = {f"C{i}": {"Fn::Equals": [{"Ref": f"P{i}"}, "yes"]} for i in range(12)}

    # All branches well under 4096: fast path skips enumeration completely.
    small_vars = {
        f"V{i}": {
            "Fn::Join": [
                "",
                [{"Fn::If": [f"C{i}", {"Fn::Sub": "${AWS::Region}-x"}, "y"]}],
            ]
        }
        for i in range(12)
    }
    assert (
        _e3697_messages(
            _lambda_template(small_vars, parameters=parameters, conditions=conditions)
        )
        == []
    )

    # All 12 values are nested Fn::Ifs with the oversized False branch on C11.
    # C10/C11 sort before C2, so plain True-first DFS capped at 128 keeps C11
    # pinned True and misses the excess; the worst-case pre-check catches it.
    big_vars = {
        f"V{i}": {"Fn::Join": ["", [{"Fn::If": [f"C{i}", "a", "b"]}]]}
        for i in range(11)
    }
    big_vars["BIG"] = {"Fn::Join": ["", [{"Fn::If": ["C11", "s", "x" * 4200]}]]}
    # 1 + 10*(len('"V0":"a",')) + 1*(len('"V10":"a",')) + len('"BIG":"x*4200"}')
    # = 1 + 90 + 10 + 4209 = 4310 bytes.
    assert _e3697_messages(
        _lambda_template(big_vars, parameters=parameters, conditions=conditions)
    ) == [
        "Lambda environment variables total size (4310) "
        "exceeds the 4 KB (4096 bytes) limit"
    ]

    # 11 independent nested Fn::Ifs that are 400 B only when False.
    multi_false_vars = {
        f"V{i}": {"Fn::Join": ["", [{"Fn::If": [f"C{i}", "", "x" * 400]}]]}
        for i in range(11)
    }
    # 1 + 11 * (len('"V0":') + len('"x"*400') + 1) -> 10 single-digit + 1 two-digit
    # keys = 1 + 10*(4+1+402+1) + 1*(5+1+402+1) = 4490 bytes.
    assert _e3697_messages(
        _lambda_template(multi_false_vars, parameters=parameters, conditions=conditions)
    ) == [
        "Lambda environment variables total size (4490) "
        "exceeds the 4 KB (4096 bytes) limit"
    ]


@pytest.mark.parametrize(
    "name,instance,template,expected_substr",
    [
        (
            "128-cap truncation emits may-exceed when worst-case is skipped",
            {
                **{
                    f"V{i}": {"Fn::Join": ["", [{"Fn::If": [f"C{i}", "a", "b"]}]]}
                    for i in range(11)
                },
                "BIG": {"Fn::Join": ["", [{"Fn::If": ["C11", "s", "x" * 4200]}]]},
            },
            {
                "Parameters": {f"P{i}": {"Type": "String"} for i in range(12)},
                "Conditions": {
                    f"C{i}": {"Fn::Equals": [{"Ref": f"P{i}"}, "yes"]}
                    for i in range(12)
                },
            },
            "may exceed the 4 KB (4096 bytes) limit",
        ),
    ],
)
def test_capped_enumeration_emits_may_exceed_when_estimate_over_limit(
    name, instance, template, expected_substr, rule, validator, monkeypatch
):
    monkeypatch.setattr(
        rule,
        "_build_worst_case_conditions",
        lambda _validator, _instance, _all_names: None,
    )
    errs = list(rule.validate(validator, "LambdaRuntime", instance, {}))
    assert len(errs) == 1, f"{name}: got {errs}"
    assert expected_substr in errs[0].message
    assert "condition enumeration cap reached" in errs[0].message


@pytest.mark.parametrize(
    "env_vars,parameters,expected",
    [
        (
            {"X": {"Fn::Base64": "a" * 3100}},
            None,
            [
                "Lambda environment variables total size (4144) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
        (
            {"X": {"Fn::Base64": "a" * 100}},
            None,
            [],
        ),
        (
            {"X": {"Fn::Base64": {"Fn::Sub": "${AWS::Region}-${P}"}}},
            {"P": {"Type": "String", "Default": "a" * 3100}},
            [],
        ),
    ],
)
def test_base64_encoded_length_counted(env_vars, parameters, expected):
    assert (
        _e3697_messages(_lambda_template(env_vars, parameters=parameters)) == expected
    )


@pytest.mark.parametrize(
    "env_vars,parameters,mappings,expected",
    [
        (
            {"X": {"Fn::FindInMap": ["M", {"Ref": "Env"}, "v"]}},
            {"Env": {"Type": "String", "Default": "prod"}},
            {"M": {"dev": {"v": "s"}, "prod": {"v": "x" * 4200}}},
            [],
        ),
        (
            {"X": {"Fn::FindInMap": ["M", {"Ref": "Env"}, "v"]}},
            {"Env": {"Type": "String", "Default": "prod"}},
            {"M": {"dev": {"v": "x" * 4200}, "prod": {"v": "y" * 4300}}},
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
        (
            {"X": {"Fn::Select": [0, {"Fn::Split": [",", {"Ref": "Cfg"}]}]}},
            {"Cfg": {"Type": "String", "Default": f"{'x' * 4200},b"}},
            None,
            [],
        ),
        (
            {"X": {"Fn::Select": [0, {"Ref": "ListParam"}]}},
            {"ListParam": {"Type": "CommaDelimitedList", "Default": f"{'x' * 4200},b"}},
            None,
            [],
        ),
        (
            {"X": {"Fn::Select": [0, {"Ref": "ListParam"}]}},
            {
                "ListParam": {
                    "Type": "CommaDelimitedList",
                    "AllowedValues": [f"{'x' * 4200},a", f"{'y' * 4300},b"],
                }
            },
            None,
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
        (
            {"X": {"Fn::Select": [0, {"Fn::Split": [",", f"{'x' * 4200},b"]}]}},
            None,
            None,
            [
                "Lambda environment variables total size (4208) "
                "exceeds the 4 KB (4096 bytes) limit"
            ],
        ),
    ],
)
def test_parameter_defaults_ignored_in_nested_intrinsics(
    env_vars, parameters, mappings, expected
):
    tmpl = _lambda_template(env_vars, parameters=parameters, mappings=mappings)
    assert _e3697_messages(tmpl) == expected
