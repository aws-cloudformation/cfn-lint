"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.context import create_context_for_template
from cfnlint.context.context import Transforms
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.functions.Ref import Ref
from cfnlint.template import Template


@pytest.fixture(scope="module")
def rule():
    rule = Ref()
    yield rule


@pytest.fixture(scope="module")
def cfn():
    return Template(
        "",
        {
            "Resources": {
                "MyVolume": {"Type": "AWS::EC2::Volume"},
                "MyInstance": {"Type": "AWS::EC2::Instance"},
            },
            "Parameters": {
                "MyParameter": {
                    "Type": "String",
                },
                "MyArrayParameter": {
                    "Type": "CommaDelimitedList",
                },
            },
        },
        regions=["us-east-1"],
    )


@pytest.fixture(scope="module")
def context(cfn):
    return create_context_for_template(cfn)


@pytest.mark.parametrize(
    "name,instance,schema,context_evolve,expected",
    [
        (
            "Valid ref",
            {"Ref": "MyVolume"},
            {"type": "string"},
            {},
            [],
        ),
        (
            "Valid array ref",
            {"Ref": "MyArrayParameter"},
            {"type": "array"},
            {},
            [],
        ),
        (
            "Invalid Ref with bad type",
            {"Ref": ["foo"]},
            {"type": "string"},
            {},
            [
                ValidationError(
                    "['foo'] is not one of ['MyParameter', 'MyArrayParameter', "
                    "'MyVolume', 'MyInstance', 'AWS::AccountId', "
                    "'AWS::NoValue', 'AWS::NotificationARNs', "
                    "'AWS::Partition', 'AWS::Region', "
                    "'AWS::StackId', 'AWS::StackName', 'AWS::URLSuffix']",
                    path=deque(["Ref"]),
                    schema_path=deque(
                        ["else", "cfnContext", "schema", "dynamicValidation", "enum"]
                    ),
                    validator="ref",
                ),
                ValidationError(
                    "['foo'] is not of type 'string'",
                    path=deque(["Ref"]),
                    validator="ref",
                    schema_path=deque(["else", "cfnContext", "schema", "type"]),
                ),
            ],
        ),
        (
            "Invalid Ref with a type that doesn't match array schema",
            {"Ref": "MyParameter"},
            {"type": "array"},
            {},
            [ValidationError("{'Ref': 'MyParameter'} is not of type 'array'")],
        ),
        (
            "Invalid Ref with a type that doesn't match singular schema",
            {"Ref": "Foo"},
            {"type": "string"},
            {},
            [
                ValidationError(
                    "'Foo' is not one of ['MyParameter', 'MyArrayParameter', "
                    "'MyVolume', 'MyInstance', 'AWS::AccountId', "
                    "'AWS::NoValue', 'AWS::NotificationARNs', "
                    "'AWS::Partition', 'AWS::Region', "
                    "'AWS::StackId', 'AWS::StackName', 'AWS::URLSuffix']",
                    path=deque(["Ref"]),
                    schema_path=deque(
                        ["else", "cfnContext", "schema", "dynamicValidation", "enum"]
                    ),
                    validator="ref",
                ),
            ],
        ),
        (
            "Valid ref",
            {"Ref": {"Ref": "MyParameter"}},
            {"type": "string"},
            {"transforms": Transforms(["AWS::LanguageExtensions"])},
            [],
        ),
        (
            "Invalid second ref with array return",
            {"Ref": {"Ref": "MyArrayParameter"}},
            {"type": "array"},
            {"transforms": Transforms(["AWS::LanguageExtensions"])},
            [
                ValidationError(
                    "{'Ref': 'MyArrayParameter'} is not of type 'string'",
                    path=deque(["Ref"]),
                    validator="ref",
                    schema_path=deque(["then", "cfnContext", "schema", "ref"]),
                ),
            ],
        ),
        (
            "Pseudo parameter (string) is not an object",
            {"Ref": "AWS::Region"},
            {"type": "object"},
            {},
            [
                ValidationError(
                    "{'Ref': 'AWS::Region'} is not of type 'object'",
                ),
            ],
        ),
        (
            "Pseudo parameter (list) does not satisfy a scalar schema",
            {"Ref": "AWS::NotificationARNs"},
            {"type": "string"},
            {},
            [
                ValidationError(
                    "{'Ref': 'AWS::NotificationARNs'} is not of type 'string'",
                ),
            ],
        ),
        (
            "Pseudo parameter (string) satisfies a string schema",
            {"Ref": "AWS::Region"},
            {"type": "string"},
            {},
            [],
        ),
        (
            "Pseudo parameter (list) satisfies an array schema",
            {"Ref": "AWS::NotificationARNs"},
            {"type": "array"},
            {},
            [],
        ),
        (
            "Pseudo parameter with no schema type is not validated",
            {"Ref": "AWS::Region"},
            {},
            {},
            [],
        ),
        (
            "Pseudo parameter (string) satisfies a string/array schema",
            {"Ref": "AWS::Region"},
            {"type": ["string", "array"]},
            {},
            [],
        ),
        (
            "Resource ref (string) is not an object",
            {"Ref": "MyVolume"},
            {"type": "object"},
            {},
            [
                ValidationError(
                    "{'Ref': 'MyVolume'} is not of type 'object'",
                ),
            ],
        ),
        (
            "Resource ref (string) does not satisfy an array schema",
            {"Ref": "MyVolume"},
            {"type": "array"},
            {},
            [
                ValidationError(
                    "{'Ref': 'MyVolume'} is not of type 'array'",
                ),
            ],
        ),
        (
            "Resource ref (string) satisfies a string schema",
            {"Ref": "MyInstance"},
            {"type": "string"},
            {},
            [],
        ),
    ],
)
def test_validate(name, instance, schema, context_evolve, expected, rule, context, cfn):
    context = context.evolve(**context_evolve)
    validator = CfnTemplateValidator({}).extend(
        validators={
            "ref": Ref().ref,
        }
    )(context=context, cfn=cfn)
    errs = list(rule.ref(validator, schema, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            # A Ref to a name that does not exist is wrong no matter
            # which composite branch is taken, so it is reported even
            # in unresolvable mode (issue #5108: Refs inside SAM
            # policy expansions were silently dropped). The unknown
            # result still stands for the resolved value, so composite
            # keywords do not treat the argument error as a branch
            # failure.
            "Unknown ref is reported in unresolvable mode",
            {"Ref": "Foo"},
            [
                ValidationError(
                    "'Foo' is not one of ['MyParameter', 'MyArrayParameter', "
                    "'MyVolume', 'MyInstance', 'AWS::AccountId', "
                    "'AWS::NoValue', 'AWS::NotificationARNs', "
                    "'AWS::Partition', 'AWS::Region', "
                    "'AWS::StackId', 'AWS::StackName', 'AWS::URLSuffix']",
                    path=deque(["Ref"]),
                    schema_path=deque(
                        ["else", "cfnContext", "schema", "dynamicValidation", "enum"]
                    ),
                    validator="ref",
                    function_argument_error=True,
                ),
                ValidationError(
                    "Cannot resolve Ref in composite validation",
                    unknown=True,
                ),
            ],
        ),
        (
            # A Ref to a name that does exist cannot be checked
            # further without resolving it, so it stays unknown.
            "Known ref stays unknown in unresolvable mode",
            {"Ref": "MyVolume"},
            [
                ValidationError(
                    "Cannot resolve Ref in composite validation",
                    unknown=True,
                ),
            ],
        ),
    ],
)
def test_validate_unresolvable_function_mode(
    name, instance, expected, rule, context, cfn
):
    context = context.evolve(unresolvable_function_mode=True)
    validator = CfnTemplateValidator({}).extend(
        validators={
            "ref": Ref().ref,
        }
    )(context=context, cfn=cfn)
    errs = list(rule.ref(validator, {"type": "string"}, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"
    assert [err.unknown for err in errs] == [err.unknown for err in expected]
    assert [err.function_argument_error for err in errs] == [
        err.function_argument_error for err in expected
    ]
