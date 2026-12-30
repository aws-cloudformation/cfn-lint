"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from unittest import TestCase

from cfnlint.api import lint
from cfnlint.decode.cfn_yaml import loads
from cfnlint.template import Template

_TEMPLATE = """
Parameters:
  Stage:
    Type: String
Mappings:
  Domains:
    OneBox:
      Name: onebox
    Prod:
      Name: prod
Conditions:
  IsOneBox: !Equals [gamma, !FindInMap [Domains, OneBox, Name]]
  IsProd: !Equals [gamma, !FindInMap [Domains, Prod, Name]]
  IsNotProd: !Not [!Equals [!FindInMap [Domains, Prod, Name], prod]]
  IsDynamic: !Equals [gamma, !FindInMap [Domains, !Ref Stage, Name]]
  IsMissing: !Equals [gamma, !FindInMap [Domains, Missing, Name]]
"""


class TestFindInMapConditions(TestCase):
    def setUp(self):
        self.conditions = Template("", loads(_TEMPLATE), ["us-east-1"]).conditions

    def _can_be_true(self, name):
        return bool(list(self.conditions.build_scenarios({name: {True}})))

    def test_literal_keys_are_resolved(self):
        self.assertFalse(self._can_be_true("IsOneBox"))
        self.assertFalse(self._can_be_true("IsProd"))
        self.assertFalse(self._can_be_true("IsNotProd"))

    def test_unresolvable_stays_unknown(self):
        # IsDynamic looks Name up by a Ref, and no mapping entry has the
        # value gamma, so it can never be true (issue #5178).  IsMissing
        # has only literal keys and no such entry, so it stays unknown.
        self.assertFalse(self._can_be_true("IsDynamic"))
        self.assertTrue(self._can_be_true("IsMissing"))

    def test_boolean_values_compare_as_strings(self):
        for mapped, literal in (("true", '"true"'), ('"true"', "true")):
            template = f"""
            Mappings:
              Flags:
                Feature:
                  Enabled: {mapped}
            Conditions:
              IsOn: !Equals [!FindInMap [Flags, Feature, Enabled], {literal}]
            """
            conditions = Template("", loads(template), ["us-east-1"]).conditions
            self.assertEqual(
                list(conditions.build_scenarios({"IsOn": {True, False}})),
                [{"IsOn": True}],
            )

    def test_fixed_conditions_do_not_use_up_scenarios(self):
        names = [f"C{i}" for i in range(8)]
        template = """
        Parameters:
          Env:
            Type: String
        Mappings:
          Stages:
            S1:
              Name: stage1
        Conditions:
          UseShared: !Equals [!Ref Env, shared]
        """ + "".join(
            f"""
          {name}: !Equals [integ{i}, !FindInMap [Stages, S1, Name]]"""
            for i, name in enumerate(names)
        )
        conditions = Template("", loads(template), ["us-east-1"]).conditions

        scenarios = list(
            conditions.build_scenarios(
                {name: {True, False} for name in [*names, "UseShared"]}
            )
        )

        self.assertEqual(
            scenarios,
            [
                {**dict.fromkeys(names, False), "UseShared": True},
                {**dict.fromkeys(names, False), "UseShared": False},
            ],
        )


_INCLUDE = (
    "{Name: AWS::Include, "
    'Parameters: {Location: "s3://amzn-s3-demo-bucket/snippet.yaml"}}'
)

_TRANSFORM_TEMPLATE = """
AWSTemplateFormatVersion: "2010-09-09"
Mappings:
{mappings}
Conditions:
  IsGamma: !Equals [gamma, !FindInMap [Domains, Prod, Name]]
Resources:
  GammaOnly:
    Type: AWS::CloudFormation::WaitConditionHandle
    Condition: IsGamma
  Dependent:
    Type: AWS::CloudFormation::WaitConditionHandle
    DependsOn: GammaOnly
"""

_NO_TRANSFORM = """
  Domains:
    Prod:
      Name: gamma
"""

# Fn::Transform at each level the lookup [Domains, Prod, Name] reads.
_TRANSFORM_ON_LOOKUP_PATH = {
    "map entry": f"""
  Domains:
    Prod:
      Name: gamma
      Fn::Transform: {_INCLUDE}
""",
    "map": f"""
  Domains:
    Prod:
      Name: gamma
    Fn::Transform: {_INCLUDE}
""",
    "Mappings section": f"""
  Domains:
    Prod:
      Name: gamma
  Fn::Transform: {_INCLUDE}
""",
}

