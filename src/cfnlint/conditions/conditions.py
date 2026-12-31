"""
Copyright 2019 Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import itertools
import logging
import traceback
from functools import lru_cache
from typing import Any, Iterable, Iterator, Set, Tuple

from sympy import And, Implies, Not, Or, Symbol
from sympy.assumptions.cnf import EncodedCNF
from sympy.logic.boolalg import BooleanFalse, BooleanTrue
from sympy.logic.inference import satisfiable

from cfnlint.conditions._condition import ConditionNamed
from cfnlint.conditions._equals import Equal, EqualParameter
from cfnlint.conditions._errors import UnknownSatisfisfaction
from cfnlint.conditions._rule import Rule
from cfnlint.conditions._utils import add_equivalence, equals_string, get_hash
from cfnlint.helpers import get_partition, is_function

LOGGER = logging.getLogger(__name__)


def _ref_name(instance: Any) -> str | None:
    fn_k, fn_v = is_function(instance)
    if fn_k == "Ref" and isinstance(fn_v, str):
        return fn_v
    return None


def _is_literal_map(instance: Any) -> bool:
    # A key the YAML decoder kept as a non-string (an unquoted account ID)
    # could be the one a Ref resolves to, so such a map is not read.  This
    # mirrors the context conditions solver, which relates the same
    # Fn::FindInMap lookups for the rules that use it.
    return (
        isinstance(instance, dict)
        and "Fn::Transform" not in instance
        and all(isinstance(k, str) for k in instance)
    )


def _find_in_map_true_values(
    fn_v: Any, mappings: Any, value: str
) -> tuple[str, frozenset[str], frozenset[str]] | None:
    """For a Fn::FindInMap with one key a Ref and the other keys static,
    return the hash of the Ref, the Ref values whose lookup returns
    ``value``, and the Ref values whose lookup returns anything at all.
    A Ref value with no entry is in neither set, because the lookup
    fails for it rather than returning a different value.  Returns None
    when the mapping cannot be read as written."""
    if not isinstance(mappings, dict) or "Fn::Transform" in mappings:
        return None
    if not isinstance(fn_v, list) or len(fn_v) != 3:
        return None
    map_name, top_key, second_key = fn_v
    if not isinstance(map_name, str):
        return None
    mapping = mappings.get(map_name)
    if not isinstance(mapping, dict) or not _is_literal_map(mapping):
        return None

    if (ref := _ref_name(top_key)) is not None and isinstance(second_key, str):
        if not all(_is_literal_map(entry) for entry in mapping.values()):
            return None
        lookups = {
            k: entry[second_key] for k, entry in mapping.items() if second_key in entry
        }
    elif (ref := _ref_name(second_key)) is not None and isinstance(top_key, str):
        entry = mapping.get(top_key)
        if not isinstance(entry, dict) or not _is_literal_map(entry):
            return None
        lookups = entry
    else:
        return None

    # CloudFormation compares Fn::Equals operands as strings, so a boolean
    # or numeric mapping value is read through equals_string: true matches
    # the literal "true" (and a boolean true literal, which _init_parameter
    # has already normalised the same way).  A list or dict value cannot be
    # compared that way, so such a mapping stays unreadable.
    if not all(isinstance(v, (str, int, float, bool)) for v in lookups.values()):
        return None

    return (
        get_hash({"Ref": ref}),
        frozenset(k for k, v in lookups.items() if equals_string(v) == value),
        frozenset(lookups),
    )


def _equal_true_values(
    equal: Equal, mappings: Any
) -> list[tuple[str, frozenset[str], bool, frozenset[str] | None]]:
    """Return, for each Ref an Fn::Equals depends on, the hash of the Ref,
    the Ref values that make the Fn::Equals true, whether the dependence
    comes through a Fn::FindInMap lookup, and the Ref values the lookup
    can be read for (None for a direct Ref, whose value is always known
    once the Ref itself is)."""
    results: list[tuple[str, frozenset[str], bool, frozenset[str] | None]] = []
    for param, other in ((equal.left, equal.right), (equal.right, equal.left)):
        if not isinstance(param, EqualParameter) or not isinstance(other, str):
            continue
        if (ref := _ref_name(param.value)) is not None:
            results.append((get_hash({"Ref": ref}), frozenset([other]), False, None))
            continue
        fn_k, fn_v = is_function(param.value)
        if fn_k == "Fn::FindInMap":
            found = _find_in_map_true_values(fn_v, mappings, other)
            if found is not None:
                results.append((found[0], found[1], True, found[2]))
    return results


def _mentions_pseudo(value: Any) -> bool:
    """Whether ``value`` holds AWS::Region or AWS::Partition as a value."""
    if isinstance(value, dict):
        return any(_mentions_pseudo(v) for v in value.values())
    if isinstance(value, list):
        return any(_mentions_pseudo(v) for v in value)
    return value in ("AWS::Region", "AWS::Partition")


class Conditions:
    """Conditions provides the logic for relating individual condition together"""

    _max_scenarios: int = 128  # equivalent to 2^7

    def __init__(self, cfn) -> None:
        self._conditions: dict[str, ConditionNamed] = {}
        self._parameters: dict[str, list[str]] = {}
        self._rules: list[Rule] = []
        # Whether a rule reads AWS::Region or AWS::Partition, directly or
        # through a condition it names, which lets it tie any Fn::Equals to
        # the region.
        self._rules_read_region = False
        # Answers that depend only on the template and the region, kept
        # across resource types.
        self._region_possible: dict[str, bool] = {}
        self._forced: dict[tuple[str, str], bool | None] = {}
        # The raw Mappings section is read for Fn::FindInMap lookups keyed
        # by a Ref: the context Mappings drops non-string keys, and a
        # dropped key could be the one a Ref resolves to.
        self._mappings = cfn.template.get("Mappings")
        self._init_conditions(cfn=cfn)
        self._init_parameters(cfn=cfn)
        self._init_rules(cfn=cfn)
        self._rule_parameter_equals = self._init_rule_parameter_equals(cfn=cfn)
        self._cnf, self._solver_params = self._build_cnf(list(self._conditions.keys()))
        # Answers from satisfiable, keyed by condition statuses and parameter
        # values.  Nothing _satisfiable reads changes after __init__.
        self._satisfiable_cache: dict[
            tuple[frozenset[tuple[str, bool]], tuple[tuple[str, Any], ...]], bool
        ] = {}
        # build_scenerios_on_region answers for conditions the region
        # pins nothing on: the solver query is then the base CNF alone,
        # identical for every region, so it is answered once per
        # condition instead of once per condition per region.
        self._region_independent_scenarios: dict[str, list[bool]] = {}

    def _init_conditions(self, cfn):
        conditions = cfn.template.get("Conditions")
        if isinstance(conditions, dict):
            conditions = self._resolve_find_in_maps(
                conditions, cfn.template.get("Mappings")
            )
            for k, _ in conditions.items():
                try:
                    self._conditions[k] = ConditionNamed(k, conditions)
                except ValueError as e:
                    LOGGER.debug(
                        "Captured error while building condition %s: %s", k, str(e)
                    )
                except Exception as e:  # pylint: disable=broad-exception-caught
                    if LOGGER.getEffectiveLevel() == logging.DEBUG:
                        error_message = traceback.format_exc()
                    else:
                        error_message = str(e)
                    LOGGER.debug(
                        "Captured unknown error while building condition %s: %s",
                        k,
                        error_message,
                    )

    def _resolve_find_in_maps(self, value: Any, mappings: Any) -> Any:
        """Replace Fn::FindInMap with literal keys by the value from Mappings"""
        if isinstance(value, list):
            return [self._resolve_find_in_maps(v, mappings) for v in value]
        if not isinstance(value, dict):
            return value

        if len(value) == 1 and "Fn::FindInMap" in value:
            keys = value["Fn::FindInMap"]
            if (
                isinstance(keys, list)
                and len(keys) == 3
                and all(isinstance(key, str) for key in keys)
            ):
                found = mappings
                for key in keys:
                    # A transform can set any key of the level it sits in,
                    # so a level holding Fn::Transform is not read.
                    if not isinstance(found, dict) or "Fn::Transform" in found:
                        found = None
                        break
                    found = found.get(key)
                if isinstance(found, (str, int, float, bool)):
                    return found
            return value

        return {k: self._resolve_find_in_maps(v, mappings) for k, v in value.items()}

    def _init_parameters(self, cfn: Any) -> None:
        parameters = cfn.template.get("Parameters")
        if not isinstance(parameters, dict):
            return
        for parameter_name, parameter in parameters.items():
            if not isinstance(parameter, dict):
                continue
            # For AWS::SSM::Parameter::Value<...> parameters the
            # AllowedValues point to SSM paths, not to the value Ref
            # returns: CloudFormation validates them against the
            # parameter key, so they do not constrain the resolved
            # value a condition compares against.  An
            # AWS::SSM::Parameter::Name parameter keeps its
            # AllowedValues, because there the key is the value Ref
            # returns and CloudFormation enforces them on it.
            parameter_type = parameter.get("Type")
            if isinstance(parameter_type, str) and parameter_type.startswith(
                "AWS::SSM::Parameter::Value<"
            ):
                continue
            allowed_values = parameter.get("AllowedValues")
            if not allowed_values or not isinstance(allowed_values, list):
                continue

            param_hash = get_hash({"Ref": parameter_name})
            self._parameters[param_hash] = []
            for allowed_value in allowed_values:
                if isinstance(allowed_value, (str, int, float, bool)):
                    self._parameters[param_hash].append(
                        get_hash(equals_string(allowed_value))
                    )

    def _init_rules(self, cfn: Any) -> None:
        rules = cfn.template.get("Rules")
        conditions = cfn.template.get("Conditions", {})
        if not isinstance(rules, dict) or not isinstance(conditions, dict):
            return
        # Resolve the lookups in the conditions a rule names as the
        # Conditions section is, so a rule's Fn::Equals have the same hashes
        # as the conditions' and share their solver variables.
        conditions = self._resolve_find_in_maps(
            conditions, cfn.template.get("Mappings")
        )
        for k, v in rules.items():
            if not isinstance(v, dict):
                continue
            try:
                rule = Rule(v, conditions)
                reads_region = any(self._depends_on_region(e) for e in rule.equals)
                self._rules.append(rule)
                self._rules_read_region |= reads_region
            except ValueError as e:
                LOGGER.debug("Captured error while building rule %s: %s", k, str(e))
            except Exception as e:  # pylint: disable=broad-exception-caught
                if LOGGER.getEffectiveLevel() == logging.DEBUG:
                    error_message = traceback.format_exc()
                else:
                    error_message = str(e)
                LOGGER.debug(
                    "Captured unknown error while building rule %s: %s",
                    k,
                    error_message,
                )

    def _init_rule_parameter_equals(self, cfn: Any) -> list[tuple[str, str, str]]:
        """Collect the Fn::Equals in Rules that compare one template parameter
        to a literal value, as (parameter name, literal, equal hash).

        These are pinned to True/False in ``satisfiable`` when a value for the
        parameter has been resolved, so a value that a rule assertion rules
        out makes the scenario unsatisfiable.
        """
        parameters = cfn.template.get("Parameters")
        if not isinstance(parameters, dict):
            return []

        ref_hashes = {get_hash({"Ref": name}): name for name in parameters}
        results: list[tuple[str, str, str]] = []
        seen: set[str] = set()
        for rule in self._rules:
            for equal in rule.equals:
                if equal.hash in seen or equal.is_static is not None:
                    continue
                if len(equal.parameters) != 1:
                    continue
                literal = equal.left if isinstance(equal.left, str) else equal.right
                name = ref_hashes.get(equal.parameters[0].hash)
                if not isinstance(literal, str) or name is None:
                    continue
                seen.add(equal.hash)
                results.append((name, literal, equal.hash))
        return results

    def _rule_parameter_props(self, parameter_values: dict[str, Any]) -> list[Any]:
        props: list[Any] = []
        for name, literal, equal_hash in self._rule_parameter_equals:
            value = parameter_values.get(name)
            if not isinstance(value, str):
                continue
            if value == literal:
                props.append(Symbol(equal_hash))
            else:
                props.append(Not(Symbol(equal_hash)))
        return props

    def get(self, name: str, default: Any = None) -> ConditionNamed:
        """Return the conditions"""
        return self._conditions.get(name, default)

    def _build_cnf(
        self, condition_names: list[str]
    ) -> Tuple[EncodedCNF, dict[str, Any]]:
        cnf = EncodedCNF()

        # build parameters and equals into solver
        equal_vars: dict[str, Symbol | BooleanFalse | BooleanTrue] = {}

        equals: dict[str, Equal] = {}

        def _build_equal_vars(c_equals: list[Equal]):
            for c_equal in c_equals:
                if c_equal.hash in equal_vars:
                    continue

                if c_equal.is_static is not None:
                    if c_equal.is_static:
                        equal_vars[c_equal.hash] = BooleanTrue()
                    else:
                        equal_vars[c_equal.hash] = BooleanFalse()
                else:
                    equal_vars[c_equal.hash] = Symbol(c_equal.hash)
                    # See if parameter in this equals is the same as another equals
                    # Only add the "not both true" clause when each Equals
                    # compares the shared parameter to a literal. When an
                    # Equals compares two Refs both can be true at the same
                    # time, so pinning them apart drops real scenarios.
                    if len(c_equal.parameters) == 1:
                        for param in c_equal.parameters:
                            for e_hash, e_equals in equals.items():
                                if (
                                    len(e_equals.parameters) == 1
                                    and param in e_equals.parameters
                                ):
                                    # equivalent to NAND logic. We want to make
                                    # sure that both equals are not both True
                                    # at the same time
                                    cnf.add_prop(
                                        ~(equal_vars[c_equal.hash] & equal_vars[e_hash])
                                    )
                equals[c_equal.hash] = c_equal

        for rule in self._rules:
            _build_equal_vars(rule.equals)

        for condition_name in condition_names:
            _build_equal_vars(self._conditions[condition_name].equals)

        # Determine if a set of conditions can never be all false
        allowed_values = {k: list(v) for k, v in self._parameters.items()}
        if allowed_values:
            # iteration 1 cleans up all the hash values
            # from allowed_values to know if we
            # used them all
            for _, equal_1 in equals.items():
                for param in equal_1.parameters:
                    if param.hash not in allowed_values:
                        continue
                    if isinstance(equal_1.left, str):
                        if get_hash(equal_1.left) in allowed_values[param.hash]:
                            allowed_values[param.hash].remove(get_hash(equal_1.left))
                        else:
                            equal_vars[equal_1.hash] = BooleanFalse()
                    if isinstance(equal_1.right, str):
                        if get_hash(equal_1.right) in allowed_values[param.hash]:
                            allowed_values[param.hash].remove(get_hash(equal_1.right))
                        else:
                            equal_vars[equal_1.hash] = BooleanFalse()

            # iteration 2 builds the cnf formulas to make sure any empty lists
            # are now full not equals
            for allowed_hash, allowed_value in allowed_values.items():
                # means the list is empty and all allowed values are validated
                # so not all equals can be false
                if not allowed_value:
                    prop = None
                    for _, equal_1 in equals.items():
                        for param in equal_1.parameters:
                            if allowed_hash == param.hash:
                                if prop is None:
                                    prop = Not(equal_vars[equal_1.hash])
                                else:
                                    prop = prop & Not(equal_vars[equal_1.hash])
                    # Need to make sure they aren't all False
                    # So Not(Not(Equal1) & Not(Equal2))
                    # When Equal1 False and Equal2 False
                    # Not(True & True) = False allowing this not to happen
                    if prop is not None:
                        cnf.add_prop(Not(prop))

        self._add_find_in_map_constraints(cnf, equals, equal_vars)

        # Create a Symbol per condition name and add implication constraints
        # so that build_true_cnf/build_false_cnf can use the simple Symbol
        # instead of the full boolean expression (avoids CNF explosion).
        # We add condition symbols to equal_vars FIRST so that when
        # build_cnf is called, nested !Condition references resolve to
        # the simple Symbol instead of expanding the full expression.
        cond_symbols: dict[str, Symbol] = {}
        for condition_name in condition_names:
            cond_symbols[condition_name] = Symbol(f"__cond_{condition_name}")

        # Build equivalences using cond_symbols for nested condition refs
        # but NOT for the condition being defined (to avoid circularity)
        for condition_name in condition_names:
            cond_sym = cond_symbols[condition_name]
            # Merge equal_vars with other condition symbols (excluding self)
            build_params = dict(equal_vars)
            for other_name, other_sym in cond_symbols.items():
                if other_name != condition_name:
                    build_params[other_name] = other_sym
            cond_expr = self._conditions[condition_name].build_cnf(build_params)
            add_equivalence(cnf, cond_sym, cond_expr)

        equal_vars.update(cond_symbols)

        for rule in self._rules:
            cnf.add_prop(rule.build_cnf(equal_vars))

        return (cnf, equal_vars)

    def _add_find_in_map_constraints(
        self,
        cnf: EncodedCNF,
        equals: dict[str, Equal],
        equal_vars: dict[str, Symbol | BooleanFalse | BooleanTrue],
    ) -> None:
        """Relate Fn::Equals that depend on one Ref through Fn::FindInMap.

        An Fn::Equals on a lookup keyed by a Ref is true exactly for the
        Ref values whose mapping entry equals the literal, so two such
        Fn::Equals on the same Ref cannot both be true when those value
        sets are disjoint, and one implies the other when its set is a
        subset.  The same holds against an Fn::Equals on the Ref itself.
        Without this the solver treats the lookups as unrelated booleans
        and checks scenarios a mapping keeps apart, such as two resources
        with one primary identifier gated by mutually exclusive
        region conditions (issue #5178)."""
        by_ref: dict[str, list[tuple[Any, frozenset[str], bool]]] = {}
        for equal in equals.values():
            for ref_hash, values, via_map, _ in _equal_true_values(
                equal, self._mappings
            ):
                by_ref.setdefault(ref_hash, []).append(
                    (equal_vars[equal.hash], values, via_map)
                )

        for members in by_ref.values():
            for var, values, via_map in members:
                # No Ref value makes the lookup return the literal, and a
                # Ref value with no entry fails the lookup, so this
                # Fn::Equals can never be true.
                if via_map and not values:
                    clause = Not(var)
                    if not isinstance(clause, BooleanTrue):
                        cnf.add_prop(clause)
            for (var_a, values_a, map_a), (
                var_b,
                values_b,
                map_b,
            ) in itertools.combinations(members, 2):
                # Direct Ref comparisons are already related above.
                if not (map_a or map_b):
                    continue
                clauses = []
                if values_a.isdisjoint(values_b):
                    clauses.append(Or(Not(var_a), Not(var_b)))
                if values_a <= values_b:
                    clauses.append(Or(Not(var_a), var_b))
                if values_b <= values_a:
                    clauses.append(Or(Not(var_b), var_a))
                for clause in clauses:
                    if not isinstance(clause, BooleanTrue):
                        cnf.add_prop(clause)

    def build_scenarios(
        self, conditions: dict[str, Set[bool]], region: str | None = None
    ) -> Iterator[dict[str, bool]]:
        """Given a list of condition names this function will
        yield scenarios that represent those conditions and
        there result (True/False)

        Args:
            conditions (dict[str, Set[bool]]): The condition names and the
                values each may take
            region (str, optional): Decide each Fn::Equals on AWS::Region
                or AWS::Partition as it is in this region

        Returns:
            Iterator[dict[str, bool]]: yield dict objects of {ConditionName: True/False}
        """
        # nothing to yield if there are no conditions
        if len(conditions) == 0:
            return

        c_cnf = self._cnf.copy()
        if region:
            self._add_region_facts(c_cnf, self._all_equals(), region)
        condition_names = []
        conditions_set = {}
        for condition_name, values in conditions.items():
            if condition_name in self._conditions:
                if values == {True}:
                    c_cnf.add_prop(
                        self._conditions[condition_name].build_true_cnf(
                            self._solver_params
                        )
                    )
                    conditions_set[condition_name] = True
                    continue
                if values == {False}:
                    c_cnf.add_prop(
                        self._conditions[condition_name].build_false_cnf(
                            self._solver_params
                        )
                    )
                    conditions_set[condition_name] = False
                    continue
            condition_names.append(condition_name)

        try:
            # Conditions that can only have one value would use up the
            # scenario limit below, so fix them before building the matrix
            if 2 ** len(condition_names) > self._max_scenarios:
                free_names = []
                for condition_name in condition_names:
                    condition = self._conditions[condition_name]
                    possible = []
                    for opt, build in (
                        (True, condition.build_true_cnf),
                        (False, condition.build_false_cnf),
                    ):
                        cnf = c_cnf.copy()
                        cnf.add_prop(build(self._solver_params))
                        if satisfiable(cnf):
                            possible.append(opt)
                    if len(possible) == 1:
                        conditions_set[condition_name] = possible[0]
                    else:
                        free_names.append(condition_name)
                condition_names = free_names

            # build a large matric of True/False options
            # based on the provided conditions
            scenarios_attempted = 0
            products = itertools.product([True, False], repeat=len(condition_names))

            for p in products:
                cnf = c_cnf.copy()
                params = dict(zip(condition_names, p))
                for condition_name, opt in params.items():
                    if opt:
                        cnf.add_prop(
                            self._conditions[condition_name].build_true_cnf(
                                self._solver_params
                            )
                        )
                    else:
                        cnf.add_prop(
                            self._conditions[condition_name].build_false_cnf(
                                self._solver_params
                            )
                        )

                # if the scenario can be satisfied then return it
                if satisfiable(cnf):
                    yield {**params, **conditions_set}

                scenarios_attempted += 1
                # On occassions people will use a lot of non-related conditions
                # this is fail safe to limit the maximum number of responses
                if scenarios_attempted >= self._max_scenarios:
                    return
        except KeyError:
            # KeyError is because the listed condition doesn't exist because of bad
            #  formatting or just the wrong condition name
            return

    def _build_cfn_implies(self, scenarios) -> And:
        conditions = []
        for condition_name, opt in scenarios.items():
            if opt:
                conditions.append(
                    self._conditions[condition_name].build_true_cnf(self._solver_params)
                )
            else:
                conditions.append(
                    self._conditions[condition_name].build_false_cnf(
                        self._solver_params
                    )
                )

        return And(*conditions)

    def check_implies(self, scenarios: dict[str, bool], implies: str) -> bool:
        """Based on a bunch of scenario conditions and their Truth/False value
        determine if implies condition is True any time the scenarios are satisfied
        solver, solver_params = self._build_solver(list(scenarios.keys()) + [implies])

        Args:
            scenarios (dict[str, bool]): A list of condition names
            and if they are True or False implies: the condition name that
            we are implying will also be True

        Returns:
            bool: if the implied condition will be True if the scenario is True
        """
        try:
            cnf = self._cnf.copy()
            # if the implies condition has to be false in the scenarios we
            # know it can never be true
            if not scenarios.get(implies, True):
                return False

            and_condition = self._build_cfn_implies(scenarios)
            cnf.add_prop(and_condition)
            implies_condition = self._conditions[implies].build_true_cnf(
                self._solver_params
            )
            cnf.add_prop(Not(Implies(and_condition, implies_condition)))

            results = satisfiable(cnf)
            if results:
                return False

            return True
        except KeyError:
            # KeyError is because the listed condition doesn't exist because of bad
            #  formatting or just the wrong condition name
            return True

    @lru_cache
    def is_always_true(self, condition_name: str) -> bool:
        """Determine if a condition provably always evaluates to true.

        Args:
            condition_name (str): The name of the condition to validate

        Returns:
            bool: True when the condition cannot evaluate to False,
                otherwise False
        """
        if condition_name not in self._conditions:
            return False
        return self.check_implies({}, condition_name)

    def group_regions(
        self, regions: Iterable[str], conditions: Iterable[str] | None = None
    ) -> list[list[str]]:
        """Group ``regions`` that decide every Fn::Equals on AWS::Region and
        AWS::Partition the same way.  Scenarios built for one region of a
        group hold for every region in it.

        With ``conditions``, only the Fn::Equals those conditions are built
        from are compared, each by the value the region facts force on it
        (true, false or either), along with what build_scenerios_on_region
        returns for those conditions.  When a rule reads AWS::Region or
        AWS::Partition, directly or through a condition it names, it can tie
        those conditions to the region, so the rules' Fn::Equals are compared
        too.

        Args:
            regions (Iterable[str]): The regions to group
            conditions (Iterable[str], optional): The condition names the
                scenarios will use

        Returns:
            list[list[str]]: The groups, in the order of their first region
        """
        equals = self._all_equals()
        groups: dict[tuple[Any, ...], list[str]] = {}
        if conditions is None:
            names = set(self._conditions)
        else:
            names = {name for name in conditions if name in self._conditions}
        candidates = [eql for name in names for eql in self._conditions[name].equals]
        if self._rules_read_region:
            candidates += [eql for rule in self._rules for eql in rule.equals]
        used = {eql.hash: eql for eql in candidates if self._depends_on_region(eql)}
        direct = [eql for eql in used.values() if self._compares_pseudo_ref(eql)]
        indirect = [eql for eql in used.values() if not self._compares_pseudo_ref(eql)]
        # build_scenerios_on_region decides a resource's own Condition.  Its
        # answers follow from the Fn::Equals compared above; keeping
        # them in the key keeps the groups right if that function changes
        # (test_mapping_condition fails if they stop agreeing and this is
        # dropped).
        region_conditions = sorted(
            name
            for name in names
            if any(self._depends_on_region(e) for e in self._conditions[name].equals)
        )
        for region in regions:
            key: list[Any] = [
                value for _, value in self._decide_for_region(direct, region)
            ]
            missing = [
                eql for eql in indirect if (region, eql.hash) not in self._forced
            ]
            if missing:
                cnf = self._cnf.copy()
                self._add_region_facts(cnf, equals, region)
                for eql in missing:
                    self._forced[(region, eql.hash)] = self._forced_value(cnf, eql)
            key.extend(self._forced[(region, eql.hash)] for eql in indirect)
            key.extend(
                tuple(self.build_scenerios_on_region(name, region))
                for name in region_conditions
            )
            if self._rules_read_region:
                # A region the rules rule out is compared differently.
                key.append(self.region_possible(region))
            groups.setdefault(tuple(key), []).append(region)
        return list(groups.values())

    def region_possible(self, region: str) -> bool:
        """Whether the conditions and rules can all hold in ``region``.  A
        rule that asserts another region rules it out.

        Args:
            region (str): The region

        Returns:
            bool: False when the region facts contradict the rules
        """
        if region not in self._region_possible:
            cnf = self._cnf.copy()
            self._add_region_facts(cnf, self._all_equals(), region)
            # satisfiable returns {} for a CNF with no clauses.
            self._region_possible[region] = satisfiable(cnf) is not False
        return self._region_possible[region]

    def region_independent(self, conditions: Iterable[str]) -> bool:
        """Whether scenarios built from ``conditions`` are the same in every
        region: none of them reads AWS::Region or AWS::Partition, and no rule
        reads it.

        Args:
            conditions (Iterable[str]): Condition names

        Returns:
            bool: True when no region changes the scenarios
        """
        if self._rules_read_region:
            return False
        return not any(
            self._depends_on_region(eql)
            for name in conditions
            if name in self._conditions
            for eql in self._conditions[name].equals
        )

    @staticmethod
    def _compares_pseudo_ref(eql: Equal) -> bool:
        """Whether the Fn::Equals compares Ref AWS::Region or Ref
        AWS::Partition to a string."""
        return bool(eql.is_region[0] or eql.is_partition[0])

    @classmethod
    def _depends_on_region(cls, eql: Equal) -> bool:
        """Whether the Fn::Equals compares Ref AWS::Region or Ref
        AWS::Partition to a string, or holds AWS::Region or AWS::Partition as
        a value inside an operand.  A wrong match only costs speed: more
        groups and less reuse."""
        return cls._compares_pseudo_ref(eql) or any(
            _mentions_pseudo(parameter.value) for parameter in eql.parameters
        )

    def _forced_value(self, cnf: EncodedCNF, eql: Equal) -> bool | None:
        """True or False when ``cnf`` forces the Fn::Equals to that value,
        None when it allows both."""
        symbol = self._solver_params[eql.hash]
        can_be = []
        for value, clause in ((True, symbol), (False, Not(symbol))):
            test = cnf.copy()
            test.add_prop(clause)
            if satisfiable(test):
                can_be.append(value)
        return can_be[0] if len(can_be) == 1 else None

    def _all_equals(self) -> list[Equal]:
        """The Fn::Equals of every condition and rule."""
        return [eql for c in self._conditions.values() for eql in c.equals] + [
            eql for rule in self._rules for eql in rule.equals
        ]

    def _decide_for_region(
        self, equals: Iterable[Equal], region: str
    ) -> Iterator[tuple[Equal, bool]]:
        """Yield each Fn::Equals in ``equals`` that compares Ref AWS::Region
        or Ref AWS::Partition to a string, with its value in ``region``."""
        # A region fixes the partition too, so an Equals against
        # Ref AWS::Partition is decided the same way as one against Ref AWS::Region
        partition = get_partition(region)
        for eql in equals:
            is_region, equal_region = eql.is_region
            if is_region:
                yield eql, equal_region == region
            is_partition, equal_partition = eql.is_partition
            if is_partition:
                yield eql, equal_partition == partition

    def _add_region_facts(
        self, cnf: EncodedCNF, equals: Iterable[Equal], region: str
    ) -> bool:
        """Decide each Fn::Equals in ``equals`` that compares Ref AWS::Region
        or Ref AWS::Partition to a string for ``region``.  Returns whether
        any was decided."""
        found_pseudo = False
        for eql, value in self._decide_for_region(equals, region):
            found_pseudo = True
            symbol = self._solver_params[eql.hash]
            cnf.add_prop(And(symbol) if value else Not(symbol))
        return found_pseudo

    @lru_cache
    def build_scenerios_on_region(self, condition_name: str, region: str) -> list[bool]:
        """Based on a region validate if the condition_name could be true

        Args:
            condition_name (str): The name of the condition we are validating against
            region (str): the name of the region

        Returns:
            list[bool]: Returns True, False, or True and False depending on if the
               condition could be True, False or both based on the region parameter
        """
        # validate the condition name exists
        # return True/False if it doesn't
        if condition_name not in self._conditions:
            return [True, False]

        # A region fixes the partition too, so an Equals against
        # Ref AWS::Partition is decided the same way as one against
        # Ref AWS::Region.  The same holds for an Equals on a
        # Fn::FindInMap keyed by either pseudo parameter: the mapping
        # and the region decide the lookup, so the Equals is pinned
        # when the region has an entry and left free when it does not,
        # because a missing entry fails the lookup instead of making
        # the Equals false.  Only this condition's Equals are pinned
        # (a nested Condition reference contributes its Equals): pinning
        # another condition's lookup would let the constraints relating
        # Equals infer a value for a lookup this region has no entry
        # for, which is unknown rather than false.
        partition = get_partition(region)
        pseudo_values = {
            get_hash({"Ref": "AWS::Region"}): region,
            get_hash({"Ref": "AWS::Partition"}): partition,
        }
        pinned: set[str] = set()
        pin_props: list[Any] = []
        for eql in self._conditions[condition_name].equals:
            if eql.hash in pinned:
                continue
            var = self._solver_params.get(eql.hash)
            if var is None or isinstance(var, (BooleanTrue, BooleanFalse)):
                # Already decided in the CNF, for example an Equals of
                # two literals or a value outside AllowedValues.
                continue
            for is_pseudo, equal_value, value in (
                (*eql.is_region, region),
                (*eql.is_partition, partition),
            ):
                if is_pseudo:
                    pinned.add(eql.hash)
                    if equal_value == value:
                        pin_props.append(And(var))
                    else:
                        pin_props.append(Not(var))
            if eql.hash in pinned:
                continue
            for ref_hash, true_values, via_map, known_values in _equal_true_values(
                eql, self._mappings
            ):
                if not via_map or ref_hash not in pseudo_values:
                    continue
                value = pseudo_values[ref_hash]
                if value in true_values:
                    pinned.add(eql.hash)
                    pin_props.append(And(var))
                elif known_values is not None and value in known_values:
                    pinned.add(eql.hash)
                    pin_props.append(Not(var))

        # No shortcut for a condition that never mentions the region:
        # it can still be decided for every parameter value, for
        # example an Equals of two different literals, and only the
        # solver knows.  A condition the solver cannot decide either
        # way returns True and False below.  When the region pinned
        # nothing the query below does not depend on the region at
        # all, so the answer is cached per condition and reused for
        # every other region instead of re-solving.
        if not pinned:
            cached = self._region_independent_scenarios.get(condition_name)
            if cached is not None:
                return list(cached)

        # Copying the CNF is the expensive part on templates with many
        # conditions, so it happens only once a solve is unavoidable.
        cnf_region = self._cnf.copy()
        for prop in pin_props:
            cnf_region.add_prop(prop)

        results = []
        cnf_test = cnf_region.copy()
        cnf_test.add_prop(
            self._conditions[condition_name].build_true_cnf(self._solver_params)
        )
        if satisfiable(cnf_test):
            results.append(True)

        cnf_test = cnf_region.copy()
        cnf_test.add_prop(
            self._conditions[condition_name].build_false_cnf(self._solver_params)
        )
        if satisfiable(cnf_test):
            results.append(False)

        if not pinned:
            self._region_independent_scenarios[condition_name] = list(results)

        return results

    def satisfiable(
        self, conditions: dict[str, bool], parameter_values: dict[str, Any]
    ) -> bool:
        """Determine if the conditions can have the given statuses
        when parameters have the given values. Answers are cached on
        the instance.

        Args:
            conditions (dict[str, bool]): Condition names and whether
              each is True or False
            parameter_values (dict[str, Any]): Parameter names and values

        Returns:
            bool: True if the conditions are satisfied

        Raises:
            UnknownSatisfisfaction: If we don't know how to satisfy a condition
        """
        # The key keeps parameter order because _satisfiable reads
        # parameter_values in order. Without conditions the answer
        # depends on parameter_values only through rule assertions.
        try:
            key = (
                frozenset(conditions.items()),
                (
                    tuple(
                        (name, tuple(value) if isinstance(value, list) else value)
                        for name, value in parameter_values.items()
                    )
                    if conditions or self._rule_parameter_equals
                    else ()
                ),
            )
            cached = self._satisfiable_cache.get(key)
        except TypeError:
            return self._satisfiable(conditions, parameter_values)
        if cached is None:
            cached = self._satisfiable_cache[key] = self._satisfiable(
                conditions, parameter_values
            )
        return cached

    def _satisfiable(
        self, conditions: dict[str, bool], parameter_values: dict[str, Any]
    ) -> bool:
        rule_props = self._rule_parameter_props(parameter_values)
        if not conditions and not rule_props:
            if self._rules:
                satisfied = satisfiable(self._cnf, all_models=False)
                if satisfied is False:
                    return satisfied
                return True
            else:
                return True

        cnf = self._cnf.copy()
        at_least_one_param_found = False

        for condition_name, opt in conditions.items():
            if condition_name not in self._conditions:
                raise UnknownSatisfisfaction(
                    f"Can't resolve satisfaction for {condition_name!r}"
                )
            condition = self._conditions[condition_name]
            # A static Fn::Equals is true or false whatever the parameter
            # values are, so the status of a condition that has one always
            # goes to the solver.
            if any(c_equals.is_static is not None for c_equals in condition.equals):
                at_least_one_param_found = True
                if opt:
                    cnf.add_prop(condition.build_true_cnf(self._solver_params))
                else:
                    cnf.add_prop(condition.build_false_cnf(self._solver_params))
            for c_equals in condition.equals:
                found_params = {}
                for param, value in parameter_values.items():
                    ref_hash = get_hash({"Ref": param})

                    for c_equal_param in c_equals.parameters:
                        if isinstance(c_equal_param, EqualParameter):
                            if c_equal_param.satisfiable is False:
                                raise UnknownSatisfisfaction(
                                    f"Can't resolve satisfaction for {condition_name!r}"
                                )

                    if ref_hash in c_equals.parameters:
                        found_params = {ref_hash: value}

                if not found_params:
                    continue

                at_least_one_param_found = True
                if c_equals.test(found_params):
                    cnf.add_prop(Symbol(c_equals.hash))
                else:
                    cnf.add_prop(Not(Symbol(c_equals.hash)))

                if opt:
                    cnf.add_prop(
                        self._conditions[condition_name].build_true_cnf(
                            self._solver_params
                        )
                    )
                else:
                    cnf.add_prop(
                        self._conditions[condition_name].build_false_cnf(
                            self._solver_params
                        )
                    )

        if rule_props:
            # A resolved parameter value is constrained by a rule assertion.
            # Pin the scenario's conditions as well so assertions under a
            # RuleCondition are evaluated against this scenario.
            at_least_one_param_found = True
            for prop in rule_props:
                cnf.add_prop(prop)
            for condition_name, opt in conditions.items():
                if opt:
                    cnf.add_prop(
                        self._conditions[condition_name].build_true_cnf(
                            self._solver_params
                        )
                    )
                else:
                    cnf.add_prop(
                        self._conditions[condition_name].build_false_cnf(
                            self._solver_params
                        )
                    )

        if at_least_one_param_found is False:
            if self._rules:
                satisfied = satisfiable(self._cnf, all_models=False)
                if satisfied is False:
                    return satisfied
                return True
            else:
                return True

        satisfied = satisfiable(cnf, all_models=False)
        if satisfied is False:
            return satisfied
        return True
