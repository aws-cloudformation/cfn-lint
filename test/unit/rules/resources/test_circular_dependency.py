"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint.rules.resources.CircularDependency import (
    CircularDependency,  # pylint: disable=E0401
)


class TestRulesRefCircular(BaseRuleTestCase):
    """Test Rules Get Att"""

    def setUp(self):
        """Setup"""
        super(TestRulesRefCircular, self).setUp()
        self.collection.register(CircularDependency())

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        err_count = 6
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency.yaml", err_count
        )

    def test_file_negative_fngetatt(self):
        """Test failure"""
        err_count = 9
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_2.yaml",
            err_count,
        )

    def test_file_negative_shared_ref_equals(self):
        """Test failure with conditions comparing two Refs"""
        err_count = 2
        self.helper_file_negative(
            "test/fixtures/templates/bad/"
            "resources_circular_dependency_shared_ref_equals.yaml",
            err_count,
        )

    def test_file_negative_dependson(self):
        """Test failure with DependsOn"""
        err_count = 2
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_dependson.yaml",
            err_count,
        )


def _cycles(resources):
    from cfnlint._graph import NoCycleError
    from cfnlint.graph import Graph
    from cfnlint.template import Template

    cfn = Template("", {"Resources": resources})
    graph = Graph(cfn)
    # reference behavior: find_cycle from every resource
    expected = []
    for name in cfn.template["Resources"]:
        try:
            for edge in graph.internal_graph.find_cycle(name):
                if edge not in expected:
                    expected.append(edge)
        except NoCycleError:
            pass
    return graph.get_cycles(cfn), expected


def _res(name, depends=None):
    r = {"Type": "AWS::SNS::Topic"}
    if depends:
        r["DependsOn"] = depends
    return name, r


def test_get_cycles_matches_per_resource_search():
    resources = dict(
        [
            _res("Chain1", "Chain2"),
            _res("Chain2", "Chain3"),
            _res("Chain3"),
            _res("Self", "Self"),
            _res("A", "B"),
            _res("B", "C"),
            _res("C", "A"),
            _res("FeedsCycle", "A"),
            _res("Other", ["Chain1", "FeedsCycle"]),
        ]
    )
    actual, expected = _cycles(resources)
    assert actual == expected
    assert len(actual) == 4


def test_get_cycles_none():
    resources = dict([_res("A", "B"), _res("B", "C"), _res("C")])
    actual, expected = _cycles(resources)
    assert actual == expected == []
