"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from test.unit.rules import BaseRuleTestCase
from unittest.mock import patch

import pytest

# ruff: noqa: E501
from cfnlint.api import ManualArgs, lint
from cfnlint.rules.resources.PrimaryIdentifiers import PrimaryIdentifiers
from cfnlint.template import Template


class TestPrimaryIdentifiers(BaseRuleTestCase):
    """Test base template"""

    def setUp(self):
        """Setup"""
        super(TestPrimaryIdentifiers, self).setUp()
        self.collection.register(PrimaryIdentifiers())
        self.success_templates = [
            "test/fixtures/templates/good/resources/primary_identifiers.yaml",
            "test/fixtures/templates/good/resources/"
            "primary_identifiers_project_membership.yaml",
        ]

    def test_file_positive(self):
        """Test Positive"""
        self.helper_file_positive()

    def test_file_negative_project_membership(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/"
            "primary_identifiers_project_membership.yaml",
            2,
        )

    def test_file_negative_alias(self):
        """Test failure"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/primary_identifiers.yaml", 8
        )

    def test_file_negative_shared_ref_equals(self):
        """Two Ref comparisons can both be true, so the duplicate is real"""
        self.helper_file_negative(
            "test/fixtures/templates/bad/resources/"
            "primary_identifiers_shared_ref_equals.yaml",
            2,
        )


def _role(name, condition=None):
    resource = {
        "Type": "AWS::IAM::Role",
        "Properties": {
            "RoleName": name,
            "AssumeRolePolicyDocument": {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "ec2.amazonaws.com"},
                        "Action": "sts:AssumeRole",
                    }
                ],
            },
        },
    }
    if name is None:
        del resource["Properties"]["RoleName"]
    if condition:
        resource["Condition"] = condition
    return resource


_CONDITIONS = {
    "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
    "IsChina": {"Fn::Equals": [{"Ref": "AWS::Partition"}, "aws-cn"]},
    "IsOne": {"Fn::Equals": [{"Ref": "Name"}, "one"]},
    "IsTwo": {"Fn::Equals": [{"Ref": "OtherName"}, "two"]},
}

_IF_NAMES = {
    "RoleOne": _role({"Fn::If": ["IsUsEast1", "role-one", "role-shared"]}),
    "RoleTwo": _role({"Fn::If": ["IsUsEast1", "role-two", "role-shared"]}),
}

_GATED_NAMES = {
    "RoleAlways": _role("role-shared"),
    "RoleInUsEast1": _role("role-shared", "IsUsEast1"),
}

_PARTITION_NAMES = {
    "RoleAlways": _role("role-shared"),
    "RoleInChina": _role("role-shared", "IsChina"),
}


_PARAMETER_NAMES = {
    "RoleOne": _role({"Ref": "Name"}),
    "RoleTwo": _role({"Ref": "OtherName"}),
    "RoleThree": _role({"Fn::If": ["DoesNotExist", "role-shared", "role-other"]}),
}

_OVERLAPPING_NAMES = {
    "RoleA": _role({"Fn::If": ["IsOne", "role-shared", "role-shared"]}),
    "RoleB": _role({"Fn::If": ["IsTwo", "role-shared", "role-shared"]}),
    "RoleC": _role("role-shared"),
}

_GATED_IF_NAMES = {
    "RoleAlways": _role("role-shared"),
    "RoleEast": _role(
        {"Fn::If": ["IsUsEast1", "role-east", "role-shared"]}, "IsUsEast1"
    ),
}

_MIXED_NAMES = {
    "RoleA": _role("role-shared"),
    "RoleB": _role("role-shared"),
    "RoleC": _role("role-shared", "IsUsEast1"),
}


@pytest.mark.parametrize(
    "resources,regions,expected",
    [
        pytest.param(_IF_NAMES, ["us-east-1"], 0, id="Fn::If names in the region"),
        pytest.param(_IF_NAMES, ["us-west-2"], 2, id="Fn::If names elsewhere"),
        pytest.param(
            _IF_NAMES, ["us-east-1", "us-west-2"], 2, id="Fn::If names in both"
        ),
        pytest.param(
            _IF_NAMES, ["us-west-2", "us-east-1"], 2, id="Fn::If names, reversed"
        ),
        pytest.param(_GATED_NAMES, ["us-east-1"], 2, id="Condition true"),
        pytest.param(_GATED_NAMES, ["us-west-2"], 0, id="Condition false"),
        pytest.param(_PARTITION_NAMES, ["us-east-1"], 0, id="Partition false"),
        pytest.param(_PARTITION_NAMES, ["cn-north-1"], 2, id="Partition true"),
        pytest.param(
            _MIXED_NAMES, ["us-east-1", "us-west-2"], 3, id="Different sets by region"
        ),
        pytest.param(
            _MIXED_NAMES, ["us-west-2", "us-east-1"], 3, id="Different sets, reversed"
        ),
        pytest.param(
            _GATED_NAMES, ["us-west-2", "eu-west-1"], 0, id="Condition false in both"
        ),
        pytest.param(
            _GATED_NAMES, ["eu-west-1", "us-west-2"], 0, id="Condition false, reversed"
        ),
        pytest.param(
            _GATED_IF_NAMES, ["us-east-1"], 0, id="Fn::If under Condition true"
        ),
        pytest.param(
            _OVERLAPPING_NAMES, ["us-east-1"], 3, id="One finding per resource"
        ),
        pytest.param(
            {**_GATED_NAMES, "RoleNoName": _role(None)},
            ["us-east-1"],
            2,
            id="Identifier absent",
        ),
        pytest.param(
            _PARAMETER_NAMES,
            ["us-east-1", "us-west-2"],
            0,
            id="Unresolvable names",
        ),
    ],
)
def test_region_conditions(resources, regions, expected):
    """Primary identifiers are compared within each linted region, and each
    resource gets one finding"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {
            "Name": {"Type": "String"},
            "OtherName": {"Type": "String"},
        },
        "Conditions": _CONDITIONS,
        "Resources": resources,
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


