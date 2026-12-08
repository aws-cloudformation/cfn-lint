"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

from cfnlint import ConfigMixIn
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

    def test_file_negative_dependson(self):
        """Test failure with DependsOn"""
        err_count = 2
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_dependson.yaml",
            err_count,
        )

    def test_file_positive_conditions(self):
        """Cycles that can never occur must not be reported"""
        self.helper_file_positive_template(
            "test/fixtures/templates/good/resources_circular_dependency_conditions.yaml"
        )

    def test_file_negative_conditions(self):
        """Cycles that can occur must still be reported"""
        err_count = 6
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_conditions.yaml",
            err_count,
        )

    def test_file_negative_region_gated(self):
        """Cycles through Condition-gated resources are still reported

        CloudFormation does not evaluate resource Conditions when
        building the dependency graph, so these cycles are rejected
        even in us-west-2, where the IsUsEast1 gate can never be true.
        """
        config = ConfigMixIn(
            include_experimental=True,
            include_checks=["I"],
            regions=["us-west-2"],
        )
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_region_gated.yaml",
            4,
            config,
        )

    def test_file_negative_conditions_other_region(self):
        """Fn::If region-gated cycles disappear outside their region,
        but DependsOn cycles to a gated target are still reported"""
        err_count = 4
        config = ConfigMixIn(
            include_experimental=True,
            include_checks=["I"],
            regions=["us-west-2"],
        )
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_conditions.yaml",
            err_count,
            config,
        )


def _cycles(resources):
    import networkx

    from cfnlint.graph import Graph
    from cfnlint.template import Template

    cfn = Template("", {"Resources": resources})
    graph = Graph(cfn)
    # reference behavior: find_cycle from every resource
    expected = []
    for name in cfn.template["Resources"]:
        try:
            for edge in networkx.find_cycle(graph.graph, name):
                if edge not in expected:
                    expected.append(edge)
        except networkx.NetworkXNoCycle:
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
