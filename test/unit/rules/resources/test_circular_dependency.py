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

    def test_file_negative_exclusive_conditions(self):
        """A cycle in one branch is reported despite a reference in an
        exclusive branch that hides it from the scenario list"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/"
            "resources_circular_dependency_exclusive_conditions.yaml",
            2,
        )

    def test_file_positive_exclusive_conditions(self):
        """Edges on mutually exclusive conditions cannot form a cycle"""
        self.helper_file_positive_template(
            "test/fixtures/templates/good/"
            "resources_circular_dependency_exclusive_conditions.yaml"
        )

    def test_file_positive_many_conditions(self):
        """Independent conditions must not consume the scenario cap and
        turn a satisfiable graph into a false positive"""
        self.helper_file_positive_template(
            "test/fixtures/templates/good/"
            "resources_circular_dependency_many_conditions.yaml"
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

    def test_file_negative_mixed_cycles(self):
        """A resource in both a ruled-out cycle and a real cycle
        still gets the real cycle reported; in us-east-1 both are"""
        err_count = 4
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_mixed_cycles.yaml",
            err_count,
        )

    def test_file_negative_mixed_cycles_other_region(self):
        """Outside us-east-1 only the unconditional cycle is reported"""
        err_count = 2
        config = ConfigMixIn(
            include_experimental=True,
            include_checks=["I"],
            regions=["us-west-2"],
        )
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_mixed_cycles.yaml",
            err_count,
            config,
        )

    def test_file_negative_mixed_cycles_tags_first(self):
        """Same template with Tags above RedrivePolicy: edge order
        must not change which cycles are reported"""
        err_count = 4
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_mixed_cycles_tags_first.yaml",
            err_count,
        )

    def test_file_negative_mixed_cycles_tags_first_other_region(self):
        """Tags-first variant outside us-east-1: same two matches"""
        err_count = 2
        config = ConfigMixIn(
            include_experimental=True,
            include_checks=["I"],
            regions=["us-west-2"],
        )
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources_circular_dependency_mixed_cycles_tags_first.yaml",
            err_count,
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
    from cfnlint._graph import NoCycleError
    from cfnlint.graph import Graph
    from cfnlint.template import Template

    cfn = Template("", {"Resources": resources})
    graph = Graph(cfn)
    # reference behavior: find_cycle from every resource
    expected = []
    for name in cfn.template["Resources"]:
        try:
            for edge in graph.graph.find_cycle(name):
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


def _queue(name, queue_name):
    return {name: {"Type": "AWS::SQS::Queue", "Properties": {"QueueName": queue_name}}}


def _rule_matches(template, regions=None):
    from cfnlint.template import Template

    return CircularDependency().match(Template("", template, regions))


def test_cycle_kept_when_condition_undefined():
    # The conditions engine cannot reason about unknown condition
    # names, so a cycle through an Fn::If on one must be kept.
    template = {
        "Resources": {
            **_queue(
                "A",
                {
                    "Fn::If": [
                        "NoSuchCondition",
                        {"Fn::Sub": "${B.QueueName}-a"},
                        "plain-a",
                    ]
                },
            ),
            **_queue("B", {"Fn::Sub": "${C.QueueName}-b"}),
            **_queue("C", {"Fn::Sub": "${A.QueueName}-c"}),
        }
    }
    matches = _rule_matches(template)
    assert [match.path for match in matches] == [
        ["Resources", "A"],
        ["Resources", "B"],
        ["Resources", "C"],
    ]


def test_cycle_silent_when_branches_contradict():
    # The opening and closing edges sit on opposite branches of the
    # same condition, so the search prunes the path and stays silent.
    template = {
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}
        },
        "Resources": {
            **_queue(
                "A",
                {
                    "Fn::If": [
                        "IsUsEast1",
                        {"Fn::Sub": "${B.QueueName}-a"},
                        "plain-a",
                    ]
                },
            ),
            **_queue("B", {"Fn::Sub": "${C.QueueName}-b"}),
            **_queue(
                "C",
                {
                    "Fn::If": [
                        "IsUsEast1",
                        "plain-c",
                        {"Fn::Sub": "${A.QueueName}-c"},
                    ]
                },
            ),
        },
    }
    assert _rule_matches(template) == []


def test_ruled_out_cycle_stays_quiet_despite_many_paths():
    # Every path back to S requires IsUsEast1 to be false, which is
    # impossible in us-east-1, so no path is realizable. The layered
    # graph offers 2**9 paths back. The old per-edge path search hit
    # its step cap here and kept the cycle; deciding the SCC once
    # from the scenarios stays quiet.
    layers = 9
    resources = {
        "S": {
            "Type": "AWS::SQS::Queue",
            "Properties": {"QueueName": "s"},
            "DependsOn": "T",
        }
    }

    def layer_ref(targets):
        sub = "-".join("${%s.QueueName}" % target for target in targets)
        return {"Fn::If": ["IsUsEast1", "plain", {"Fn::Sub": sub}]}

    resources["T"] = {
        "Type": "AWS::SQS::Queue",
        "Properties": {"QueueName": layer_ref(["L1a", "L1b"])},
    }
    for i in range(1, layers + 1):
        if i < layers:
            nxt = ["L%d%s" % (i + 1, s) for s in ("a", "b")]
        else:
            nxt = ["S"]
        for s in ("a", "b"):
            resources["L%d%s" % (i, s)] = {
                "Type": "AWS::SQS::Queue",
                "Properties": {"QueueName": layer_ref(nxt)},
            }
    template = {
        "Conditions": {
            "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}
        },
        "Resources": resources,
    }
    assert _rule_matches(template) == []


def test_cycle_reported_with_eight_flags_in_one_component():
    # Eight flags in one component need 2**8 condition scenarios,
    # more than the 128 build_scenarios enumerates. The truncated
    # enumeration must not hide the real cycle: with the defaults
    # NoneSet is true, so A and B reference each other. With seven
    # flags the scenarios fit in the cap and the cycle is reported
    # either way; this test pins the eight-flag case.
    template = {
        "Parameters": {
            "P%d" % i: {
                "Type": "String",
                "Default": "no",
                "AllowedValues": ["yes", "no"],
            }
            for i in range(8)
        },
        "Conditions": {
            **{
                "C%d" % i: {"Fn::Equals": [{"Ref": "P%d" % i}, "yes"]} for i in range(8)
            },
            "NoneSet": {
                "Fn::Not": [{"Fn::Or": [{"Condition": "C%d" % i} for i in range(8)]}]
            },
        },
        "Resources": {
            "A": {
                "Type": "AWS::SQS::Queue",
                "Properties": {
                    "Tags": [
                        {
                            "Key": "k%d" % i,
                            "Value": {
                                "Fn::If": [
                                    "C%d" % i,
                                    {"Ref": "B"},
                                    {"Fn::GetAtt": ["B", "Arn"]},
                                ]
                            },
                        }
                        for i in range(8)
                    ]
                },
            },
            "B": {
                "Type": "AWS::SQS::Queue",
                "Properties": {
                    "Tags": [
                        {
                            "Key": "k0",
                            "Value": {
                                "Fn::If": [
                                    "NoneSet",
                                    {"Fn::GetAtt": ["A", "Arn"]},
                                    "plain",
                                ]
                            },
                        }
                    ]
                },
            },
        },
    }
    matches = _rule_matches(template)
    # One match per cycle edge: 16 A -> B edges (Ref and GetAtt in
    # each of the eight tags) and 1 B -> A edge.
    assert len(matches) == 17
    assert {tuple(match.path) for match in matches} == {
        ("Resources", "A"),
        ("Resources", "B"),
    }


def _layered_template(n_resources, gate="region"):
    """Layered diamond template: S -> T -> L1a/L1b -> ... -> S.

    Every layer edge sits on the false branch of an Fn::If. With
    gate="region" the condition is IsUsEast1, always true in
    us-east-1, so the cycle can never occur. With gate="parameter"
    the condition compares a parameter against a value it need not
    take, so the cycle can occur.
    """
    layers = (n_resources - 2) // 2
    if gate == "region":
        template = {
            "Conditions": {
                "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]}
            }
        }
        condition = "IsUsEast1"
    else:
        template = {
            "Parameters": {
                "Mode": {
                    "Type": "String",
                    "Default": "layered",
                    "AllowedValues": ["plain", "layered"],
                }
            },
            "Conditions": {"UsePlain": {"Fn::Equals": [{"Ref": "Mode"}, "plain"]}},
        }
        condition = "UsePlain"

    def layer_ref(targets):
        sub = "-".join("${%s.QueueName}" % target for target in targets)
        return {"Fn::If": [condition, "plain", {"Fn::Sub": sub}]}

    resources = {
        "S": {
            "Type": "AWS::SQS::Queue",
            "Properties": {"QueueName": "s"},
            "DependsOn": "T",
        },
        "T": {
            "Type": "AWS::SQS::Queue",
            "Properties": {"QueueName": layer_ref(["L1a", "L1b"])},
        },
    }
    for i in range(1, layers + 1):
        if i < layers:
            nxt = ["L%d%s" % (i + 1, s) for s in ("a", "b")]
        else:
            nxt = ["S"]
        for s in ("a", "b"):
            resources["L%d%s" % (i, s)] = {
                "Type": "AWS::SQS::Queue",
                "Properties": {"QueueName": layer_ref(nxt)},
            }
    template["Resources"] = resources
    return template, 4 * layers + 1


def test_dense_layered_template_reports_real_cycle():
    # 30 resources, 57 cycle edges, realizable when the parameter
    # condition is false. The SCC decision must still report every
    # edge of the cycle.
    template, edge_count = _layered_template(30, gate="parameter")
    matches = _rule_matches(template)
    assert len(matches) == edge_count


def test_dense_layered_template_is_fast_and_quiet():
    # 300 resources, 2**149 paths back through the layers. The old
    # per-edge path search did not finish in 150s and the step cap
    # kept the ruled-out cycle; the SCC decision stays quiet in
    # well under a second.
    import time

    template, _ = _layered_template(300, gate="region")
    start = time.monotonic()
    matches = _rule_matches(template)
    elapsed = time.monotonic() - start
    assert matches == []
    assert elapsed < 20


def test_match_returns_no_matches_when_graph_is_none():
    from cfnlint.template import Template

    template = {
        "Resources": {
            **_queue("A", {"Fn::Sub": "${B.QueueName}-a"}),
            **_queue("B", {"Fn::Sub": "${A.QueueName}-b"}),
        }
    }
    cfn = Template("", template)
    cfn.graph = None
    assert CircularDependency().match(cfn) == []
