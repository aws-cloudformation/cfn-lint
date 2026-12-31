"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

import pytest

from cfnlint.rules.resources.codepipeline.PipelineVariableNamespaces import (
    PipelineVariableNamespaces,
)

_BASE_PATH = ["Resources", "Pipeline", "Properties", "Stages"]


@pytest.fixture(scope="module")
def rule():
    return PipelineVariableNamespaces()


@pytest.fixture
def template():
    return {
        "Conditions": {
            "UseAction": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
        },
        "Parameters": {
            "NamespaceWithDefault": {
                "Type": "String",
                "Default": "FromParameter",
            },
            "NamespaceWithoutDefault": {"Type": "String"},
        },
    }


def _action(configuration: Any = None, namespace: Any = None) -> dict[str, Any]:
    action: dict[str, Any] = {}
    if configuration is not None:
        action["Configuration"] = configuration
    if namespace is not None:
        action["Namespace"] = namespace
    return action


def _stages(*actions: Any) -> list[dict[str, Any]]:
    return [{"Actions": list(actions)}]


def _results(rule, validator, instance):
    return [
        (error.message, list(error.path_override))
        for error in rule.validate(validator, "", instance, {})
    ]


@pytest.mark.parametrize(
    "path",
    [{"path": deque(_BASE_PATH)}],
    indirect=True,
)
@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            _stages(
                _action(
                    {
                        "ParameterOverrides": {
                            "Fn::Sub": [
                                '{"LambdaS3Key": '
                                '"#{file-gw-r53-handler.LAMBDA_S3_KEY}"}',
                                {"Unused": "value"},
                            ]
                        }
                    }
                )
            ),
            [
                (
                    "'file-gw-r53-handler' is not the 'Namespace' of any action "
                    "in this pipeline (in '#{file-gw-r53-handler.LAMBDA_S3_KEY}')",
                    _BASE_PATH
                    + [
                        0,
                        "Actions",
                        0,
                        "Configuration",
                        "ParameterOverrides",
                        "Fn::Sub",
                        0,
                    ],
                )
            ],
        ),
        (
            _stages(
                _action(
                    {
                        "Value": {
                            "Fn::If": [
                                "UseAction",
                                {
                                    "Fn::If": [
                                        "UseAction",
                                        "#{nested.value}",
                                        "nothing",
                                    ]
                                },
                                "nothing",
                            ]
                        }
                    }
                )
            ),
            [
                (
                    "'nested' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{nested.value}')",
                    _BASE_PATH
                    + [
                        0,
                        "Actions",
                        0,
                        "Configuration",
                        "Value",
                        "Fn::If",
                        1,
                        "Fn::If",
                        1,
                    ],
                )
            ],
        ),
        (
            _stages(
                _action(
                    {
                        "Substitution": {
                            "Fn::Sub": [
                                "literal",
                                {"Unused": "#{sub-map.output}"},
                            ]
                        }
                    }
                )
            ),
            [],
        ),
        (
            _stages(
                _action(
                    {
                        "Plain": "#{plain.value}",
                        "Json": '{"value":"#{json.value}"}',
                    }
                )
            ),
            [
                (
                    "'plain' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{plain.value}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Plain"],
                ),
                (
                    "'json' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{json.value}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Json"],
                ),
            ],
        ),
        (
            _stages(
                _action({"Joined": {"Fn::Join": ["", ["prefix", "#{joined.value}"]]}})
            ),
            [
                (
                    "'joined' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{joined.value}')",
                    _BASE_PATH
                    + [
                        0,
                        "Actions",
                        0,
                        "Configuration",
                        "Joined",
                        "Fn::Join",
                        1,
                        1,
                    ],
                )
            ],
        ),
        (
            _stages(_action({"Joined": {"Fn::Join": ["", ["#{split", ".value}"]]}})),
            [],
        ),
        (
            _stages(
                _action(
                    {
                        "Execution": "#{codepipeline.PipelineExecutionId}",
                        "PipelineVariable": "#{variables.BranchName}",
                    }
                )
            ),
            [],
        ),
        (
            _stages(
                _action(namespace="Declared"),
                _action({"Value": "#{Declared.output}"}),
            ),
            [],
        ),
        (
            _stages(
                _action(namespace="Declared"),
                _action({"Value": "#{Declraed.output}"}),
            ),
            [
                (
                    "'Declraed' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{Declraed.output}')",
                    _BASE_PATH + [0, "Actions", 1, "Configuration", "Value"],
                )
            ],
        ),
        (
            _stages(
                _action(namespace={"Ref": "NamespaceWithoutDefault"}),
                _action({"Value": "#{Missing.output}"}),
            ),
            [],
        ),
        (
            _stages(
                _action(namespace={"Fn::ImportValue": "Namespace"}),
                _action({"Value": "#{Missing.output}"}),
            ),
            [],
        ),
        pytest.param(
            _stages(
                _action(namespace="{{resolve:ssm:/pipeline/ns}}"),
                _action({"Value": "#{Missing.output}"}),
            ),
            [],
            id="dynamic-reference-namespace-suppresses",
        ),
        (
            _stages(
                _action(namespace={"Ref": "NamespaceWithDefault"}),
                _action({"Value": "#{Missing.output}"}),
            ),
            [],
        ),
        (
            _stages(
                {
                    "Fn::If": [
                        "UseAction",
                        _action({"Value": "#{Missing.output}"}),
                        {"Ref": "AWS::NoValue"},
                    ]
                }
            ),
            [
                (
                    "'Missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{Missing.output}')",
                    _BASE_PATH
                    + [
                        0,
                        "Actions",
                        0,
                        "Fn::If",
                        1,
                        "Configuration",
                        "Value",
                    ],
                )
            ],
        ),
        (
            _stages(
                _action(namespace={"Fn::If": ["UseAction", "Alpha", "Beta"]}),
                _action({"Value": "#{Alpha.x} #{Beta.y}"}),
            ),
            [],
        ),
        (
            _stages(
                _action(
                    namespace={
                        "Fn::If": [
                            "UseAction",
                            "Conditional",
                            {"Ref": "AWS::NoValue"},
                        ]
                    }
                ),
                _action({"Value": "#{Missing.output}"}),
            ),
            [
                (
                    "'Missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{Missing.output}')",
                    _BASE_PATH + [0, "Actions", 1, "Configuration", "Value"],
                )
            ],
        ),
        pytest.param(
            _stages(
                _action(
                    {
                        "Value": {
                            "Fn::If": [
                                "UseAction",
                                {
                                    "Fn::If": [
                                        "UseAction",
                                        "nothing",
                                        "#{unreachable.value}",
                                    ]
                                },
                                "nothing",
                            ]
                        }
                    }
                )
            ),
            [],
            id="unsatisfiable-nested-if-branch-is-skipped",
        ),
        (
            _stages(
                _action(
                    namespace={
                        "Fn::If": [
                            "UseAction",
                            {"Fn::If": ["UseAction", "Alpha", "Beta"]},
                            {"Ref": "AWS::NoValue"},
                        ]
                    }
                ),
                _action({"Value": "#{Alpha.x} #{Beta.y}"}),
            ),
            [
                (
                    "'Beta' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{Beta.y}')",
                    _BASE_PATH + [0, "Actions", 1, "Configuration", "Value"],
                )
            ],
        ),
        (
            _stages(
                _action(
                    {
                        "Dynamic": "#{${Ns}.X}",
                        "NoKey": "#{name}",
                        "ExtraDot": "#{name.key.more}",
                        "BadName": "#{bad$name.key}",
                        "BadKey": "#{name.bad$key}",
                    }
                )
            ),
            [],
        ),
        ("not-a-list", []),
        (
            {"Fn::If": [{"Ref": "Env"}, _stages(_action()), _stages(_action())]},
            [],
        ),
        ([{"Actions": None}], []),
        (
            _stages(_action(["#{list.value}"])),
            [
                (
                    "'list' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{list.value}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", 0],
                )
            ],
        ),
        pytest.param(
            {
                "Fn::If": [
                    "UseAction",
                    _stages(_action({"Value": "#{missing.key}"})),
                    {"Ref": "AWS::NoValue"},
                ]
            },
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH
                    + ["Fn::If", 1, 0, "Actions", 0, "Configuration", "Value"],
                )
            ],
            id="absent-stages-branch-keeps-present-branch-finding",
        ),
        pytest.param(
            [
                {
                    "Fn::If": [
                        "UseAction",
                        {"Ref": "AWS::NoValue"},
                        {"Actions": [_action({"Value": "#{missing.key}"})]},
                    ]
                }
            ],
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH
                    + [0, "Fn::If", 2, "Actions", 0, "Configuration", "Value"],
                )
            ],
            id="absent-stage-branch-keeps-present-branch-finding",
        ),
        pytest.param(
            [
                {
                    "Actions": {
                        "Fn::If": [
                            "UseAction",
                            {"Ref": "AWS::NoValue"},
                            [_action({"Value": "#{missing.key}"})],
                        ]
                    }
                }
            ],
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH
                    + [0, "Actions", "Fn::If", 2, 0, "Configuration", "Value"],
                )
            ],
            id="absent-actions-branch-keeps-present-branch-finding",
        ),
        pytest.param(
            _stages(_action({"Value": "#{missing.key}"})) + [{"Name": "Incomplete"}],
            [],
            id="stage-without-actions-suppresses-pipeline-finding",
        ),
        pytest.param(
            _stages(_action({"Value": {"Fn::Sub": "${AWS::Region}/#{missing.key}"}})),
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Value", "Fn::Sub"],
                )
            ],
            id="scalar-sub-reports-missing-namespace",
        ),
        pytest.param(
            _stages(
                _action(
                    {
                        "Value": {
                            "Fn::Join": [
                                "-",
                                [
                                    {"Fn::Sub": "${AWS::Region}/#{hidden.key}"},
                                    "#{missing.key}",
                                ],
                            ]
                        }
                    }
                )
            ),
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH
                    + [0, "Actions", 0, "Configuration", "Value", "Fn::Join", 1, 1],
                )
            ],
            id="join-skips-nonliteral-part-and-checks-literal-part",
        ),
        pytest.param(
            _stages(
                _action(
                    {
                        "Value": {
                            "Fn::If": [
                                "UseAction",
                                {"Ref": "AWS::NoValue"},
                                "#{missing.key}",
                            ]
                        },
                        "Count": 3,
                        "Other": "#{other.key}",
                    }
                )
            ),
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.key}')",
                    _BASE_PATH
                    + [0, "Actions", 0, "Configuration", "Value", "Fn::If", 2],
                ),
                (
                    "'other' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{other.key}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Other"],
                ),
            ],
            id="absent-and-numeric-configuration-values-are-skipped",
        ),
        (
            [
                {"Actions": [_action({"Value": "#{Missing.output}"})]},
                {"Actions": {"Fn::Transform": {"Name": "Unknown"}}},
            ],
            [],
        ),
        (
            _stages(
                {
                    "Name": "Action",
                    "Fn::Transform": {"Name": "Unknown"},
                    "Configuration": {"Value": "#{Missing.output}"},
                }
            ),
            [],
        ),
        (
            [
                {
                    "Name": "Stage",
                    "Fn::Transform": {"Name": "Unknown"},
                    "Actions": [_action({"Value": "#{Missing.output}"})],
                }
            ],
            [],
        ),
        (
            _stages(
                _action(
                    {
                        "Encoded": {"Fn::Base64": "#{encoded.value}"},
                        "Selected": {"Fn::Select": [0, ["#{selected.value}"]]},
                    }
                )
            ),
            [],
        ),
        (
            [
                {"Actions": [_action({"Value": "#{Missing.output}"})]},
                {
                    "Actions": [_action({"Value": "#{Missing.output}"})],
                    "Fn::ForEach::Stages": ["Stage", [], {}],
                },
            ],
            [],
        ),
        (
            _stages(
                _action(
                    {
                        "Literal": "#{visible.value}",
                        "Fn::Base64": "#{hidden.value}",
                    }
                )
            ),
            [
                (
                    "'visible' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{visible.value}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Literal"],
                )
            ],
        ),
        (
            _stages(_action({"Value": "#{missing.one} and #{missing.two}"})),
            [
                (
                    "'missing' is not the 'Namespace' of any action in this "
                    "pipeline (in '#{missing.one}')",
                    _BASE_PATH + [0, "Actions", 0, "Configuration", "Value"],
                )
            ],
        ),
        (
            _stages(
                _action(
                    {
                        "Value": {
                            "Fn::If": [
                                "UseAction",
                                "#{conditional.value}",
                                "nothing",
                            ]
                        }
                    }
                )
            ),
            [
                (
                    "'conditional' is not the 'Namespace' of any action in "
                    "this pipeline (in '#{conditional.value}')",
                    _BASE_PATH
                    + [
                        0,
                        "Actions",
                        0,
                        "Configuration",
                        "Value",
                        "Fn::If",
                        1,
                    ],
                )
            ],
        ),
    ],
)
def test_validate(instance, expected, rule, validator):
    assert _results(rule, validator, instance) == expected


