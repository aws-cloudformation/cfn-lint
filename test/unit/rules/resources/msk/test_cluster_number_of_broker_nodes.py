"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.msk.ClusterNumberOfBrokerNodes import (
    ClusterNumberOfBrokerNodes,
)

SUBNETS_2 = ["subnet-11111111111111111", "subnet-22222222222222222"]
SUBNETS_3 = SUBNETS_2 + ["subnet-33333333333333333"]


def _instance(nodes, subnets):
    return {
        "NumberOfBrokerNodes": nodes,
        "BrokerNodeGroupInfo": {"ClientSubnets": subnets},
    }


def _error(nodes, subnets):
    return ValidationError(
        f"'NumberOfBrokerNodes' ({nodes}) must be a multiple of the "
        f"number of client subnets ({len(subnets)}) in "
        "'BrokerNodeGroupInfo'",
        path=deque(["NumberOfBrokerNodes"]),
    )


@pytest.fixture(scope="module")
def rule():
    rule = ClusterNumberOfBrokerNodes()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        # Valid: broker count is a multiple of the subnet count
        (_instance(6, SUBNETS_3), []),
        (_instance(3, SUBNETS_3), []),
        (_instance(4, SUBNETS_2), []),
        (_instance("6", SUBNETS_3), []),
        (_instance(5, SUBNETS_2[:1]), []),
        # Valid: subnet entries may be references, they still count
        (_instance(4, [{"Ref": "SubnetA"}, {"Ref": "SubnetB"}]), []),
        # Skipped: values that cannot be resolved statically
        (_instance({"Ref": "BrokerNodes"}, SUBNETS_3), []),
        (_instance({"Fn::If": ["UseSix", 6, 3]}, SUBNETS_3), []),
        (_instance(4, {"Ref": "ClientSubnets"}), []),
        (
            _instance(
                4,
                SUBNETS_2
                + [{"Fn::If": ["UseThirdAz", SUBNETS_3[2], {"Ref": "AWS::NoValue"}]}],
            ),
            [],
        ),
        (
            {
                "NumberOfBrokerNodes": 4,
                "BrokerNodeGroupInfo": {"Ref": "BrokerNodeGroupInfo"},
            },
            [],
        ),
        # Skipped: missing or malformed values are other rules' concern
        ({"NumberOfBrokerNodes": 4}, []),
        ({"BrokerNodeGroupInfo": {"ClientSubnets": SUBNETS_3}}, []),
        (_instance(4, []), []),
        (_instance(True, SUBNETS_3), []),
        (_instance("four", SUBNETS_3), []),
        ([], []),
        # Invalid: broker count is not a multiple of the subnet count
        (_instance(4, SUBNETS_3), [_error(4, SUBNETS_3)]),
        (_instance(5, SUBNETS_2), [_error(5, SUBNETS_2)]),
        (_instance(2, SUBNETS_3), [_error(2, SUBNETS_3)]),
        (_instance("4", SUBNETS_3), [_error(4, SUBNETS_3)]),
        (
            _instance(3, [{"Ref": "SubnetA"}, {"Ref": "SubnetB"}]),
            [_error(3, SUBNETS_2)],
        ),
    ],
)
def test_cluster_number_of_broker_nodes(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