@pytest.mark.parametrize(
    "in_list",
    [pytest.param(False, id="in a value"), pytest.param(True, id="in a list")],
)
@pytest.mark.parametrize(
    "regions",
    [
        pytest.param(["us-east-1"], id="us-east-1"),
        pytest.param(["us-west-2"], id="us-west-2"),
        pytest.param(["us-east-1", "us-west-2"], id="both"),
    ],
)
def test_nested_if_under_properties_if(regions, in_list):
    """An Fn::If inside a branch of a Properties-level Fn::If is not resolved
    in the scenarios, so the resources are compared without a region"""
    template = {
        "Parameters": {"Name": {"Type": "String"}},
        "Conditions": _CONDITIONS,
        "Resources": {
            "BucketA": {
                "Type": "AWS::S3::Bucket",
                "Properties": {"BucketName": "bucket-shared"},
            },
            "BucketB": {
                "Type": "AWS::S3::Bucket",
                "Properties": {
                    "Fn::If": [
                        "IsUsEast1",
                        {
                            "BucketName": {
                                "Fn::If": ["IsOne", "bucket-shared", "bucket-b"]
                            }
                        },
                        {"BucketName": "bucket-shared"},
                    ]
                },
            },
        },
    }
    if in_list:
        # The first Fn::If found is in a list.
        template["Resources"]["BucketB"]["Properties"]["Fn::If"][1] = {
            "BucketName": [{"Fn::If": ["IsOne", "bucket-shared", "bucket-b"]}],
        }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == 2, matches


def test_region_conditions_one_finding_per_resource():
    """RoleC shares the name only in us-east-1, so each role gets one
    finding that names all three"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Conditions": _CONDITIONS,
        "Resources": _MIXED_NAMES,
    }
    matches = [
        m
        for m in lint(
            json.dumps(template), config=ManualArgs(regions=["us-east-1", "us-west-2"])
        )
        if m.rule.id == "E3019"
    ]

    assert sorted(m.path[1] for m in matches) == ["RoleA", "RoleB", "RoleC"]
    for match in matches:
        assert all(name in match.message for name in ["RoleA", "RoleB", "RoleC"])


@pytest.mark.parametrize(
    "regions,expected",
    [
        # RootRole4 and RootRole6 share a name outside us-east-1, while
        # RootRole3, RootRole5 and the buckets do not.
        pytest.param(["us-west-2"], 6, id="us-west-2"),
        pytest.param(["us-east-1", "us-west-2"], 10, id="both"),
        pytest.param(["us-west-2", "us-east-1"], 10, id="both, reversed"),
    ],
)
def test_bad_fixture_by_region(regions, expected):
    with open("test/fixtures/templates/bad/resources/primary_identifiers.yaml") as f:
        template = f.read()
    matches = [
        m
        for m in lint(template, config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


def test_identifier_with_mixed_key_types():
    """An identifier value that is a mapping with string and non-string keys
    is compared like any other value"""
    template = """
Resources:
  A:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: {1: a, b: c}
  B:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: {1: a, b: c}
