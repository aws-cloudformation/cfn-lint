"""
Copyright 2019 Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any, Dict

import jsonpatch

from cfnlint.schema._getatts import AttributeDict, GetAtts
from cfnlint.schema._ref import Ref
from cfnlint.schema.resolver import RefResolver

# Can't use a dataclass because its hard to parse in json
# with optional fields without addtional help

# The enhanced schemas assign ipv4-network/ipv6-network by property name
# (CidrBlock, CidrIp, DestinationCidrBlock, and similar). The service
# canonicalises a CIDR with host bits set instead of rejecting it only
# for the types below, verified by deploy, so those usages are relaxed
# to the non-strict formats at load time. Every other type keeps the
# strict formats because it rejects host bits (for example
# AWS::EC2::PrefixList, AWS::Route53::CidrCollection and
# AWS::EC2::TrafficMirrorFilterRule). Add a type here only after a
# deploy shows it accepts host bits. Once the enhanced schemas assign the
# non-strict formats directly, this rewrite can be removed.
_NON_STRICT_NETWORK_TYPES = frozenset(
    {
        "AWS::EC2::LocalGatewayRoute",
        "AWS::EC2::NetworkAclEntry",
        "AWS::EC2::Route",
        "AWS::EC2::SecurityGroup",
        "AWS::EC2::SecurityGroupEgress",
        "AWS::EC2::SecurityGroupIngress",
        "AWS::EC2::Subnet",
        "AWS::EC2::SubnetCidrBlock",
        "AWS::EC2::VPC",
        "AWS::EC2::VPCCidrBlock",
        "AWS::FMS::Policy",
        "AWS::RDS::DBSecurityGroup",
        "AWS::RDS::DBSecurityGroupIngress",
        "AWS::Redshift::ClusterSecurityGroupIngress",
    }
)
_NON_STRICT_NETWORK_FORMATS = {
    "ipv4-network": "ipv4-network-non-strict",
    "ipv6-network": "ipv6-network-non-strict",
}


def _relax_network_formats(node: Any) -> None:
    if isinstance(node, dict):
        fmt = node.get("format")
        if isinstance(fmt, str) and fmt in _NON_STRICT_NETWORK_FORMATS:
            node["format"] = _NON_STRICT_NETWORK_FORMATS[fmt]
        for value in node.values():
            _relax_network_formats(value)
    elif isinstance(node, list):
        for value in node:
            _relax_network_formats(value)


class Schema:
    def __init__(self, schema: dict[str, Any]) -> None:
        self._schema: dict[str, Any] = schema
        self._type_name: str = schema["typeName"]
        if self._type_name in _NON_STRICT_NETWORK_TYPES:
            _relax_network_formats(self._schema)
        self.resolver: RefResolver = RefResolver.from_schema(schema)
        self._getatts: GetAtts = GetAtts(self)
        self._ref: Ref = Ref(self)

    @property
    def type_name(self) -> str:
        """Return the type name of the schema"""
        return self._type_name

    @property
    def schema(self) -> Dict:
        """Return the JSON Schema version of the CFN Schema

        Args:
        Returns:
            Dict: the JSON schema representation of the CFN schema
        """
        return self._schema

    def patch(self, patches: list[Dict]) -> None:
        """Patches the schema file

        Args:
            patches: A list of JSON Patches
        Returns:
            None: Returns when the patches have been applied
        """
        jsonpatch.JsonPatch(patches).apply(self.schema, in_place=True)

    @property
    def get_atts(self) -> AttributeDict:
        """Get the valid GetAtts for this schema. Schemas are defined in property
            readOnlyProperties and we need to build definitions of those properties

        Args:
        Returns:
            dict[str, GetAtt]: Dict of keys with valid strings and the json schema
            object for the property
        """
        return self._getatts.attrs

    @property
    def ref(self) -> dict[str, Any]:
        return self._ref.ref