# Fn::Transform at levels the lookup [Domains, Prod, Name] does not read.
_TRANSFORM_OFF_LOOKUP_PATH = {
    "another map entry": f"""
  Domains:
    Prod:
      Name: gamma
    Other:
      Fn::Transform: {_INCLUDE}
""",
    "another map": f"""
  Domains:
    Prod:
      Name: gamma
  Others:
    Fn::Transform: {_INCLUDE}
""",
}


class TestFindInMapTransform(TestCase):
    """A Fn::Transform can set any key of the level it sits in, so a
    Fn::FindInMap with literal keys is resolved only when no level it
    reads holds one."""

    def _is_gamma(self, mappings):
        template = _TRANSFORM_TEMPLATE.format(mappings=mappings)
        conditions = Template("", loads(template), ["us-east-1"]).conditions
        return list(conditions.build_scenarios({"IsGamma": {True, False}}))

    def test_transform_on_the_lookup_path_stays_unknown(self):
        for level, mappings in _TRANSFORM_ON_LOOKUP_PATH.items():
            with self.subTest(level=level):
                self.assertEqual(
                    self._is_gamma(mappings),
                    [{"IsGamma": True}, {"IsGamma": False}],
                )

    def test_transform_off_the_lookup_path_is_resolved(self):
        for level, mappings in {
            "none": _NO_TRANSFORM,
            **_TRANSFORM_OFF_LOOKUP_PATH,
        }.items():
            with self.subTest(level=level):
                self.assertEqual(self._is_gamma(mappings), [{"IsGamma": True}])

    def test_e3005_when_transform_is_on_the_lookup_path(self):
        for level, mappings in _TRANSFORM_ON_LOOKUP_PATH.items():
            with self.subTest(level=level):
                matches = lint(_TRANSFORM_TEMPLATE.format(mappings=mappings))
                self.assertEqual(
                    [match.message for match in matches if match.rule.id == "E3005"],
                    ["'GammaOnly' will not exist when condition 'IsGamma' is False"],
                )

    def test_no_e3005_when_the_lookup_is_resolved(self):
        for level, mappings in {
            "none": _NO_TRANSFORM,
            **_TRANSFORM_OFF_LOOKUP_PATH,
        }.items():
            with self.subTest(level=level):
                matches = lint(_TRANSFORM_TEMPLATE.format(mappings=mappings))
                self.assertNotIn("E3005", [match.rule.id for match in matches])


_ALARM = """
  {name}:
    Type: AWS::CloudWatch::Alarm
    Condition: {condition}
    Properties:
      AlarmName: !Sub "${{AWS::StackName}}-CPUUtilization-SEV0"
      ComparisonOperator: GreaterThanThreshold
      EvaluationPeriods: 1
      MetricName: CPUUtilization
      Namespace: AWS/ECS
      Period: 60
      Statistic: Average
      Threshold: 80
"""


_REGION_TEMPLATE = """
Mappings:
  RegionSettings:
    us-east-1:
      Primary: "true"
      Secondary: "false"
      Either: "true"
    us-west-2:
      Primary: "false"
      Secondary: "true"
      Either: "true"
Conditions:
  CreatePrimary: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", Primary]
    - "true"
  CreateSecondary: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", Secondary]
    - "true"
  CreateEither: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", Either]
    - "true"
  IsEast: !Equals [!Ref "AWS::Region", us-east-1]
  Never: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", Primary]
    - never
"""


