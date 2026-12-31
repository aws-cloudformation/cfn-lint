"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import random

import pytest

from cfnlint._graph import MultiDiGraph, NoCycleError
from cfnlint.graph import Graph
from cfnlint.template import Template


def _random_graphs(count=400):
    rng = random.Random(1234)
    for _ in range(count):
        size = rng.randint(1, 14)
        nodes = [f"n{i}" for i in range(size)]
        graph = MultiDiGraph()
        for node in nodes:
            graph.add_node(node, type="Resource")
        for _ in range(rng.randint(0, size * 2)):
            graph.add_edge(rng.choice(nodes), rng.choice(nodes), label="Ref")
        yield graph


def _to_networkx(graph):
    import networkx

    nx_graph = networkx.MultiDiGraph()
    for node, attrs in graph.nodes.items():
        nx_graph.add_node(node, **attrs)
    for u, v, key, attrs in graph.edges(keys=True, data=True):
        nx_graph.add_edge(u, v, key, **attrs)
    return nx_graph


def test_matches_networkx_on_random_graphs():
    networkx = pytest.importorskip("networkx")
    for graph in _random_graphs():
        nx_graph = _to_networkx(graph)

        assert {frozenset(c) for c in graph.strongly_connected_components()} == {
            frozenset(c) for c in networkx.strongly_connected_components(nx_graph)
        }
        for node in graph.nodes:
            assert sorted(graph.predecessors(node)) == sorted(
                nx_graph.predecessors(node)
            )
            assert list(graph.successors(node)) == list(nx_graph.successors(node))
            assert sorted(graph.in_edges(node)) == sorted(nx_graph.in_edges(node))
            assert sorted(graph.out_edges(node, keys=True)) == sorted(
                nx_graph.out_edges(node, keys=True)
            )
            assert sorted(graph.in_edges(node, keys=True, data=True)) == sorted(
                nx_graph.in_edges(node, keys=True, data=True)
            )
            try:
                expected = networkx.find_cycle(nx_graph, node)
            except networkx.NetworkXNoCycle:
                with pytest.raises(NoCycleError):
                    graph.find_cycle(node)
            else:
                assert graph.find_cycle(node) == expected


def test_edge_keys_and_removal():
    graph = MultiDiGraph()
    assert graph.add_edge("a", "b", x=1) == 0
    assert graph.add_edge("a", "b", x=2) == 1
    assert graph.has_edge("a", "b")
    assert not graph.has_edge("b", "a")
    graph.remove_edge("a", "b", 0)
    assert list(graph.edges(keys=True, data=True)) == [("a", "b", 1, {"x": 2})]
    assert graph.add_edge("a", "b", x=3) == 2
    assert graph.get_edge_data("a", "b", 1) == {"x": 2}
    assert graph.get_edge_data("a", "b", 9, "d") == "d"
    assert graph.get_edge_data("b", "a") is None
    assert list(graph.in_edges("missing")) == []
    assert list(graph.out_edges("missing")) == []
    assert set(graph.get_edge_data("a", "b")) == {1, 2}
    clone = graph.copy()
    graph.remove_edge("a", "b", 1)
    graph.remove_edge("a", "b", 2)
    assert not graph.has_edge("a", "b")
    assert list(graph.predecessors("b")) == []
    assert len(list(clone.edges)) == 2


def test_deep_chain_does_not_recurse():
    graph = MultiDiGraph()
    size = 5000
    for i in range(size):
        graph.add_edge(i, (i + 1) % size)
    assert [len(c) for c in graph.strongly_connected_components()] == [size]
    assert len(graph.find_cycle(0)) == size


def _template():
    return Template(
        "",
        {
            "Resources": {
                "A": {"Type": "AWS::SNS::Topic", "DependsOn": "B"},
                "B": {"Type": "AWS::SNS::Topic", "Properties": {"Id": {"Ref": "A"}}},
            }
        },
    )


def test_drawing_with_networkx():
    pytest.importorskip("networkx")
    pytest.importorskip("pydot")
    dot = Graph(_template()).to_dot_string()
    assert dot.startswith('digraph "template"')
    assert "A -> B" in dot


def test_drawing_without_networkx(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "networkx" or name.startswith("networkx."):
            raise ImportError("no networkx")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    with pytest.raises(ImportError, match=r"cfn-lint\[graph\]"):
        Graph(_template()).to_dot_string()
