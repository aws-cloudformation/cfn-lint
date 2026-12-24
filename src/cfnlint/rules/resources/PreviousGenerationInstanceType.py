"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import regex as re

from cfnlint._typing import RuleMatches
from cfnlint.rules import CloudFormationLintRule, RuleMatch
from cfnlint.template import Template


class PreviousGenerationInstanceType(CloudFormationLintRule):
    id = "I3100"
    shortdesc = "Checks for legacy instance type generations"
    description = "New instance type generations increase performance and decrease cost"
    source_url = "https://aws.amazon.com/ec2/previous-generation/"
    tags = ["resources", "ec2", "rds", "elasticcache", "elasticsearch"]

    def match(self, cfn: Template) -> RuleMatches:
        matches = []
        for resource_type, property_type in [
            ("AWS::AutoScaling::LaunchConfiguration", "InstanceType"),
            ("AWS::EC2::CapacityReservation", "InstanceType"),
            ("AWS::EC2::Host", "InstanceType"),
            ("AWS::EC2::Instance", "InstanceType"),
            ("AWS::RDS::DBInstance", "DBInstanceClass"),
            ("AWS::ElastiCache::CacheCluster", "CacheNodeType"),
            ("AWS::ElastiCache::GlobalReplicationGroup", "CacheNodeType"),
            ("AWS::ElastiCache::ReplicationGroup", "CacheNodeType"),
        ]:
            for resource_name, resource in cfn.get_resources([resource_type]).items():
                path = ["Properties", property_type]
                matches.extend(self._check_instance_type(resource_name, resource, path))

        for resource_type, top_level_property_type, property_type in [
            (
                "AWS::EC2::EC2Fleet",
                "FleetLaunchTemplateOverridesRequest",
                "InstanceType",
            ),
            ("AWS::EC2::LaunchTemplate", "LaunchTemplateData", "InstanceType"),
            ("AWS::EC2::SpotFleet", "SpotFleetLaunchSpecification", "InstanceType"),
            ("AWS::OpenSearchService::Domain", "ClusterConfig", "InstanceType"),
            (
                "AWS::Elasticsearch::Domain",
                "ElasticsearchClusterConfig",
                "InstanceType",
            ),
        ]:
            for resource_name, resource in cfn.get_resources([resource_type]).items():
                path = ["Properties", top_level_property_type, property_type]
                matches.extend(self._check_instance_type(resource_name, resource, path))
        return matches

    def _check_instance_type(self, resource_name, resource, path):
        instance_type = resource
        for key in path:
            if not isinstance(instance_type, dict):
                return
            instance_type = instance_type.get(key)

        if isinstance(
            instance_type, str
        ) and self.__is_previous_generation_instance_type(instance_type):
            yield RuleMatch(
                ["Resources", resource_name, *path],
                f"Upgrade previous generation instance type: {instance_type}",
            )

    def __is_previous_generation_instance_type(self, instance_type):
        return (
            re.search(
                r"(^|\.)([cmr][1-3]|cc2|cg1|cr1|g2|hi1|hs1|i2|t1)($|\.)", instance_type
            )
            is not None
        )