class TestFindInMapRefConditions(TestCase):
    """Fn::Equals on a Fn::FindInMap keyed by a Ref are related through
    the values that make each of them true (issue #5178)."""

    def setUp(self):
        self.conditions = Template(
            "", loads(_REGION_TEMPLATE), ["us-east-1"]
        ).conditions

    def _scenarios(self, **status):
        return list(
            self.conditions.build_scenarios(
                {name: {value} for name, value in status.items()}
            )
        )

    def test_disjoint_lookups_cannot_both_be_true(self):
        self.assertEqual(self._scenarios(CreatePrimary=True, CreateSecondary=True), [])
        self.assertTrue(self._scenarios(CreatePrimary=True, CreateSecondary=False))
        self.assertTrue(self._scenarios(CreatePrimary=False, CreateSecondary=True))

    def test_overlapping_lookups_can_both_be_true(self):
        self.assertTrue(self._scenarios(CreatePrimary=True, CreateEither=True))
        self.assertTrue(self._scenarios(CreateSecondary=True, CreateEither=True))

    def test_subset_lookup_implies_the_wider_one(self):
        self.assertEqual(self._scenarios(CreatePrimary=True, CreateEither=False), [])
        self.assertTrue(self._scenarios(CreatePrimary=False, CreateEither=True))

    def test_lookup_is_related_to_a_direct_ref_comparison(self):
        self.assertEqual(self._scenarios(IsEast=True, CreateSecondary=True), [])
        self.assertTrue(self._scenarios(IsEast=True, CreatePrimary=True))

    def test_lookup_that_never_matches_cannot_be_true(self):
        self.assertEqual(self._scenarios(Never=True), [])
        self.assertTrue(self._scenarios(Never=False))

    def test_second_key_ref(self):
        template = """
        Parameters:
          Stage:
            Type: String
        Mappings:
          Flags:
            Feature:
              Dev: "true"
              Prod: "false"
        Conditions:
          IsDev: !Equals [!FindInMap [Flags, Feature, !Ref Stage], "true"]
          IsProdStage: !Equals [!Ref Stage, Prod]
        """
        conditions = Template("", loads(template), ["us-east-1"]).conditions
        self.assertEqual(
            list(conditions.build_scenarios({"IsDev": {True}, "IsProdStage": {True}})),
            [],
        )

    def test_boolean_mapping_values_are_related(self):
        # Issue #5259: CloudFormation accepts boolean mapping values and
        # Fn::Equals compares them as the strings "true"/"false", so a
        # Ref-keyed lookup returning booleans relates to a direct Ref
        # comparison exactly like the string form.  The literal may be
        # written either way, and mapping values may mix the two forms.
        for dev_value, prod_value, literal in (
            ("true", "false", "true"),
            ("true", "false", '"true"'),
            ('"true"', "false", "true"),
            ("true", '"false"', "true"),
        ):
            template = f"""
            Parameters:
              Environment:
                Type: String
                AllowedValues: [dev, prod]
            Mappings:
              Settings:
                dev:
                  UseShared: {dev_value}
                prod:
                  UseShared: {prod_value}
            Conditions:
              UseShared: !Equals
                - !FindInMap [Settings, !Ref Environment, UseShared]
                - {literal}
              IsProd: !Equals [!Ref Environment, prod]
            """
            conditions = Template("", loads(template), ["us-east-1"]).conditions
            self.assertEqual(
                list(
                    conditions.build_scenarios({"UseShared": {True}, "IsProd": {True}})
                ),
                [],
                (dev_value, prod_value, literal),
            )
            self.assertTrue(
                list(
                    conditions.build_scenarios({"UseShared": {True}, "IsProd": {False}})
                ),
                (dev_value, prod_value, literal),
            )

    def test_numeric_mapping_values_are_related(self):
        template = """
        Parameters:
          Environment:
            Type: String
            AllowedValues: [dev, prod]
        Mappings:
          Settings:
            dev:
              Level: 1
            prod:
              Level: 0
        Conditions:
          IsLevelOne: !Equals [!FindInMap [Settings, !Ref Environment, Level], "1"]
          IsProd: !Equals [!Ref Environment, prod]
        """
        conditions = Template("", loads(template), ["us-east-1"]).conditions
        self.assertEqual(
            list(conditions.build_scenarios({"IsLevelOne": {True}, "IsProd": {True}})),
            [],
        )

    def test_second_key_ref_boolean_values(self):
        template = """
        Parameters:
          Stage:
            Type: String
        Mappings:
          Flags:
            Feature:
              Dev: true
              Prod: false
        Conditions:
          IsDev: !Equals [!FindInMap [Flags, Feature, !Ref Stage], true]
          IsProdStage: !Equals [!Ref Stage, Prod]
        """
        conditions = Template("", loads(template), ["us-east-1"]).conditions
        self.assertEqual(
            list(conditions.build_scenarios({"IsDev": {True}, "IsProdStage": {True}})),
            [],
        )

    def test_unreadable_mapping_stays_unknown(self):
        # A list mapping value cannot be compared as a string, so the
        # solver must not relate the two conditions.  (Boolean values
        # used to be treated this way too, until issue #5259.)
        template = """
        Mappings:
          RegionSettings:
            us-east-1:
              Primary: [true]
              Secondary: "false"
            us-west-2:
              Primary: "false"
              Secondary: "true"
        Conditions:
          CreatePrimary: !Equals
            - !FindInMap [RegionSettings, !Ref "AWS::Region", Primary]
            - "true"
          CreateSecondary: !Equals
            - !FindInMap [RegionSettings, !Ref "AWS::Region", Secondary]
            - "true"
        """
        conditions = Template("", loads(template), ["us-east-1"]).conditions
        self.assertTrue(
            list(
                conditions.build_scenarios(
                    {"CreatePrimary": {True}, "CreateSecondary": {True}}
                )
            )
        )


