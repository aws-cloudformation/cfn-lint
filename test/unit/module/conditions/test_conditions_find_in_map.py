"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from unittest import TestCase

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
        self.assertTrue(self._can_be_true("IsDynamic"))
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
