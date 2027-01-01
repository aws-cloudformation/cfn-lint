"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.context import Path
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.codepipeline.PipelineArtifactNames import (
    PipelineArtifactNames,
)


@pytest.fixture
def rule():
    rule = PipelineArtifactNames()
    yield rule


@pytest.fixture
def template():
    return {
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "IsUsEast2": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-2"]},
            "IsUsEast": {
                "Fn::Or": [
                    {"Condition": "IsUsEast1"},
                    {"Condition": "IsUsEast2"},
                ]
            },
        }
    }


_path = ["Resources", "TestPipeline", "Properties", "Stages"]


def _action(inputs=None, outputs=None, run_order=None):
    action = {}
    if inputs:
        action["InputArtifacts"] = [{"Name": name} for name in inputs]
    if outputs:
        action["OutputArtifacts"] = [{"Name": name} for name in outputs]
    if run_order is not None:
        action["RunOrder"] = run_order
    return action


def _if(condition, when_true, when_false):
    return {"Fn::If": [condition, when_true, when_false]}


def _stage(*actions):
    return {"Actions": list(actions)}


def _duplicate(name, *path):
    return ValidationError(
        f"{name!r} is already a defined 'OutputArtifact' Name",
        rule=PipelineArtifactNames(),
        path_override=deque([*_path, *path]),
    )


def _undefined(name, *path):
    return ValidationError(
        f"{name!r} is not previously defined as an 'OutputArtifact'",
        rule=PipelineArtifactNames(),
        path_override=deque([*_path, *path]),
    )


@pytest.mark.parametrize(
    "name,stages,expected",
    [
        ("Wrong type for stages", "foo", []),
        ("Wrong type for an artifact name", [_stage(_action(outputs=[[]]))], []),
        (
            "Inputs defined by an earlier action",
            [
                _stage(
                    _action(outputs=["Foo", "Bar"]),
                    _action(inputs=["Foo", "Bar"], run_order=2),
                )
            ],
            [],
        ),
        (
            "Input defined by an earlier stage",
            [
                _stage(_action(outputs=["Foo"], run_order=2)),
                _stage(_action(inputs=["Foo"], run_order=1)),
            ],
            [],
        ),
        (
            "Input defined by a later stage",
            [
                _stage(_action(inputs=["Foo"], run_order=2)),
                _stage(_action(outputs=["Foo"], run_order=1)),
            ],
            [_undefined("Foo", 0, "Actions", 0, "InputArtifacts", 0, "Name")],
        ),
        (
            "Input is an output of the same action",
            [_stage(_action(inputs=["Foo"], outputs=["Foo"]))],
            [_undefined("Foo", 0, "Actions", 0, "InputArtifacts", 0, "Name")],
        ),
        (
            "Output name used twice",
            [_stage(_action(outputs=["Foo", "Foo"]))],
            [_duplicate("Foo", 0, "Actions", 0, "OutputArtifacts", 1, "Name")],
        ),
        # Issue #4584: Fn::If for OutputArtifacts Name should not be a false positive.
        (
            "Names with the same Fn::If",
            [
                _stage(_action(outputs=[_if("IsUsEast1", "SourceGit", "SourceZip")])),
                _stage(_action(inputs=[_if("IsUsEast1", "SourceGit", "SourceZip")])),
            ],
            [],
        ),
        (
            "Output name used twice under conditions that exclude each other",
            [
                _stage(
                    _if("IsUsEast1", _action(outputs=["Foo"]), {"Ref": "AWS::NoValue"}),
                    _if("IsUsEast2", _action(outputs=["Foo"]), {"Ref": "AWS::NoValue"}),
                    _if(
                        "IsUsEast",
                        _action(inputs=["Foo"], run_order=2),
                        {"Ref": "AWS::NoValue"},
                    ),
                )
            ],
            [],
        ),
        (
            "Output only defined under the other condition",
            [
                _stage(
                    _if("IsUsEast1", _action(outputs=["Foo"]), {"Ref": "AWS::NoValue"}),
                    _if("IsUsEast1", _action(outputs=["Foo"]), {"Ref": "AWS::NoValue"}),
                    _if("IsUsEast2", _action(inputs=["Foo"]), {"Ref": "AWS::NoValue"}),
                )
            ],
            [
                _duplicate(
                    "Foo", 0, "Actions", 1, "Fn::If", 1, "OutputArtifacts", 0, "Name"
                ),
                _undefined(
                    "Foo", 0, "Actions", 2, "Fn::If", 1, "InputArtifacts", 0, "Name"
                ),
            ],
        ),
        # Issue #5323: RunOrder decides which action of a stage runs first
        (
            "RunOrder puts the producer first",
            [
                _stage(
                    _action(inputs=["Foo"], run_order=2),
                    _action(outputs=["Foo"], run_order=1),
                )
            ],
            [],
        ),
        (
            "RunOrder is 1 when it isn't specified",
            [
                _stage(
                    _action(inputs=["Foo"], run_order="2"),
                    _action(outputs=["Foo"]),
                )
            ],
            [],
        ),
        (
            "RunOrder puts the producer last",
            [
                _stage(
                    _action(outputs=["Foo"], run_order=2),
                    _action(inputs=["Foo"], run_order=1),
                )
            ],
            [_undefined("Foo", 0, "Actions", 1, "InputArtifacts", 0, "Name")],
        ),
        (
            "Same RunOrder with the producer listed first",
            [
                _stage(
                    _action(outputs=["Foo"], run_order=1),
                    _action(inputs=["Foo"], run_order=1),
                )
            ],
            [_undefined("Foo", 0, "Actions", 1, "InputArtifacts", 0, "Name")],
        ),
        (
            "Same RunOrder with the producer listed last",
            [
                _stage(
                    _action(inputs=["Foo"], run_order=1),
                    _action(outputs=["Foo"], run_order=1),
                )
            ],
            [_undefined("Foo", 0, "Actions", 0, "InputArtifacts", 0, "Name")],
        ),
        (
            "No RunOrder on either action",
            [_stage(_action(outputs=["Foo"]), _action(inputs=["Foo"]))],
            [_undefined("Foo", 0, "Actions", 1, "InputArtifacts", 0, "Name")],
        ),
        (
            "Unknown RunOrder falls back to the order of the actions",
            [
                _stage(
                    _action(outputs=["Foo"], run_order={"Ref": "RunOrder"}),
                    _action(inputs=["Foo"], run_order=1),
                )
            ],
            [],
        ),
        (
            "RunOrder with an Fn::If that always runs later",
            [
                _stage(
                    _action(
                        inputs=["Foo"],
                        outputs=["Bar"],
                        run_order=_if("IsUsEast1", 2, 3),
                    ),
                    _action(outputs=["Foo"], run_order=1),
                )
            ],
            [],
        ),
        (
            "RunOrder with an Fn::If that runs later under one condition",
            [
                _stage(
                    _action(inputs=["Foo"], run_order=_if("IsUsEast1", 2, 1)),
                    _action(outputs=["Foo"], run_order=1),
                )
            ],
            [_undefined("Foo", 0, "Actions", 0, "InputArtifacts", 0, "Name")],
        ),
    ],
)
def test_validate(name, stages, expected, rule, validator):
    stages_validator = validator.evolve(
        context=validator.context.evolve(path=Path(path=deque(_path)))
    )
    errs = list(rule.validate(stages_validator, "", stages, {}))

    assert errs == expected, f"Test {name!r} got {errs!r}"
    assert [err.path_override for err in errs] == [
        err.path_override for err in expected
    ]