class TestFindInMapPrimaryIdentifiers(TestCase):
    def test_e3019_uses_resolved_conditions(self):
        template = (
            """
AWSTemplateFormatVersion: "2010-09-09"
Mappings:
  DomainMapping:
    OneBoxDomain:
      Name: onebox
    ProdDomain:
      Name: prod
Conditions:
  OneBoxStage: !Equals [gamma, !FindInMap [DomainMapping, OneBoxDomain, Name]]
  ProdStage: !Equals [gamma, !FindInMap [DomainMapping, ProdDomain, Name]]
Resources:"""
            + _ALARM.format(name="OneBoxCpuAlarm", condition="OneBoxStage")
            + _ALARM.format(name="ProdCpuAlarm", condition="ProdStage")
        )
        unconditional = "\n".join(
            line
            for line in template.splitlines()
            if not line.startswith("    Condition:")
        )

        self.assertNotIn("E3019", [match.rule.id for match in lint(template)])
        self.assertIn("E3019", [match.rule.id for match in lint(unconditional)])

    def test_e3019_region_keyed_conditions(self):
        # Issue #5178: exactly one condition is true in each region the
        # mapping lists, so the shared AlarmName is used once.
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Mappings:
  RegionSettings:
    us-east-1:
      PrimaryAlarm: "true"
      SecondaryAlarm: "false"
    us-west-2:
      PrimaryAlarm: "false"
      SecondaryAlarm: "true"
Conditions:
  CreatePrimary: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", PrimaryAlarm]
    - "true"
  CreateSecondary: !Equals
    - !FindInMap [RegionSettings, !Ref "AWS::Region", SecondaryAlarm]
    - "true"
Resources:
  PrimaryAlarm:
    Type: AWS::CloudWatch::CompositeAlarm
    Condition: CreatePrimary
    Properties:
      AlarmName: example-e3019-region-key
      AlarmRule: "FALSE"
  SecondaryAlarm:
    Type: AWS::CloudWatch::CompositeAlarm
    Condition: CreateSecondary
    Properties:
      AlarmName: example-e3019-region-key
      AlarmRule: "FALSE"
"""
        self.assertNotIn("E3019", [match.rule.id for match in lint(template)])

        # When the mapping lets both conditions be true in one region the
        # duplicate is real and still reported.
        overlapping = template.replace(
            '      SecondaryAlarm: "false"', '      SecondaryAlarm: "true"', 1
        )
        self.assertIn("E3019", [match.rule.id for match in lint(overlapping)])

    def test_e3019_boolean_mapping_values(self):
        # Issue #5259 template A: boolean mapping values with a boolean
        # literal.  UseShared is true for dev only and IsProd for prod
        # only, so the shared LogGroupName is used once.
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Environment:
    Type: String
    AllowedValues: [dev, prod]
Mappings:
  Settings:
    dev:
      UseShared: true
    prod:
      UseShared: false
Conditions:
  UseShared: !Equals [!FindInMap [Settings, !Ref Environment, UseShared], true]
  IsProd: !Equals [!Ref Environment, prod]
Resources:
  SharedLogGroup:
    Type: AWS::Logs::LogGroup
    Condition: UseShared
    Properties:
      LogGroupName: !Sub "${AWS::StackName}-logs"
  OwnLogGroup:
    Type: AWS::Logs::LogGroup
    Condition: IsProd
    Properties:
      LogGroupName: !Sub "${AWS::StackName}-logs"
"""
        self.assertNotIn("E3019", [match.rule.id for match in lint(template)])

        # When the mapping makes UseShared true for prod as well, both
        # resources can be created together and the duplicate is real.
        overlapping = template.replace("UseShared: false", "UseShared: true", 1)
        self.assertIn("E3019", [match.rule.id for match in lint(overlapping)])


