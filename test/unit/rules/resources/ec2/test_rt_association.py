"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.unit.rules import BaseRuleTestCase

import pytest

from cfnlint.api import lint
from cfnlint.rules.resources.ectwo.RouteTableAssociation import (
    RouteTableAssociation,  # pylint: disable=E0401
)


class TestPropertyRtAssociation(BaseRuleTestCase):
    """Test Route Table Association"""

    def setUp(self):
        """Setup"""
        super(TestPropertyRtAssociation, self).setUp()
        self.collection.register(RouteTableAssociation())

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/properties_rt_association.yaml", 5
        )


_TEMPLATE = """
Parameters:
  Env:
    Type: String
  Color:
    Type: String
  SubnetA:
    Type: String
  SubnetB:
    Type: String
  SubnetC:
    Type: String
Conditions:
  IsProd: !Equals [!Ref Env, prod]
  IsBlue: !Equals [!Ref Color, blue]
Resources:
  Network:
    Type: Custom::Network
    Properties:
      ServiceToken: arn:aws:lambda:us-east-1:123456789012:function:network
  First:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties:
      RouteTableId: rtb-0123456789abcdef0
      SubnetId: {first}
  Second:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties:
      RouteTableId: rtb-0123456789abcdef1
      SubnetId: {second}
"""


def _duplicates(template, first, second):
    template = template.replace("{first}", first).replace("{second}", second)
    matches = lint(template, regions=["us-east-1"])
    assert "E0002" not in [m.rule.id for m in matches]
    return [m.message for m in matches if m.rule.id == "E3022"]


_FIRST = "SubnetId in First is also associated with Second"
_SECOND = "SubnetId in Second is also associated with First"


@pytest.mark.parametrize(
    "first,second,expected",
    [
        (
            "!If [IsProd, !Ref SubnetA, !Ref SubnetB]",
            "!If [IsProd, !Ref SubnetB, !Ref SubnetA]",
            [],
        ),
        (
            "!If [IsProd, !Ref SubnetA, !Ref SubnetB]",
            "!If [IsProd, !Ref SubnetA, !Ref SubnetC]",
            [_FIRST, _SECOND],
        ),
        (
            "!Ref SubnetA",
            "!If [IsProd, !Ref SubnetB, !Ref SubnetA]",
            [_SECOND],
        ),
        (
            "!If [IsProd, !If [IsBlue, !Ref SubnetA, !Ref SubnetB], !Ref SubnetC]",
            "!If [IsProd, !Ref SubnetC, !If [IsBlue, !Ref SubnetA, !Ref SubnetB]]",
            [],
        ),
        (
            "!If [IsProd, !Ref SubnetA, !Ref SubnetB]",
            "!If [IsBlue, !If [IsProd, !Ref SubnetA, !Ref SubnetC], !Ref SubnetC]",
            [_SECOND],
        ),
        (
            "!GetAtt Network.Subnet",
            "{'Fn::GetAtt': Network.Subnet}",
            [_FIRST, _SECOND],
        ),
        ("[]", "[]", []),
        ("{'Fn::GetAtt': [Network]}", "{'Fn::GetAtt': 1}", []),
    ],
    ids=[
        "swapped branches",
        "same branch",
        "always and in one branch",
        "nested in different branches",
        "nested in the same branch",
        "GetAtt as a list and as a string",
        "lists",
        "malformed GetAtt",
    ],
)
def test_subnet_conditions(first, second, expected):
    assert _duplicates(_TEMPLATE, first, second) == expected


@pytest.mark.parametrize(
    "second,expected",
    [
        ("!If [IsProd, !Ref SubnetB, !Ref SubnetA]", []),
        ("!If [IsProd, !Ref SubnetA, !Ref SubnetB]", [_SECOND]),
        ("!If [IsBlue, !Ref SubnetB, !Ref SubnetA]", [_SECOND]),
    ],
    ids=[
        "never exists with the subnet",
        "always exists with the subnet",
        "exists with the subnet in one branch",
    ],
)
def test_resource_condition(second, expected):
    template = _TEMPLATE.replace("  Second:\n", "  Second:\n    Condition: IsProd\n")
    assert _duplicates(template, "!Ref SubnetA", second) == expected


def test_properties_not_an_object():
    template = _TEMPLATE.replace("{first}", "!Ref SubnetA")
    template = template[: template.index("  Second:\n")] + (
        "  Second:\n"
        "    Type: AWS::EC2::SubnetRouteTableAssociation\n"
        "    Properties: []\n"
    )
    assert _duplicates(template, "", "") == []