@pytest.mark.parametrize(
    "path",
    [{"path": deque(_BASE_PATH)}],
    indirect=True,
)
@pytest.mark.parametrize(
    "malformed_function",
    [
        pytest.param({"Fn::Sub": []}, id="empty-sub-arguments"),
        pytest.param({"Fn::Join": ["#{delimiter.key}"]}, id="join-without-parts"),
        pytest.param({"Fn::Join": ["", "#{nonlist.key}"]}, id="nonlist-join-parts"),
    ],
)
def test_malformed_function_keeps_sibling_finding(malformed_function, rule, validator):
    instance = _stages(
        _action({"Malformed": malformed_function, "Literal": "#{visible.key}"})
    )
    assert _results(rule, validator, instance) == [
        (
            "'visible' is not the 'Namespace' of any action in this pipeline "
            "(in '#{visible.key}')",
            _BASE_PATH + [0, "Actions", 0, "Configuration", "Literal"],
        )
    ]


@pytest.mark.parametrize(
    "path",
    [{"path": deque(_BASE_PATH)}],
    indirect=True,
)
@pytest.mark.parametrize(
    "instance,expected_namespaces",
    [
        pytest.param(
            _stages(_action({"Value": "#{team@prod.key_1}"})),
            ["team@prod"],
            id="allowed-boundary-characters",
        ),
        pytest.param(
            _stages(_action({"Value": "#{one.two.three}"})),
            [],
            id="extra-dot-is-not-a-reference",
        ),
        pytest.param(
            _stages(_action({"Value": "#{empty.}"})),
            [],
            id="empty-key-is-not-a-reference",
        ),
        pytest.param(
            _stages(_action({"Value": "#{same.one} #{same.two}"})),
            ["same"],
            id="one-finding-per-namespace-per-string",
        ),
        pytest.param(
            _stages(_action({"Value": "#{first.x} #{second.y}"})),
            ["first", "second"],
            id="two-distinct-namespaces",
        ),
        pytest.param(
            _stages(_action({"Value": "#{CodePipeline.ExecutionId}"})),
            ["CodePipeline"],
            id="reserved-namespace-is-case-sensitive",
        ),
        pytest.param(
            _stages(_action({"Nested": [{"Value": "#{deep.key}"}]})),
            ["deep"],
            id="deep-configuration-walk",
        ),
        pytest.param(
            {"Fn::Transform": {"Name": "UnknownStages"}},
            [],
            id="unknown-stages-suppresses",
        ),
        pytest.param(
            _stages(
                _action(namespace=0),
                _action({"Value": "#{missing.key}"}),
            ),
            [],
            id="non-string-namespace-suppresses",
        ),
        pytest.param(
            {
                "Fn::If": [
                    "UseAction",
                    _stages(_action({"Value": "#{stage.key}"})),
                    _stages(_action(namespace="stage")),
                ]
            },
            [],
            id="conditional-stages-use-conservative-union",
        ),
    ],
)
def test_reference_and_suppression_cases(
    instance, expected_namespaces, rule, validator
):
    results = _results(rule, validator, instance)
    namespaces = [message.split("'", 2)[1] for message, _ in results]
    assert namespaces == expected_namespaces
