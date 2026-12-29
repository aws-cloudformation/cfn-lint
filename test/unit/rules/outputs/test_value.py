"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.context import Path
from cfnlint.helpers import load_resource
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.functions.Cidr import Cidr
from cfnlint.rules.functions.FindInMap import FindInMap
from cfnlint.rules.functions.ImportValue import ImportValue
from cfnlint.rules.functions.Join import Join
from cfnlint.rules.functions.RawPseudoParameter import RawPseudoParameter
from cfnlint.rules.functions.Ref import Ref
from cfnlint.rules.functions.RefResolved import RefResolved
from cfnlint.rules.outputs.ImportValue import ImportValue as OutputsImportValue
from cfnlint.rules.outputs.Value import Value  # pylint: disable=E0401

# The expected message for the bad-CIDR case is built from the schema so it
# cannot drift from the pattern in cidr.json again.
_CIDR_PATTERN = load_resource("cfnlint.data.schemas.other.functions", "cidr.json")[
    "cfnContext"
]["schema"]["prefixItems"][0]["cfnContext"]["schema"]["pattern"]


@pytest.fixture
def template(request):
    if hasattr(request, "param"):
        return request.param
    return {
        "Parameters": {
            "additionalVpcCidr": {
                "Type": "String",
                "Default": "",
            },
            "badAdditionalVpcCidr": {
                "Type": "String",
                "Default": "1",
            },
        },
        "Conditions": {
            "isAdditionalVpc": {
                "Fn::Not": [
                    {
                        "Fn::Equals": [
                            {"Ref": "additionalVpcCidr"},
                            "",
                        ]
                    }
                ]
            },
            "isBadAdditionalVpc": {
                "Fn::Not": [
                    {
                        "Fn::Equals": [
                            {"Ref": "badAdditionalVpcCidr"},
                            "",
                        ]
                    }
                ]
            },
        },
    }


@pytest.fixture
def path():
    return Path(
        path=deque(["Outputs", "Test"]),
        value_path=deque(),
        cfn_path=deque(["Outputs", "*"]),
    )


@pytest.fixture
def validator(cfn, context):
    ref = Ref()
    ref.child_rules["W1030"] = RefResolved()

    importvalue = ImportValue()
    importvalue.child_rules["W6001"] = OutputsImportValue()

    yield CfnTemplateValidator(schema={}).extend(
        validators={
            "fn_join": Join().fn_join,
            "ref": ref.ref,
            "fn_cidr": Cidr().fn_cidr,
            "fn_findinmap": FindInMap().fn_findinmap,
            "rawPseudoParameter": RawPseudoParameter().rawPseudoParameter,
            "fn_importvalue": importvalue.fn_importvalue,
        }
    )(
        schema={},
        cfn=cfn,
        context=context,
    )


@pytest.mark.parametrize(
    "input,expected",
    [
        (
            {
                "Value": "foo",
            },
            [],
        ),
        (
            {
                "Value": 1.0,
            },
            [],
        ),
        (
            {
                "Value": 1,
            },
            [],
        ),
        (
            {"Value": True},
            [],
        ),
        (
            {"Value": [{}]},
            [
                ValidationError(
                    "[{}] is not of type 'string'",
                    validator="type",
                    schema_path=deque(["type"]),
                    path=deque(["Value"]),
                    rule=Value(),
                )
            ],
        ),
        (
            {"Value": {"foo": "bar"}},
            [
                ValidationError(
                    "{'foo': 'bar'} is not of type 'string'",
                    validator="type",
                    schema_path=deque(["type"]),
                    path=deque(["Value"]),
                    rule=Value(),
                )
            ],
        ),
        (
            {
                "Value": {"Fn::ImportValue": "test-stack-value"},
            },
            [
                ValidationError(
                    "The output value {'Fn::ImportValue': 'test-stack-value'} "
                    "is an import from another output",
                    validator="fn_importvalue",
                    schema_path=deque(["fn_importvalue"]),
                    path=deque(["Value", "Fn::ImportValue"]),
                    rule=OutputsImportValue(),
                )
            ],
        ),
        (
            {
                "Condition": "isAdditionalVpc",
                "Value": {
                    "Fn::Join": [
                        ",",
                        {"Fn::Cidr": [{"Ref": "additionalVpcCidr"}, 3, 8]},
                    ]
                },
            },
            [],
        ),
        (
            {
                "Condition": "isBadAdditionalVpc",
                "Value": {
                    "Fn::Join": [
                        ",",
                        {"Fn::Cidr": [{"Ref": "badAdditionalVpcCidr"}, 3, 8]},
                    ]
                },
            },
            [
                ValidationError(
                    # The message embeds repr(pattern), so build it the
                    # same way instead of pasting the pattern.
                    "{'Ref': 'badAdditionalVpcCidr'} does not match "
                    + repr(_CIDR_PATTERN)
                    + " when 'Ref' is resolved",
                    validator="ref",
                    schema_path=deque(
                        [
                            "fn_join",
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            1,
                            "cfnContext",
                            "schema",
                            "fn_cidr",
                            "cfnContext",
                            "schema",
                            "prefixItems",
                            0,
                            "cfnContext",
                            "schema",
                            "ref",
                            "pattern",
                        ]
                    ),
                    path=deque(["Value", "Fn::Join", 1, "Fn::Cidr", 0, "Ref"]),
                    rule=RefResolved(),
                )
            ],
        ),
    ],
)
def test_output_value(input, expected, validator):
    rule = Value()
    results = list(rule.validate(validator, {}, input, {}))
    assert results == expected, f"Expected {expected} results, got {results}"


