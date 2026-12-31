"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.rules import CloudFormationLintRule, RuleMatch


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


class DomainClusterConfig(CloudFormationLintRule):
    """Check the cluster configuration of an OpenSearch domain"""

    id = "E3735"
    shortdesc = "Validate OpenSearch domain cluster configuration"
    description = (
        "'DedicatedMasterCount' must be greater than 2 and not 4 when "
        "dedicated master nodes are enabled. 'InstanceCount' must be a "
        "multiple of the number of Availability Zones when zone awareness "
        "uses two zones or Multi-AZ with Standby is enabled, so the data "
        "nodes can be distributed equally across the zones. OpenSearch "
        "Service rejects domains that break these rules."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-opensearchservice-domain.html"
    tags = ["resources", "opensearch"]

    def __init__(self) -> None:
        """Init"""
        super().__init__()
        self.resource_property_types.append("AWS::OpenSearchService::Domain")

    def match_resource_properties(
        self, properties: dict[str, Any], _, path: list[Any], cfn: Any
    ) -> list[RuleMatch]:
        """Check CloudFormation Properties"""
        matches: list[RuleMatch] = []
        if not isinstance(properties, dict):
            return matches

        cluster_config = properties.get("ClusterConfig")
        if not isinstance(cluster_config, dict):
            return matches
        config_path = path + ["ClusterConfig"]

        if _as_bool(cluster_config.get("DedicatedMasterEnabled")) is True:
            master_count = _as_int(cluster_config.get("DedicatedMasterCount"))
            if master_count is not None and (master_count <= 2 or master_count == 4):
                matches.append(
                    RuleMatch(
                        config_path + ["DedicatedMasterCount"],
                        "'DedicatedMasterCount' must be greater than 2 and "
                        "not 4 when 'DedicatedMasterEnabled' is true",
                    )
                )

        zone_count = self._zone_count(cluster_config)
        instance_count = _as_int(cluster_config.get("InstanceCount"))
        if (
            zone_count is not None
            and instance_count is not None
            and instance_count % zone_count != 0
        ):
            matches.append(
                RuleMatch(
                    config_path + ["InstanceCount"],
                    f"'InstanceCount' must be a multiple of {zone_count} "
                    "when zone awareness is enabled for "
                    f"{zone_count} Availability Zones",
                )
            )

        return matches

    def _zone_count(self, cluster_config: dict[str, Any]) -> int | None:
        """Number of zones the data nodes must divide equally across

        Multi-AZ with Standby always spans three zones with the data
        equally distributed in each zone. Two-zone deployments must use
        an even number of data nodes. For three zones without standby
        AWS only recommends a multiple of three, so uneven counts are
        left alone. Returns None when the count cannot be proven or no
        equal distribution is required.
        """
        if _as_bool(cluster_config.get("MultiAZWithStandbyEnabled")) is True:
            return 3

        if _as_bool(cluster_config.get("ZoneAwarenessEnabled")) is not True:
            return None

        zone_config = cluster_config.get("ZoneAwarenessConfig")
        if zone_config is None:
            # AvailabilityZoneCount defaults to 2 when zone awareness
            # is enabled.
            return 2
        if not isinstance(zone_config, dict):
            return None
        if any(key == "Ref" or key.startswith("Fn::") for key in zone_config):
            return None
        if "AvailabilityZoneCount" not in zone_config:
            return 2
        if _as_int(zone_config.get("AvailabilityZoneCount")) == 2:
            return 2
        return None
