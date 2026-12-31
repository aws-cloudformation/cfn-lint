"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.context.context import Transforms
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.CreationPolicy import CreationPolicy


@pytest.fixture
def rule():
    return CreationPolicy()


@pytest.fixture
def template():
    return {
        "Resources": {
            "MyInstance": {
                "Type": "AWS::EC2::Instance",
            },
            "MyWaitCondition": {
                "Type": "AWS::CloudFormation::WaitCondition",
            },
            "MyAutoScalingGroup": {
                "Type": "AWS::AutoScaling::AutoScalingGroup",
            },
            "MyAppStreamFleet": {
                "Type": "AWS::AppStream::Fleet",
            },
            "MyLambdaFunction": {
                "Type": "AWS::Lambda::Function",
            },
        }
    }


@pytest.mark.parametrize(
    "name, instance, path, expected",
    [
        (
            "Correct for app stream",
            {"StartFleet": True},
            {
                "path": deque(["Resources", "MyAppStreamFleet", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Bad type for app stream",
            {
                "StartFleet": {
                    "Type": {},
                }
            },
            {
                "path": deque(["Resources", "MyAppStreamFleet", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "{'Type': {}} is not of type 'boolean'",
                    rule=CreationPolicy(),
                    path=deque(["StartFleet"]),
                    schema_path=deque(["properties", "StartFleet", "type"]),
                    validator="type",
                ),
            ],
        ),
        (
            "Valid ASG",
            {
                "AutoScalingCreationPolicy": {"MinSuccessfulInstancesPercent": 100},
                "ResourceSignal": {"Count": 1, "Timeout": "60"},
            },
            {
                "path": deque(["Resources", "MyAutoScalingGroup", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Invalid ASG",
            {
                "AutoScalingCreationPolicy": {"MinSuccessfulInstancesPercent": 100},
                "ResourceSignal": {"Count": "one", "Timeout": "60"},
            },
            {
                "path": deque(["Resources", "MyAutoScalingGroup", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "'one' is not of type 'integer'",
                    rule=CreationPolicy(),
                    path=deque(["ResourceSignal", "Count"]),
                    schema_path=deque(
                        ["properties", "ResourceSignal", "properties", "Count", "type"]
                    ),
                    validator="type",
                )
            ],
        ),
        (
            "Valid Wait Condition",
            {"ResourceSignal": {"Timeout": "PT15M", "Count": "5"}},
            {
                "path": deque(["Resources", "MyWaitCondition", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Invalid Wait Condition",
            {"ResourceSignal": {"Timeout": "PT15M", "Count": "five"}},
            {
                "path": deque(["Resources", "MyWaitCondition", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "'five' is not of type 'integer'",
                    rule=CreationPolicy(),
                    path=deque(["ResourceSignal", "Count"]),
                    schema_path=deque(
                        ["properties", "ResourceSignal", "properties", "Count", "type"]
                    ),
                    validator="type",
                )
            ],
        ),
        (
            "Valid instance",
            {"ResourceSignal": {"Timeout": "PT15M", "Count": "5"}},
            {
                "path": deque(["Resources", "MyInstance", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Valid instance without a count",
            {"ResourceSignal": {"Timeout": "PT15M"}},
            {
                "path": deque(["Resources", "MyInstance", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Valid instance with a function",
            {"ResourceSignal": {"Count": {"Ref": "AWS::NoValue"}}},
            {
                "path": deque(["Resources", "MyInstance", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Invalid Wait Condition select policy",
            {"Fn::Select": [0, [{"ResourceSignal": {"Count": 0, "Timeout": "PT1M"}}]]},
            {
                "path": deque(["Resources", "MyWaitCondition", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "{'Fn::Select': [0, [{'ResourceSignal': {'Count': 0, "
                    "'Timeout': 'PT1M'}}]]} is not of type 'object'",
                    rule=CreationPolicy(),
                    validator="type",
                )
            ],
        ),
        (
            "Invalid instance with an unknown property",
            {"ResourceSignals": {"Count": 1}},
            {
                "path": deque(["Resources", "MyInstance", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "Additional properties are not allowed ('ResourceSignals' "
                    "was unexpected. Did you mean 'ResourceSignal'?)",
                    rule=CreationPolicy(),
                    path=deque(["ResourceSignals"]),
                    schema_path=deque(["additionalProperties"]),
                    validator="additionalProperties",
                )
            ],
        ),
        (
            "Invalid instance with a bad count",
            {"ResourceSignal": {"Timeout": "PT15M", "Count": "five"}},
            {
                "path": deque(["Resources", "MyInstance", "CreationPolicy"]),
            },
            [
                ValidationError(
                    "'five' is not of type 'integer'",
                    rule=CreationPolicy(),
                    path=deque(["ResourceSignal", "Count"]),
                    schema_path=deque(
                        ["properties", "ResourceSignal", "properties", "Count", "type"]
                    ),
                    validator="type",
                )
            ],
        ),
        (
            "Wait condition ignored on wrong type",
            {"Foo": {"Bar"}},
            {
                "path": deque(["Resources", "MyLambdaFunction", "CreationPolicy"]),
            },
            [],
        ),
        (
            "Invalid but integer name ",
            {"ResourceSignal": {"Timeout": "PT15M", "Count": "five"}},
            {
                "path": deque(["Resources", 1, "CreationPolicy"]),
            },
            [],
        ),
    ],
    indirect=["path"],
)
def test_deletion_policy(name, instance, expected, rule, validator):
    rule = CreationPolicy()
    errors = list(
        rule.validate(
            validator=validator,
            dP="creationpolicy",
            instance=instance,
            schema={},
        )
    )

    assert errors == expected, f"{name}: {errors} != {expected}"


@pytest.mark.parametrize(
    "path",
    [
        {
            "path": deque(["Resources", "MyWaitCondition", "CreationPolicy"]),
        },
    ],
    indirect=["path"],
)
def test_creation_policy_allows_select_with_language_extensions(rule, validator):
    validator = validator.evolve(
        context=validator.context.evolve(
            transforms=Transforms(["AWS::LanguageExtensions"]),
        )
    )
    errors = list(
        rule.validate(
            validator=validator,
            dP="creationpolicy",
            instance={
                "Fn::Select": [
                    0,
                    [{"ResourceSignal": {"Count": 0, "Timeout": "PT1M"}}],
                ]
            },
            schema={},
        )
    )

    assert errors == []
