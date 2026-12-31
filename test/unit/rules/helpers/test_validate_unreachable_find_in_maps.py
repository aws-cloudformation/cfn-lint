"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json

import pytest

from cfnlint.api import ManualArgs, lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.functions.FindInMap import FindInMap
from cfnlint.rules.functions.RawPseudoParameter import RawPseudoParameter
from cfnlint.rules.functions.Ref import Ref
from cfnlint.rules.helpers import validate_unreachable_find_in_maps

_MAPPINGS = {
    "DelayByMode": {"extended": {"Seconds": 600}},
    "DelayByRegion": {"us-east-1": {"extended": 600}},
    "DelayByPartition": {"aws": {"extended": 600}},
    "DelayByAccount": {"111111111111": {"extended": 600}},
}
_NO_STANDARD = {"Fn::FindInMap": ["DelayByMode", "standard", "Seconds"]}
_NO_MINUTES = {"Fn::FindInMap": ["DelayByMode", "extended", "Minutes"]}
_NO_STANDARD_MESSAGE = "'standard' is not one of ['extended'] for mapping 'DelayByMode'"


def _keyed(mapping, pseudo_parameter, key="standard"):
    return {"Fn::FindInMap": [mapping, {"Ref": pseudo_parameter}, key]}


def _keyed_message(mapping, pseudo_parameter):
    return (
        f"'standard' is not a second level key when {{'Ref': {pseudo_parameter!r}}} "
        f"is resolved for mapping {mapping!r}"
    )


_REGION = _keyed("DelayByRegion", "AWS::Region")
_REGION_MESSAGE = _keyed_message("DelayByRegion", "AWS::Region")
_PARTITION = _keyed("DelayByPartition", "AWS::Partition")
_PARTITION_MESSAGE = _keyed_message("DelayByPartition", "AWS::Partition")
_ACCOUNT = _keyed("DelayByAccount", "AWS::AccountId")
_ACCOUNT_MESSAGE = _keyed_message("DelayByAccount", "AWS::AccountId")
_URL_SUFFIX = _keyed("DelayByPartition", "AWS::URLSuffix")
_URL_SUFFIX_MESSAGE = _keyed_message("DelayByPartition", "AWS::URLSuffix")
_RAW_REGION = {"Fn::FindInMap": ["DelayByRegion", "AWS::Region", "extended"]}
_RAW_REGION_MESSAGE = (
    "'AWS::Region' is a pseudo-parameter and should probably be used as "
    "'Ref: AWS::Region' instead of a plain string"
)


@pytest.fixture
def template():
    return {
        "Parameters": {"Mode": {"Type": "String"}},
        "Mappings": _MAPPINGS,
        "Resources": {},
    }


@pytest.fixture
def validators(request):
    return getattr(request, "param", {"fn_findinmap": FindInMap().fn_findinmap})


def _validate(validator, instance, pseudo_parameter_keys):
    errs = validate_unreachable_find_in_maps(
        validator,
        instance,
        "Properties",
        pseudo_parameter_keys=pseudo_parameter_keys,
    )
    return [(err.message, list(err.path), err.validator) for err in errs]


