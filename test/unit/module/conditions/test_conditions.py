"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
import string
from unittest import TestCase, mock

from cfnlint.api import ManualArgs, lint
from cfnlint.conditions import Conditions, UnknownSatisfisfaction
from cfnlint.conditions._utils import get_hash
from cfnlint.decode import decode_str
from cfnlint.template import Template


class TestConditions(TestCase):
    """Test Conditions"""

    def test_bad_condition_definition(self):
        """Badly formatted condition statements will return no results"""
        template = decode_str(
            """
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod", "production"]
          IsUsEast1: !Equals [!Ref "AWS::Region", "us-east-1"]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(
            len(cfn.conditions._conditions), 1
        )  # would be 2 but IsProd fails
        # test coverage for KeyErrors in the following functions
        self.assertTrue(
            cfn.conditions.check_implies(
                {
                    "Test": True,
                },
                "IsUsEast1",
            )
        )
        self.assertEqual(
            list(cfn.conditions.build_scenarios({"IsProd": None, "IsUsEast1": None})),
            [],
        )

    def test_run_away_scenarios(self):
        """We cap runaway scenarios"""
        template = {
            "Parameters": {},
            "Conditions": {},
        }
        condition_names = {}
        for p in string.ascii_letters[0:10]:
            template["Parameters"][f"{p}Parameter"] = {
                "Type": "String",
            }
            template["Conditions"][f"{p}Condition"] = {
                "Fn::Equals": [{"Ref": f"{p}Parameter"}, "{p}"]
            }
            condition_names[f"{p}Condition"] = None

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 10)
        self.assertEqual(
            len(list(cfn.conditions.build_scenarios(condition_names))),
            cfn.conditions._max_scenarios,
        )

    def test_check_implies(self):
        """We properly validate implies scenarios"""
        template = {
            "Parameters": {},
            "Conditions": {},
        }
        condition_names = []
        for p in string.ascii_letters[0:4]:
            template["Parameters"][f"{p}Parameter"] = {
                "Type": "String",
            }
            template["Conditions"][f"{p}Condition"] = {
                "Fn::Equals": [{"Ref": f"{p}Parameter"}, "{p}"]
            }
            condition_names.append(f"{p}Condition")

        cfn = Template("", template)
        self.assertFalse(
            cfn.conditions.check_implies({"aCondition": False}, "aCondition")
        )
        self.assertTrue(
            cfn.conditions.check_implies({"aCondition": True}, "aCondition")
        )
        self.assertTrue(
            cfn.conditions.check_implies(
                {"aCondition": True, "bCondition": False}, "aCondition"
            )
        )

    def test_check_always_true_or_false(self):
        """We properly validate static equals"""
        template = decode_str(
            """
        Parameters:
          FalseParameter:
            Default: "false"
            Type: String
        Conditions:
          IsTrue: !Equals ["true", "true"]
          IsFalse: !Equals [!Ref FalseParameter, !Ref FalseParameter]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        # test coverage for KeyErrors in the following functions
        self.assertTrue(cfn.conditions.check_implies({"IsTrue": True}, "IsFalse"))

    def test_check_never_false(self):
        """With allowed values two conditions can not both be false"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev"]
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod"]
          IsDev: !Equals [!Ref Environment, "dev"]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsProd": None, "IsDev": None})),
            [
                {"IsProd": True, "IsDev": False},
                {"IsProd": False, "IsDev": True},
            ],
        )

    def test_check_can_be_false(self):
        """With allowed values two conditions can both be false"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev", "stage"]
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod"]
          IsDev: !Equals [!Ref Environment, "dev"]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsProd": None, "IsDev": None})),
            [
                {"IsProd": True, "IsDev": False},
                {"IsProd": False, "IsDev": True},
                {"IsProd": False, "IsDev": False},
            ],
        )
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsProd": {True}, "IsDev": None})),
            [
                {"IsProd": True, "IsDev": False},
            ],
        )
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsProd": {False}, "IsDev": None})),
            [
                {"IsProd": False, "IsDev": True},
                {"IsProd": False, "IsDev": False},
            ],
        )

    def test_check_can_be_good_when_condition_value(self):
        """Some times a condition Equals doesn't match to allowed values"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev", "stage"]
        Conditions:
          IsGamma: !Equals [!Ref Environment, "gamma"]
          IsBeta: !Equals ["beta", !Ref Environment]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsGamma": None, "IsBeta": None})),
            [
                {"IsBeta": False, "IsGamma": False},
            ],
        )
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsGamma": None})),
            [
                {"IsGamma": False},
            ],
        )

    def test_shared_ref_equals_can_both_be_true(self):
        """Two Equals that share a Ref operand can both be true"""
        template = decode_str(
            """
        Parameters:
          P:
            Type: String
            Default: x
          Q:
            Type: String
            Default: x
          R:
            Type: String
            Default: x
        Conditions:
          PEqQ: !Equals [!Ref P, !Ref Q]
          QEqR: !Equals [!Ref Q, !Ref R]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"PEqQ": None, "QEqR": None})),
            [
                {"PEqQ": True, "QEqR": True},
                {"PEqQ": True, "QEqR": False},
                {"PEqQ": False, "QEqR": True},
                {"PEqQ": False, "QEqR": False},
            ],
        )

    def test_region_equals_with_ref_can_both_be_true(self):
        """An Equals against a literal and one against a Ref can both be true"""
        template = decode_str(
            """
        Parameters:
          HomeRegion:
            Type: String
            Default: us-east-1
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          IsHomeRegion: !Equals [!Ref AWS::Region, !Ref HomeRegion]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 2)
        self.assertListEqual(
            list(
                cfn.conditions.build_scenarios(
                    {"IsUsEast1": None, "IsHomeRegion": None}
                )
            ),
            [
                {"IsUsEast1": True, "IsHomeRegion": True},
                {"IsUsEast1": True, "IsHomeRegion": False},
                {"IsUsEast1": False, "IsHomeRegion": True},
                {"IsUsEast1": False, "IsHomeRegion": False},
            ],
        )

    def test_check_condition_region(self):
        """Regional based condition testing"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev", "stage"]
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          IsUsWest2: !Equals ["us-west-2", !Ref AWS::Region]
          IsProd: !Equals [!Ref Environment, "prod"]
        """
        )[0]

        cfn = Template("", template)
        self.assertEqual(len(cfn.conditions._conditions), 3)
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsUsEast1", "us-east-1"),
            [
                True,
            ],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsUsEast1", "us-west-2"),
            [
                False,
            ],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsUsWest2", "us-west-2"),
            [
                True,
            ],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsUsWest2", "us-east-1"),
            [
                False,
            ],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsProd", "us-east-1"),
            [
                True,
                False,
            ],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("Foo", "us-east-1"),
            [
                True,
                False,
            ],
        )

    def test_test_condition(self):
        """Get condition and test"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev", "stage"]
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          IsUsWest2: !Equals ["us-west-2", !Ref AWS::Region]
          IsProd: !Equals [!Ref Environment, "prod"]
          IsUsEast1AndProd: !And [!Condition IsUsEast1, !Condition IsProd]
        """
        )[0]

        h_region = get_hash({"Ref": "AWS::Region"})
        h_environment = get_hash({"Ref": "Environment"})

        cfn = Template("", template)
        self.assertTrue(cfn.conditions.get("IsUsEast1").test({h_region: "us-east-1"}))
        self.assertFalse(cfn.conditions.get("IsProd").test({h_environment: "dev"}))
        self.assertTrue(
            cfn.conditions.get("IsUsEast1AndProd").test(
                {h_region: "us-east-1", h_environment: "prod"}
            )
        )
        self.assertFalse(
            cfn.conditions.get("IsUsEast1AndProd").test(
                {h_region: "us-east-1", h_environment: "dev"}
            )
        )

    def test_check_condition_partition(self):
        """Partition based condition testing"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: ["prod", "dev", "stage"]
        Conditions:
          IsIso: !Equals [!Ref AWS::Partition, "aws-iso"]
          IsChina: !Equals ["aws-cn", !Ref AWS::Partition]
          IsNotIso: !Not [!Condition IsIso]
          IsIsoEast1: !And
            - !Condition IsIso
            - !Equals [!Ref AWS::Region, "us-iso-east-1"]
          IsGovOrIso: !Or
            - !Condition IsIso
            - !Equals [!Ref AWS::Partition, "aws-us-gov"]
          IsProd: !Equals [!Ref Environment, "prod"]
          IsProdIso: !And [!Condition IsProd, !Condition IsIso]
        """
        )[0]

        cfn = Template("", template)

        def scenarios(name, region):
            return cfn.conditions.build_scenerios_on_region(name, region)

        self.assertListEqual(scenarios("IsIso", "us-iso-east-1"), [True])
        self.assertListEqual(scenarios("IsIso", "us-iso-west-1"), [True])
        self.assertListEqual(scenarios("IsIso", "us-isob-east-1"), [False])
        self.assertListEqual(scenarios("IsIso", "us-east-1"), [False])
        self.assertListEqual(scenarios("IsChina", "cn-north-1"), [True])
        self.assertListEqual(scenarios("IsChina", "us-gov-west-1"), [False])
        self.assertListEqual(scenarios("IsNotIso", "us-iso-east-1"), [False])
        self.assertListEqual(scenarios("IsNotIso", "eu-west-1"), [True])
        self.assertListEqual(scenarios("IsIsoEast1", "us-iso-east-1"), [True])
        self.assertListEqual(scenarios("IsIsoEast1", "us-iso-west-1"), [False])
        self.assertListEqual(scenarios("IsGovOrIso", "us-gov-east-1"), [True])
        self.assertListEqual(scenarios("IsGovOrIso", "cn-north-1"), [False])
        self.assertListEqual(scenarios("IsProd", "us-iso-east-1"), [True, False])
        self.assertListEqual(scenarios("IsProdIso", "us-iso-east-1"), [True, False])
        self.assertListEqual(scenarios("IsProdIso", "us-east-1"), [False])

    def test_check_condition_region_decided_without_region_ref(self):
        """Conditions decided without a direct Ref AWS::Region comparison

        An Equals of two different literals is false in every region, and
        an Equals on a Fn::FindInMap keyed by Ref AWS::Region is decided
        by the mapping entry for the region.  A region with no entry is
        not decided, because the lookup fails there instead of returning
        a different value, and a parameter comparison stays undecided.
        """
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
        Mappings:
          RegionSettings:
            us-east-1:
              ProfilerAvailable: "true"
            us-west-1:
              ProfilerAvailable: "false"
        Conditions:
          LiteralFalse: !Equals ["us-west-1", "us-east-1"]
          LiteralTrue: !Equals ["us-west-1", "us-west-1"]
          MappingAvailable: !Equals
            - !FindInMap [RegionSettings, !Ref AWS::Region, ProfilerAvailable]
            - "true"
          IsProd: !Equals [!Ref Environment, "prod"]
        """
        )[0]

        cfn = Template("", template)

        def scenarios(name, region):
            return cfn.conditions.build_scenerios_on_region(name, region)

        self.assertListEqual(scenarios("LiteralFalse", "us-west-1"), [False])
        self.assertListEqual(scenarios("LiteralFalse", "us-east-1"), [False])
        self.assertListEqual(scenarios("LiteralTrue", "us-west-1"), [True])
        self.assertListEqual(scenarios("MappingAvailable", "us-west-1"), [False])
        self.assertListEqual(scenarios("MappingAvailable", "us-east-1"), [True])
        self.assertListEqual(scenarios("MappingAvailable", "eu-west-1"), [True, False])
        self.assertListEqual(scenarios("IsProd", "us-west-1"), [True, False])

    def test_check_condition_region_ssm_parameter_allowed_values(self):
        """SSM parameter AllowedValues constrain the parameter name

        For an AWS::SSM::Parameter::Value<...> parameter CloudFormation
        validates AllowedValues against the parameter key (the SSM
        path), not against the value Ref returns, so an Equals against
        a value outside AllowedValues can still be true and must not
        be decided false.  A plain String parameter keeps the
        AllowedValues constraint, and so does an
        AWS::SSM::Parameter::Name parameter, where the key is the
        value Ref returns.
        """
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: AWS::SSM::Parameter::Value<String>
            Default: /environment
            AllowedValues:
              - /environment
          Stage:
            Type: String
            AllowedValues:
              - dev
          ParameterName:
            Type: AWS::SSM::Parameter::Name
            Default: /environment
            AllowedValues:
              - /environment
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod"]
          StageIsProd: !Equals [!Ref Stage, "prod"]
          NameIsProd: !Equals [!Ref ParameterName, "prod"]
        """
        )[0]

        cfn = Template("", template)

        def scenarios(name, region):
            return cfn.conditions.build_scenerios_on_region(name, region)

        self.assertListEqual(scenarios("IsProd", "us-west-1"), [True, False])
        self.assertListEqual(scenarios("IsProd", "us-east-1"), [True, False])
        self.assertListEqual(scenarios("StageIsProd", "us-west-1"), [False])
        self.assertListEqual(scenarios("NameIsProd", "us-west-1"), [False])

    def test_check_condition_region_find_in_map_partition_and_second_key(self):
        """FindInMap keyed by Ref AWS::Partition, and Region as second key

        Both lookups are decided by the region (through its partition
        for the first) when the mapping has an entry, and undecided
        when it does not, because the lookup fails there instead of
        returning a different value.
        """
        template = decode_str(
            """
        Mappings:
          PartitionSettings:
            aws:
              Available: "true"
            aws-cn:
              Available: "false"
          EnvironmentSettings:
            prod:
              us-east-1: "true"
              us-west-1: "false"
        Conditions:
          PartitionAvailable: !Equals
            - !FindInMap [PartitionSettings, !Ref AWS::Partition, Available]
            - "true"
          RegionAvailable: !Equals
            - !FindInMap [EnvironmentSettings, prod, !Ref AWS::Region]
            - "true"
        """
        )[0]

        cfn = Template("", template)

        def scenarios(name, region):
            return cfn.conditions.build_scenerios_on_region(name, region)

        self.assertListEqual(scenarios("PartitionAvailable", "us-east-1"), [True])
        self.assertListEqual(scenarios("PartitionAvailable", "cn-north-1"), [False])
        self.assertListEqual(
            scenarios("PartitionAvailable", "us-iso-east-1"), [True, False]
        )
        self.assertListEqual(scenarios("RegionAvailable", "us-east-1"), [True])
        self.assertListEqual(scenarios("RegionAvailable", "us-west-1"), [False])
        self.assertListEqual(scenarios("RegionAvailable", "eu-west-1"), [True, False])

    def test_build_scenarios_with_region(self):
        """Scenarios for a region leave out the values the region rules out"""
        template = decode_str(
            """
        Parameters:
          Env:
            Type: String
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          IsChina: !Equals [!Ref AWS::Partition, "aws-cn"]
          IsProd: !Equals [!Ref Env, "prod"]
        """
        )[0]

        cfn = Template("", template)

        def scenarios(conditions, region):
            return list(cfn.conditions.build_scenarios(conditions, region))

        self.assertListEqual(
            scenarios({"IsUsEast1": None, "IsProd": None}, "us-west-2"),
            [
                {"IsUsEast1": False, "IsProd": True},
                {"IsUsEast1": False, "IsProd": False},
            ],
        )
        self.assertListEqual(
            scenarios({"IsUsEast1": {True}, "IsProd": None}, "us-west-2"), []
        )
        self.assertListEqual(
            scenarios({"IsChina": None, "IsProd": None}, "cn-north-1"),
            [
                {"IsChina": True, "IsProd": True},
                {"IsChina": True, "IsProd": False},
            ],
        )

    def test_build_scenarios_with_region_fixes_single_values(self):
        """A condition with one possible value does not use up the scenario
        limit when a region is given"""
        conditions = {"Never": {"Fn::Equals": ["a", "b"]}}
        parameters = {}
        for i in range(8):
            parameters[f"P{i}"] = {"Type": "String"}
            conditions[f"C{i}"] = {"Fn::Equals": [{"Ref": f"P{i}"}, "x"]}
        cfn = Template("", {"Parameters": parameters, "Conditions": conditions})

        scenarios = list(
            cfn.conditions.build_scenarios(dict.fromkeys(conditions), "us-east-1")
        )

        self.assertEqual(len(scenarios), 128)
        self.assertTrue(all(s["Never"] is False for s in scenarios))

    def test_group_regions(self):
        """Regions that decide the region and partition conditions the same
        way are grouped"""
        template = decode_str(
            """
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          IsChina: !Equals [!Ref AWS::Partition, "aws-cn"]
        """
        )[0]
        cfn = Template("", template)

        self.assertListEqual(
            cfn.conditions.group_regions(
                ["us-east-1", "us-west-2", "eu-west-1", "cn-north-1", "cn-northwest-1"]
            ),
            [
                ["us-east-1"],
                ["us-west-2", "eu-west-1"],
                ["cn-north-1", "cn-northwest-1"],
            ],
        )
        self.assertListEqual(
            cfn.conditions.group_regions(["us-east-2", "us-west-2"]),
            [["us-east-2", "us-west-2"]],
        )
        # Only the Fn::Equals behind the named conditions split the regions.
        self.assertListEqual(
            cfn.conditions.group_regions(
                ["us-east-1", "us-west-2", "cn-north-1"], ["IsChina"]
            ),
            [["us-east-1", "us-west-2"], ["cn-north-1"]],
        )
        self.assertListEqual(
            Template("", {"Conditions": {}}).conditions.group_regions(
                ["us-east-1", "us-west-2"]
            ),
            [["us-east-1", "us-west-2"]],
        )

    def test_region_possible(self):
        """A template with no conditions or rules allows every region; a
        rule that asserts another region rules one out"""
        self.assertTrue(
            Template("", {"Resources": {}}).conditions.region_possible("us-east-1")
        )
        template = decode_str(
            """
        Rules:
          OnlyEuWest1:
            Assertions:
              - Assert: !Equals [!Ref AWS::Region, eu-west-1]
        """
        )[0]
        cfn = Template("", template)
        self.assertTrue(cfn.conditions.region_possible("eu-west-1"))
        self.assertFalse(cfn.conditions.region_possible("us-east-1"))

    def test_group_regions_with_find_in_map_on_region(self):
        """A condition that reads AWS::Region through Fn::FindInMap splits
        the regions by the value the region facts force on it"""
        template = decode_str(
            """
        Mappings:
          Map:
            us-east-1: {Big: "true"}
            us-west-2: {Big: "false"}
        Conditions:
          IsUsWest2: !Equals [!Ref AWS::Region, "us-west-2"]
          IsBig: !Equals ["true", !FindInMap [Map, !Ref AWS::Region, Big]]
        """
        )[0]
        cfn = Template("", template)

        self.assertListEqual(
            cfn.conditions.group_regions(["us-east-1", "us-west-2"], ["IsBig"]),
            [["us-east-1"], ["us-west-2"]],
        )

    def test_rule_names_a_condition_with_a_lookup(self):
        """The condition a rule names is the condition itself, lookup
        resolved, so the rule adds no Fn::Equals of its own on Env"""
        template = decode_str(
            """
        Parameters:
          Env:
            Type: String
            AllowedValues: [a, b]
        Mappings:
          M:
            k:
              v: a
        Rules:
          R:
            RuleCondition: !Condition IsA
            Assertions:
              - Assert: !Equals [x, x]
        Conditions:
          IsA: !Equals [!Ref Env, !FindInMap [M, k, v]]
          IsB: !Equals [!Ref Env, b]
          AorB: !Or [!Condition IsA, !Condition IsB]
        """
        )[0]
        conditions = Template("", template).conditions

        self.assertTrue(conditions.is_always_true("AorB"))
        self.assertListEqual(
            list(conditions.build_scenarios({"IsA": [], "IsB": []})),
            [{"IsA": True, "IsB": False}, {"IsA": False, "IsB": True}],
        )

    def test_group_regions_with_rules(self):
        """A rule that reads AWS::Region can tie any Fn::Equals to the
        region, so the rule's own Fn::Equals on AWS::Region split the
        regions.  A rule that does not read it changes nothing."""
        template = decode_str(
            """
        Parameters:
          Env:
            Type: String
        Rules:
          ProdInUsEast1:
            RuleCondition: !Equals [!Ref AWS::Region, "us-east-1"]
            Assertions:
              - Assert: !Equals [!Ref Env, "prod"]
        Conditions:
          IsProd: !Equals [!Ref Env, "prod"]
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
        """
        )[0]
        regions = ["us-east-1", "us-west-2"]

        self.assertListEqual(
            Template("", template).conditions.group_regions(regions, ["IsProd"]),
            [["us-east-1"], ["us-west-2"]],
        )

        template["Rules"]["ProdInUsEast1"]["RuleCondition"] = {
            "Fn::Equals": [{"Ref": "Env"}, "dev"]
        }
        self.assertListEqual(
            Template("", template).conditions.group_regions(regions, ["IsProd"]),
            [regions],
        )

    def test_build_scenerios_on_region_with_condition_dne(self):
        """Get condition and test"""
        template = decode_str(
            """
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
        """
        )[0]

        cfn = Template("", template)
        self.assertListEqual(
            list(cfn.conditions.build_scenerios_on_region("IsProd", "us-east-1")),
            [True, False],
        )

    def test_satifaction(self):
        """Get condition and test"""
        template = decode_str(
            """
        Parameters:
          SecurityGroups:
            Default: ""
            Type: CommaDelimitedList
        Conditions:
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
          HasSecurityGroups: !Not [ !Equals [ !Join [ '', !Ref SecurityGroups ], ''] ]
        """
        )[0]

        cfn = Template("", template)

        with self.assertRaises(UnknownSatisfisfaction):
            cfn.conditions.satisfiable(
                {"HasSecurityGroups": True}, {"SecurityGroups": [""]}
            )

    def test_unknown_condition_satisfaction(self):
        """Test raising UnknownSatisfisfaction when condition name
        is not in conditions"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            Default: "dev"
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod"]
        """
        )[0]

        cfn = Template("", template)

        # Test for line 412 in conditions.py - when condition_name
        # not in self._conditions
        with self.assertRaises(UnknownSatisfisfaction):
            cfn.conditions.satisfiable(
                {"NonExistentCondition": True}, {"Environment": "dev"}
            )

    def test_satisfiable_with_static_equals(self):
        """The status of a condition with a static Fn::Equals is decided
        by the solver, whatever parameter values are given"""
        template = decode_str(
            """
        Parameters:
          Toggle:
            Type: String
        Mappings:
          Settings:
            Current:
              Mode: standard
        Conditions:
          IsExtended: !Equals [extended, !FindInMap [Settings, Current, Mode]]
          IsStandard: !Equals [standard, !FindInMap [Settings, Current, Mode]]
          IsLiteral: !Equals [extended, standard]
          IsNotExtended: !Not [!Condition IsExtended]
          IsExtendedAndOn: !And
            - !Equals [extended, !FindInMap [Settings, Current, Mode]]
            - !Equals [!Ref Toggle, "on"]
          IsExtendedOrOn: !Or
            - !Equals [extended, !FindInMap [Settings, Current, Mode]]
            - !Equals [!Ref Toggle, "on"]
        """
        )[0]

        cfn = Template("", template)

        def statuses(name, parameter_values):
            return [
                status
                for status in (True, False)
                if cfn.conditions.satisfiable({name: status}, parameter_values)
            ]

        region = {"AWS::Region": "us-east-1"}
        for name, expected in (
            ("IsExtended", [False]),
            ("IsStandard", [True]),
            ("IsLiteral", [False]),
            ("IsNotExtended", [True]),
            ("IsExtendedAndOn", [False]),
            # Toggle decides the Fn::Or, and it has no value here
            ("IsExtendedOrOn", [True, False]),
        ):
            with self.subTest(name=name):
                self.assertEqual(statuses(name, region), expected)

        for name, toggle, expected in (
            ("IsExtendedAndOn", "on", [False]),
            ("IsExtendedOrOn", "on", [True]),
            ("IsExtendedOrOn", "off", [False]),
        ):
            with self.subTest(name=name, toggle=toggle):
                self.assertEqual(statuses(name, {"Toggle": toggle}), expected)

        self.assertTrue(
            cfn.conditions.satisfiable(
                {"IsExtended": False, "IsStandard": True}, region
            )
        )
        self.assertFalse(
            cfn.conditions.satisfiable({"IsExtended": True, "IsStandard": True}, region)
        )

    def test_satisfiable_answers_each_question_once(self):
        """Repeated satisfiable questions reuse the first answer"""
        template = decode_str(
            """
        Parameters:
          Environment:
            Type: String
            AllowedValues: [dev, prod]
        Conditions:
          IsProd: !Equals [!Ref Environment, "prod"]
          IsUsEast1: !Equals [!Ref AWS::Region, "us-east-1"]
        """
        )[0]

        cfn = Template("", template)
        questions = [
            ({"IsProd": True}, {"Environment": "prod"}, True),
            ({"IsProd": True}, {"Environment": "dev"}, False),
            ({"IsUsEast1": False}, {"AWS::Region": "us-east-1"}, False),
            (
                {"IsProd": False, "IsUsEast1": True},
                {"AWS::Region": "us-east-1", "AWS::NotificationARNs": ["arn"]},
                True,
            ),
        ]

        with mock.patch.object(
            Conditions,
            "_satisfiable",
            autospec=True,
            side_effect=Conditions._satisfiable,
        ) as uncached:
            for _ in range(3):
                for conditions, parameter_values, expected in questions:
                    self.assertEqual(
                        cfn.conditions.satisfiable(conditions, parameter_values),
                        expected,
                    )
            self.assertEqual(uncached.call_count, len(questions))

            # Without conditions the parameter values don't change the answer
            for region in ("us-east-1", "us-west-2"):
                self.assertTrue(cfn.conditions.satisfiable({}, {"AWS::Region": region}))
            self.assertEqual(uncached.call_count, len(questions) + 1)

            # A value that can't be part of a cache key is still answered
            for _ in range(2):
                self.assertTrue(
                    cfn.conditions.satisfiable(
                        {"IsProd": True},
                        {"Environment": "prod", "Other": {"Key": "Value"}},
                    )
                )
            self.assertEqual(uncached.call_count, len(questions) + 3)

        for _ in range(2):
            with self.assertRaises(UnknownSatisfisfaction):
                cfn.conditions.satisfiable(
                    {"NonExistentCondition": True}, {"Environment": "dev"}
                )

    def test_distinct_questions_do_not_grow_with_reused_fn_if_in_fn_sub(self):
        """Resources that reuse the same Fn::If inside Fn::Sub ask the same
        satisfiable questions, so a whole lint answers the same number of
        distinct questions however many such resources there are
        (issue #5048)."""

        def template(log_groups):
            return {
                "AWSTemplateFormatVersion": "2010-09-09",
                "Conditions": {
                    "IsUsEast1": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-east-1"]},
                    "IsUsWest2": {"Fn::Equals": [{"Ref": "AWS::Region"}, "us-west-2"]},
                },
                "Resources": {
                    f"LogGroup{i}": {
                        "Type": "AWS::Logs::LogGroup",
                        "Properties": {
                            "LogGroupName": {
                                "Fn::Sub": [
                                    f"/${{A}}/${{B}}/{i}",
                                    {
                                        "A": {"Fn::If": ["IsUsEast1", "a", "other"]},
                                        "B": {"Fn::If": ["IsUsWest2", "b", "other"]},
                                    },
                                ]
                            }
                        },
                    }
                    for i in range(log_groups)
                },
            }

        calls = []
        for log_groups in (5, 20):
            with mock.patch.object(
                Conditions,
                "_satisfiable",
                autospec=True,
                side_effect=Conditions._satisfiable,
            ) as uncached:
                matches = lint(
                    json.dumps(template(log_groups)),
                    config=ManualArgs(regions=["us-east-1"]),
                )
            self.assertEqual(matches, [])
            calls.append(uncached.call_count)

        self.assertGreater(calls[0], 0)
        self.assertEqual(calls[0], calls[1])

    def test_or_of_and_pairs_does_not_explode(self):
        """An Fn::Or of Fn::And pairs is encoded with a linear number of
        clauses (issue #4737). Converting it to CNF by distribution would
        create 2^30 clauses."""
        pairs = 30
        template = {
            "Parameters": {
                "Stage": {"Type": "String", "AllowedValues": ["beta", "prod"]},
            },
            "Conditions": {
                "IsDeployed": {
                    "Fn::Or": [
                        {
                            "Fn::And": [
                                {"Fn::Equals": [{"Ref": "AWS::Region"}, f"region-{i}"]},
                                {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
                            ]
                        }
                        for i in range(pairs)
                    ]
                },
                "IsProd": {"Fn::Equals": [{"Ref": "Stage"}, "prod"]},
            },
        }

        cfn = Template("", template)
        self.assertLess(len(cfn.conditions._cnf.data), 50 * pairs)

        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsDeployed", "region-0"),
            [True, False],
        )
        self.assertListEqual(
            cfn.conditions.build_scenerios_on_region("IsDeployed", "us-east-1"),
            [False],
        )
        self.assertTrue(cfn.conditions.check_implies({"IsDeployed": True}, "IsProd"))
        self.assertListEqual(
            list(cfn.conditions.build_scenarios({"IsDeployed": None, "IsProd": None})),
            [
                {"IsDeployed": True, "IsProd": True},
                {"IsDeployed": False, "IsProd": True},
                {"IsDeployed": False, "IsProd": False},
            ],
        )
