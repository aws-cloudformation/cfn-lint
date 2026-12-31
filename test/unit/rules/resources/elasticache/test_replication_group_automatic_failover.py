"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

import cfnlint.decode
from cfnlint.rules.resources.elasticache.ReplicationGroupAutomaticFailover import (
    ReplicationGroupAutomaticFailover,
)
from cfnlint.template import Template

GOOD_TEMPLATE = (
    "test/fixtures/templates/good/resources/elasticache/"
    "replication_group_automatic_failover.yaml"
)
BAD_TEMPLATE = (
    "test/fixtures/templates/bad/resources/elasticache/"
    "replication_group_automatic_failover.yaml"
)

MULTI_AZ_MESSAGE = (
    "'AutomaticFailoverEnabled' must be true when 'MultiAZEnabled' is true"
)
CLUSTER_MODE_MESSAGE = (
    "'AutomaticFailoverEnabled' must be true when 'ClusterMode' is 'enabled'"
)
NUM_CLUSTERS_MESSAGE = (
    "'NumCacheClusters' must be at least 2 when 'AutomaticFailoverEnabled' is true"
)


@pytest.fixture(scope="module")
def rule():
    rule = ReplicationGroupAutomaticFailover()
    yield rule


def _matches(rule, properties):
    return rule.match_resource_properties(
        properties,
        "AWS::ElastiCache::ReplicationGroup",
        ["Resources", "Group", "Properties"],
        None,
    )


@pytest.mark.parametrize(
    "properties,expected",
    [
        # Multi-AZ requires automatic failover
        (
            {"MultiAZEnabled": True, "AutomaticFailoverEnabled": False},
            [MULTI_AZ_MESSAGE],
        ),
        ({"MultiAZEnabled": True}, [MULTI_AZ_MESSAGE]),
        (
            {"MultiAZEnabled": "true", "AutomaticFailoverEnabled": "false"},
            [MULTI_AZ_MESSAGE],
        ),
        (
            {
                "MultiAZEnabled": True,
                "AutomaticFailoverEnabled": True,
                "NumCacheClusters": 2,
            },
            [],
        ),
        ({"MultiAZEnabled": False, "AutomaticFailoverEnabled": False}, []),
        # Cluster mode enabled requires automatic failover
        (
            {"ClusterMode": "enabled", "AutomaticFailoverEnabled": False},
            [CLUSTER_MODE_MESSAGE],
        ),
        ({"ClusterMode": "enabled"}, [CLUSTER_MODE_MESSAGE]),
        (
            {
                "ClusterMode": "enabled",
                "AutomaticFailoverEnabled": True,
                "NumNodeGroups": 2,
                "ReplicasPerNodeGroup": 1,
            },
            [],
        ),
        ({"ClusterMode": "disabled", "AutomaticFailoverEnabled": False}, []),
        ({"ClusterMode": "compatible", "AutomaticFailoverEnabled": False}, []),
        # Automatic failover needs a replica to promote
        (
            {"AutomaticFailoverEnabled": True, "NumCacheClusters": 1},
            [NUM_CLUSTERS_MESSAGE],
        ),
        (
            {"AutomaticFailoverEnabled": True, "NumCacheClusters": "1"},
            [NUM_CLUSTERS_MESSAGE],
        ),
        ({"AutomaticFailoverEnabled": True}, [NUM_CLUSTERS_MESSAGE]),
        ({"AutomaticFailoverEnabled": True, "NumCacheClusters": 2}, []),
        ({"AutomaticFailoverEnabled": False, "NumCacheClusters": 1}, []),
        # Cluster mode sizing replaces NumCacheClusters
        (
            {
                "AutomaticFailoverEnabled": True,
                "NumNodeGroups": 2,
                "ReplicasPerNodeGroup": 1,
            },
            [],
        ),
        (
            {
                "AutomaticFailoverEnabled": True,
                "NodeGroupConfiguration": [{"NodeGroupId": "0001", "ReplicaCount": 1}],
            },
            [],
        ),
        ({"AutomaticFailoverEnabled": True, "ReplicasPerNodeGroup": 1}, []),
        # Restores, global secondaries and existing primaries inherit sizing
        ({"AutomaticFailoverEnabled": True, "PrimaryClusterId": "my-cluster"}, []),
        (
            {"AutomaticFailoverEnabled": True, "GlobalReplicationGroupId": "my-global"},
            [],
        ),
        ({"AutomaticFailoverEnabled": True, "SnapshotName": "my-snapshot"}, []),
        # Values that cannot be resolved are not checked
        ({"MultiAZEnabled": {"Ref": "MultiAz"}}, []),
        (
            {
                "MultiAZEnabled": True,
                "AutomaticFailoverEnabled": {"Ref": "Failover"},
            },
            [],
        ),
        ({"ClusterMode": {"Ref": "Mode"}}, []),
        (
            {
                "AutomaticFailoverEnabled": True,
                "NumCacheClusters": {"Ref": "NodeCount"},
            },
            [],
        ),
        (
            {
                "AutomaticFailoverEnabled": {"Fn::If": ["UseFailover", True, False]},
                "NumCacheClusters": 1,
            },
            [],
        ),
        ({}, []),
    ],
)
def test_match_resource_properties(properties, expected, rule):
    matches = _matches(rule, properties)

    assert [match.message for match in matches] == expected


def test_good_fixture(rule):
    template = cfnlint.decode.cfn_yaml.load(GOOD_TEMPLATE)
    cfn = Template(GOOD_TEMPLATE, template, ["us-east-1"], [])

    matches = []
    for name, resource in cfn.get_resources().items():
        matches.extend(
            rule.match_resource_properties(
                resource.get("Properties", {}),
                resource.get("Type"),
                ["Resources", name, "Properties"],
                cfn,
            )
        )

    assert matches == []


def test_bad_fixture(rule):
    template = cfnlint.decode.cfn_yaml.load(BAD_TEMPLATE)
    cfn = Template(BAD_TEMPLATE, template, ["us-east-1"], [])

    matches = []
    for name, resource in cfn.get_resources().items():
        matches.extend(
            rule.match_resource_properties(
                resource.get("Properties", {}),
                resource.get("Type"),
                ["Resources", name, "Properties"],
                cfn,
            )
        )

    assert sorted(match.message for match in matches) == sorted(
        [MULTI_AZ_MESSAGE, CLUSTER_MODE_MESSAGE, NUM_CLUSTERS_MESSAGE]
    )
