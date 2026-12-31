"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.rules.custom import make_rule

_PREFIX = "AWS::S3::Bucket Tags LIST_CONTAINS"


@pytest.mark.parametrize(
    "tags,expected",
    [
        ([{"Key": "stage"}, {"Key": "service", "Value": {"Ref": "Name"}}], 0),
        ([{"Key": "service-name"}], 1),
        ([], 1),
        (["service"], 1),
        ({"Key": "service"}, 1),
        ({"Ref": "Tags"}, 0),
        ({"Ref": "AWS::NoValue"}, 1),
        (None, 1),
    ],
)
def test_list_contains(cfn, tags, expected):
    rule = make_rule(_PREFIX + ' {"Key":"service"}', 1)
    bucket = {"Type": "AWS::S3::Bucket"}
    if tags is not None:
        bucket["Properties"] = {"Tags": tags}
    cfn.template["Resources"] = {"Bucket": bucket, "Other": {"Type": "AWS::SNS::Topic"}}
    matches = list(rule.match(cfn))
    assert len(matches) == expected
    if matches:
        assert matches[0].path == ["Resources", "Bucket", "Properties", "Tags"]


def test_list_contains_requires_one_matching_item(cfn):
    rule = make_rule(
        "AWS::EC2::LaunchTemplate LaunchTemplateData.TagSpecifications.Tags "
        'LIST_CONTAINS {"Key": "service", "Value": "a WARN b"} WARN "Missing service"',
        2,
    )
    tags = [{"Key": "service", "Value": "b"}, {"Key": "stage", "Value": "a WARN b"}]
    properties = {"LaunchTemplateData": {"TagSpecifications": [{"Tags": tags}]}}
    cfn.template["Resources"] = {
        "Launch": {"Type": "AWS::EC2::LaunchTemplate", "Properties": properties}
    }
    matches = list(rule.match(cfn))
    assert rule.id == "W9002"
    assert len(matches) == 1
    assert matches[0].path[-4:] == [
        "LaunchTemplateData",
        "TagSpecifications",
        0,
        "Tags",
    ]
    assert matches[0].message == "Missing service"

    tags[0]["Value"] = "a WARN b"
    assert list(rule.match(cfn)) == []


@pytest.mark.parametrize(
    "value", ["", "[]", "null", "{bad}", '{"Key":"service"} extra']
)
def test_list_contains_invalid_object(cfn, value):
    rule = make_rule(f"{_PREFIX} {value}", 1)
    assert rule.id == "E9001"
    assert "JSON object" in rule.match(cfn)[0].message