class TestFindInMapMutuallyExclusiveProperties(TestCase):
    def test_e3020_boolean_mapping_values_and_literal(self):
        # Issue #5259 templates B and C: mutually exclusive properties
        # set through Fn::If on conditions that cannot both be true,
        # whether the boolean is in the mapping, the Fn::Equals literal,
        # or both.
        template = """
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Environment:
    Type: String
    AllowedValues: [dev, prod]
Mappings:
  Settings:
    dev:
      UseShared: {dev_value}
    prod:
      UseShared: {prod_value}
Conditions:
  UseShared: !Equals [!FindInMap [Settings, !Ref Environment, UseShared], {literal}]
  IsProd: !Equals [!Ref Environment, prod]
Resources:
  Alarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      Namespace: AWS/SQS
      MetricName: ApproximateNumberOfMessagesVisible
      ComparisonOperator: GreaterThanThreshold
      EvaluationPeriods: 1
      Period: 300
      Threshold: 10
      Statistic: !If [UseShared, Maximum, !Ref "AWS::NoValue"]
      ExtendedStatistic: !If [IsProd, p90, !Ref "AWS::NoValue"]
"""
        for dev_value, prod_value, literal in (
            ("true", "false", "true"),  # template B
            ('"true"', '"false"', "true"),  # template C
            ("true", "false", '"true"'),
        ):
            rendered = template.format(
                dev_value=dev_value, prod_value=prod_value, literal=literal
            )
            self.assertNotIn(
                "E3020",
                [match.rule.id for match in lint(rendered)],
                (dev_value, prod_value, literal),
            )

        # When the mapping makes UseShared true for prod as well, both
        # properties can be set together and E3020 is real.
        overlapping = template.format(
            dev_value="true", prod_value="true", literal="true"
        )
        self.assertIn("E3020", [match.rule.id for match in lint(overlapping)])


_LOOKUP = "!Equals [extended, !FindInMap [Settings, Current, Mode]]"
_TOGGLE = '!Equals [!Ref Toggle, "on"]'


def _queue_template(condition, delay, resource_condition="", mode="standard"):
    return f"""
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  LongDelay:
    Type: Number
    Default: 9999
  Toggle:
    Type: String
    Default: "off"
    AllowedValues: ["on", "off"]
Mappings:
  Settings:
    Current:
      Mode: {mode}
Conditions:
  UseLongDelay: {condition}
Resources:
  Queue:
    Type: AWS::SQS::Queue
    {resource_condition}
    Properties:
      DelaySeconds: {delay}
  Placeholder:
    Type: AWS::CloudFormation::WaitConditionHandle
"""


class TestFindInMapResolvedRef(TestCase):
    """A Ref is validated with its resolved value (W1030) where the
    condition a literal key lookup decides lets the value be used.
    The default of LongDelay is above the maximum of DelaySeconds."""

    _IF_TRUE = "!If [UseLongDelay, !Ref LongDelay, 0]"
    _IF_FALSE = "!If [UseLongDelay, 0, !Ref LongDelay]"

    def _w1030(self, *args, **kwargs):
        return [
            match.message
            for match in lint(_queue_template(*args, **kwargs))
            if match.rule.id == "W1030"
        ]

    def test_ref_on_the_branch_the_lookup_selects(self):
        for delay, mode, branch in (
            (self._IF_FALSE, "standard", "Fn::If/2'"),
            (self._IF_TRUE, "extended", "Fn::If/1'"),
        ):
            messages = self._w1030(_LOOKUP, delay, mode=mode)
            self.assertEqual(len(messages), 1)
            self.assertTrue(messages[0].endswith(branch), messages[0])

    def test_ref_on_the_branch_the_lookup_never_selects(self):
        self.assertEqual(self._w1030(_LOOKUP, self._IF_TRUE), [])
        self.assertEqual(self._w1030(_LOOKUP, self._IF_FALSE, mode="extended"), [])

    def test_ref_in_a_resource_with_the_condition(self):
        condition = "Condition: UseLongDelay"
        self.assertEqual(self._w1030(_LOOKUP, "!Ref LongDelay", condition), [])
        self.assertEqual(
            len(self._w1030(_LOOKUP, "!Ref LongDelay", condition, mode="extended")),
            1,
        )

    def test_literal_comparison(self):
        literal = "!Equals [extended, standard]"
        self.assertEqual(self._w1030(literal, self._IF_TRUE), [])
        self.assertEqual(len(self._w1030(literal, self._IF_FALSE)), 1)

    def test_lookup_combined_with_a_parameter(self):
        # The Fn::And is false whatever Toggle is.  The Fn::Or follows
        # Toggle, so either branch can be selected.
        fn_and = f"!And [{_LOOKUP}, {_TOGGLE}]"
        fn_or = f"!Or [{_LOOKUP}, {_TOGGLE}]"
        self.assertEqual(self._w1030(fn_and, self._IF_TRUE), [])
        self.assertEqual(len(self._w1030(fn_and, self._IF_FALSE)), 1)
        self.assertEqual(len(self._w1030(fn_or, self._IF_TRUE)), 1)
        self.assertEqual(len(self._w1030(fn_or, self._IF_FALSE)), 1)
