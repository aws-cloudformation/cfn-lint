"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import copy
import dataclasses
import pickle
from collections import deque

import pytest

from cfnlint.context import Context, Path, create_context_for_template
from cfnlint.template import Template


def _slow_evolve(context: Context, **kwargs) -> Context:
    if "ref_values" in kwargs:
        ref_values = context.ref_values.copy()
        ref_values.update(kwargs["ref_values"])
        kwargs["ref_values"] = ref_values
    for f in dataclasses.fields(Context):
        if f.init:
            kwargs.setdefault(f.name, getattr(context, f.name))
    return Context(**kwargs)


@pytest.fixture
def context():
    cfn = Template(
        "",
        {
            "Resources": {
                "Module": {"Type": "My::Module::MODULE"},
                "Bucket": {"Type": "AWS::S3::Bucket"},
            }
        },
        regions=["us-east-1"],
    )
    return create_context_for_template(cfn)


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"strict_types": False},
        {"path": Path(path=deque(["Resources"]))},
        {"ref_values": {"Foo": "Bar"}},
        {"regions": ["us-west-2"], "is_resolved_value": True},
    ],
)
def test_context_evolve_matches_init(context, kwargs):
    expected = _slow_evolve(context, **copy.copy(kwargs))
    result = context.evolve(**kwargs)
    assert result == expected
    assert type(result) is Context
    for f in dataclasses.fields(Context):
        assert getattr(result, f.name) == getattr(expected, f.name)


def test_context_evolve_is_frozen_and_does_not_change_source(context):
    result = context.evolve(strict_types=False)
    assert context.strict_types is True
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.strict_types = True  # type: ignore[misc]


def test_context_evolve_merges_ref_values(context):
    first = context.evolve(ref_values={"A": 1})
    second = first.evolve(ref_values={"B": 2})
    assert second.ref_values == {"A": 1, "B": 2}
    assert first.ref_values == {"A": 1}
    assert second.ref_values is not first.ref_values


def test_context_evolve_drops_cached_properties(context):
    assert context.module_names == ("Module",)
    assert context.evolve(resources={}).module_names == ()
    assert "module_names" not in context.evolve().__dict__


def test_context_evolve_unknown_argument(context):
    with pytest.raises(TypeError):
        context.evolve(not_a_field=True)


def test_context_evolve_subclass_uses_init():
    calls = []

    @dataclasses.dataclass(frozen=True)
    class SubContext(Context):
        def __post_init__(self):
            calls.append(self)

    result = SubContext().evolve(strict_types=False)
    assert type(result) is SubContext
    assert len(calls) == 2


def test_context_evolve_copy(context):
    result = Context().evolve(strict_types=False, ref_values={"A": "B"})
    assert copy.copy(result) == result
    assert copy.deepcopy(result) == result


def test_context_evolve_pickles_like_init():
    # Transforms holds per instance lru_cache wrappers, so a Context
    # can't be pickled either way; the copy must not change that.
    def outcome(value):
        try:
            return pickle.loads(pickle.dumps(value)) == value
        except Exception as e:
            return type(e)

    assert outcome(Context().evolve(strict_types=False)) == outcome(
        Context(strict_types=False)
    )


def test_path_descend_matches_init():
    path = Path(
        path=deque(["Resources"]),
        value_path=deque(["Parameters"]),
        cfn_path=deque(["Resources"]),
    )
    result = path.descend(path="Bucket", cfn_path="AWS::S3::Bucket")
    assert result == Path(
        path=deque(["Resources", "Bucket"]),
        value_path=deque(["Parameters"]),
        cfn_path=deque(["Resources", "AWS::S3::Bucket"]),
    )
    # the source is not changed and unchanged values are shared
    assert path.path == deque(["Resources"])
    assert result.value_path is path.value_path
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.path = deque()  # type: ignore[misc]


def test_path_descend_zero_and_errors():
    assert Path().descend(path=0).path == deque([0])
    with pytest.raises(ValueError):
        Path().descend(cfn_path="Fn::If")
    with pytest.raises(ValueError):
        Path().descend(cfn_path=1)
    with pytest.raises(TypeError):
        Path().descend(not_a_field="x")


def test_path_descend_subclass_uses_init():
    @dataclasses.dataclass(frozen=True)
    class SubPath(Path):
        pass

    result = SubPath().descend(path="A")
    assert type(result) is SubPath
    assert result.path == deque(["A"])


def test_path_descend_copy_and_pickle():
    result = Path().descend(path="A", cfn_path="B")
    assert copy.deepcopy(result) == result
    assert pickle.loads(pickle.dumps(result)) == result
