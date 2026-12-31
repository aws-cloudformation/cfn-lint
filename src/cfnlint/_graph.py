"""
A small directed multigraph with only what the lint path needs.

The layout and the method names follow networkx.MultiDiGraph so the
rules that read the template graph keep working unchanged.

Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any, Iterator

Node = Any


class NoCycleError(Exception):
    """No cycle was found"""


class _EdgeView:
    def __init__(self, graph: MultiDiGraph) -> None:
        self._graph = graph

    def __call__(
        self, nbunch: Node | None = None, keys: bool = False, data: bool = False
    ) -> Iterator[Any]:
        graph = self._graph
        nodes = graph._succ if nbunch is None else [nbunch]
        for u in nodes:
            if u not in graph._succ:
                continue
            for v, keydict in graph._succ[u].items():
                for key, attrs in keydict.items():
                    edge: tuple[Any, ...] = (u, v)
                    if keys:
                        edge += (key,)
                    if data:
                        edge += (attrs,)
                    yield edge

    def __iter__(self) -> Iterator[Any]:
        return self(keys=True)

    def data(self) -> Iterator[Any]:
        return self(data=True)


class MultiDiGraph:
    """Directed graph that allows self loops and parallel edges"""

    def __init__(self, name: str = "") -> None:
        self.graph: dict[str, Any] = {"name": name}
        self._node: dict[Node, dict[str, Any]] = {}
        # _succ[u][v][key] and _pred[v][u][key] share one attribute dict
        self._succ: dict[Node, dict[Node, dict[Node, dict[str, Any]]]] = {}
        self._pred: dict[Node, dict[Node, dict[Node, dict[str, Any]]]] = {}

    @property
    def nodes(self) -> dict[Node, dict[str, Any]]:
        return self._node

    @property
    def edges(self) -> _EdgeView:
        return _EdgeView(self)

    def add_node(self, node: Node, **attr: Any) -> None:
        if node not in self._node:
            self._succ[node] = {}
            self._pred[node] = {}
            self._node[node] = {}
        self._node[node].update(attr)

    def add_edge(self, u: Node, v: Node, key: Node | None = None, **attr: Any) -> Node:
        self.add_node(u)
        self.add_node(v)
        keydict = self._succ[u].get(v)
        if keydict is None:
            keydict = {}
            self._succ[u][v] = keydict
            self._pred[v][u] = keydict
        if key is None:
            key = len(keydict)
            while key in keydict:
                key += 1
        keydict.setdefault(key, {}).update(attr)
        return key

    def remove_edge(self, u: Node, v: Node, key: Node) -> None:
        keydict = self._succ[u][v]
        del keydict[key]
        if not keydict:
            del self._succ[u][v]
            del self._pred[v][u]

    def has_edge(self, u: Node, v: Node) -> bool:
        return v in self._succ.get(u, {})

    def get_edge_data(
        self, u: Node, v: Node, key: Node | None = None, default: Any = None
    ) -> Any:
        keydict = self._succ.get(u, {}).get(v)
        if keydict is None:
            return default
        if key is None:
            return keydict
        return keydict.get(key, default)

    def successors(self, node: Node) -> Iterator[Node]:
        return iter(self._succ[node])

    def predecessors(self, node: Node) -> Iterator[Node]:
        return iter(self._pred[node])

    def in_edges(
        self, node: Node, keys: bool = False, data: bool = False
    ) -> Iterator[Any]:
        for u, keydict in self._pred.get(node, {}).items():
            for key, attrs in keydict.items():
                edge: tuple[Any, ...] = (u, node)
                if keys:
                    edge += (key,)
                if data:
                    edge += (attrs,)
                yield edge

    def out_edges(
        self, node: Node, keys: bool = False, data: bool = False
    ) -> Iterator[Any]:
        return self.edges(node, keys=keys, data=data)

    def copy(self) -> MultiDiGraph:
        new = MultiDiGraph()
        new.graph = dict(self.graph)
        for node, attrs in self._node.items():
            new.add_node(node, **attrs)
        for u, v, key, attrs in self.edges(keys=True, data=True):
            new.add_edge(u, v, key, **attrs)
        return new

    def strongly_connected_components(self) -> Iterator[set[Node]]:
        """Tarjan's algorithm without recursion"""
        index: dict[Node, int] = {}
        low: dict[Node, int] = {}
        on_stack: set[Node] = set()
        stack: list[Node] = []
        counter = 0
        for root in self._node:
            if root in index:
                continue
            index[root] = low[root] = counter
            counter += 1
            stack.append(root)
            on_stack.add(root)
            work = [(root, iter(self._succ[root]))]
            while work:
                node, children = work[-1]
                advanced = False
                for child in children:
                    if child not in index:
                        index[child] = low[child] = counter
                        counter += 1
                        stack.append(child)
                        on_stack.add(child)
                        work.append((child, iter(self._succ[child])))
                        advanced = True
                        break
                    if child in on_stack:
                        low[node] = min(low[node], index[child])
                if advanced:
                    continue
                work.pop()
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[node])
                if low[node] == index[node]:
                    component = set()
                    while True:
                        member = stack.pop()
                        on_stack.discard(member)
                        component.add(member)
                        if member == node:
                            break
                    yield component

    def _edge_dfs(self, source: Node) -> Iterator[tuple[Node, Node, Any]]:
        """Edges in depth first order, same as networkx.edge_dfs"""
        visited_edges: set[tuple[Node, Node, Any]] = set()
        visited_nodes: set[Node] = set()
        edges: dict[Node, Iterator[Any]] = {}
        stack = [source]
        while stack:
            current = stack[-1]
            if current not in visited_nodes:
                edges[current] = self.edges(current, keys=True)
                visited_nodes.add(current)
            try:
                edge = next(edges[current])
            except StopIteration:
                stack.pop()
                continue
            if edge not in visited_edges:
                visited_edges.add(edge)
                stack.append(edge[1])
                yield edge

    def find_cycle(self, source: Node) -> list[tuple[Node, Node, Any]]:
        """Return a cycle reachable from source as (u, v, key) edges.

        Same result as networkx.find_cycle(graph, source) on a MultiDiGraph.
        Raises NoCycleError when there is none.
        """
        if source not in self._node:
            raise KeyError(source)
        edges: list[tuple[Node, Node, Any]] = []
        active_nodes = {source}
        previous_head = None
        for edge in self._edge_dfs(source):
            tail, head = edge[:2]
            if previous_head is not None and tail != previous_head:
                # backtracked: drop edges until one ends at the current tail
                while True:
                    try:
                        popped = edges.pop()
                    except IndexError:
                        edges = []
                        active_nodes = {tail}
                        break
                    active_nodes.remove(popped[1])
                    if edges and tail == edges[-1][1]:
                        break
            edges.append(edge)
            if head in active_nodes:
                for i, (tail, _, _) in enumerate(edges):
                    if tail == head:
                        return edges[i:]
            active_nodes.add(head)
            previous_head = head
        raise NoCycleError("No cycle found.")
