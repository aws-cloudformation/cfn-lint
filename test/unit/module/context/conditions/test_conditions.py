"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import itertools
import json
from dataclasses import replace
from unittest.mock import patch

import pytest
from sympy import Not, Symbol
from sympy.logic.inference import satisfiable

from cfnlint.api import ManualArgs, lint
from cfnlint.context import create_context_for_template
from cfnlint.context.conditions import _conditions
from cfnlint.context.conditions._conditions import Conditions
from cfnlint.context.conditions.exceptions import Unsatisfiable
from cfnlint.template import Template


def template():
    return {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {
            "Environment": {
                "Type": "String",
                "Default": "dev",
                "AllowedValues": ["dev", "prod"],
            },
            "Name": {
                "Type": "String",
                "Default": "bi",
                "AllowedValues": ["bi", "ai"],
            },
            "AmiId": {
                "Type": "String",
                "Default": "",
            },
        },
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "IsNotUsEast1": {"Fn::Not": [{"Condition": "IsUsEast1"}]},
            "IsUsWest2": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-2"]},
            "IsProd": {"Fn::Equals": [{"Ref": "Environment"}, "prod"]},
            "IsDev": {"Fn::Equals": [{"Ref": "Environment"}, "dev"]},
            "IsAmiProvided": {"Fn::Not": [{"Fn::Equals": [{"Ref": "AmiId"}, ""]}]},
            "IsAi": {"Fn::Equals": [{"Ref": "Name"}, "ai"]},
            "IsBi": {"Fn::Equals": [{"Ref": "Name"}, "bi"]},
            "IsUsEast1OrUsWest2": {
                "Fn::Or": [
                    {"Condition": "IsUsEast1"},
                    {"Condition": "IsUsWest2"},
                ]
            },
            "IsUsEast1AndProd": {
                "Fn::And": [
                    {"Condition": "IsUsEast1"},
                    {"Condition": "IsProd"},
                ]
            },
            "IsStaticTrue": {"Fn::Equals": [1, "1"]},
            "IsStaticFalse": {"Fn::Equals": [1, "2"]},
            "TwoObjects": {
                "Fn::Equals": [
                    {"Ref": "Environment"},
                    {"Ref": "AWS::Region"},
                ]
            },
            "TwoObjectsSameHash": {
                "Fn::Equals": [
                    {"Ref": "AWS::Region"},
                    {"Ref": "Environment"},
                ]
            },
            "BadAwsFn": {"Ref": "Foo"},
            "BadFn": {"Key": "Foo"},
            "BadNotList": {"Fn::And": "Foo"},
            "UseBadFn": {"Condition": "BadFn"},
            "UseBadCondition": {"Condition": []},
            "EqualsTooLong": {"Fn::Equals": ["a", "b", "c"]},
            "EqualsWrongTypes": {"Fn::Equals": ["a", []]},
            "NotWithTwoItems": {
                "Fn::Not": [
                    {"Condition": "IsAi"},
                    {"Condition": "IsBi"},
                ]
            },
        },
    }


def test_conditions():
    cfn = Template(None, template(), regions=["us-east-1"])
    context = create_context_for_template(cfn)

    assert len(context.conditions.conditions) == 22
    assert context.conditions.conditions["IsStaticTrue"].fn_equals.is_static is True
    assert context.conditions.conditions["IsStaticFalse"].fn_equals.is_static is False
    assert (
        context.conditions.conditions["TwoObjects"].fn_equals.hash
        == context.conditions.conditions["TwoObjectsSameHash"].fn_equals.hash
    )
    assert context.conditions.conditions["TwoObjects"].fn_equals.is_static is None

    for k in [
        "IsUsEast1",
        "IsNotUsEast1",
        "IsUsWest2",
        "IsUsEast1OrUsWest2",
        "IsUsEast1AndProd",
    ]:
        assert context.conditions.conditions[k].is_region is True

    for k in ["IsAmiProvided", "IsProd", "IsDev", "IsAi", "IsBi"]:
        assert context.conditions.conditions[k].is_region is False

    for k in [
        "BadAwsFn",
        "BadFn",
        "BadNotList",
        "UseBadCondition",
        "EqualsTooLong",
        "EqualsWrongTypes",
        "NotWithTwoItems",
    ]:
        assert context.conditions.conditions[k].fn_equals.left.instance is None
        assert context.conditions.conditions[k].fn_equals.right.instance is None
        assert context.conditions.conditions[k].fn_equals.is_static is None
        assert context.conditions.conditions[k].is_region is False

    assert (
        context.conditions.conditions["UseBadFn"].condition.fn_equals.left.instance
        is None
    )
    assert (
        context.conditions.conditions["UseBadFn"].condition.fn_equals.right.instance
        is None
    )
    assert (
        context.conditions.conditions["UseBadFn"].condition.fn_equals.is_static is None
    )


@pytest.mark.parametrize(
    "current_status,new_status,expected",
    [
        ({}, {}, {}),
        ({"IsUsEast1": True}, {}, {"IsUsEast1": True}),
        (
            {"IsUsEast1": True},
            {"IsUsEast1": False},
            Unsatisfiable(
                new_status={"IsUsEast1": False}, current_status={"IsUsEast1": True}
            ),
        ),
        (
            {"IsUsEast1": True},
            {"IsNotUsEast1": True},
            Unsatisfiable(
                new_status={"IsNotUsEast1": True},
                current_status={"IsUsEast1": True},
            ),
        ),
        (
            {"IsUsEast1": False, "IsUsWest2": False},
            {"IsUsEast1OrUsWest2": True},
            Unsatisfiable(
                new_status={"IsUsEast1OrUsWest2": True},
                current_status={"IsUsEast1": True},
            ),
        ),
        (
            {"IsDev": False},
            {"IsProd": False},
            Unsatisfiable(new_status={"IsProd": False}, current_status={"IsDev": True}),
        ),
        ({}, {"BadFn": True}, {"BadFn": True}),
        ({}, {"BadFn": False}, {"BadFn": False}),
    ],
)
def test_condition_status(current_status, new_status, expected):
    cfn = Template(None, template(), regions=["us-east-1"])
    context = create_context_for_template(cfn)

    context = context.evolve(conditions=context.conditions.evolve(current_status))

    if isinstance(expected, Exception):
        with pytest.raises(ValueError):
            context.conditions.evolve(new_status)
    else:
        context = context.evolve(conditions=context.conditions.evolve(new_status))
        assert context.conditions.status == expected


@pytest.mark.parametrize(
    "current_status,instance,expected",
    [
        ({}, {"Foo": "Bar"}, [({"Foo": "Bar"}, {})]),
        (
            {},
            {"Fn::If": ["IsUsEast1", {"Foo": "Foo"}, {"Bar": "Bar"}]},
            [
                ({"Foo": "Foo"}, {"IsUsEast1": True}),
                ({"Bar": "Bar"}, {"IsUsEast1": False}),
            ],
        ),
        (
            {
                "IsUsEast1": True,
            },
            {"Fn::If": ["IsUsEast1", {"Foo": "Foo"}, {"Bar": "Bar"}]},
            [
                ({"Foo": "Foo"}, {"IsUsEast1": True}),
            ],
        ),
        (
            {
                "IsUsEast1": False,
            },
            {"Fn::If": ["IsUsEast1", {"Foo": "Foo"}, {"Bar": "Bar"}]},
            [
                ({"Bar": "Bar"}, {"IsUsEast1": False}),
            ],
        ),
        (
            {},
            {"Ref": "AWS::NoValue"},
            [
                (None, {}),
            ],
        ),
        (
            {},
            [{"Foo": {"Fn::If": ["IsUsEast1", "Foo", "Bar"]}}],
            [
                ([{"Foo": {"Fn::If": ["IsUsEast1", "Foo", "Bar"]}}], {}),
            ],
        ),
        (
            {},
            [{"Fn::If": ["IsUsEast1", {"Foo": "Bar"}, {"Ref": "AWS::NoValue"}]}],
            [
                ([{"Foo": "Bar"}], {"IsUsEast1": True}),
                ([], {"IsUsEast1": False}),
            ],
        ),
        (
            {"IsUsEast1": True, "IsProd": True},
            {
                "A": {"Fn::If": ["IsUsEast1AndProd", 1, 2]},
                "B": {"Fn::If": ["IsAi", 10, 11]},
            },
            [
                (
                    {"A": 1, "B": 10},
                    {
                        "IsUsEast1": True,
                        "IsProd": True,
                        "IsUsEast1AndProd": True,
                        "IsAi": True,
                    },
                ),
                (
                    {"A": 1, "B": 11},
                    {
                        "IsUsEast1": True,
                        "IsProd": True,
                        "IsUsEast1AndProd": True,
                        "IsAi": False,
                    },
                ),
            ],
        ),
        (
            {},
            {
                "A": {"Fn::If": ["IsUsEast1AndProd", 1]},
            },
            [
                (
                    {"A": {"Fn::If": ["IsUsEast1AndProd", 1]}},
                    {},
                ),
            ],
        ),
        (
            {},
            [
                "a",
                "b",
                {"Fn::If": ["IsDev", "c", {"Ref": "AWS::NoValue"}]},
                {"Fn::If": ["IsProd", "d", {"Ref": "AWS::NoValue"}]},
            ],
            [
                (["a", "b", "c"], {"IsDev": True, "IsProd": False}),
                (["a", "b", "d"], {"IsDev": False, "IsProd": True}),
            ],
        ),
    ],
)
def test_evolve_from_instance(current_status, instance, expected):
    cfn = Template(None, template(), regions=["us-east-1"])
    context = create_context_for_template(cfn)

    context = context.evolve(
        conditions=context.conditions.evolve(current_status),
        functions=["Fn::If", "Ref"],
    )

    results = list(context.conditions.evolve_from_instance(instance, context))
    assert len(results) == len(expected)
    result_set = {(str(r[0]), tuple(sorted(r[1].status.items()))) for r in results}
    expected_set = {(str(e[0]), tuple(sorted(e[1].items()))) for e in expected}
    assert result_set == expected_set


