"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class ClusterNumberOfBrokerNodes(CfnLintKeyword):
    id = "E3737"
    shortdesc = "MSK NumberOfBrokerNodes must be a multiple of the client subnets"
    description = (
        "Check that NumberOfBrokerNodes in an AWS::MSK::Cluster is a "
        "multiple of the number of subnets in "
        "BrokerNodeGroupInfo.ClientSubnets. Amazon MSK distributes "
        "broker nodes evenly over the Availability Zones of the client "
        "subnets, so the total number of broker nodes must be a "
        "multiple of the number of Availability Zones. MSK rejects "
        "the cluster at create time when it is not."
    )
    source_url = (
        "https://docs.aws.amazon.com/msk/latest/developerguide/"
        "msk-update-broker-count.html"
    )
    tags = ["resources", "msk"]

    def __init__(self) -> None:
        super().__init__(
            [
                "Resources/AWS::MSK::Cluster/Properties",
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        nodes = instance.get("NumberOfBrokerNodes")
        # bool is a subclass of int and is never a valid broker count
        if isinstance(nodes, bool):
            return
        if isinstance(nodes, str) and nodes.isdigit():
            nodes = int(nodes)
        if not isinstance(nodes, int):
            return

        broker_node_group_info = instance.get("BrokerNodeGroupInfo")
        if not isinstance(broker_node_group_info, dict):
            return

        client_subnets = broker_node_group_info.get("ClientSubnets")
        if not isinstance(client_subnets, list) or not client_subnets:
            return

        # A conditional or generated entry can change the number of
        # subnets at deploy time, so the count is not known statically.
        # References still count as one subnet each.
        for subnet in client_subnets:
            if isinstance(subnet, dict) and any(
                key == "Fn::If" or key.startswith("Fn::ForEach") for key in subnet
            ):
                return

        if nodes % len(client_subnets) != 0:
            yield ValidationError(
                f"'NumberOfBrokerNodes' ({nodes}) must be a multiple of the "
                f"number of client subnets ({len(client_subnets)}) in "
                "'BrokerNodeGroupInfo'",
                path=["NumberOfBrokerNodes"],
            )
