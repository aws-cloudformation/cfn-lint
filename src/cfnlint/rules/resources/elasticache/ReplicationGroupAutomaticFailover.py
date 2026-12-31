"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.rules import CloudFormationLintRule, RuleMatch

# Sizing properties for cluster mode enabled replication groups. When one of
# these is present the group is sized by shards and replicas per shard, so
# NumCacheClusters does not decide whether a replica exists to promote.
_CLUSTER_SIZING_PROPERTIES = (
    "NumNodeGroups",
    "NodeGroupConfiguration",
    "ReplicasPerNodeGroup",
)

# Replication groups created from an existing primary, a snapshot or a global
# replication group inherit their node count, so a missing or single
# NumCacheClusters does not prove there is no replica.
_INHERITED_SIZING_PROPERTIES = (
    "PrimaryClusterId",
    "GlobalReplicationGroupId",
    "SnapshotName",
    "SnapshotArns",
)


def _as_bool(value: Any) -> bool | None:
    """Return the boolean a literal value represents, or None if unknown.

    CloudFormation accepts booleans written as strings, while intrinsic
    functions and other values cannot be resolved here.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
    return None


def _as_int(value: Any) -> int | None:
    """Return the integer a literal value represents, or None if unknown."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return None
    return None


class ReplicationGroupAutomaticFailover(CloudFormationLintRule):
    """Check automatic failover settings on a replication group"""

    id = "E3734"
    shortdesc = "Validate ElastiCache replication group automatic failover settings"
    description = (
        "Automatic failover must be enabled when 'MultiAZEnabled' is true or "
        "'ClusterMode' is 'enabled', and 'NumCacheClusters' must be at least "
        "2 when automatic failover is enabled so a replica can be promoted. "
        "ElastiCache rejects replication groups that break these rules."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-elasticache-replicationgroup.html"
    tags = ["resources", "elasticache"]

    def __init__(self) -> None:
        """Init"""
        super().__init__()
        self.resource_property_types.append("AWS::ElastiCache::ReplicationGroup")

    def match_resource_properties(
        self, properties: dict[str, Any], _, path: list[Any], cfn: Any
    ) -> list[RuleMatch]:
        """Check CloudFormation Properties"""
        matches: list[RuleMatch] = []
        if not isinstance(properties, dict):
            return matches

        failover = _as_bool(properties.get("AutomaticFailoverEnabled"))
        # AutomaticFailoverEnabled defaults to false, so an absent value is
        # only acceptable where failover is not required. A value that is
        # present but cannot be resolved is left alone.
        failover_missing = "AutomaticFailoverEnabled" not in properties
        failover_disabled = failover is False or failover_missing

        if _as_bool(properties.get("MultiAZEnabled")) is True and failover_disabled:
            matches.append(
                RuleMatch(
                    path + ["MultiAZEnabled"],
                    "'AutomaticFailoverEnabled' must be true when "
                    "'MultiAZEnabled' is true",
                )
            )

        cluster_mode = properties.get("ClusterMode")
        if (
            isinstance(cluster_mode, str)
            and cluster_mode.lower() == "enabled"
            and failover_disabled
        ):
            matches.append(
                RuleMatch(
                    path + ["ClusterMode"],
                    "'AutomaticFailoverEnabled' must be true when "
                    "'ClusterMode' is 'enabled'",
                )
            )

        if failover is True and self._needs_replica(properties):
            matches.append(
                RuleMatch(
                    path
                    + [
                        "NumCacheClusters"
                        if "NumCacheClusters" in properties
                        else "AutomaticFailoverEnabled"
                    ],
                    "'NumCacheClusters' must be at least 2 when "
                    "'AutomaticFailoverEnabled' is true",
                )
            )

        return matches

    def _needs_replica(self, properties: dict[str, Any]) -> bool:
        """Whether failover is enabled without a replica to promote"""
        cluster_mode = properties.get("ClusterMode")
        if isinstance(cluster_mode, str) and cluster_mode.lower() in (
            "enabled",
            "compatible",
        ):
            return False
        if any(name in properties for name in _CLUSTER_SIZING_PROPERTIES):
            return False
        if any(name in properties for name in _INHERITED_SIZING_PROPERTIES):
            return False

        if "NumCacheClusters" not in properties:
            # NumCacheClusters defaults to 1, leaving no replica.
            return True
        num_cache_clusters = _as_int(properties.get("NumCacheClusters"))
        return num_cache_clusters is not None and num_cache_clusters < 2
