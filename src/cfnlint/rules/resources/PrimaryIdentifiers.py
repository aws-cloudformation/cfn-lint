"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import itertools
from copy import copy
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from cfnlint._typing import RuleMatches
from cfnlint.jsonschema._utils import equal
from cfnlint.rules import CloudFormationLintRule, RuleMatch
from cfnlint.schema import PROVIDER_SCHEMA_MANAGER, ResourceNotFoundError
from cfnlint.template import Template


@dataclass
class _Cache:
    """Answers that do not depend on the region, kept across region groups:
    each resource's scenarios, and whether a set of merged conditions has a
    scenario."""

    scenarios: Dict[str, Any] = field(default_factory=dict)
    merged: Dict[Any, List[Dict[str, bool]]] = field(default_factory=dict)


@dataclass
class _Seen:
    conditions: Dict[str, Set[bool]] = field(init=True, default_factory=dict)
    resources: Set[str] = field(init=True, default_factory=set)
    instance: Dict[str, Any] = field(init=True, default_factory=dict)


class PrimaryIdentifiers(CloudFormationLintRule):
    id = "E3019"
    shortdesc = "Validate that all resources have unique primary identifiers"
    description = (
        "Use the primary identifiers in a resource schema to validate that "
        "resources inside the template are unique"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/resources-section-structure.html"
    tags = ["parameters", "resources"]

    def __init__(self):
        super().__init__()

        self.config_definition = {
            "exceptions": {
                "default": {
                    "AWS::CodeBuild::Project": {
                        "primaryIdentifier": ["/properties/Name"]
                    },
                    "AWS::DataZone::ProjectMembership": {
                        # The published primaryIdentifier also lists
                        # MemberIdentifier and MemberIdentifierType, but
                        # both are read-only, so E3019 skips the type.
                        # This exception keeps the rule checking
                        # memberships by domain, project, and member
                        # instead: a second membership for the same
                        # member is a real duplicate (AlreadyExists on
                        # deploy), while different members deploy fine.
                        "primaryIdentifier": [
                            "/properties/DomainIdentifier",
                            "/properties/ProjectIdentifier",
                            "/properties/Member",
                        ]
                    },
                },
                "type": "object",
                "itemtype": "object",
            }
        }
        self.configure()

    def _merge_conditions(
        self, conditions1: Dict[str, Set[bool]], conditions2: Dict[str, Set[bool]]
    ):
        for k2, v2 in conditions2.items():
            if k2 in conditions1:
                if v2 != conditions1[k2]:
                    raise ValueError("Condition mismatch")
            conditions1[k2] = v2

        return conditions1

    def _find_duplicates(
        self,
        cfn: Template,
        resource_type: str,
        ids: List[str],
        region: Optional[str],
        cache: _Cache,
    ) -> List[_Seen]:
        """The identifier values more than one resource has in ``region``.
        ``cache`` keeps the answers that do not depend on the region, for the
        other region groups."""
        seens: List[_Seen] = []
        for resource_name, resource_attributes in cfn.get_resources(
            resource_type
        ).items():
            condition = resource_attributes.get("Condition")
            if (
                region is not None
                and condition
                and True
                not in cfn.conditions.build_scenerios_on_region(condition, region)
            ):
                # The resource is not created in this region.  Building its
                # scenarios with the region would rule them all out too; this
                # only saves building them.
                continue
            properties = resource_attributes.get("Properties", {})
            if resource_name in cache.scenarios:
                scenarios = cache.scenarios[resource_name]
            else:
                scenarios = cfn.get_object_without_conditions(properties, region=region)
                if cfn.conditions.region_independent(
                    self._conditions_used([resource_attributes])
                ):
                    cache.scenarios[resource_name] = scenarios
            for scenario in scenarios:
                object = scenario.get("Object")
                conditions = scenario.get("Scenario")
                if conditions is None:
                    conditions = {}
                # we need to change this to a set for implies to work
                conditions = {k: set([v]) for k, v in conditions.items()}

                # if there is a resource level condition lets see if its valid
                # and add it to the scenario as needed
                if condition:
                    if scenario:
                        if not cfn.conditions.check_implies(scenario, condition):
                            continue
                    conditions[condition] = set([True])

                # validate object is an object just in case it was emptied out
                # from the condition (Ref: AWS::NoValue)
                if not isinstance(object, dict):
                    continue

                # get_object_without_conditions will return all elements
                # so we are going to filter down to the ids that we care about
                identifiers = {id: object.get(id) for id in ids}
                # if any of the identifiers are None that means the service
                # will define it and we can skip this test
                if any(identifier is None for identifier in identifiers.values()):
                    continue

                # build the element
                element = _Seen(conditions, set([resource_name]), identifiers)

                found = False
                for seen in seens:
                    if equal(seen.instance, element.instance):
                        try:
                            merged_conditions = self._merge_conditions(
                                copy(seen.conditions), copy(element.conditions)
                            )
                            # if conditions are empty we found it
                            if not merged_conditions:
                                found = True
                                seen.resources.add(resource_name)
                            for _ in self._merged_scenarios(
                                cfn, merged_conditions, region, cache
                            ):
                                seen.resources.add(resource_name)
                                # because the conditions could be unique
                                # we will validate conditions being equal
                                # and only say found if they match
                                if equal(element.conditions, seen.conditions):
                                    found = True
                                break

                        except ValueError:
                            continue

                # add anything not already Found to the seens element
                if not found:
                    seens.append(element)

        return [seen for seen in seens if len(seen.resources) > 1]

    @staticmethod
    def _has_nested_if(properties: Any) -> bool:
        """Whether ``properties`` is an Fn::If with another Fn::If inside a
        branch."""
        if not isinstance(properties, dict) or list(properties) != ["Fn::If"]:
            return False

        def has_if(value: Any) -> bool:
            if isinstance(value, dict):
                return "Fn::If" in value or any(has_if(v) for v in value.values())
            if isinstance(value, list):
                return any(has_if(v) for v in value)
            return False

        branches = properties["Fn::If"]
        return isinstance(branches, list) and any(has_if(b) for b in branches[1:])

    @staticmethod
    def _conditions_used(resources: Iterable[Dict[str, Any]]) -> Set[str]:
        """The names in each resource's Condition and in the Fn::If of its
        Properties.  This must include every name that
        get_object_without_conditions builds scenarios from, or regions that
        differ for that name share one group."""
        names: Set[str] = set()

        def walk(value) -> None:
            if isinstance(value, dict):
                fn_if = value.get("Fn::If")
                if isinstance(fn_if, list) and fn_if and isinstance(fn_if[0], str):
                    names.add(fn_if[0])
                for v in value.values():
                    walk(v)
            elif isinstance(value, list):
                for v in value:
                    walk(v)

        for resource in resources:
            if isinstance(resource.get("Condition"), str):
                names.add(resource["Condition"])
            walk(resource.get("Properties"))
        return names

    @staticmethod
    def _merged_scenarios(
        cfn: Template,
        conditions: Dict[str, Set[bool]],
        region: Optional[str],
        cache: _Cache,
    ) -> List[Dict[str, bool]]:
        key = frozenset((k, frozenset(v)) for k, v in conditions.items())
        if key in cache.merged:
            return cache.merged[key]
        # The loop that reads this stops at the first scenario.
        scenarios = list(
            itertools.islice(cfn.conditions.build_scenarios(conditions, region), 1)
        )
        if cfn.conditions.region_independent(conditions):
            cache.merged[key] = scenarios
        return scenarios

    @staticmethod
    def _merge_duplicate(
        duplicates: List[Tuple[str, _Seen]], resource: str, seen: _Seen
    ) -> None:
        for name, duplicate in duplicates:
            if name == resource and equal(duplicate.instance, seen.instance):
                duplicate.resources.update(seen.resources)
                return
        duplicates.append(
            (resource, _Seen(instance=seen.instance, resources=set(seen.resources)))
        )

    def _validate_resource_type_uniqueness(self, cfn, resource_type, ids):
        # Resources and Fn::If branches can differ by region, so each group
        # of regions that decides the region conditions the same way is
        # checked on its own (see Conditions.group_regions).  A resource
        # gets one finding for each identifier value, naming every resource
        # that shares it in any of the regions.
        resources = cfn.get_resources(resource_type).values()
        conditions = self._conditions_used(resources)
        groups = [cfn.regions]
        if any(self._has_nested_if(r.get("Properties")) for r in resources):
            # get_object_without_conditions leaves such an Fn::If unresolved,
            # so a region could hide the scenario where the names match.
            # The check is broad on purpose: compare once without a region.
            groups = [[None]]
        elif conditions and len(cfn.regions) > 1:
            groups = cfn.conditions.group_regions(cfn.regions, conditions)

        duplicates: List[Tuple[str, _Seen]] = []
        # Per resource type, so it is keyed by resource name only.
        cache = _Cache()
        compared_without_region = False
        for regions in groups:
            region: Optional[str] = regions[0]
            if region is not None and not cfn.conditions.region_possible(region):
                # The rules rule the region out, so no scenario holds there.
                # Compare without a region instead, once for all such groups.
                if compared_without_region:
                    continue
                compared_without_region = True
                region = None
            for seen in self._find_duplicates(
                cfn, resource_type, ids, region=region, cache=cache
            ):
                for resource in seen.resources:
                    self._merge_duplicate(duplicates, resource, seen)

        matches = []
        for resource, seen in duplicates:
            path = ["Resources", resource, "Properties"]
            if len(seen.instance) == 1:
                key = list(seen.instance.keys())[0]
                path.append(key)

            message = (
                f"Primary identifiers {seen.instance!r} should "
                "have unique values across the resources "
                f"{seen.resources!r}"
            )

            matches.append(RuleMatch(path, message))

        return matches

    def match(self, cfn: Template) -> RuleMatches:
        tS = set()
        for _, resource_properties in cfn.get_resources().items():
            t = resource_properties.get("Type")
            if isinstance(t, str):
                tS.add(t)

        matches = []
        for t in tS:
            try:
                if t in self.config.get("exceptions", {}):
                    schema = self.config.get("exceptions", {}).get(t)
                else:
                    schema = PROVIDER_SCHEMA_MANAGER.get_resource_schema(
                        cfn.regions[0], t
                    ).schema

                # we are worried about primary identifiers that can be set
                # by the customer so if any primary identifiers are read
                # only we have to skip evaluation
                primary_ids = schema.get("primaryIdentifier", [])
                if not primary_ids:
                    continue

                read_only_ids = schema.get("readOnlyProperties", [])

                if any(id in read_only_ids for id in primary_ids):
                    continue

                primary_ids = [id.replace("/properties/", "") for id in primary_ids]
                # most primaryIdentifiers are at the root level. At this time
                # we can only validate if they are at the root of Properties
                if any("/" in id for id in primary_ids):
                    continue
                matches.extend(
                    self._validate_resource_type_uniqueness(cfn, t, primary_ids)
                )
            except ResourceNotFoundError:
                continue
        return matches