@pytest.mark.parametrize(
    "instance,pseudo_parameter_keys,expected,keyword",
    [
        (
            _NO_STANDARD,
            False,
            [(_NO_STANDARD_MESSAGE, ["Fn::FindInMap", 1])],
            "fn_findinmap",
        ),
        (
            {"Delays": [0, {"Seconds": _NO_MINUTES}]},
            False,
            [
                (
                    "'Minutes' is not one of ['Seconds'] for mapping "
                    "'DelayByMode' and key 'extended'",
                    ["Delays", 1, "Seconds", "Fn::FindInMap", 2],
                )
            ],
            "fn_findinmap",
        ),
        (
            {"Fn::If": ["IsExtended", {"Fn::FindInMap": ["Delay", "a", "b"]}, _REGION]},
            True,
            [
                (
                    "'Delay' is not one of ['DelayByMode', 'DelayByRegion', "
                    "'DelayByPartition', 'DelayByAccount']",
                    ["Fn::If", 1, "Fn::FindInMap", 0],
                ),
                (_REGION_MESSAGE, ["Fn::If", 2, "Fn::FindInMap", 2]),
            ],
            "fn_findinmap",
        ),
        (
            [_PARTITION, _ACCOUNT, _URL_SUFFIX],
            True,
            [
                (_PARTITION_MESSAGE, [0, "Fn::FindInMap", 2]),
                (_ACCOUNT_MESSAGE, [1, "Fn::FindInMap", 2]),
                (_URL_SUFFIX_MESSAGE, [2, "Fn::FindInMap", 2]),
            ],
            "fn_findinmap",
        ),
        (
            {"Fn::Join": ["", [_NO_STANDARD, {"Fn::If": ["IsExtended", _REGION, 0]}]]},
            True,
            [
                (_NO_STANDARD_MESSAGE, ["Fn::Join", 1, 0, "Fn::FindInMap", 1]),
                (_REGION_MESSAGE, ["Fn::Join", 1, 1, "Fn::If", 1, "Fn::FindInMap", 2]),
            ],
            "fn_join",
        ),
        (
            {"Fn::Sub": ["${Delay}", {"Delay": {"Fn::Join": ["", [_NO_STANDARD]]}}]},
            False,
            [
                (
                    _NO_STANDARD_MESSAGE,
                    ["Fn::Sub", 1, "Delay", "Fn::Join", 1, 0, "Fn::FindInMap", 1],
                )
            ],
            "fn_sub",
        ),
        (
            [_REGION, {"Fn::Join": ["", [_PARTITION]]}, _ACCOUNT, _URL_SUFFIX],
            False,
            [],
            "fn_findinmap",
        ),
        (
            {"Fn::Join": ["", [_NO_STANDARD]], "Other": 0},
            False,
            [(_NO_STANDARD_MESSAGE, ["Fn::Join", 1, 0, "Fn::FindInMap", 1])],
            "fn_findinmap",
        ),
    ],
    ids=[
        "string keys",
        "inside an object and a list",
        "both branches of an Fn::If, with pseudo parameter keys",
        "pseudo parameter keys",
        "inside Fn::Join, as the keyword of Fn::Join",
        "inside Fn::Join in Fn::Sub, as the keyword of Fn::Sub",
        "pseudo parameter keys, without pseudo parameter keys",
        "inside an object that has a function name beside another key",
    ],
)
def test_lookups_that_are_validated(
    instance, pseudo_parameter_keys, expected, keyword, validator
):
    assert _validate(validator, instance, pseudo_parameter_keys) == [
        (message, ["Properties", *path], keyword) for message, path in expected
    ]