def test_mutually_exclusive_equals_without_allowed_values():
    """Two Fn::Equals comparing the same Ref to different literals can never
    both be true, even when the parameter has no AllowedValues or is a
    pseudo-parameter (issue #4799)."""
    cfn = Template(
        None,
        {
            "Parameters": {
                "Source": {"Type": "String", "Default": "ipv4"},
            },
            "Conditions": {
                "UseIpv4": {"Fn::Equals": [{"Ref": "Source"}, "ipv4"]},
                "UseIpv6": {"Fn::Equals": [{"Ref": "Source"}, "ipv6"]},
                "UseAcct1": {"Fn::Equals": [{"Ref": "AWS::AccountId"}, "111111111111"]},
                "UseAcct2": {"Fn::Equals": [{"Ref": "AWS::AccountId"}, "222222222222"]},
            },
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    # each condition is still individually reachable
    assert conditions.is_reachable("UseIpv4", True) is True
    assert conditions.is_reachable("UseIpv6", True) is True
    assert conditions.is_reachable("UseAcct1", True) is True

    # ...but the mutually exclusive pairs can never both be true
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"UseIpv4": True, "UseIpv6": True})
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"UseAcct1": True, "UseAcct2": True})


_REGION_FLAGS = {
    "us-east-1": {"A": "true", "B": "false"},
    "us-west-2": {"A": "false", "B": "true"},
}


def _find_in_map_equals(*keys, value="true"):
    return {"Fn::Equals": [{"Fn::FindInMap": ["Flags", *keys]}, value]}


