"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from dataclasses import fields
from unittest.mock import patch

import cfnlint.jsonschema.validators as validators_module
from cfnlint.jsonschema._filter import FunctionFilter
from cfnlint.jsonschema.validators import (
    CfnTemplateValidator,
    StandardValidator,
    _extend_key,
)


def _one(validator, value, instance, schema):
    yield from ()


def _two(validator, value, instance, schema):
    yield from ()


def test_extend_reuses_class_for_equal_inputs():
    first = CfnTemplateValidator({}).extend(validators={"a": _one})
    second = CfnTemplateValidator({}).extend(validators={"a": _one})
    assert first is second


def test_extend_new_class_when_any_input_changes():
    base = CfnTemplateValidator({})
    cls = base.extend(validators={"a": _one})
    assert base.extend(validators={"a": _two}) is not cls
    assert base.extend(validators={"b": _one}) is not cls
    assert (
        base.extend(
            validators={"a": _one},
            function_filter=FunctionFilter(add_cfn_lint_keyword=False),
        )
        is not cls
    )
    assert (
        base.extend(
            validators={"a": _one},
            function_filter=FunctionFilter(validate_dynamic_references=False),
        )
        is not cls
    )
    assert base.extend(validators={"a": _one}, fn_resolvers={"x": _one}) is not cls


def test_extend_key_covers_every_function_filter_field():
    function_filter = FunctionFilter()
    key = _extend_key({}, function_filter, {})
    assert len(key[2]) == len(fields(FunctionFilter))

    function_filter.group_functions = ["if"]
    assert _extend_key({}, function_filter, {}) != key


def test_extended_class_keeps_its_inputs():
    cls = CfnTemplateValidator({}).extend(
        validators={"a": _one},
        function_filter=FunctionFilter(add_cfn_lint_keyword=False),
        fn_resolvers={"x": _two},
    )
    validator = cls({})
    assert validator.validators["a"] is _one
    assert validator.fn_resolvers["x"] is _two
    assert validator.function_filter.add_cfn_lint_keyword is False


def test_extend_unhashable_input_is_not_cached():
    with patch.dict(validators_module._extend_cache, clear=True):
        cls = CfnTemplateValidator({}).extend(validators={"a": [1]})  # type: ignore
        assert cls({}).validators["a"] == [1]
        assert len(validators_module._extend_cache) == 0


def test_extend_without_function_filter_is_not_cached():
    with patch.dict(validators_module._extend_cache, clear=True):
        cls = StandardValidator({}, function_filter=None).extend(validators={})
        assert isinstance(cls({}).function_filter, FunctionFilter)
        assert len(validators_module._extend_cache) == 0


def test_extend_cache_is_bounded():
    with (
        patch.object(validators_module, "_EXTEND_CACHE_MAX", 2),
        patch.dict(validators_module._extend_cache, clear=True),
    ):
        base = CfnTemplateValidator({})
        first = base.extend(validators={"a": _one})
        base.extend(validators={"b": _one})
        base.extend(validators={"c": _one})
        assert len(validators_module._extend_cache) == 2
        # the oldest entry was dropped, so a new class is built
        assert base.extend(validators={"a": _one}) is not first