"""
    matches = lint(template, config=ManualArgs(regions=["us-east-1"]))

    assert [m.rule.id for m in matches if m.rule.id in ("E3019", "E0002")] == [
        "E3019",
        "E3019",
    ]


_REGION = {"Ref": "AWS::Region"}


_RULE_ON_REGION = {"Fn::Equals": [_REGION, "us-east-1"]}


@pytest.mark.parametrize(
    "rule_condition,conditions",
    [
        pytest.param(_RULE_ON_REGION, {}, id="rule reads the region"),
        pytest.param(
            {"Condition": "IsUsEast1"},
            {"IsUsEast1": _RULE_ON_REGION},
            id="rule names a region condition",
        ),
    ],
)
@pytest.mark.parametrize(
    "regions,expected",
    [
        pytest.param(["us-east-1"], 0, id="us-east-1"),
        pytest.param(["us-east-1", "us-west-2"], 2, id="us-east-1 first"),
        pytest.param(["us-west-2", "us-east-1"], 2, id="us-west-2 first"),
    ],
)
def test_region_rule(rule_condition, conditions, regions, expected):
    """A rule on AWS::Region forces Env to prod in us-east-1 only, so the
    names collide in us-west-2 whichever region is linted first"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {"Env": {"Type": "String"}},
        "Rules": {
            "ProdInUsEast1": {
                "RuleCondition": rule_condition,
                "Assertions": [{"Assert": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}}],
            }
        },
        "Conditions": {
            "IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
            **conditions,
        },
        "Resources": {
            "RoleA": _role({"Fn::If": ["IsProd", "role-prod", "role-shared"]}),
            "RoleB": _role("role-shared"),
        },
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


@pytest.mark.parametrize(
    "regions",
    [
        pytest.param(["us-east-1", "us-west-2"], id="us-east-1 first"),
        pytest.param(["us-west-2", "us-east-1"], id="us-west-2 first"),
    ],
)
def test_mapping_condition(regions):
    """Guard: IsBig reads the region through Fn::FindInMap and the template
    has no Fn::Equals that compares Ref AWS::Region with a region name, so
    IsBig is not decided for a region. RoleBig is kept in the comparison,
    not dropped, and the name it shares with RoleAlways in us-east-1, where
    the mapping makes IsBig true, is reported whichever region is linted
    first"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Mappings": {
            "Map": {"us-east-1": {"Big": "true"}, "us-west-2": {"Big": "false"}}
        },
        "Conditions": {
            "IsBig": {
                "Fn::Equals": ["true", {"Fn::FindInMap": ["Map", _REGION, "Big"]}]
            },
        },
        "Resources": {
            "RoleAlways": _role("role-shared"),
            "RoleBig": _role("role-shared", "IsBig"),
        },
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert sorted(m.path[1] for m in matches) == ["RoleAlways", "RoleBig"], matches


@pytest.mark.parametrize(
    "regions",
    [
        pytest.param(["us-east-1"], id="ruled out"),
        pytest.param(["us-east-1", "eu-west-1"], id="ruled out and allowed"),
        pytest.param(["eu-west-1", "us-east-1"], id="allowed and ruled out"),
        pytest.param(["us-east-1", "us-west-2", "eu-west-1"], id="two ruled out"),
    ],
)
def test_region_ruled_out_by_a_rule(regions):
    """A region the rules rule out is compared as a template with no region
    is, so each role gets one finding for each name"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {"Env": {"Type": "String"}},
        "Rules": {
            "OnlyEuWest1": {
                "Assertions": [{"Assert": {"Fn::Equals": [_REGION, "eu-west-1"]}}]
            }
        },
        "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "Env"}, "prod"]}},
        "Resources": {
            "RoleA": _role({"Fn::If": ["IsProd", "role-prod", "role-dev"]}),
            "RoleB": _role({"Fn::If": ["IsProd", "role-prod", "role-dev"]}),
        },
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == 4, matches
    assert not any("Fn::If" in m.message for m in matches), matches