@pytest.mark.parametrize(
    "instance",
    [
        {"Fn::FindInMap": ["DelayByMode", "extended", "Seconds"]},
        _keyed("DelayByAccount", "AWS::AccountId", "extended"),
        _keyed("DelayByMode", "AWS::NotificationARNs"),
        _keyed("DelayByMode", "AWS::StackName"),
        {"Fn::FindInMap": ["DelayByMode", {"Ref": "Mode"}, "Minutes"]},
        {"Fn::FindInMap": ["DelayByMode", {"Ref": "Missing"}, "Seconds"]},
        {"Fn::FindInMap": ["DelayByMode", {"Ref": ["AWS::Region"]}, "Minutes"]},
        {"Fn::FindInMap": ["DelayByMode", {"Ref": "AWS::Region", "A": 1}, "Minutes"]},
        {"Fn::FindInMap": ["DelayByMode", 1, "Seconds"]},
        {"Fn::FindInMap": [["DelayByMode"], "standard", "Seconds"]},
        {"Fn::FindInMap": ["DelayByMode", "standard", {"Ref": "Mode"}]},
        {"Fn::FindInMap": ["DelayByMode", _NO_STANDARD, "Seconds"]},
        {"Fn::FindInMap": ["DelayByMode", "standard"]},
        {"Fn::FindInMap": ["DelayByMode", "standard", "Seconds", {"DefaultValue": 0}]},
        {"Fn::FindInMap": ["DelayByMode", "standard", "Seconds", "extended"]},
        {"Fn::FindInMap": "abc"},
        {"Fn::Transform": {"Name": "AWS::Include"}, "DelaySeconds": _NO_STANDARD},
        {"Fn::Join": ["", [{"Fn::Transform": {"Name": "AWS::Include"}}]]},
        None,
    ],
    ids=[
        "finds a value",
        "an account key, where an account has the second level key",
        "a NotificationARNs key",
        "a StackName key",
        "a parameter key",
        "a key that is a Ref to nothing",
        "a Ref to a list",
        "a Ref beside another key",
        "a number key",
        "a map name that is a list",
        "a second level key that is a function",
        "a lookup that is the key of a lookup",
        "two values",
        "a DefaultValue",
        "four values",
        "not a list",
        "beside Fn::Transform",
        "Fn::Transform inside Fn::Join",
        "no value",
    ],
)
def test_lookups_that_are_not_validated(instance, validator):
    assert _validate(validator, instance, True) == []


@pytest.mark.parametrize(
    "validators",
    [
        {
            "fn_findinmap": FindInMap().fn_findinmap,
            "rawPseudoParameter": RawPseudoParameter().rawPseudoParameter,
        }
    ],
    indirect=True,
)
@pytest.mark.parametrize(
    "instance,lookup_path,keyword",
    [
        (_RAW_REGION, ["Fn::FindInMap", 1], "fn_findinmap"),
        (
            {"Fn::Join": ["", [_RAW_REGION]]},
            ["Fn::Join", 1, 0, "Fn::FindInMap", 1],
            "fn_join",
        ),
    ],
    ids=["directly", "inside Fn::Join"],
)
def test_key_written_as_a_pseudo_parameter(instance, lookup_path, keyword, validator):
    """A key that is the name of a pseudo parameter as a string is
    reported by W1054, as in a value that is validated."""
    errs = list(validate_unreachable_find_in_maps(validator, instance, "Properties"))

    assert [(err.message, list(err.path), err.validator) for err in errs] == [
        (_RAW_REGION_MESSAGE, ["Properties", *lookup_path], keyword)
    ]
    assert [err.rule.id for err in errs] == ["W1054"]


def _finding_of_another_rule(validator, s, instance, schema):
    yield ValidationError("a finding of the Ref rule", rule=Ref())


@pytest.mark.parametrize(
    "validators", [{"fn_findinmap": _finding_of_another_rule}], indirect=True
)
def test_findings_of_other_rules(validator):
    """A finding that carries a rule other than W1054 is not about the
    lookup and is not reported."""
    assert _validate(validator, _NO_STANDARD, True) == []


def _context_path(validator, s, instance, schema):
    yield ValidationError(validator.context.path.path_string)


@pytest.mark.parametrize("validators", [{"fn_findinmap": _context_path}], indirect=True)
def test_lookup_is_validated_at_its_path(validator):
    instance = {"Delays": [0, {"Seconds": _NO_STANDARD}]}
    assert _validate(validator, instance, False) == [
        (
            "Properties/Delays/1/Seconds",
            ["Properties", "Delays", 1, "Seconds"],
            "fn_findinmap",
        )
    ]


def test_lookups_in_composite_schema(validator):
    """Where functions are not resolved (inside anyOf and oneOf) a lookup
    adds no finding."""
    validator = validator.evolve(
        context=validator.context.evolve(unresolvable_function_mode=True)
    )
    assert _validate(validator, _NO_STANDARD, True) == []


def _queue(delay, condition=None, **attributes):
    queue = {
        "Type": "AWS::SQS::Queue",
        "Properties": {"DelaySeconds": delay},
        **attributes,
    }
    return {**queue, "Condition": condition} if condition else queue