@pytest.mark.parametrize(
    "name,mappings,condition_a,condition_b,exclusive",
    [
        (
            "Mapping keyed by AWS::Region",
            {"Flags": _REGION_FLAGS},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            True,
        ),
        (
            "Mapping keyed by a parameter at the second level",
            {"Flags": {"A": {"dev": "true", "prod": "false"}, "B": {"prod": "true"}}},
            _find_in_map_equals("A", {"Ref": "Env"}),
            _find_in_map_equals("B", {"Ref": "Env"}),
            True,
        ),
        (
            "A Ref value with no entry is not a value that makes it true",
            {
                "Flags": {
                    "us-east-1": {"A": "true"},
                    "us-west-2": {"A": "false", "B": "true"},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            True,
        ),
        (
            "Fn::Equals on the Ref and a mapping keyed by it",
            {"Flags": _REGION_FLAGS},
            {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            True,
        ),
        (
            "Fn::Equals on the Ref with a value the mapping makes true",
            {"Flags": _REGION_FLAGS},
            {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-2"]},
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "A key where both are true",
            {
                "Flags": {
                    **_REGION_FLAGS,
                    "eu-west-1": {"A": "true", "B": "true"},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            # Issue #5259: CloudFormation compares Fn::Equals operands
            # as strings, so boolean mapping values relate like "true"
            # and "false" do.
            "Boolean mapping values",
            {
                "Flags": {
                    "us-east-1": {"A": True, "B": False},
                    "us-west-2": {"A": False, "B": True},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            True,
        ),
        (
            "Boolean mapping values compared to a boolean literal",
            {
                "Flags": {
                    "us-east-1": {"A": True, "B": False},
                    "us-west-2": {"A": False, "B": True},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value=True),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value=True),
            True,
        ),
        (
            "Mixed boolean and string mapping values",
            {
                "Flags": {
                    "us-east-1": {"A": True, "B": "false"},
                    "us-west-2": {"A": "false", "B": True},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value=True),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value=True),
            True,
        ),
        (
            "Numeric mapping values",
            {
                "Flags": {
                    "us-east-1": {"A": 1, "B": 0},
                    "us-west-2": {"A": 0, "B": 1},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value="1"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value="1"),
            True,
        ),
        (
            "Boolean values at the second level",
            {"Flags": {"A": {"dev": True, "prod": False}, "B": {"prod": True}}},
            _find_in_map_equals("A", {"Ref": "Env"}, value=True),
            _find_in_map_equals("B", {"Ref": "Env"}, value=True),
            True,
        ),
        (
            # Issue #5259 template C: string mapping values with a
            # boolean Fn::Equals literal.
            "Boolean literal compared to string mapping values",
            {"Flags": _REGION_FLAGS},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value=True),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value=True),
            True,
        ),
        (
            "List mapping value stays unreadable",
            {
                "Flags": {
                    "us-east-1": {"A": [True], "B": False},
                    "us-west-2": {"A": False, "B": True},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value=True),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value=True),
            False,
        ),
        (
            "Dict mapping value stays unreadable",
            {
                "Flags": {
                    "us-east-1": {"A": {"Nested": True}, "B": False},
                    "us-west-2": {"A": False, "B": True},
                }
            },
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", value=True),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", value=True),
            False,
        ),
        (
            "Top-level key that is not a string",
            {
                "Flags": {
                    "111111111111": {"A": "true", "B": "false"},
                    222222222222: {"A": "true", "B": "true"},
                }
            },
            _find_in_map_equals({"Ref": "AWS::AccountId"}, "A"),
            _find_in_map_equals({"Ref": "AWS::AccountId"}, "B"),
            False,
        ),
        (
            "Fn::FindInMap with a DefaultValue",
            {"Flags": _REGION_FLAGS},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A", {"DefaultValue": "true"}),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B", {"DefaultValue": "true"}),
            False,
        ),
        (
            "Mapping built by Fn::Transform",
            {"Flags": {**_REGION_FLAGS, "Fn::Transform": {"Name": "AWS::Include"}}},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Both keys are Refs",
            {"Flags": _REGION_FLAGS},
            _find_in_map_equals({"Ref": "AWS::Region"}, {"Ref": "Env"}),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Mapping that does not exist",
            {},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Mappings that are not an object",
            [],
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Mappings section built by Fn::Transform",
            {"Flags": _REGION_FLAGS, "Fn::Transform": {"Name": "AWS::Include"}},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Mapping name that is not a string",
            {"Flags": _REGION_FLAGS},
            {
                "Fn::Equals": [
                    {"Fn::FindInMap": [{"Ref": "Env"}, {"Ref": "AWS::Region"}, "A"]},
                    "true",
                ]
            },
            {
                "Fn::Equals": [
                    {"Fn::FindInMap": [{"Ref": "Env"}, {"Ref": "AWS::Region"}, "B"]},
                    "true",
                ]
            },
            False,
        ),
        (
            "Top-level entry that is not an object",
            {"Flags": {**_REGION_FLAGS, "eu-west-1": "true"}},
            _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
            False,
        ),
        (
            "Static top-level key with no entry",
            {"Flags": {"A": {"dev": "true", "prod": "false"}}},
            _find_in_map_equals("A", {"Ref": "Env"}),
            _find_in_map_equals("B", {"Ref": "Env"}),
            False,
        ),
    ],
)
def test_find_in_map_mutual_exclusion(
    name, mappings, condition_a, condition_b, exclusive
):
    """Two Fn::Equals that depend on the same Ref through Fn::FindInMap
    cannot both be true when no mapping key makes both true."""
    cfn = Template(
        None,
        {
            "Parameters": {"Env": {"Type": "String"}},
            "Mappings": mappings,
            "Conditions": {"A": condition_a, "B": condition_b},
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("A", True) is True, name
    assert conditions.is_reachable("B", True) is True, name
    if exclusive:
        with pytest.raises(Unsatisfiable):
            conditions.evolve({"A": True, "B": True})
    else:
        conditions.evolve({"A": True, "B": True})


def test_referenced_equals_paired_once():
    """A condition's equals includes those of every condition it references,
    so the same Fn::Equals is reachable many times over. Pairing it on each
    visit makes the clause count quadratic in the references rather than in
    the distinct Fn::Equals (issue #4984)."""
    regions = 30
    cfn = Template(
        None,
        {
            "Conditions": {
                **{
                    f"IsRegion{i}": {
                        "Fn::Equals": [{"Ref": "AWS::Region"}, f"region-{i}"]
                    }
                    for i in range(regions)
                },
                **{
                    f"InGroup{i}": {
                        "Fn::Or": [
                            {"Condition": f"IsRegion{(i + j) % regions}"}
                            for j in range(10)
                        ]
                    }
                    for i in range(regions)
                },
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert len(conditions.cnf.data) < 2 * regions * regions

    # the mutual exclusion from #4799 still holds
    assert conditions.is_reachable("IsRegion0", True) is True
    assert conditions.is_reachable("IsRegion1", True) is True
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsRegion0": True, "IsRegion1": True})

    # a group is satisfiable, and excludes a region none of its members allow
    in_group = conditions.evolve({"InGroup0": True})
    assert in_group.is_reachable("IsRegion0", True) is True
    assert in_group.is_reachable("IsRegion20", True) is False


def test_inline_equals_mutual_exclusion():
    """An Fn::Equals reached only by traversing another condition is still
    paired, so an enclosing Fn::Or stays mutually exclusive with a sibling
    condition on the same Ref (issue #4984)."""
    cfn = Template(
        None,
        {
            "Conditions": {
                "IsEast": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
                "IsElsewhere": {
                    "Fn::Or": [
                        {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-2"]},
                        {"Fn::Equals": [{"Ref": "AWS::Region"}, "eu-west-1"]},
                    ]
                },
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("IsEast", True) is True
    assert conditions.is_reachable("IsElsewhere", True) is True

    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsEast": True, "IsElsewhere": True})


def test_allowed_values_covered_through_reference():
    """The Or that forces a fully covered AllowedValues parameter is still
    emitted when the covering Fn::Equals are only reachable by traversing
    another condition. Deduping on the Ref rather than on the Fn::Equals
    would leave a value uncovered and drop the Or (issue #4984)."""
    cfn = Template(
        None,
        {
            "Parameters": {
                "Stage": {"Type": "String", "AllowedValues": ["beta", "prod"]},
            },
            "Conditions": {
                "IsBetaOrProd": {
                    "Fn::Or": [
                        {"Fn::Equals": [{"Ref": "Stage"}, "beta"]},
                        {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
                    ]
                },
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    # Stage can only be beta or prod, so a condition covering both is always true
    assert conditions.is_reachable("IsBetaOrProd", True) is True
    assert conditions.is_reachable("IsBetaOrProd", False) is False


def test_find_in_map_implication():
    """When every mapping key that makes one Fn::Equals true also makes the
    other true, the first implies the second."""
    cfn = Template(
        None,
        {
            "Mappings": {"Flags": {"us-east-1": {"A": "true", "B": "true"}}},
            "Conditions": {
                "A": _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
                "B": _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
                "IsEast": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.evolve({"A": True}).is_reachable("B", False) is False
    assert conditions.evolve({"A": True}).is_reachable("IsEast", False) is False
    assert conditions.evolve({"IsEast": True}).is_reachable("A", False) is False
    assert conditions.is_reachable("A", False) is True


def test_allowed_values_with_duplicates():
    """A parameter whose AllowedValues repeat one value can only take it."""
    cfn = Template(
        None,
        {
            "Parameters": {
                "AppType": {"Type": "String", "AllowedValues": ["Public", "Public"]}
            },
            "Conditions": {"IsPublic": {"Fn::Equals": [{"Ref": "AppType"}, "Public"]}},
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("IsPublic", False) is False


@pytest.mark.parametrize(
    "conditions_section",
    [
        {"A": _find_in_map_equals({"Ref": "AWS::Region"}, "A")},
        {
            "A": _find_in_map_equals({"Ref": "AWS::Region"}, "A"),
            "B": _find_in_map_equals({"Ref": "AWS::Region"}, "B"),
        },
    ],
    ids=["alone", "with another Fn::Equals on the Ref"],
)
def test_find_in_map_never_true(conditions_section):
    """A Fn::Equals that no mapping key makes true is false, whether or not
    another Fn::Equals depends on the same Ref."""
    cfn = Template(
        None,
        {
            "Mappings": {"Flags": {"us-east-1": {"A": "false", "B": "true"}}},
            "Conditions": conditions_section,
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("A", True) is False


def test_allowed_values_with_other_literals():
    """A parameter with AllowedValues takes one of its AllowedValues, so a
    comparison against a value outside the list can never be true
    (issue #5075).  CloudFormation rejects such a value before creating
    anything, so the compared value is not part of the domain."""
    cfn = Template(
        None,
        {
            "Parameters": {"Env": {"Type": "String", "AllowedValues": ["dev", "prod"]}},
            "Conditions": {
                "IsDev": {"Fn::Equals": [{"Ref": "Env"}, "dev"]},
                "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
                "IsTest": {"Fn::Equals": [{"Ref": "Env"}, "test"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("IsTest", True) is False
    assert conditions.is_reachable("IsTest", False) is True
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsTest": True})
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsDev": False, "IsProd": False, "IsTest": False})
    # Comparisons against allowed values stay reachable both ways.
    conditions.evolve({"IsDev": True})
    conditions.evolve({"IsProd": True})


def test_single_allowed_value():
    """With one AllowedValue, a comparison against it is always true and a
    comparison against any other value is always false (issue #5075)."""
    cfn = Template(
        None,
        {
            "Parameters": {"Env": {"Type": "String", "AllowedValues": ["prod"]}},
            "Conditions": {
                "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
                "IsDev": {"Fn::Equals": [{"Ref": "Env"}, "dev"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("IsProd", False) is False
    assert conditions.is_reachable("IsDev", True) is False
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsProd": False})
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsDev": True})
    conditions.evolve({"IsProd": True, "IsDev": False})


def test_static_equals_condition():
    """A constant Fn::Equals folds to a constant in the solver, so pinning
    the condition to its impossible value is unsatisfiable (issue #5074).
    CloudFormation compares operands as strings, so [true, "true"] is
    always true while [false, "true"] is always false."""
    cfn = Template(
        None,
        {
            "Conditions": {
                "NeverTrue": {"Fn::Equals": [False, "true"]},
                "AlwaysTrue": {"Fn::Equals": [True, "true"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert conditions.is_reachable("NeverTrue", True) is False
    assert conditions.is_reachable("AlwaysTrue", False) is False
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"NeverTrue": True})
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"AlwaysTrue": False})
    conditions.evolve({"NeverTrue": False, "AlwaysTrue": True})


@pytest.mark.parametrize("allowed_values", [5, True, "dev,prod", {"dev": "prod"}])
def test_allowed_values_not_a_list(allowed_values):
    """AllowedValues that is not a list adds no constraint."""
    cfn = Template(
        None,
        {
            "Parameters": {"Env": {"Type": "String", "AllowedValues": allowed_values}},
            "Conditions": {
                "IsDev": {"Fn::Equals": [{"Ref": "Env"}, "dev"]},
                "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert set(conditions.conditions) == {"IsDev", "IsProd"}
    conditions.evolve({"IsDev": False, "IsProd": False})


def test_values_with_the_same_effect_share_a_variable():
    """Mapping keys that make the same Fn::Equals true share one variable,
    so the clause count follows the distinct lookups, not the keys."""
    keys = [f"key{i}" for i in range(200)]
    cfn = Template(
        None,
        {
            "Parameters": {"Env": {"Type": "String"}},
            "Mappings": {
                "Flags": {
                    k: {f"F{j}": "true" if i % 4 == j else "false" for j in range(4)}
                    for i, k in enumerate(keys)
                }
            },
            "Conditions": {
                f"C{j}": _find_in_map_equals({"Ref": "Env"}, f"F{j}") for j in range(4)
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert len(conditions.cnf.data) < 50
    with pytest.raises(Unsatisfiable):
        conditions.evolve({"C0": True, "C1": True})
    conditions.evolve({"C0": False, "C1": False, "C2": False, "C3": False})


def test_condition_failures():
    with pytest.raises(ValueError):
        Conditions.create_from_instance([], {}, {})


def test_condition_non_string_names_skipped():
    # Regression test for https://github.com/aws-cloudformation/cfn-lint/issues/4813
    # A non-string condition logical ID must not crash create_from_instance
    # (sympy Symbol requires a string name).  The invalid name is skipped
    # here and reported by rule E8001.
    conditions = Conditions.create_from_instance(
        {123: {"Fn::Equals": ["a", "b"]}, "IsValid": {"Fn::Equals": ["a", "b"]}},
        {},
        {},
    )
    assert 123 not in conditions.conditions
    assert "IsValid" in conditions.conditions


def test_is_reachable_unknown_condition():
    cfn = Template(None, template(), regions=["us-east-1"])
    context = create_context_for_template(cfn)

    # An unknown condition is conservatively considered reachable.
    assert context.conditions.is_reachable("DoesNotExist", True) is True
    assert context.conditions.is_reachable("DoesNotExist", False) is True


def test_is_reachable_fact_vs_assumption():
    cfn = Template(None, template(), regions=["us-east-1"])
    base = create_context_for_template(cfn).conditions

    # A fact (e.g. a resource Condition or enclosing Fn::If) forces the value,
    # so the opposite is unreachable.
    fact = base.evolve({"IsUsEast1": True})
    assert fact.is_reachable("IsUsEast1", True) is True
    assert fact.is_reachable("IsUsEast1", False) is False

    # An assumption from scenario enumeration does not force anything, so both
    # values remain reachable.
    assumed = base.evolve({"IsUsEast1": True}, assumed=True)
    assert assumed.is_reachable("IsUsEast1", True) is True
    assert assumed.is_reachable("IsUsEast1", False) is True


def test_is_reachable_implication():
    cfn = Template(None, template(), regions=["us-east-1"])
    base = create_context_for_template(cfn).conditions

    # IsUsEast1AndProd = IsUsEast1 AND IsProd, so pinning it True as a fact
    # forces both operands True; their False values are unreachable.
    fact = base.evolve({"IsUsEast1AndProd": True})
    assert fact.is_reachable("IsUsEast1", True) is True
    assert fact.is_reachable("IsUsEast1", False) is False
    assert fact.is_reachable("IsProd", False) is False

    # As an assumption it forces nothing.
    assumed = base.evolve({"IsUsEast1AndProd": True}, assumed=True)
    assert assumed.is_reachable("IsUsEast1", False) is True


def test_or_of_and_pairs_does_not_explode():
    """An Fn::Or of Fn::And pairs is encoded with a linear number of
    clauses (issue #4737). Converting it to CNF by distribution would
    create 2^30 clauses."""
    pairs = 30
    cfn = Template(
        None,
        {
            "Parameters": {
                "Stage": {"Type": "String", "AllowedValues": ["beta", "prod"]},
            },
            "Conditions": {
                "IsDeployed": {
                    "Fn::Or": [
                        {
                            "Fn::And": [
                                {"Fn::Equals": [{"Ref": "AWS::Region"}, f"region-{i}"]},
                                {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
                            ]
                        }
                        for i in range(pairs)
                    ]
                },
                "IsProd": {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
            },
            "Resources": {},
        },
        regions=["us-east-1"],
    )
    conditions = create_context_for_template(cfn).conditions

    assert len(conditions.cnf.data) < 50 * pairs

    deployed = conditions.evolve({"IsDeployed": True})
    assert deployed.is_reachable("IsProd", True) is True
    assert deployed.is_reachable("IsProd", False) is False

    with pytest.raises(Unsatisfiable):
        conditions.evolve({"IsDeployed": True, "IsProd": False})

    not_prod = conditions.evolve({"IsProd": False})
    assert not_prod.is_reachable("IsDeployed", True) is False


def test_each_set_of_pins_is_solved_once():
    """Every Fn::If and condition scenario asks whether its pins are
    satisfiable, and most ask about the same pins. Solving each set once
    keeps the solver calls from growing with the number of Fn::If
    (issue #4991)."""
    cfn = Template(None, template(), regions=["us-east-1"])
    base = create_context_for_template(cfn).conditions

    with patch(
        "cfnlint.context.conditions._conditions.satisfiable", wraps=satisfiable
    ) as solver:
        first = base.evolve({"IsUsEast1": True})
        base.evolve({"IsUsEast1": True})
        base.evolve({"IsUsEast1": True}, assumed=True)
        assert solver.call_count == 1

        # The same pins reached in a different order or from another branch.
        first.evolve({"IsProd": True})
        base.evolve({"IsProd": True}).evolve({"IsUsEast1": True})
        base.evolve({"IsProd": True, "IsUsEast1": True})
        assert solver.call_count == 3

        # A reachability question is a set of pins too.
        assert first.is_reachable("IsProd", True) is True
        assert first.evolve({"IsProd": True}).is_reachable("IsUsEast1", True)
        assert solver.call_count == 3

        # An unsatisfiable set is remembered as well.
        for _ in range(2):
            with pytest.raises(Unsatisfiable):
                first.evolve({"IsUsWest2": True})
        assert solver.call_count == 4


def test_pins_keep_facts_and_assumptions_apart():
    cfn = Template(None, template(), regions=["us-east-1"])
    base = create_context_for_template(cfn).conditions

    # Same statuses after the second pin, but only the fact forces IsUsEast1.
    assumed = base.evolve({"IsUsEast1": True}, assumed=True).evolve({"IsProd": True})
    fact = base.evolve({"IsUsEast1": True}).evolve({"IsProd": True})
    assert assumed.status == fact.status
    assert assumed.is_reachable("IsUsEast1", False) is True
    assert fact.is_reachable("IsUsEast1", False) is False


def test_cnf_is_the_template_clauses_plus_one_per_pin():
    cfn = Template(None, template(), regions=["us-east-1"])
    base = create_context_for_template(cfn).conditions
    clauses = len(base.cnf.data)

    pinned = base.evolve({"IsUsEast1": True}, assumed=True).evolve({"IsProd": True})
    assert len(pinned.cnf.data) == clauses + 2
    assert len(pinned.hard_cnf.data) == clauses + 1

    # Each access is a new copy, so changing one does not reach later answers:
    # this evolve would raise Unsatisfiable if Not(IsProd) had been kept.
    pinned.cnf.add_prop(Not(Symbol("IsProd")))
    assert len(pinned.cnf.data) == clauses + 2
    pinned.evolve({"IsAi": True})


def _alarms_reusing_conditions(alarms):
    return {
        "Parameters": {"Stage": {"Type": "String", "AllowedValues": ["beta", "prod"]}},
        "Conditions": {
            "IsProd": {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
            "IsEast": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "IsProdEast": {
                "Fn::And": [{"Condition": "IsProd"}, {"Condition": "IsEast"}]
            },
        },
        "Resources": {
            f"Alarm{i}": {
                "Type": "AWS::CloudWatch::Alarm",
                # Fn::If inside a conditional resource evolves the resource's
                # Conditions, so the cache must reach evolved objects too.
                "Condition": "IsProd",
                "Properties": {
                    "Namespace": "Service",
                    "MetricName": f"Metric{i}",
                    "Statistic": "Sum",
                    "ComparisonOperator": "GreaterThanThreshold",
                    "EvaluationPeriods": 1,
                    "Threshold": {"Fn::If": ["IsProdEast", 1, 10]},
                    "Period": {"Fn::If": ["IsEast", 300, 60]},
                },
            }
            for i in range(alarms)
        },
    }


def test_solver_calls_do_not_grow_with_reused_conditions():
    """Resources that reuse the same conditions in Fn::If ask the same
    questions, so a whole lint solves the same number of pin sets however
    many such resources there are (issue #4991)."""
    calls = []
    for alarms in (5, 20):
        with patch(
            "cfnlint.context.conditions._conditions.satisfiable", wraps=satisfiable
        ) as solver:
            matches = lint(
                json.dumps(_alarms_reusing_conditions(alarms)),
                config=ManualArgs(regions=["us-east-1"]),
            )
        assert matches == []
        calls.append(solver.call_count)

    assert calls[0] > 0
    assert calls[0] == calls[1]


def _subscription_with_exclusive_conditions(count):
    """An SNS subscription missing its required Protocol, with one optional
    property per condition. Every condition compares the same parameter to a
    different value, so at most one of them is true."""
    properties = [
        ("DeliveryPolicy", {"healthyRetryPolicy": {"numRetries": 3}}),
        ("Endpoint", "arn:aws:lambda:us-east-1:123456789012:function:handler"),
        ("FilterPolicy", {"type": ["order"]}),
        ("FilterPolicyScope", "MessageAttributes"),
        ("RawMessageDelivery", True),
        (
            "RedrivePolicy",
            {"deadLetterTargetArn": "arn:aws:sqs:us-east-1:123456789012:dlq"},
        ),
        ("Region", "us-east-1"),
        (
            "ReplayPolicy",
            {"pointType": "Timestamp", "startingPoint": "2024-01-01T00:00:00Z"},
        ),
        ("SubscriptionRoleArn", "arn:aws:iam::123456789012:role/sns"),
    ][:count]
    return {
        "Parameters": {"Env": {"Type": "String", "Default": "none"}},
        "Conditions": {
            f"IsEnv{i}": {"Fn::Equals": [{"Ref": "Env"}, f"env{i}"]}
            for i in range(count)
        },
        "Resources": {
            "Topic": {"Type": "AWS::SNS::Topic"},
            "Subscription": {
                "Type": "AWS::SNS::Subscription",
                "Properties": {
                    "TopicArn": {"Ref": "Topic"},
                    **{
                        name: {"Fn::If": [f"IsEnv{i}", value, {"Ref": "AWS::NoValue"}]}
                        for i, (name, value) in enumerate(properties)
                    },
                },
            },
        },
    }


@pytest.mark.parametrize("count", [7, 9])
def test_scenarios_skip_unsatisfiable_combinations(count):
    """Combinations that pin two exclusive conditions True are never
    satisfiable, so they must not use up the scenario limit before the
    satisfiable ones are reached (issue #5047)."""
    cfn = Template(None, _subscription_with_exclusive_conditions(count))
    context = create_context_for_template(cfn)
    instance = cfn.template["Resources"]["Subscription"]["Properties"]

    scenarios = [
        s.status for _, s in context.conditions.evolve_from_instance(instance, context)
    ]

    # One scenario with every condition False, and one per condition True.
    assert len(scenarios) == count + 1
    assert sorted(sum(s.values()) for s in scenarios) == [0] + [1] * count


def test_scenarios_limit_counts_satisfiable_scenarios():
    """Independent conditions are all satisfiable together, so the limit is
    reached with exactly that many scenarios."""
    count = 8
    cfn = Template(
        None,
        {
            "Parameters": {
                f"P{i}": {"Type": "String", "Default": "a"} for i in range(count)
            },
            "Conditions": {
                f"C{i}": {"Fn::Equals": [{"Ref": f"P{i}"}, "a"]} for i in range(count)
            },
        },
    )
    context = create_context_for_template(cfn)
    instance = [{"Fn::If": [f"C{i}", i, {"Ref": "AWS::NoValue"}]} for i in range(count)]

    scenarios = [
        tuple(sorted(s.status.items()))
        for _, s in context.conditions.evolve_from_instance(instance, context)
    ]

    assert len(scenarios) == context.conditions._max_scenarios
    assert len(set(scenarios)) == len(scenarios)


def test_scenarios_skip_solving_the_only_possible_value():
    """When pinning a condition True is unsatisfiable, pinning it False is
    satisfiable without asking the solver."""
    cfn = Template(None, _subscription_with_exclusive_conditions(3))
    context = create_context_for_template(cfn)
    instance = cfn.template["Resources"]["Subscription"]["Properties"]

    with patch(
        "cfnlint.context.conditions._conditions.satisfiable", wraps=satisfiable
    ) as solver:
        scenarios = list(context.conditions.evolve_from_instance(instance, context))

    assert len(scenarios) == 4
    # 12 sets of pins are evaluated; the three False pins that follow an
    # unsatisfiable True pin are not solved.
    assert solver.call_count == 9


@pytest.mark.parametrize("count", [7, 9])
def test_required_property_with_exclusive_conditions(count):
    """E3003 reports the missing Protocol however many exclusive conditions
    the other properties use (issue #5047)."""
    matches = lint(
        json.dumps(_subscription_with_exclusive_conditions(count)),
        config=ManualArgs(regions=["us-east-1"]),
    )

    assert [(m.rule.id, m.message) for m in matches] == [
        ("E3003", "'Protocol' is a required property")
    ]


@pytest.mark.parametrize("attempts,expected", [(17, 1), (16, 0)])
def test_scenarios_stop_at_the_pin_attempt_limit(attempts, expected):
    """The first scenario takes at most two pins per condition: with nine
    exclusive conditions, the first condition True and then each later one
    tried True and False."""
    cfn = Template(None, _subscription_with_exclusive_conditions(9))
    context = create_context_for_template(cfn)
    instance = cfn.template["Resources"]["Subscription"]["Properties"]
    object.__setattr__(context.conditions, "_max_pin_attempts", attempts)

    scenarios = list(context.conditions.evolve_from_instance(instance, context))

    assert len(scenarios) == expected


def _region_conditions():
    return {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {
            "Env": {"Type": "String", "AllowedValues": ["dev", "prod"]},
        },
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "IsChina": {"Fn::Equals": [{"Ref": "AWS::Partition"}, "aws-cn"]},
            "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
        },
        "Resources": {},
    }


def test_evolve_regions():
    cfn = Template(None, _region_conditions())
    base = create_context_for_template(cfn).conditions

    north = base.evolve_regions(["eu-north-1"])
    with pytest.raises(Unsatisfiable):
        north.evolve({"IsUsEast1": True})
    with pytest.raises(Unsatisfiable):
        north.evolve({"IsChina": True})
    assert north.evolve({"IsUsEast1": False, "IsProd": True}).status == {
        "IsUsEast1": False,
        "IsProd": True,
    }

    # W1028 asks across every region; regional asks for these regions.
    assert north.is_reachable("IsUsEast1", True) is True
    assert north.is_reachable("IsUsEast1", True, regional=True) is False
    assert north.is_reachable("IsUsEast1", False, regional=True) is True

    china = base.evolve_regions(["cn-north-1"])
    with pytest.raises(Unsatisfiable):
        china.evolve({"IsChina": False})

    # Regions in two partitions allow each value of a partition condition.
    mixed = base.evolve_regions(["cn-north-1", "eu-north-1"])
    mixed.evolve({"IsChina": True})
    mixed.evolve({"IsChina": False})
    with pytest.raises(Unsatisfiable):
        mixed.evolve({"IsChina": True, "IsUsEast1": True})

    # A region set allows each value one of its regions allows.
    both = base.evolve_regions(["us-east-1", "eu-north-1"])
    both.evolve({"IsUsEast1": True})
    both.evolve({"IsUsEast1": False})

    # A pin that no region in the set allows.
    with pytest.raises(Unsatisfiable):
        base.evolve({"IsUsEast1": True}).evolve_regions(["eu-north-1"])

    east = base.evolve_regions(["us-east-1"])
    assert east.evolve_regions(["us-east-1"]) is east


def test_region_restriction_does_not_explode():
    """Restricting many region conditions to many regions adds clauses in
    proportion to regions times conditions."""
    regions = [f"region-{i}" for i in range(20)]
    cfn = Template(
        None,
        {
            "Conditions": {
                f"Is{i}": {"Fn::Equals": [{"Ref": "AWS::Region"}, region]}
                for i, region in enumerate(regions)
            },
            "Resources": {},
        },
    )
    base = create_context_for_template(cfn).conditions
    restricted = base.evolve_regions(regions)

    assert len(restricted.cnf.data) - len(base.cnf.data) <= 2 * len(regions) ** 2
    with pytest.raises(Unsatisfiable):
        restricted.evolve({"Is0": True, "Is1": True})
    restricted.evolve({"Is0": False, "Is1": True})
    assert (
        restricted.evolve_regions(["region-1"]).is_reachable("Is0", True, regional=True)
        is False
    )


def _mixed_conditions():
    template = _region_conditions()
    template["Conditions"]["IsProdInUsEast1"] = {
        "Fn::And": [{"Condition": "IsUsEast1"}, {"Condition": "IsProd"}]
    }
    template["Conditions"]["Loop1"] = {"Condition": "Loop2"}
    template["Conditions"]["Loop2"] = {"Condition": "Loop1"}
    return template


def test_region_check_reduces_conditions_by_region():
    """A pinned condition that reads the region is reduced by the region's
    values, so the region clauses are never solved"""
    template = _mixed_conditions()
    del template["Conditions"]["Loop1"], template["Conditions"]["Loop2"]
    base = create_context_for_template(Template(None, template)).conditions

    with patch.object(
        Conditions,
        "_add_region_facts",
        autospec=True,
        side_effect=Conditions._add_region_facts,
    ) as built:
        north = base.evolve_regions(["eu-north-1"])
        north.evolve({"IsProdInUsEast1": False}).evolve({"IsProd": True})
        with pytest.raises(Unsatisfiable):
            north.evolve({"IsProdInUsEast1": True})

        east = base.evolve_regions(["us-east-1"])
        east.evolve({"IsProdInUsEast1": True})
        with pytest.raises(Unsatisfiable):
            east.evolve({"IsProdInUsEast1": True, "IsProd": False})
        assert east.is_reachable("IsProd", False, regional=True) is True

    assert built.call_count == 0


def test_region_check_with_a_condition_cycle():
    """CloudFormation rejects a condition reference cycle, so the region is
    not restricted for such a template"""
    base = create_context_for_template(Template(None, _mixed_conditions())).conditions

    assert base.evolve_regions(["eu-north-1", "cn-north-1"]) is base


def test_region_check_with_a_tied_condition():
    """A boolean literal compared to a region lookup is read through the
    lookup (#5260), so Cb is a region condition of its own rather than one
    tied to N's Fn::Equals, and the region decides it without building the
    region clauses"""
    base = create_context_for_template(Template(None, _tied_template())).conditions

    with patch.object(
        Conditions,
        "_add_region_facts",
        autospec=True,
        side_effect=Conditions._add_region_facts,
    ) as built:
        east = base.evolve_regions(["us-east-1"])
        east.evolve({"Cb": True})
        with pytest.raises(Unsatisfiable):
            east.evolve({"Cb": False, "N": False})
        east.is_reachable("Cb", False, regional=True)

    assert built.call_count == 0


def test_region_check_with_an_equals_tied_to_the_region():
    """A condition that reads an Fn::Equals tied to a region one, directly
    or through another condition, has no known expression, so its pins are
    solved with the region clauses, built once for a set of regions. No
    well-formed template ties an Fn::Equals to a region one, so the tied
    set is passed in"""
    template = _mixed_conditions()
    del template["Conditions"]["Loop1"], template["Conditions"]["Loop2"]
    base = create_context_for_template(Template(None, template)).conditions
    is_prod = base.conditions["IsProd"].cnf

    region_conditions = _conditions._expand_region_conditions(
        base.conditions,
        base._condition_symbols,
        list(base._region_equals),
        {equal for equal, _, _, _ in base._region_equals},
        {is_prod},
    )

    assert region_conditions["IsProd"] is None
    assert region_conditions["IsProdInUsEast1"] is None
    for name in ("IsUsEast1", "IsChina"):
        assert region_conditions[name] == base._region_conditions[name]

    tied = replace(base, _region_conditions=region_conditions)
    with patch.object(
        Conditions,
        "_add_region_facts",
        autospec=True,
        side_effect=Conditions._add_region_facts,
    ) as built:
        north = tied.evolve_regions(["eu-north-1"])
        north.evolve({"IsProd": True})
        north.evolve({"IsProdInUsEast1": False})
        with pytest.raises(Unsatisfiable):
            north.evolve({"IsProdInUsEast1": True})

    assert built.call_count == 1


@pytest.mark.parametrize("regions", [["us-east-1"], ["us-east-1", "us-west-2"]])
def test_region_check_with_pins_that_contradict_each_other(regions):
    """Pins that a linted region allows one by one are unsatisfiable when
    they contradict each other in every region"""
    template = _region_conditions()
    template["Conditions"]["IsDev"] = {"Fn::Equals": [{"Ref": "Env"}, "dev"]}
    base = create_context_for_template(Template(None, template)).conditions

    pinned = base.evolve_regions(regions).evolve({"IsUsEast1": True, "IsProd": True})

    assert pinned.is_reachable("IsDev", False, regional=True) is True
    assert pinned.is_reachable("IsDev", True, regional=True) is False
    with pytest.raises(Unsatisfiable):
        pinned.evolve({"IsDev": True})


def test_reduced_region_check_is_solved_once():
    """Two sets of regions that reduce a pinned condition to the same
    expression share one solver call"""
    template = _mixed_conditions()
    del template["Conditions"]["Loop1"], template["Conditions"]["Loop2"]
    base = create_context_for_template(Template(None, template)).conditions

    with patch(
        "cfnlint.context.conditions._conditions.satisfiable", wraps=satisfiable
    ) as solver:
        # In us-east-1 IsProdInUsEast1 is what IsProd is.
        base.evolve_regions(["us-east-1"]).evolve({"IsProdInUsEast1": True})
        calls = solver.call_count
        assert calls > 0

        both = base.evolve_regions(["us-east-1", "eu-north-1"])
        assert both.evolve({"IsProdInUsEast1": True}).status == {
            "IsProdInUsEast1": True
        }
        assert solver.call_count == calls


@pytest.mark.parametrize(
    "regions", [["us-east-1"], ["eu-north-1"], ["cn-north-1", "eu-north-1"]]
)
def test_region_check_matches_the_solver(regions):
    """The reduced check gives the same answers as solving the pins with
    the region clauses"""
    template = _mixed_conditions()
    del template["Conditions"]["Loop1"], template["Conditions"]["Loop2"]
    base = create_context_for_template(Template(None, template)).conditions
    restricted = base.evolve_regions(regions)
    names = ["IsUsEast1", "IsChina", "IsProd", "IsProdInUsEast1"]

    for values in itertools.product([True, False, None], repeat=len(names)):
        pins = frozenset((n, v) for n, v in zip(names, values) if v is not None)
        expected = bool(
            satisfiable(restricted._cnf_with(pins, restricted._region_facts))
        )
        assert restricted._is_satisfiable(pins, regional=True) is expected, pins


def test_reduced_region_condition_does_not_explode():
    """A pinned condition that reads the partition and an Fn::Or of Fn::And
    pairs is still solved with a linear number of clauses (issue #4737)"""
    pairs = 30
    conditions = {
        f"P{i}": {"Fn::Equals": [{"Ref": f"Param{i}"}, "yes"]} for i in range(2 * pairs)
    }
    conditions["AnyTier"] = {
        "Fn::Or": [
            {"Fn::And": [{"Condition": f"P{2 * i}"}, {"Condition": f"P{2 * i + 1}"}]}
            for i in range(pairs)
        ]
    }
    conditions["IsChina"] = {"Fn::Equals": [{"Ref": "AWS::Partition"}, "aws-cn"]}
    conditions["AnyTierOutsideChina"] = {
        "Fn::And": [
            {"Fn::Not": [{"Condition": "IsChina"}]},
            {"Condition": "AnyTier"},
        ]
    }
    template = {
        "Parameters": {f"Param{i}": {"Type": "String"} for i in range(2 * pairs)},
        "Conditions": conditions,
        "Resources": {},
    }
    base = create_context_for_template(Template(None, template)).conditions
    sizes = []

    def solve(cnf, *args, **kwargs):
        sizes.append(len(cnf.data))
        return satisfiable(cnf, *args, **kwargs)

    with patch("cfnlint.context.conditions._conditions.satisfiable", side_effect=solve):
        east = base.evolve_regions(["us-east-1"])
        east.evolve({"AnyTierOutsideChina": True})
        east.evolve({"AnyTierOutsideChina": False})
        with pytest.raises(Unsatisfiable):
            base.evolve_regions(["cn-north-1"]).evolve({"AnyTierOutsideChina": True})

    assert sizes
    assert max(sizes) < 50 * pairs


@pytest.mark.parametrize(
    "depth",
    [
        pytest.param(160, id="expands, too deep to reduce"),
        pytest.param(320, id="too deep to expand"),
    ],
)
def test_deep_condition_chain(depth):
    """A chain of conditions too deep to expand or reduce is answered by the
    solver"""
    conditions = {"C0": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}}
    for i in range(1, depth):
        conditions[f"C{i}"] = {
            "Fn::Or": [
                {
                    "Fn::And": [
                        {"Condition": f"C{i - 1}"},
                        {"Fn::Equals": [{"Ref": f"P{i}"}, "yes"]},
                    ]
                },
                {"Fn::Equals": [{"Ref": f"P{i}"}, "no"]},
            ]
        }
    template = {
        "Parameters": {f"P{i}": {"Type": "String"} for i in range(1, depth)},
        "Conditions": conditions,
        "Resources": {
            "Queue": {
                "Type": "AWS::SQS::Queue",
                "Properties": {
                    "DelaySeconds": _if(f"C{depth - 1}", 1001, 1002),
                },
            }
        },
    }
    matches = lint(json.dumps(template), config=ManualArgs(regions=["us-east-1"]))

    assert [m.rule.id for m in matches if m.rule.id == "E3034"] == ["E3034"] * 2


@pytest.mark.parametrize(
    "regions,expected",
    [
        pytest.param(["us-east-1"], True, id="reduced to an expression"),
        pytest.param(["us-west-2"], False, id="reduced to a constant"),
    ],
)
def test_reduced_expression_too_deep_to_encode(regions, expected):
    """A reduced expression that cannot be encoded is answered by the solver"""
    template = {
        "Parameters": {"A": {"Type": "String"}, "B": {"Type": "String"}},
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
            "Mixed": {
                "Fn::And": [
                    {"Condition": "IsUsEast1"},
                    {
                        "Fn::Or": [
                            {"Fn::Equals": [{"Ref": "A"}, "yes"]},
                            {"Fn::Equals": [{"Ref": "B"}, "yes"]},
                        ]
                    },
                ]
            },
        },
        "Resources": {},
    }
    conditions = create_context_for_template(
        Template(None, template)
    ).conditions.evolve_regions(regions)
    with patch(
        "cfnlint.context.conditions._conditions.add_equivalence",
        side_effect=RecursionError,
    ) as encode:
        assert conditions.is_reachable("Mixed", True, regional=True) is expected

    assert encode.called is expected


def test_evolve_regions_without_region_conditions():
    template = _region_conditions()
    template["Conditions"] = {"IsProd": template["Conditions"]["IsProd"]}
    base = create_context_for_template(Template(None, template)).conditions

    assert base.evolve_regions(["eu-north-1"]) is base


def _region_template(conditions, resources, mappings=None):
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Conditions": conditions,
        "Resources": resources,
    }
    if mappings:
        template["Mappings"] = mappings
    return template


def _if(condition, true, false):
    return {"Fn::If": [condition, true, false]}


_IS_US_EAST_1 = {"IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}}


def _instance(instance_type, condition=None):
    resource = {
        "Type": "AWS::EC2::Instance",
        "Properties": {"ImageId": "ami-12345678", "InstanceType": instance_type},
    }
    if condition:
        resource["Condition"] = condition
    return resource


def _cache(node_type):
    return {
        "Type": "AWS::ElastiCache::CacheCluster",
        "Properties": {
            "Engine": "redis",
            "NumCacheNodes": 1,
            "CacheNodeType": node_type,
        },
    }


def _queues():
    fifo_arn = {"Fn::GetAtt": ["FifoDlq", "Arn"]}
    standard_arn = {"Fn::GetAtt": ["StdDlq", "Arn"]}
    return {
        "StdDlq": {"Type": "AWS::SQS::Queue"},
        "FifoDlq": {"Type": "AWS::SQS::Queue", "Properties": {"FifoQueue": True}},
        "Source": {
            "Type": "AWS::SQS::Queue",
            "Properties": {
                "RedrivePolicy": {
                    "deadLetterTargetArn": _if("IsUsEast1", standard_arn, fifo_arn),
                    "maxReceiveCount": 5,
                }
            },
        },
    }


def _tied_template():
    """Cb compares a boolean and N a string with one region lookup; both
    are read through the lookup.  In us-east-1 Cb is true; the
    AWS::NoValue branch is never used."""
    large = {"Fn::FindInMap": ["Regions", {"Ref": "AWS::Region"}, "Large"]}
    return {
        "Mappings": {
            "Regions": {
                "us-east-1": {"Large": "true"},
                "us-west-2": {"Large": "false"},
            }
        },
        "Conditions": {
            "Cb": {"Fn::Equals": [True, large]},
            "N": {"Fn::Not": [{"Fn::Equals": ["true", large]}]},
        },
        "Resources": {
            "Sg": {
                "Type": "AWS::EC2::SecurityGroup",
                "Properties": {
                    "GroupDescription": _if(
                        "Cb", "a", _if("N", "b", {"Ref": "AWS::NoValue"})
                    )
                },
            }
        },
    }


@pytest.mark.parametrize(
    "name,template,regions,expected",
    [
        (
            "Fn::If branch for another region",
            _region_template(
                _IS_US_EAST_1,
                {"Host": _instance(_if("IsUsEast1", "c4.2xlarge", "t3.micro"))},
            ),
            ["eu-north-1"],
            [],
        ),
        (
            "Fn::If branch for the linted region",
            _region_template(
                _IS_US_EAST_1,
                {"Host": _instance(_if("IsUsEast1", "t3.micro", "c4.2xlarge"))},
            ),
            ["eu-north-1"],
            [("E3628", ["Resources", "Host", "Properties", "InstanceType"])],
        ),
        (
            "Resource Condition false in the linted region",
            _region_template(
                _IS_US_EAST_1, {"Host": _instance("c4.2xlarge", "IsUsEast1")}
            ),
            ["eu-north-1"],
            [],
        ),
        (
            "Resource Condition true in the linted region",
            _region_template(
                {
                    **_IS_US_EAST_1,
                    "NotUsEast1": {"Fn::Not": [{"Condition": "IsUsEast1"}]},
                },
                {"Host": _instance("c4.2xlarge", "NotUsEast1")},
            ),
            ["eu-north-1"],
            [("E3628", ["Resources", "Host", "Properties", "InstanceType"])],
        ),
        (
            "Partition decided by the linted region",
            _region_template(
                {"IsChina": {"Fn::Equals": [{"Ref": "AWS::Partition"}, "aws-cn"]}},
                {"Host": _instance(_if("IsChina", "c4.2xlarge", "t3.micro"))},
            ),
            ["eu-north-1"],
            [],
        ),
        (
            "Mapping keyed by AWS::Region",
            _region_template(
                {
                    "UseLarge": {
                        "Fn::Equals": [
                            "true",
                            {
                                "Fn::FindInMap": [
                                    "Regions",
                                    {"Ref": "AWS::Region"},
                                    "Large",
                                ]
                            },
                        ]
                    }
                },
                {
                    "Cache": _cache(
                        _if("UseLarge", "cache.c7gn.2xlarge", "cache.t3.micro")
                    )
                },
                {
                    "Regions": {
                        "us-east-1": {"Large": "true"},
                        "il-central-1": {"Large": "false"},
                    }
                },
            ),
            ["il-central-1"],
            [],
        ),
        (
            "Nested Fn::If on Fn::Or of region conditions",
            {
                "AWSTemplateFormatVersion": "2010-09-09",
                "Parameters": {
                    "NodeType": {"Type": "String", "Default": "cache.t3.micro"}
                },
                "Conditions": {
                    **_IS_US_EAST_1,
                    "IsUsWest1": {"Fn::Equals": ["us-west-1", {"Ref": "AWS::Region"}]},
                    "IsUsWest2": {"Fn::Equals": ["us-west-2", {"Ref": "AWS::Region"}]},
                    "IsUsWest": {
                        "Fn::Or": [
                            {"Condition": "IsUsWest1"},
                            {"Condition": "IsUsWest2"},
                        ]
                    },
                },
                "Resources": {
                    "Cache": _cache(
                        _if(
                            "IsUsEast1",
                            "cache.c7gn.2xlarge",
                            _if("IsUsWest", "cache.c7gn.4xlarge", {"Ref": "NodeType"}),
                        )
                    )
                },
            },
            ["il-central-1"],
            [],
        ),
        (
            "Mapping without an entry for the linted region",
            _region_template(
                {
                    "UseLarge": {
                        "Fn::Equals": [
                            "true",
                            {
                                "Fn::FindInMap": [
                                    "Regions",
                                    {"Ref": "AWS::Region"},
                                    "Large",
                                ]
                            },
                        ]
                    }
                },
                {"Host": _instance(_if("UseLarge", "c4.2xlarge", "t3.micro"))},
                {"Regions": {"us-east-1": {"Large": "true"}}},
            ),
            ["eu-north-1"],
            [("E3628", ["Resources", "Host", "Properties", "InstanceType"])],
        ),
        (
            "Mapping without an entry for the linted region, with a region condition",
            _region_template(
                {
                    **_IS_US_EAST_1,
                    "UseLarge": {
                        "Fn::Equals": [
                            "true",
                            {
                                "Fn::FindInMap": [
                                    "Regions",
                                    {"Ref": "AWS::Region"},
                                    "Large",
                                ]
                            },
                        ]
                    },
                },
                {
                    "Host": _instance(_if("UseLarge", "c4.2xlarge", "t3.micro")),
                    "Other": _instance(_if("IsUsEast1", "c4.2xlarge", "t3.micro")),
                },
                {"Regions": {"us-east-1": {"Large": "true"}}},
            ),
            ["eu-north-1"],
            [
                ("E3628", ["Resources", "Host", "Properties", "InstanceType"]),
                ("E3628", ["Resources", "Other", "Properties", "InstanceType"]),
            ],
        ),
        (
            "Mapping keyed by AWS::Partition",
            _region_template(
                {
                    "IsChina": {
                        "Fn::Equals": [
                            "yes",
                            {
                                "Fn::FindInMap": [
                                    "Partitions",
                                    {"Ref": "AWS::Partition"},
                                    "China",
                                ]
                            },
                        ]
                    }
                },
                {"Host": _instance(_if("IsChina", "c4.2xlarge", "t3.micro"))},
                {"Partitions": {"aws": {"China": "no"}, "aws-cn": {"China": "yes"}}},
            ),
            ["eu-north-1"],
            [],
        ),
        (
            "Condition on a region and a parameter, other region",
            _region_template(
                {
                    **_IS_US_EAST_1,
                    "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
                    "IsProdInUsEast1": {
                        "Fn::And": [{"Condition": "IsUsEast1"}, {"Condition": "IsProd"}]
                    },
                },
                {"Host": _instance(_if("IsProdInUsEast1", "c4.2xlarge", "t3.micro"))},
            )
            | {"Parameters": {"Env": {"Type": "String"}}},
            ["eu-north-1"],
            [],
        ),
        (
            "Condition on a region and a parameter, linted region",
            _region_template(
                {
                    "IsEuNorth1": {
                        "Fn::Equals": [{"Ref": "AWS::Region"}, "eu-north-1"]
                    },
                    "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
                    "IsProdInEuNorth1": {
                        "Fn::And": [
                            {"Condition": "IsEuNorth1"},
                            {"Condition": "IsProd"},
                        ]
                    },
                },
                {"Host": _instance(_if("IsProdInEuNorth1", "c4.2xlarge", "t3.micro"))},
            )
            | {"Parameters": {"Env": {"Type": "String"}}},
            ["eu-north-1"],
            [("E3628", ["Resources", "Host", "Properties", "InstanceType"])],
        ),
        (
            "Conditions in a reference cycle",
            _region_template(
                {
                    **_IS_US_EAST_1,
                    "Loop1": {"Condition": "Loop2"},
                    "Loop2": {"Condition": "Loop1"},
                },
                {
                    "Host": _instance(_if("IsUsEast1", "c4.2xlarge", "t3.micro")),
                    "Other": _instance("c4.2xlarge"),
                },
            ),
            ["eu-north-1"],
            [
                ("E3628", ["Resources", "Host", "Properties", "InstanceType"]),
                ("E3628", ["Resources", "Other", "Properties", "InstanceType"]),
            ],
        ),
        (
            "Conditions that contradict each other",
            _region_template(
                {
                    **_IS_US_EAST_1,
                    "Loop1": {"Fn::Not": [{"Condition": "Loop2"}]},
                    "Loop2": {"Condition": "Loop1"},
                },
                {"Host": _instance("c4.2xlarge")},
            ),
            ["eu-north-1"],
            [
                ("W8001", ["Conditions", "IsUsEast1"]),
                ("E3628", ["Resources", "Host", "Properties", "InstanceType"]),
            ],
        ),
        (
            "Regions that share a schema",
            _region_template(
                _IS_US_EAST_1,
                {
                    "Cache": _cache(
                        {
                            "Fn::If": [
                                "IsUsEast1",
                                "cache.c7gn.2xlarge",
                                "cache.t3.micro",
                            ]
                        }
                    )
                },
            ),
            ["us-east-1", "il-central-1"],
            [],
        ),
        (
            "Regions that share a schema, value for the other region",
            _region_template(
                _IS_US_EAST_1,
                {
                    "Cache": _cache(
                        {
                            "Fn::If": [
                                "IsUsEast1",
                                "cache.t3.micro",
                                "cache.c7gn.2xlarge",
                            ]
                        }
                    )
                },
            ),
            ["us-east-1", "il-central-1"],
            [("E3647", ["Resources", "Cache", "Properties", "CacheNodeType"])],
        ),
        (
            "Gathered resource for another region",
            _region_template(_IS_US_EAST_1, _queues()),
            ["us-east-1"],
            [],
        ),
        (
            "Gathered resource for the linted region",
            _region_template(_IS_US_EAST_1, _queues()),
            ["us-west-2"],
            [("E3502", ["Resources", "Source", "Properties", "FifoQueue"])],
        ),
        (
            "Branch no region can reach",
            _region_template(
                _IS_US_EAST_1,
                {
                    "Host": _instance(
                        _if("IsUsEast1", "t3.micro", "t3.small"), "IsUsEast1"
                    )
                },
            ),
            ["us-east-1"],
            [("W1028", ["Resources", "Host", "Properties", "InstanceType"])],
        ),
        (
            "A finding hidden on main by the branch for another region",
            {
                "Conditions": {
                    "IsChina": {"Fn::Equals": [{"Ref": "AWS::Partition"}, "aws-cn"]}
                },
                "Resources": {
                    "Dlq": {
                        "Type": "AWS::SQS::Queue",
                        "Properties": {"FifoQueue": True},
                    },
                    "Source": {
                        "Type": "AWS::SQS::Queue",
                        "Properties": {
                            "FifoQueue": _if("IsChina", True, {"Ref": "AWS::NoValue"}),
                            "RedrivePolicy": {
                                "deadLetterTargetArn": {"Fn::GetAtt": ["Dlq", "Arn"]},
                                "maxReceiveCount": 5,
                            },
                        },
                    },
                },
            },
            ["us-east-1"],
            [("E3502", ["Resources", "Source", "Properties", "FifoQueue"])],
        ),
        (
            "A boolean and a string compared with one region lookup, taken",
            _tied_template(),
            ["us-east-1"],
            [],
        ),
        (
            "A boolean and a string compared with one region lookup, not taken",
            _tied_template(),
            ["us-west-2"],
            [("W1028", ["Resources", "Sg", "Properties", "GroupDescription"])],
        ),
    ],
)
def test_region_conditions(name, template, regions, expected):
    """Resources and Fn::If branches that a region condition rules out for
    every linted region are not validated (issue #4746)."""
    matches = lint(json.dumps(template), config=ManualArgs(regions=regions))

    # The template is one JSON line, so matches tie on line number and their
    # order between rules is not fixed; compare them as a sorted list.
    assert sorted([(m.rule.id, list(m.path)[:4]) for m in matches]) == sorted(
        expected
    ), f"{name}: {matches!r}"


def test_resolve_scenarios_sorted_deterministic():
    """resolve_scenarios explores conditions in sorted name order and respects
    the scenario cap."""
    cond_names = [f"Cond{i}" for i in range(9, -1, -1)]
    tmpl = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {f"P{i}": {"Type": "String"} for i in range(10)},
        "Conditions": {
            name: {"Fn::Equals": [{"Ref": f"P{i}"}, "yes"]}
            for i, name in enumerate(cond_names)
        },
    }
    cfn = Template(None, tmpl)
    context = create_context_for_template(cfn)
    instance = {"K": "v"}

    scenarios = list(
        context.conditions.resolve_scenarios(instance, context, set(cond_names))
    )

    assert len(scenarios) == 128
    # Sorted order keeps Cond0..Cond2 pinned True across the first 128
    # scenarios while enumerating Cond3..Cond9 (Cond9 flips first).
    assert all(s.status["Cond0"] is True for _, s in scenarios)
    assert all(s.status["Cond1"] is True for _, s in scenarios)
    assert all(s.status["Cond2"] is True for _, s in scenarios)
    assert scenarios[0][1].status["Cond9"] is True
    assert scenarios[1][1].status["Cond9"] is False


def test_resolve_scenarios_reports_truncation():
    """truncated is set only when the scenario cap cuts off enumeration."""
    cond_names = [f"C{i}" for i in range(10)]
    tmpl = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {f"P{i}": {"Type": "String"} for i in range(10)},
        "Conditions": {
            name: {"Fn::Equals": [{"Ref": f"P{i}"}, "yes"]}
            for i, name in enumerate(cond_names)
        },
    }
    cfn = Template(None, tmpl)
    context = create_context_for_template(cfn)

    trunc_large: list[bool] = []
    list(
        context.conditions.resolve_scenarios(
            {"K": "v"}, context, set(cond_names), truncated=trunc_large
        )
    )
    assert trunc_large == [True]

    trunc_small: list[bool] = []
    list(
        context.conditions.resolve_scenarios(
            {"K": "v"}, context, {"C0", "C1"}, truncated=trunc_small
        )
    )
    assert trunc_small == []
