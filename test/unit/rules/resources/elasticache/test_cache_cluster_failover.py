"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.api import lint
from cfnlint.config import ManualArgs
from cfnlint.rules.resources.elasticache.CacheClusterFailover import (  # pylint: disable=E0401
    CacheClusterFailover,
)


class TestElasticCacheClusterFailover(BaseRuleTestCase):
    """Test ElasticCache CacheClusterFailover"""

    def setUp(self):
        """Setup"""
        super(TestElasticCacheClusterFailover, self).setUp()
        self.collection.register(CacheClusterFailover())
        self.success_templates = [
            "test/fixtures/templates/good/resources/elasticache/cache_cluster_failover.yaml"
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_artifact_failure(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/elasticache/cache_cluster_failover.yaml",
            5,
        )


@pytest.mark.parametrize(
    "num_cache_clusters,expected",
    [
        ("1", {"E3026"}),
        ("'1'", {"E3026"}),
        ("2", set()),
        ("'2'", set()),
        ("!Ref Number", set()),
        ("!If [Two, 2, !Ref Number]", set()),
        ("!If [Two, 2, 1]", {"E3026"}),
    ],
)
def test_num_cache_clusters(num_cache_clusters, expected):
    template = f"""
Parameters:
  Number: {{Type: Number, Default: 2}}
Conditions:
  Two: !Equals [!Ref Number, 2]
Resources:
  ParameterGroup:
    Type: AWS::ElastiCache::ParameterGroup
    Properties:
      CacheParameterGroupFamily: redis7
      Description: Cluster mode
      Properties: {{cluster-enabled: "yes"}}
  ReplicationGroup:
    Type: AWS::ElastiCache::ReplicationGroup
    Properties:
      ReplicationGroupDescription: Replication group
      Engine: redis
      CacheNodeType: cache.r6g.large
      CacheParameterGroupName: !Ref ParameterGroup
      AutomaticFailoverEnabled: true
      NumCacheClusters: {num_cache_clusters}
"""
    matches = lint(template, config=ManualArgs(regions=["us-east-1"]))
    assert {m.rule.id for m in matches} & {"E0002", "E3026"} == expected