def _output(value, condition=None, **attributes):
    output = {"Value": value, **attributes}
    return {**output, "Condition": condition} if condition else output


def _if(value, other=0):
    return {"Fn::If": ["UseStandard", value, other]}


def _join(value):
    return {"Fn::Join": ["", [value]]}


_W1028 = (
    "W1028",
    "['Fn::If', 1] is not reachable. When setting condition 'UseStandard' to True",
)
_W1028_IN_RESOURCE = (
    "W1028",
    "['Fn::If', 2] is not reachable. When setting condition 'UseStandard' "
    "to False from current status True",
)
_TOO_LONG = ("E3034", "9999 is greater than the maximum of 900")
_CONDITIONS = {
    "two literals": {"Fn::Equals": ["standard", "extended"]},
    "a literal-key Fn::FindInMap": {
        "Fn::Equals": ["standard", {"Fn::FindInMap": ["Settings", "Current", "Mode"]}]
    },
    "a parameter": {"Fn::Equals": ["standard", {"Ref": "Mode"}]},
}


def _lint(condition, resources, outputs):
    """Lint the resources and outputs with UseStandard written as the
    named condition.  UseStandard is false in the first two."""
    template = {
        "Mappings": dict(_MAPPINGS),
        "Conditions": {"UseStandard": _CONDITIONS[condition]},
        "Resources": {
            "Used": {
                "Type": "AWS::SQS::Queue",
                "Properties": {
                    "DelaySeconds": {
                        "Fn::FindInMap": ["DelayByMode", "extended", "Seconds"]
                    },
                    "MessageRetentionPeriod": _keyed(
                        "DelayByRegion", "AWS::Region", "extended"
                    ),
                    "VisibilityTimeout": _keyed(
                        "DelayByPartition", "AWS::Partition", "extended"
                    ),
                    "KmsDataKeyReusePeriodSeconds": _keyed(
                        "DelayByAccount", "AWS::AccountId", "extended"
                    ),
                },
            },
            **resources,
        },
        **({"Outputs": outputs} if outputs else {}),
    }
    if condition == "a literal-key Fn::FindInMap":
        template["Mappings"]["Settings"] = {"Current": {"Mode": "extended"}}
    if condition == "a parameter":
        template["Parameters"] = {"Mode": {"Type": "String"}}
    matches = lint(json.dumps(template), config=ManualArgs(regions=["us-east-1"]))
    return sorted((m.rule.id, m.message) for m in matches)


def _check(condition, resources, outputs, expected, expected_with_parameter):
    if condition == "a parameter":
        expected = expected_with_parameter
    elif condition == "two literals":
        expected = expected + [
            ("W8003", "['extended', 'standard'] will always return False")
        ]
    assert _lint(condition, resources, outputs) == sorted(expected)