@pytest.mark.parametrize(
    "template",
    [
        {
            "Conditions": {
                "IsStageA": {"Fn::Equals": ["beta", "beta"]},
                "IsStageB": {"Fn::Equals": ["beta", "beta"]},
                "AAndNotB": {
                    "Fn::And": [
                        {"Condition": "IsStageA"},
                        {"Fn::Not": [{"Condition": "IsStageB"}]},
                    ]
                },
            },
        }
    ],
    indirect=True,
)
def test_output_value_with_unsatisfiable_condition(validator):
    # Regression tests for
    # https://github.com/aws-cloudformation/cfn-lint/issues/4785 and
    # https://github.com/aws-cloudformation/cfn-lint/issues/5074
    # An output whose own condition can never be true (here `X and not X`
    # over two identical conditions) must not raise Unsatisfiable
    # (previously surfaced as an E6001 exception).  It is not validated
    # either: CloudFormation ignores entities associated with a false
    # condition.
    rule = Value()
    instance = {
        "Condition": "AAndNotB",
        "Value": {"foo": "bar"},
    }
    results = list(rule.validate(validator, {}, instance, {}))
    messages = [e.message for e in results]
    assert messages == [], f"dead output was validated: {messages!r}"
    assert not any("raised while validating" in message for message in messages), (
        f"crash surfaced: {messages!r}"
    )


@pytest.mark.parametrize(
    "template",
    [
        {
            "Mappings": {
                "DelayByMode": {"extended": {"Seconds": 600}},
                "DelayByRegion": {"us-east-1": {"extended": 600}},
            },
            "Conditions": {"NeverTrue": {"Fn::Equals": ["a", "b"]}},
        }
    ],
    indirect=True,
)
@pytest.mark.parametrize(
    "value,expected,rule_id",
    [
        (
            {"Fn::FindInMap": ["DelayByMode", "standard", "Seconds"]},
            [
                (
                    "'standard' is not one of ['extended'] for mapping 'DelayByMode'",
                    ["Value", "Fn::FindInMap", 1],
                )
            ],
            "E6101",
        ),
        (
            {
                "Fn::Join": [
                    "",
                    [{"Fn::FindInMap": ["DelayByMode", "standard", "Seconds"]}],
                ]
            },
            [
                (
                    "'standard' is not one of ['extended'] for mapping 'DelayByMode'",
                    ["Value", "Fn::Join", 1, 0, "Fn::FindInMap", 1],
                )
            ],
            "E6101",
        ),
        (
            {"Fn::FindInMap": ["DelayByRegion", {"Ref": "AWS::Region"}, "standard"]},
            [],
            "E6101",
        ),
        (
            {"Fn::FindInMap": ["DelayByRegion", "AWS::Region", "extended"]},
            [
                (
                    "'AWS::Region' is a pseudo-parameter and should probably be "
                    "used as 'Ref: AWS::Region' instead of a plain string",
                    ["Value", "Fn::FindInMap", 1],
                )
            ],
            "W1054",
        ),
    ],
    ids=[
        "string keys",
        "string keys inside Fn::Join",
        "a Region key",
        "a key written as the name of a pseudo parameter",
    ],
)
def test_output_value_lookups_with_unsatisfiable_condition(
    value, expected, rule_id, validator
):
    # CloudFormation resolves a Fn::FindInMap whose map name and keys are
    # strings in an output whose condition can never be true, also inside
    # another function, and not one whose top level key is a pseudo
    # parameter.  A finding that has a rule keeps it, as in a value that
    # is validated.
    rule = Value()
    instance = {"Condition": "NeverTrue", "Value": value}
    errs = list(rule.validate(validator, {}, instance, {}))

    assert [(err.message, list(err.path)) for err in errs] == expected
    assert all(err.rule.id == rule_id for err in errs)
