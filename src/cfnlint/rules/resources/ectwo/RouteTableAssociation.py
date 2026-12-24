"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import defaultdict
from itertools import permutations
from typing import Any, Iterator

from cfnlint._typing import RuleMatches
from cfnlint.rules import CloudFormationLintRule, RuleMatch
from cfnlint.template import Template


class RouteTableAssociation(CloudFormationLintRule):
    """Check only one route table association defined per subnet"""

    id = "E3022"
    shortdesc = "Resource SubnetRouteTableAssociation Properties"
    description = "Validate there is only one SubnetRouteTableAssociation per subnet"
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-ec2-subnet-route-table-assoc.html"
    tags = ["resources", "ec2", "subnet", "route table"]

    def _get_subnet(self, subnet_id: Any) -> str | None:
        """Get a string that identifies the subnet, if there is one"""
        if isinstance(subnet_id, dict) and len(subnet_id) == 1:
            subnet_id = subnet_id.get("Ref", subnet_id.get("Fn::GetAtt"))
            if isinstance(subnet_id, list) and all(
                isinstance(part, str) for part in subnet_id
            ):
                return ".".join(subnet_id)
        return subnet_id if isinstance(subnet_id, str) else None

    def _get_subnets(
        self, cfn: Template, resource: Any
    ) -> Iterator[tuple[str, dict[str, bool]]]:
        """Get the subnets of an association and the conditions for each"""
        properties = resource.get("Properties")
        if not isinstance(properties, dict):
            return

        condition = resource.get("Condition")
        for scenario in cfn.get_object_without_conditions(properties, ["SubnetId"]):
            conditions = scenario["Scenario"] or {}
            if isinstance(condition, str):
                # there is no association when its own condition is false
                if not conditions.get(condition, True):
                    continue
                conditions = {**conditions, condition: True}
            subnet = self._get_subnet(scenario["Object"].get("SubnetId"))
            if subnet is not None:
                yield subnet, conditions

    def match(self, cfn: Template) -> RuleMatches:
        """Check SubnetRouteTableAssociation Resource Properties"""

        associations: defaultdict[str, list[tuple[str, dict[str, bool]]]] = defaultdict(
            list
        )
        for name, resource in cfn.get_resources(
            ["AWS::EC2::SubnetRouteTableAssociation"]
        ).items():
            for subnet, conditions in self._get_subnets(cfn, resource):
                associations[subnet].append((name, conditions))

        matches = []
        for same_subnet in associations.values():
            # a dict for the other names, to list each one once and in order
            duplicates: defaultdict[str, dict[str, None]] = defaultdict(dict)
            for (name, conditions), (other, others) in permutations(same_subnet, 2):
                # the other association exists whenever this one does
                if other != name and others.items() <= conditions.items():
                    duplicates[name][other] = None

            for name, other_names in duplicates.items():
                matches.append(
                    RuleMatch(
                        ["Resources", name, "Properties", "SubnetId"],
                        f"SubnetId in {name} is also associated with "
                        f"{', '.join(other_names)}",
                    )
                )

        return matches