@pytest.mark.parametrize("condition", list(_CONDITIONS))
@pytest.mark.parametrize(
    "resources,outputs,expected,expected_with_parameter",
    [
        pytest.param(
            {"Queue": _queue(_if(9999))},
            {},
            [_W1028],
            [_TOO_LONG],
            id="A, E: a value on the Fn::If branch that is not selected "
            "(CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue(9999, "UseStandard")},
            {},
            [],
            [_TOO_LONG],
            id="B: a value in a resource whose Condition is false (CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue(_REGION, "UseStandard")},
            {},
            [],
            [("E1011", _REGION_MESSAGE)],
            id="C: a Region key in a resource whose Condition is false "
            "(CREATE_COMPLETE)",
        ),
        pytest.param(
            {},
            {"Delay": _output(_REGION, "UseStandard")},
            [],
            [("E6101", _REGION_MESSAGE)],
            id="D: a Region key in an output whose Condition is false "
            "(CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue({"Fn::If": ["UseStandard", 0, 9999]})},
            {},
            [_TOO_LONG, _W1028],
            [_TOO_LONG],
            id="F: a value on the Fn::If branch that is selected (CREATE_FAILED)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_REGION))},
            {},
            [("E1011", _REGION_MESSAGE), _W1028],
            [("E1011", _REGION_MESSAGE)],
            id="G, H: a Region key on the Fn::If branch that is not selected "
            "(rejected by create-stack)",
        ),
        pytest.param(
            {"Queue": _queue(_NO_STANDARD, "UseStandard")},
            {},
            [("E1011", _NO_STANDARD_MESSAGE)],
            [("E1011", _NO_STANDARD_MESSAGE)],
            id="I: string keys in a resource whose Condition is false "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {},
            {"Delay": _output(_NO_STANDARD, "UseStandard")},
            [("E6101", _NO_STANDARD_MESSAGE)],
            [("E6101", _NO_STANDARD_MESSAGE)],
            id="J: string keys in an output whose Condition is false "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(_join(_NO_STANDARD), "UseStandard")},
            {},
            [("E1022", _NO_STANDARD_MESSAGE)],
            [("E1022", _NO_STANDARD_MESSAGE)],
            id="string keys inside Fn::Join in a resource whose Condition is false "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {},
            {
                "Delay": _output(
                    {"Fn::Sub": ["${Delay}", {"Delay": _NO_STANDARD}]}, "UseStandard"
                )
            },
            [("E6101", _NO_STANDARD_MESSAGE)],
            [("E6101", _NO_STANDARD_MESSAGE)],
            id="string keys inside Fn::Sub in an output whose Condition is false "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(_PARTITION, "UseStandard")},
            {},
            [],
            [("E1011", _PARTITION_MESSAGE)],
            id="a Partition key in a resource whose Condition is false "
            "(CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_NO_STANDARD), "UseStandard")},
            {},
            [("E1011", _NO_STANDARD_MESSAGE)],
            [("E1011", _NO_STANDARD_MESSAGE), _W1028_IN_RESOURCE],
            id="string keys on that branch in a resource whose Condition is false "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_REGION), "UseStandard")},
            {},
            [],
            [("E1011", _REGION_MESSAGE), _W1028_IN_RESOURCE],
            id="a Region key on that branch in a resource whose Condition is false "
            "(CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue(0, "UseStandard", Metadata={"Delay": _if(_REGION)})},
            {},
            [_W1028],
            [("E1011", _REGION_MESSAGE)],
            id="a Region key on that branch in the Metadata of a resource whose "
            "Condition is false (CREATE_COMPLETE)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_NO_STANDARD))},
            {},
            [("E1011", _NO_STANDARD_MESSAGE), _W1028],
            [("E1011", _NO_STANDARD_MESSAGE)],
            id="string keys on that branch (rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_join(_NO_STANDARD)))},
            {},
            [("E1022", _NO_STANDARD_MESSAGE), _W1028],
            [("E1022", _NO_STANDARD_MESSAGE)],
            id="string keys inside Fn::Join on that branch "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(_if({"Fn::Select": [0, [_NO_STANDARD]]}))},
            {},
            [("E1017", _NO_STANDARD_MESSAGE), _W1028],
            [("E1017", _NO_STANDARD_MESSAGE)],
            id="string keys inside Fn::Select on that branch "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {"Queue": _queue(0, Metadata={"Delay": _if(_NO_STANDARD)})},
            {},
            [("E1011", _NO_STANDARD_MESSAGE), _W1028],
            [("E1011", _NO_STANDARD_MESSAGE)],
            id="string keys on that branch in Metadata (rejected by validate-template)",
        ),
        pytest.param(
            {},
            {"Delay": _output("0", Export={"Name": _if(_NO_STANDARD, "delay")})},
            [("E1011", _NO_STANDARD_MESSAGE), _W1028],
            [("E1011", _NO_STANDARD_MESSAGE)],
            id="string keys on that branch in an export name "
            "(rejected by validate-template)",
        ),
        pytest.param(
            {
                "Queue": _queue(
                    0,
                    DeletionPolicy="Delete",
                    UpdateReplacePolicy=_if(_NO_STANDARD, "Delete"),
                )
            },
            {},
            [("E1011", _NO_STANDARD_MESSAGE), _W1028],
            [("E1011", _NO_STANDARD_MESSAGE)],
            id="string keys on that branch in UpdateReplacePolicy "
            "(rejected by create-stack)",
        ),
        pytest.param(
            {},
            {"Delay": _output(_if(_REGION, "0"))},
            [("E6101", _REGION_MESSAGE), _W1028],
            [("E6101", _REGION_MESSAGE)],
            id="a Region key on that branch in the value of an output "
            "(rejected by create-stack)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_join(_REGION)))},
            {},
            [("E1022", _REGION_MESSAGE), _W1028],
            [("E1022", _REGION_MESSAGE)],
            id="a Region key inside Fn::Join on that branch (rejected by create-stack)",
        ),
        pytest.param(
            {"Queue": _queue(0, Metadata={"Delay": _if(_REGION)})},
            {},
            [("E1011", _REGION_MESSAGE), _W1028],
            [("E1011", _REGION_MESSAGE)],
            id="a Region key on that branch in Metadata (rejected by create-stack)",
        ),
        pytest.param(
            {},
            {"Delay": _output("0", Export={"Name": _if(_REGION, "delay")})},
            [("E1011", _REGION_MESSAGE), _W1028],
            [("E1011", _REGION_MESSAGE)],
            id="a Region key on that branch in an export name "
            "(rejected by create-stack)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_PARTITION))},
            {},
            [("E1011", _PARTITION_MESSAGE), _W1028],
            [("E1011", _PARTITION_MESSAGE)],
            id="a Partition key on that branch (rejected by create-stack)",
        ),
        pytest.param(
            {"Queue": _queue(_if(_URL_SUFFIX))},
            {},
            [("E1011", _URL_SUFFIX_MESSAGE), _W1028],
            [("E1011", _URL_SUFFIX_MESSAGE)],
            id="a URLSuffix key on that branch (rejected by create-stack)",
        ),
        pytest.param(
            {
                "Queue": _queue(
                    _if(_keyed("DelayByAccount", "AWS::AccountId", "extended"))
                )
            },
            {},
            [_W1028],
            [],
            id="an AccountId key on that branch, with the second level key under "
            "another account (rejected by create-stack, the account is not known)",
        ),
    ],
)
def test_lookups_cloudformation_was_sent(
    condition, resources, outputs, expected, expected_with_parameter
):
    """Each case is a template CloudFormation was sent in us-east-1, and its
    id ends with the result: the stack was created (CREATE_COMPLETE), a
    resource failed (CREATE_FAILED), or validate-template or create-stack
    rejected the template because a lookup failed.  The lettered cases
    are the templates of issue #5261.

    CloudFormation resolves a Fn::FindInMap whose keys are strings in a
    resource and an output whose Condition is false and on the Fn::If
    branch it does not select, and one whose top level key is a pseudo
    parameter on that branch of a resource or an output it creates.
    Nothing else in those places is reported.  When a parameter decides
    the condition everything is validated."""
    _check(condition, resources, outputs, expected, expected_with_parameter)


