"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

import cfnlint.decode
from cfnlint.rules.resources.opensearch.DomainClusterConfig import (
    DomainClusterConfig,
)
from cfnlint.template import Template

GOOD_TEMPLATE = (
    "test/fixtures/templates/good/resources/opensearch/domain_cluster_config.yaml"
)
BAD_TEMPLATE = (
    "test/fixtures/templates/bad/resources/opensearch/domain_cluster_config.yaml"
)

MASTER_MESSAGE = (
    "'DedicatedMasterCount' must be greater than 2 and not 4 when "
    "'DedicatedMasterEnabled' is true"
)
TWO_ZONE_MESSAGE = (
    "'InstanceCount' must be a multiple of 2 when zone awareness is "
    "enabled for 2 Availability Zones"
)
THREE_ZONE_MESSAGE = (
    "'InstanceCount' must be a multiple of 3 when zone awareness is "
    "enabled for 3 Availability Zones"
)


@pytest.fixture(scope="module")
def rule():
    rule = DomainClusterConfig()
    yield rule


def _matches(rule, cluster_config):
    return rule.match_resource_properties(
        {"ClusterConfig": cluster_config},
        "AWS::OpenSearchService::Domain",
        ["Resources", "Domain", "Properties"],
        None,
    )


@pytest.mark.parametrize(
    "cluster_config,expected",
    [
        # Dedicated master count must be greater than 2 and not 4
        (
            {"DedicatedMasterEnabled": True, "DedicatedMasterCount": 4},
            [MASTER_MESSAGE],
        ),
        (
            {"DedicatedMasterEnabled": True, "DedicatedMasterCount": 2},
            [MASTER_MESSAGE],
        ),
        (
            {"DedicatedMasterEnabled": True, "DedicatedMasterCount": 1},
            [MASTER_MESSAGE],
        ),
        (
            {"DedicatedMasterEnabled": "true", "DedicatedMasterCount": "4"},
            [MASTER_MESSAGE],
        ),
        ({"DedicatedMasterEnabled": True, "DedicatedMasterCount": 3}, []),
        ({"DedicatedMasterEnabled": True, "DedicatedMasterCount": 5}, []),
        ({"DedicatedMasterEnabled": True}, []),
        # The count is ignored when dedicated masters are not enabled
        ({"DedicatedMasterEnabled": False, "DedicatedMasterCount": 4}, []),
        ({"DedicatedMasterCount": 4}, []),
        # Two zones require an even number of data nodes
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": 2},
            },
            [TWO_ZONE_MESSAGE],
        ),
        (
            {
                "InstanceCount": "3",
                "ZoneAwarenessEnabled": "true",
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": "2"},
            },
            [TWO_ZONE_MESSAGE],
        ),
        # AvailabilityZoneCount defaults to 2
        (
            {"InstanceCount": 3, "ZoneAwarenessEnabled": True},
            [TWO_ZONE_MESSAGE],
        ),
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {},
            },
            [TWO_ZONE_MESSAGE],
        ),
        (
            {
                "InstanceCount": 4,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": 2},
            },
            [],
        ),
        # Three zones without standby only recommend a multiple of three
        (
            {
                "InstanceCount": 20,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": 3},
            },
            [],
        ),
        # Multi-AZ with Standby distributes data equally across three zones
        (
            {
                "InstanceCount": 4,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": 3},
                "MultiAZWithStandbyEnabled": True,
            },
            [THREE_ZONE_MESSAGE],
        ),
        (
            {"InstanceCount": 6, "MultiAZWithStandbyEnabled": "true"},
            [],
        ),
        # No zone awareness, no equal distribution requirement
        ({"InstanceCount": 3}, []),
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": False,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": 2},
            },
            [],
        ),
        # Intrinsic values cannot be resolved and are left alone
        (
            {
                "DedicatedMasterEnabled": True,
                "DedicatedMasterCount": {"Ref": "MasterCount"},
            },
            [],
        ),
        (
            {
                "DedicatedMasterEnabled": {"Fn::If": ["UseMasters", True, False]},
                "DedicatedMasterCount": 4,
            },
            [],
        ),
        (
            {
                "InstanceCount": {"Ref": "NodeCount"},
                "ZoneAwarenessEnabled": True,
            },
            [],
        ),
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": {"Fn::If": ["UseZones", True, False]},
            },
            [],
        ),
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"Ref": "ZoneConfig"},
            },
            [],
        ),
        (
            {
                "InstanceCount": 3,
                "ZoneAwarenessEnabled": True,
                "ZoneAwarenessConfig": {"AvailabilityZoneCount": {"Ref": "ZoneCount"}},
            },
            [],
        ),
        ({}, []),
    ],
)
def test_match_resource_properties(cluster_config, expected, rule):
    matches = _matches(rule, cluster_config)

    assert [match.message for match in matches] == expected


def test_match_resource_properties_without_cluster_config(rule):
    assert (
        rule.match_resource_properties(
            {},
            "AWS::OpenSearchService::Domain",
            ["Resources", "Domain", "Properties"],
            None,
        )
        == []
    )
    assert _matches(rule, {"Ref": "ClusterConfig"}) == []


def _fixture_matches(rule, filename):
    template = cfnlint.decode.cfn_yaml.load(filename)
    cfn = Template(filename, template, ["us-east-1"], [])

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
    return matches


def test_good_fixture(rule):
    assert _fixture_matches(rule, GOOD_TEMPLATE) == []


def test_bad_fixture(rule):
    matches = _fixture_matches(rule, BAD_TEMPLATE)

    assert sorted(match.message for match in matches) == sorted(
        [MASTER_MESSAGE, TWO_ZONE_MESSAGE, THREE_ZONE_MESSAGE]
    )
