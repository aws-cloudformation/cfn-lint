"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.ectwo.SecurityGroupProtocolsAndPortsInclusive import (
    SecurityGroupProtocolsAndPortsInclusive,
)


@pytest.fixture(scope="module")
def rule():
    rule = SecurityGroupProtocolsAndPortsInclusive()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {
                "IpProtocol": -1,
            },
            [],
        ),
        (
            {
                "IpProtocol": 9,
            },
            [],
        ),
        (
            [],  # wrong type
            [],
        ),
        (
            {
                "IpProtocol": "icmpv6",
                "FromPort": -1,
                "ToPort": -1,
            },
            [],
        ),
        (
            {
                "IpProtocol": "TCP",
                "FromPort": 443,
                "ToPort": 443,
            },
            [],
        ),
        (
            {
                "IpProtocol": "tcp",
                "FromPort": 1,
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'tcp'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "tcp", "FromPort": 1},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "TCP",
                "FromPort": 443,
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'TCP'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "TCP", "FromPort": 443},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "UDP",
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'UDP'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "UDP"},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "ICMP",
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'ICMP'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "ICMP"},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "icmpv6",
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'icmpv6'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "icmpv6"},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "ICMPv6",
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 'ICMPv6'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "ICMPv6"},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": 58,
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value 58",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": 58},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
        (
            {
                "IpProtocol": "58",
            },
            [
                ValidationError(
                    "['FromPort', 'ToPort'] are required properties "
                    "when using 'IpProtocol' value '58'",
                    rule=SecurityGroupProtocolsAndPortsInclusive(),
                    path=deque([]),
                    instance={"IpProtocol": "58"},
                    validator="required",
                    validator_value=["FromPort", "ToPort"],
                    schema_path=deque(["then", "required"]),
                )
            ],
        ),
    ],
)
def test_backup_lifecycle(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