@pytest.mark.parametrize("condition", list(_CONDITIONS))
@pytest.mark.parametrize(
    "resources,outputs,expected,expected_with_parameter",
    [
        pytest.param(
            {
                "Queue": _queue(_if("a")),
                "Other": _queue("a", "UseStandard"),
            },
            {"Delay": _output(["a"], "UseStandard")},
            [_W1028],
            [("E3012", "'a' is not of type 'integer'")] * 2
            + [("E6101", "['a'] is not of type 'string'")],
            id="values of another type",
        ),
        pytest.param(
            {
                "Queue": _queue(_REGION, "UseStandard"),
                "Other": _queue(_ACCOUNT, "UseStandard"),
                "Third": _queue(_join(_URL_SUFFIX), "UseStandard"),
            },
            {"Delay": _output(_PARTITION, "UseStandard")},
            [],
            [
                ("E1011", _REGION_MESSAGE),
                ("E1011", _ACCOUNT_MESSAGE),
                ("E1022", _URL_SUFFIX_MESSAGE),
                ("E6101", _PARTITION_MESSAGE),
            ],
            id="pseudo parameter keys where the Condition is false",
        ),
        pytest.param(
            {
                "Queue": _queue(0, "UseStandard", Metadata={"Delay": _if(_PARTITION)}),
            },
            {
                "Delay": _output(
                    "0", "UseStandard", Export={"Name": _if(_REGION, "delay")}
                )
            },
            [_W1028] * 2,
            [("E1011", _PARTITION_MESSAGE), ("E1011", _REGION_MESSAGE)],
            id="pseudo parameter keys on that branch in Metadata and an export "
            "name where the Condition is false",
        ),
        pytest.param(
            {"Queue": _queue(_if(_ACCOUNT))},
            {},
            [("E1011", _ACCOUNT_MESSAGE), _W1028],
            [("E1011", _ACCOUNT_MESSAGE)],
            id="an AccountId key on that branch, no account has the second level key",
        ),
        pytest.param(
            {
                "Queue": _queue(_RAW_REGION, "UseStandard"),
                "Other": _queue(_if(_join(_RAW_REGION))),
            },
            {"Delay": _output(_RAW_REGION, "UseStandard")},
            [("W1054", _RAW_REGION_MESSAGE)] * 3 + [_W1028],
            [("W1054", _RAW_REGION_MESSAGE)] * 3,
            id="a key written as the name of a pseudo parameter",
        ),
    ],
)
def test_lookups_in_places_that_are_not_validated(
    condition, resources, outputs, expected, expected_with_parameter
):
    """What is reported follows the results CloudFormation gave for the
    cases of test_lookups_cloudformation_was_sent."""
    _check(condition, resources, outputs, expected, expected_with_parameter)


