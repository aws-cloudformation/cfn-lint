"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.context import Context
from cfnlint.jsonschema import CfnTemplateValidator, ValidationError
from cfnlint.rules.jsonschema.CfnLintJsonSchemaRegional import CfnLintJsonSchemaRegional

_schema = {"us-east-1": {"enum": ["foo"]}, "us-west-2": {"enum": ["bar"]}}


class _Error(CfnLintJsonSchemaRegional):
    id = "EXXXX"
    shortdesc = "Rule to create errors"
    description = "Rule to create errors"

    def __init__(self) -> None:
        super().__init__([], None, True)
        self._schema = _schema


@pytest.mark.parametrize(
    "name,rule,instance,regions,expected_errs",
    [
        (
            "No errors found",
            _Error(),
            "foo",
            ["us-east-1"],
            [],
        ),
        (
            "All matches returned",
            _Error(),
            "bar",
            ["us-east-1"],
            [
                ValidationError("'bar' is not one of ['foo'] in 'us-east-1'"),
            ],
        ),
        (
            "Value known in another region passes in a region with no data",
            _Error(),
            "bar",
            ["us-iso-east-1"],
            [],
        ),
        (
            "Value known nowhere fails in a region with no data",
            _Error(),
            "baz",
            ["us-iso-east-1"],
            [
                ValidationError(
                    "'baz' is not one of ['bar', 'foo'] in any region with "
                    "data for this check (no data for 'us-iso-east-1')"
                ),
            ],
        ),
    ],
)
def test_cfn_region_schema(name, rule, instance, regions, expected_errs):
    context = Context(regions)
    validator = CfnTemplateValidator(schema=_schema, context=context)

    errs = list(rule.validate(validator, [], instance, {}))
    assert len(errs) == len(expected_errs), name
    for i, expected_err in enumerate(expected_errs):
        assert errs[i].message == expected_err.message, name


class _PlaceholderKeys(CfnLintJsonSchemaRegional):
    id = "EXXXX"
    shortdesc = "Rule to create errors"
    description = "Rule to create errors"

    def __init__(self) -> None:
        super().__init__([], None, True)
        self._schema = {
            "description": "Automatically updated using aws api",
            "all": {"enum": ["placeholder"]},
            "us-east-1": {"enum": ["foo"]},
        }


def test_cfn_region_schema_ignores_non_region_keys():
    # "all" is a pricing placeholder, not a region, so its values must not
    # become valid in a region that has no data.
    context = Context(["us-iso-east-1"])
    validator = CfnTemplateValidator(schema={}, context=context)

    errs = list(_PlaceholderKeys().validate(validator, [], "placeholder", {}))
    assert len(errs) == 1
    assert "'placeholder' is not one of ['foo']" in errs[0].message


class _AllOf(CfnLintJsonSchemaRegional):
    id = "EXXXX"
    shortdesc = "Rule to create errors"
    description = "Rule to create errors"

    def __init__(self) -> None:
        super().__init__([], None, True)
        self._schema = {
            region: {
                "allOf": [
                    {
                        "if": {
                            "properties": {"Engine": {"const": "mysql"}},
                            "required": ["Engine", "Class"],
                        },
                        "then": {
                            "properties": {"Class": {"enum": [value]}},
                        },
                    }
                ]
            }
            for region, value in (
                ("us-east-1", "db.foo"),
                ("us-west-2", "db.bar"),
            )
        }


@pytest.mark.parametrize(
    "instance,expected_count",
    [
        ({"Class": "db.bar", "Engine": "mysql"}, 0),
        ({"Class": "db.baz", "Engine": "mysql"}, 1),
    ],
)
def test_cfn_region_schema_all_of_missing_region(instance, expected_count):
    # Schemas that are more than a plain enum (for example the RDS
    # instance class schemas) fall back to accepting a value that
    # satisfies any known region's schema.
    context = Context(["us-iso-east-1"])
    validator = CfnTemplateValidator(schema={}, context=context)

    errs = list(_AllOf().validate(validator, [], instance, {}))
    assert len(errs) == expected_count
    if errs:
        assert errs[0].message.endswith(
            "in any region with data for this check (no data for 'us-iso-east-1')"
        )


def _repeated_if_schema(first_region_values, second_region_values):
    # The RDS instance class files repeat identical "if" items within a
    # region, so each region here holds one item per value list given.
    def region_schema(value_lists):
        return {
            "allOf": [
                {
                    "if": {
                        "properties": {
                            "Engine": {"const": "oracle-se2"},
                            "LicenseModel": {"const": "bring-your-own-license"},
                        },
                        "required": ["Engine", "LicenseModel", "Class"],
                    },
                    "then": {
                        "properties": {"Class": {"enum": values}},
                    },
                }
                for values in value_lists
            ]
        }

    return {
        "af-south-1": region_schema(first_region_values),
        "us-east-1": region_schema(second_region_values),
    }


class _AllOfRepeatedIf(CfnLintJsonSchemaRegional):
    id = "EXXXX"
    shortdesc = "Rule to create errors"
    description = "Rule to create errors"

    def __init__(self, schema) -> None:
        super().__init__([], None, True)
        self._schema = schema


@pytest.mark.parametrize(
    "schema",
    [
        # Repeated "if" items on both sides, as in the RDS files.
        _repeated_if_schema([["db.foo"], ["db.foo"]], [["db.foo", "db.bar"]] * 2),
        # Repeated only in the first region.
        _repeated_if_schema([["db.foo"], ["db.foo"]], [["db.bar"]]),
        # Repeated only in a later region.
        _repeated_if_schema([["db.foo"]], [["db.bar"], ["db.bar"]]),
    ],
)
@pytest.mark.parametrize(
    "instance,expected_count",
    [
        # db.bar is valid only outside the first region; every repeated
        # item must receive the union or allOf rejects it.
        (
            {
                "Class": "db.bar",
                "Engine": "oracle-se2",
                "LicenseModel": "bring-your-own-license",
            },
            0,
        ),
        (
            {
                "Class": "db.baz",
                "Engine": "oracle-se2",
                "LicenseModel": "bring-your-own-license",
            },
            1,
        ),
    ],
)
def test_cfn_region_schema_all_of_repeated_if_missing_region(
    schema, instance, expected_count
):
    context = Context(["us-iso-east-1"])
    validator = CfnTemplateValidator(schema={}, context=context)

    errs = list(_AllOfRepeatedIf(schema).validate(validator, [], instance, {}))
    assert len(errs) == expected_count
