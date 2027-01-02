"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint import lint

_OVERRIDES = [{"InstanceType": "t3.micro"}, {"InstanceRequirements": {}}]
_BY_ID = {
    "LaunchTemplateId": {"Ref": "LaunchTemplate"},
    "Version": {"Fn::GetAtt": ["LaunchTemplate", "LatestVersionNumber"]},
}
_LISTED = {"InstanceType": "m7a.large"}
_BY_NAME = {"LaunchTemplateName": "my-template", "Version": "1"}


def _group(spec, overrides):
    launch_template = {"LaunchTemplateSpecification": spec}
    if overrides is not None:
        launch_template["Overrides"] = overrides
    return {
        "Type": "AWS::AutoScaling::AutoScalingGroup",
        "Properties": {
            "MinSize": "1",
            "MaxSize": "1",
            "AvailabilityZones": ["us-west-1a"],
            "MixedInstancesPolicy": {"LaunchTemplate": launch_template},
        },
    }


@pytest.mark.parametrize(
    "groups,outputs,expected",
    [
        ([], {}, 1),
        ([_group(_BY_ID, _OVERRIDES)], {}, 0),
        ([_group(_BY_NAME, _OVERRIDES)], {}, 0),
        ([_group(_BY_ID, None)], {}, 1),
        ([_group(_BY_ID, [{"WeightedCapacity": "1"}])], {}, 1),
        ([_group(_BY_ID, _OVERRIDES), _group(_BY_ID, None)], {}, 1),
        ([_group(_BY_ID, _OVERRIDES), _group(_BY_NAME, None)], {}, 1),
        (
            [_group(_BY_ID, _OVERRIDES)],
            {"Id": {"Value": {"Fn::Sub": "${LaunchTemplate}"}}},
            1,
        ),
        ([_group(_BY_ID, [_LISTED, *_OVERRIDES])], {}, 1),
        ([_group(_BY_ID, _OVERRIDES), _group(_BY_ID, [_LISTED])], {}, 1),
        ([_group(_BY_ID, [{"InstanceType": {"Ref": "Type"}}])], {}, 1),
        (
            [
                _group(
                    _BY_ID,
                    [{"InstanceType": {"Fn::If": ["C", "m7a.large", "t3.micro"]}}],
                )
            ],
            {},
            1,
        ),
        (
            [
                _group(
                    _BY_ID,
                    [{"InstanceType": {"Fn::FindInMap": ["M", "a", "b"]}}],
                )
            ],
            {},
            1,
        ),
        (
            [
                _group(
                    _BY_ID,
                    [{"Fn::If": ["C", _LISTED, {"Ref": "AWS::NoValue"}]}],
                )
            ],
            {},
            1,
        ),
        ([_group(_BY_ID, {"Fn::If": ["C", [_LISTED], _OVERRIDES]})], {}, 1),
    ],
)
def test_launch_template_instance_type(groups, outputs, expected):
    template = {
        "Parameters": {"Type": {"Type": "String", "Default": "m7a.large"}},
        "Conditions": {"C": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-1"]}},
        "Mappings": {"M": {"a": {"b": "m7a.large"}}},
        "Resources": {
            "LaunchTemplate": {
                "Type": "AWS::EC2::LaunchTemplate",
                "Properties": {
                    "LaunchTemplateName": "my-template",
                    "LaunchTemplateData": {"InstanceType": "m7a.large"},
                },
            },
            **{f"Group{i}": group for i, group in enumerate(groups)},
        },
        "Outputs": outputs,
    }

    matches = lint(str(template), regions=["us-west-1"])

    assert len([m for m in matches if m.rule.id == "E3628"]) == expected