@pytest.mark.parametrize("condition", ["two literals", "a literal-key Fn::FindInMap"])
@pytest.mark.parametrize(
    "resources,outputs,unreachable",
    [
        (
            {
                "Queue": _queue(_if(_keyed("DelayByMode", "AWS::NotificationARNs"))),
                "Other": _queue(_if(_keyed("DelayByMode", "AWS::StackName"))),
            },
            {"Delay": _output(_keyed("DelayByMode", "AWS::StackId"), "UseStandard")},
            2,
        ),
        (
            {
                "Queue": _queue(_if({"Fn::GetAtt": ["Used", "Size"]})),
                "Other": _queue(
                    _if({"Fn::FindInMap": ["DelayByMode", {"Ref": "Missing"}, "a"]})
                ),
                "Third": _queue({"Ref": "Missing"}, "UseStandard"),
            },
            {"Delay": _output({"Fn::GetAtt": ["Used", "Size"]}, "UseStandard")},
            2,
        ),
        (
            {
                "Queue": _queue(
                    _if({"Fn::Transform": {"Name": "Delay"}, "Delay": _NO_STANDARD})
                ),
                "Other": {
                    "Type": "AWS::SQS::Queue",
                    "Condition": "UseStandard",
                    "Properties": {
                        "Fn::Transform": {"Name": "Delay"},
                        "DelaySeconds": _NO_STANDARD,
                    },
                },
            },
            {},
            1,
        ),
    ],
    ids=[
        "other pseudo parameter keys",
        "other functions, a Ref to nothing as a key and as a value",
        "beside Fn::Transform",
    ],
)
def test_nothing_else_is_reported(condition, resources, outputs, unreachable):
    """On the Fn::If branch that is not selected and in a resource or an
    output whose Condition is false, nothing but the lookups
    CloudFormation resolves is reported."""
    _check(condition, resources, outputs, [_W1028] * unreachable, None)