@pytest.mark.parametrize(
    "regions",
    [
        pytest.param(["us-west-2", "eu-west-1"], id="us-west-2 first"),
        pytest.param(["eu-west-1", "us-west-2"], id="eu-west-1 first"),
    ],
)
def test_mapping_condition_is_not_cached_across_regions(regions):
    """Whether IsBig can hold differs by region, so the answer for one
    region is not reused for another"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Mappings": {
            "Map": {"us-east-1": {"Big": "true"}, "eu-west-1": {"Big": "true"}}
        },
        "Conditions": {
            "IsBig": {
                "Fn::Equals": ["true", {"Fn::FindInMap": ["Map", _REGION, "Big"]}]
            },
            "IsUsWest2": {"Fn::Equals": [_REGION, "us-west-2"]},
        },
        "Resources": {
            "RoleAlways": _role("s"),
            "RoleBig": _role("s", "IsBig"),
        },
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == 2, matches


@pytest.mark.parametrize(
    "regions,expected",
    [
        pytest.param(["us-west-2"], 0, id="us-west-2"),
        pytest.param(["us-east-1"], 2, id="us-east-1"),
    ],
)
def test_merged_conditions_use_the_region(regions, expected):
    """Outside us-east-1, X picks s only when Env is prod and Y holds only
    when it is not, so RoleA and RoleB never share s there"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Parameters": {"Env": {"Type": "String"}},
        "Conditions": {
            "IsE": {"Fn::Equals": [_REGION, "us-east-1"]},
            "IsP": {"Fn::Equals": [{"Ref": "Env"}, "prod"]},
            "X": {"Fn::Or": [{"Condition": "IsE"}, {"Condition": "IsP"}]},
            "Y": {
                "Fn::Or": [{"Condition": "IsE"}, {"Fn::Not": [{"Condition": "IsP"}]}]
            },
        },
        "Resources": {
            "RoleA": _role({"Fn::If": ["X", "s", "t"]}),
            "RoleB": _role("s", "Y"),
        },
    }
    matches = [
        m
        for m in lint(json.dumps(template), config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


_ROLE_YAML = """    Type: AWS::IAM::Role
    Properties:
      RoleName: {name}
      AssumeRolePolicyDocument: {{}}
"""


@pytest.mark.parametrize(
    "regions,expected",
    [
        pytest.param(["us-east-1"], 0, id="us-east-1"),
        pytest.param(["us-east-1", "us-west-2"], 2, id="us-east-1 first"),
        pytest.param(["us-west-2", "us-east-1"], 2, id="us-west-2 first"),
    ],
)
def test_region_rule_names_a_condition_with_a_lookup(regions, expected):
    """IsHome compares the region to a literal-key lookup, so the rule that
    names it applies in us-east-1 only"""
    template = (
        """
Parameters:
  Env:
    Type: String
Mappings:
  Cfg:
    Home:
      Region: us-east-1
Rules:
  ProdAtHome:
    RuleCondition: !Condition IsHome
    Assertions:
      - Assert: !Equals [!Ref Env, prod]
Conditions:
  IsHome: !Equals [!Ref "AWS::Region", !FindInMap [Cfg, Home, Region]]
  IsProd: !Equals [!Ref Env, prod]
Resources:
  RoleA:
"""
        + _ROLE_YAML.format(name="!If [IsProd, role-prod, role-shared]")
        + "  RoleB:\n"
        + _ROLE_YAML.format(name="role-shared")
    )
    matches = [
        m
        for m in lint(template, config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


@pytest.mark.parametrize(
    "regions,expected",
    [
        pytest.param(["us-west-2"], 2, id="us-west-2"),
        pytest.param(["ap-south-1"], 0, id="ap-south-1"),
        pytest.param(["us-west-2", "ap-south-1"], 2, id="us-west-2 first"),
        pytest.param(["ap-south-1", "us-west-2"], 2, id="ap-south-1 first"),
    ],
)
def test_ruled_out_region_does_not_share_a_group(regions, expected):
    """A region the rules rule out is not grouped with one they allow"""
    template = (
        """
Mappings:
  Map:
    us-east-1: {A: "true", B: "false"}
    eu-west-1: {A: "false", B: "true"}
Rules:
  AorB:
    Assertions:
      - Assert: !Or [!Condition IsA, !Condition IsB]
Conditions:
  IsA: !Equals ["true", !FindInMap [Map, !Ref "AWS::Region", A]]
  IsB: !Equals ["true", !FindInMap [Map, !Ref "AWS::Region", B]]
  IsUsWest2: !Equals [!Ref "AWS::Region", us-west-2]
  IsChina: !Equals [!Ref "AWS::Partition", aws-cn]
Resources:
  RoleA:
"""
        + _ROLE_YAML.format(name="!If [IsChina, role-shared, role-a]")
        + "  RoleB:\n"
        + _ROLE_YAML.format(name="role-shared")
    )
    matches = [
        m
        for m in lint(template, config=ManualArgs(regions=regions))
        if m.rule.id == "E3019"
    ]

    assert len(matches) == expected, matches


def test_two_ruled_out_groups_are_compared_once():
    """us-east-1 and us-west-2 decide IsUsEast1 differently, and the rule
    rules out both, so they form two groups compared once without a region"""
    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Rules": {
            "OnlyEuWest1": {
                "Assertions": [{"Assert": {"Fn::Equals": [_REGION, "eu-west-1"]}}]
            }
        },
        "Conditions": {"IsUsEast1": {"Fn::Equals": [_REGION, "us-east-1"]}},
        "Resources": {
            "RoleA": _role({"Fn::If": ["IsUsEast1", "role-a", "role-shared"]}),
            "RoleB": _role("role-shared"),
        },
    }
    cfn = Template("", template, ["us-east-1", "us-west-2"])
    with patch.object(
        PrimaryIdentifiers,
        "_find_duplicates",
        autospec=True,
        side_effect=PrimaryIdentifiers._find_duplicates,
    ) as compared:
        matches = PrimaryIdentifiers().match(cfn)

    assert len(matches) == 2, matches
    assert [call.kwargs["region"] for call in compared.call_args_list] == [None]
