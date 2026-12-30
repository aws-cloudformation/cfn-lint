"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import copy
import dataclasses

import pytest

from cfnlint.context import create_context_for_template
from cfnlint.jsonschema._filter import FunctionFilter
from cfnlint.jsonschema.validators import CfnTemplateValidator
from cfnlint.schema.resolver import RefResolver
from cfnlint.template import Template


def _init_evolve(validator, **kwargs):
    for f in dataclasses.fields(validator):
        if f.init:
            kwargs.setdefault(f.name, getattr(validator, f.name))
    return type(validator)(**kwargs)


@pytest.fixture
def validator():
    cfn = Template("", {"Resources": {}}, regions=["us-east-1"])
    return CfnTemplateValidator({"type": "string"}, cfn=cfn).extend(
        validators={"a": lambda v, s, i, sc: iter(())},
        function_filter=FunctionFilter(add_cfn_lint_keyword=False),
    )(schema={"type": "string"}, cfn=cfn, context=create_context_for_template(cfn))


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"schema": {"type": "number"}},
        {"function_filter": FunctionFilter(validate_dynamic_references=False)},
        {"resolver": RefResolver.from_schema({"a": "b"})},
        {"cfn": Template("", {}, regions=["us-west-2"])},
    ],
)
def test_evolve_matches_init(validator, kwargs):
    expected = _init_evolve(validator, **kwargs)
    result = validator.evolve(**kwargs)
    assert type(result) is type(validator)
    for f in dataclasses.fields(validator):
        assert getattr(result, f.name) is getattr(expected, f.name), f.name
    assert result.__dict__.keys() == expected.__dict__.keys()


def test_evolve_context(validator):
    context = validator.context.evolve(strict_types=False)
    result = validator.evolve(context=context)
    assert result.context is context
    assert validator.context is not context


def test_evolve_resets_instance_overrides_like_init(validator):
    # init=False fields come from the class, not the instance
    validator.fn_resolvers = {}
    validator.extra = True
    result = validator.evolve(schema={})
    assert result.fn_resolvers is _init_evolve(validator).fn_resolvers
    assert result.fn_resolvers != {}
    assert not hasattr(result, "extra")


def test_evolve_none_context_and_resolver_are_filled(validator):
    result = validator.evolve(context=None, resolver=None)
    assert result.context is not None
    assert isinstance(result.resolver, RefResolver)


def test_evolve_fills_context_and_resolver_set_to_none(validator):
    # __post_init__ also fills them when they were set to None on the
    # current validator after it was built
    validator.context = None
    validator.resolver = None
    result = validator.evolve(schema={})
    assert result.context is not None
    assert isinstance(result.resolver, RefResolver)


def test_evolve_unknown_argument(validator):
    with pytest.raises(TypeError):
        validator.evolve(validators={})


def test_evolve_subclass_uses_init(validator):
    calls = []
    base = type(validator)

    @dataclasses.dataclass
    class SubValidator(base):  # type: ignore[valid-type, misc]
        def __post_init__(self):
            calls.append(self)
            super().__post_init__()

    sub = SubValidator(schema={})
    result = sub.evolve(schema={"type": "string"})
    assert type(result) is SubValidator
    assert len(calls) == 2


def test_evolve_copy(validator):
    result = validator.evolve(schema={"type": "number"})
    assert copy.copy(result) == result
    assert copy.copy(result).schema is result.schema
