"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Iterable, Iterator, TypeGuard

from sympy import Not, Or, Symbol, false, true
from sympy.assumptions.cnf import EncodedCNF
from sympy.logic.inference import satisfiable

from cfnlint.conditions._utils import add_equivalence, equals_string, get_hash
from cfnlint.context.conditions._condition import Condition
from cfnlint.context.conditions._equals import REF_PARTITION, REF_REGION, Equal
from cfnlint.context.conditions._utils import (
    build_instance_from_scenario,
    get_conditions_from_property,
)
from cfnlint.context.conditions.exceptions import Unsatisfiable
from cfnlint.helpers import get_partition, is_function

if TYPE_CHECKING:
    from cfnlint.context.context import Context, Parameter


def _ref_name(instance: Any) -> str | None:
    fn_k, fn_v = is_function(instance)
    if fn_k == "Ref" and isinstance(fn_v, str):
        return fn_v
    return None


def _is_literal_map(instance: Any) -> TypeGuard[dict[str, Any]]:
    # A key the YAML decoder kept as a non-string (an unquoted account ID)
    # could be the one a Ref resolves to, so such a map is not read.
    return (
        isinstance(instance, dict)
        and "Fn::Transform" not in instance
        and all(isinstance(k, str) for k in instance)
    )


def _find_in_map_true_values(
    fn_v: Any, mappings: dict[str, Any], value: str
) -> tuple[str, frozenset[str], frozenset[str]] | None:
    """For a Fn::FindInMap with one key a Ref and the other keys static,
    return the hash of the Ref, the Ref values whose lookup returns
    ``value``, and the Ref values the mapping has an entry for.  A Ref
    value with no entry is left out of the first set, because the lookup
    fails for it.  Returns None when the mapping cannot be read as written."""
    if "Fn::Transform" in mappings:
        return None
    if not isinstance(fn_v, list) or len(fn_v) != 3:
        return None
    map_name, top_key, second_key = fn_v
    if not isinstance(map_name, str):
        return None
    mapping = mappings.get(map_name)
    if not _is_literal_map(mapping):
        return None

    if (ref := _ref_name(top_key)) is not None and isinstance(second_key, str):
        if not all(_is_literal_map(entry) for entry in mapping.values()):
            return None
        lookups = {
            k: entry[second_key] for k, entry in mapping.items() if second_key in entry
        }
    elif (ref := _ref_name(second_key)) is not None and isinstance(top_key, str):
        entry = mapping.get(top_key)
        if not _is_literal_map(entry):
            return None
        lookups = entry
    else:
        return None

    # CloudFormation compares Fn::Equals operands as strings, so a boolean
    # or numeric mapping value is read through equals_string: true matches
    # the literal "true" (and a boolean true literal, which
    # EqualParameter.create_from_instance has already normalised the same
    # way).  A list or dict value cannot be compared that way, so such a
    # mapping stays unreadable.  This mirrors the conditions solver, which
    # relates the same Fn::FindInMap lookups for the rules that use it.
    if not all(isinstance(v, (str, int, float, bool)) for v in lookups.values()):
        return None

    return (
        get_hash({"Ref": ref}),
        frozenset(k for k, v in lookups.items() if equals_string(v) == value),
        frozenset(lookups),
    )


def _true_values(
    equal: Equal, mappings: dict[str, Any]
) -> list[tuple[str, frozenset[str], frozenset[str] | None]]:
    """Return, for each expression an Fn::Equals compares to a literal, the
    hash of the expression, the values of it that make the Fn::Equals true,
    and the values it can be decided for (None for every value).  A
    Fn::FindInMap keyed by a Ref also yields the Ref, decided only for the
    values the mapping has an entry for."""
    if not isinstance(equal.left.instance, str):
        return []
    if not isinstance(equal.right.instance, dict):
        return []
    results: list[tuple[str, frozenset[str], frozenset[str] | None]] = [
        (equal.right.hash, frozenset([equal.left.instance]), None)
    ]
    fn_k, fn_v = is_function(equal.right.instance)
    # left.instance is the literal in the string form CloudFormation
    # compares (equals_string, so a YAML true is "true"), whether the
    # literal was written as a string, a boolean, or a number.
    if fn_k == "Fn::FindInMap":
        found = _find_in_map_true_values(fn_v, mappings, equal.left.instance)
        if found is not None:
            results.append(found)
    return results


def _allowed_values_by_ref(
    parameters: dict[str, "Parameter"],
) -> dict[str, frozenset[str]]:
    """Map the Ref hash of each parameter whose AllowedValues are all
    strings to those values."""
    result = {}
    for name, parameter in parameters.items():
        allowed = parameter.allowed_values
        if (
            isinstance(allowed, list)
            and allowed
            and all(isinstance(v, str) for v in allowed)
        ):
            result[get_hash({"Ref": name})] = frozenset(allowed)
    return result


def _expand_conditions(
    conditions: dict[str, Condition], symbols: dict[str, Symbol]
) -> dict[str, Any]:
    """Each condition's expression with the conditions it references
    replaced by their own expressions, so it is in Fn::Equals symbols only.
    A condition in a reference cycle, or one that refers to such a
    condition, is left out."""
    expanded: dict[str, Any] = {}
    by_symbol = {symbol: name for name, symbol in symbols.items()}

    def expand(name: str, seen: frozenset[str]) -> Any:
        if name in expanded:
            return expanded[name]
        if name in seen:
            raise ValueError(name)
        expression = conditions[name].cnf
        nested = {
            symbol: expand(by_symbol[symbol], seen | {name})
            for symbol in getattr(expression, "free_symbols", set())
            if symbol in by_symbol
        }
        expanded[name] = expression.subs(nested) if nested else expression
        return expanded[name]

    for name in conditions:
        try:
            expand(name, frozenset())
        except ValueError:
            continue
    return expanded


def _expand_region_conditions(
    conditions: dict[str, Condition],
    symbols: dict[str, Symbol],
    region_equals: list[tuple[Any, frozenset[str], frozenset[str] | None, bool]],
    region_symbols: set[Any],
    tied_symbols: set[Any],
) -> dict[str, Any] | None:
    """Each condition that reads one of ``region_symbols``, with its expanded
    expression and the positions in ``region_equals`` of the ones it reads,
    or None when the expression is not known.  A condition that reads one of
    ``tied_symbols``, an Fn::Equals the value constraints tie to a region
    one, is None too: reducing it by the region alone would miss the tie.
    Returns None when a reference cycle hides what some conditions depend
    on."""
    expanded = _expand_conditions(conditions, symbols)
    if len(expanded) < len(conditions):
        return None
    result: dict[str, Any] = {}
    positions = {equal: i for i, (equal, _, _, _) in enumerate(region_equals)}
    for name, expression in expanded.items():
        free: set[Any] = getattr(expression, "free_symbols", set())
        if free & tied_symbols:
            result[name] = None
        elif free & region_symbols:
            result[name] = (
                expression,
                tuple(sorted(positions[s] for s in free & region_symbols)),
            )
    return result


# How the regions being validated decide the Fn::Equals in
# Conditions._region_equals, one entry for each way they decide them.
_RegionFacts = frozenset[tuple[bool | None, ...]]


# Up to this many symbols, at-most-one is written as one clause per pair.
_PAIRWISE_AT_MOST_ONE = 7


def _add_at_most_one(cnf: EncodedCNF, ref_hash: str, symbols: list[Any]) -> None:
    """Add clauses so that at most one of ``symbols`` is true."""
    if len(symbols) <= _PAIRWISE_AT_MOST_ONE:
        for a, b in itertools.combinations(symbols, 2):
            cnf.add_prop(Or(Not(a), Not(b)))
        return
    # Binary encoding: each symbol implies its own index in bit variables.
    bits = [
        Symbol(f"bit:{ref_hash}:{j}") for j in range((len(symbols) - 1).bit_length())
    ]
    for n, symbol in enumerate(symbols):
        for j, bit in enumerate(bits):
            cnf.add_prop(Or(Not(symbol), bit if (n >> j) & 1 else Not(bit)))


def _add_value_constraints(
    cnf: EncodedCNF,
    ref_hash: str,
    members: list[tuple[Symbol, frozenset[str]]],
    allowed: frozenset[str] | None,
) -> None:
    """Constrain the Fn::Equals that depend on one single-valued reference.

    Values that make the same members true are interchangeable and share
    one variable, which means "the reference has one of these values".  At
    most one variable is true, at least one is true when the reference is a
    parameter with AllowedValues, and each Fn::Equals is true exactly when
    one of its values' variables is.

    When the reference is a parameter with AllowedValues the domain is
    those values only: CloudFormation rejects any other value before
    creating anything, so a value outside AllowedValues can never make an
    Fn::Equals true.  Including it would leave a comparison against a
    disallowed value satisfiable, and rules would keep validating the
    Fn::If branch or resource that only that value could reach."""
    if allowed is not None:
        domain = set(allowed)
    else:
        domain = set().union(*(values for _, values in members))
    classes: dict[tuple[int, ...], None] = {}
    for value in sorted(domain):
        signature = tuple(n for n, (_, values) in enumerate(members) if value in values)
        classes[signature] = None

    # A member true for exactly one class serves as that class's variable.
    variables: dict[tuple[int, ...], Any] = {}
    for n, (equal_cnf, _) in enumerate(members):
        own = [key for key in classes if n in key]
        if len(own) == 1 and own[0] not in variables:
            variables[own[0]] = equal_cnf
    for n, key in enumerate(classes):
        variables.setdefault(key, Symbol(f"value:{ref_hash}:{n}"))

    _add_at_most_one(cnf, ref_hash, list(variables.values()))
    if allowed is not None:
        cnf.add_prop(Or(*variables.values()))
    for n, (equal_cnf, _) in enumerate(members):
        own = [v for signature, v in variables.items() if n in signature]
        if own != [equal_cnf]:
            add_equivalence(cnf, equal_cnf, Or(*own))


@dataclass(frozen=True)
class Conditions:
    conditions: dict[str, Condition] = field(init=True, default_factory=dict)
    # The template's condition definitions and parameter constraints.
    _base_cnf: EncodedCNF = field(init=True, default_factory=EncodedCNF, compare=False)
    # Every pinned condition, including those assumed by scenario enumeration.
    _pins: frozenset[tuple[str, bool]] = field(
        init=True, default_factory=frozenset, compare=False
    )
    # The pins that are facts at this point in the template (resource/output
    # Condition, enclosing Fn::If).  Pins only *assumed* by condition-scenario
    # enumeration (see evolve(assumed=True)) are left out.  Reachability
    # questions (W1028) must be answered against these so that a value merely
    # being explored by enumeration is not mistaken for an impossible one.
    _hard_pins: frozenset[tuple[str, bool]] = field(
        init=True, default_factory=frozenset, compare=False
    )
    _condition_symbols: dict[str, Symbol] = field(
        init=True, default_factory=dict, compare=False
    )
    # Each Fn::Equals on AWS::Region or AWS::Partition: its symbol, the
    # values that make it true, the values it can be decided for (None for
    # every value) and whether those values are partitions.
    _region_equals: tuple[
        tuple[Any, frozenset[str], frozenset[str] | None, bool], ...
    ] = field(init=True, default=(), compare=False)
    # How each region being validated decides the Fn::Equals in
    # _region_equals: True, False, or None where a lookup has no entry for
    # the region and the Fn::Equals is left free.  Regions that decide them
    # the same way share one entry.  Empty means AWS::Region is not
    # restricted.  Pins are solved with the restriction; W1028 is answered
    # without it, because a branch for another region is reachable in that
    # region.
    _region_facts: _RegionFacts = field(
        init=True, default_factory=frozenset, compare=False
    )
    # Each condition whose Fn::Equals include one in _region_equals, with
    # its expression in Fn::Equals symbols and the positions in
    # _region_equals of the ones it reads, or None when that is not known.
    _region_conditions: dict[str, Any] = field(
        init=True, default_factory=dict, compare=False
    )
    # Caches that, like _satisfiable, hold only for this template: each
    # region condition reduced by an entry's values, the answers of
    # _is_satisfiable_with, and the _region_facts for a list of regions.
    _reduced: dict[tuple[str, tuple[bool | None, ...]], Any] = field(
        init=True, default_factory=dict, compare=False, repr=False
    )
    _satisfiable_with: dict[
        tuple[frozenset[tuple[str, bool]], frozenset[tuple[Any, bool]]], bool | None
    ] = field(init=True, default_factory=dict, compare=False, repr=False)
    _facts_by_regions: dict[tuple[str, ...], _RegionFacts] = field(
        init=True, default_factory=dict, compare=False, repr=False
    )
    # Whether a set of pins is satisfiable under a region restriction.  The
    # answer holds only for this _base_cnf, so pass the dict on only together
    # with it (evolve does).
    _satisfiable: dict[tuple[_RegionFacts, frozenset[tuple[str, bool]]], bool] = field(
        init=True, default_factory=dict, compare=False, repr=False
    )
    # _base_cnf plus each region restriction, built once.  Like _satisfiable
    # it holds only for this _base_cnf.
    _region_cnfs: dict[_RegionFacts, EncodedCNF] = field(
        init=True, default_factory=dict, compare=False, repr=False
    )
    _max_scenarios: int = field(init=False, default=128)
    _max_pin_attempts: int = field(init=False, default=2048)

    @property
    def cnf(self) -> EncodedCNF:
        """The template's condition clauses plus every pin and the region
        restriction, as a new copy."""
        return self._cnf_with(self._pins, self._region_facts)

    @property
    def hard_cnf(self) -> EncodedCNF:
        """The template's condition clauses plus the hard pins, as a new copy."""
        return self._cnf_with(self._hard_pins, frozenset())

    def _cnf_with(
        self,
        pins: frozenset[tuple[str, bool]],
        region_facts: _RegionFacts,
    ) -> EncodedCNF:
        if not region_facts:
            cnf = self._base_cnf.copy()
        else:
            if region_facts not in self._region_cnfs:
                region_cnf = self._base_cnf.copy()
                self._add_region_facts(region_cnf, region_facts)
                self._region_cnfs[region_facts] = region_cnf
            cnf = self._region_cnfs[region_facts].copy()
        for name, value in sorted(pins):
            sym = self._condition_symbols[name]
            cnf.add_prop(sym if value else Not(sym))
        return cnf

    def _decide_for_region(self, region: str) -> tuple[bool | None, ...]:
        partition = get_partition(region)
        # A lookup with no entry for the region fails there rather than
        # returning a different value.  The constraints that relate the
        # Fn::Equals on one pseudo parameter would let the others decide
        # that lookup, so none of them is decided for the region.
        undecided = {
            is_partition
            for _, _, domain, is_partition in self._region_equals
            if domain is not None
            and (partition if is_partition else region) not in domain
        }
        return tuple(
            (
                None
                if is_partition in undecided
                else (partition if is_partition else region) in values
            )
            for _, values, _, is_partition in self._region_equals
        )

    def _add_region_facts(self, cnf: EncodedCNF, region_facts: _RegionFacts) -> None:
        """Restrict the Fn::Equals in _region_equals to the combinations in
        ``region_facts``.

        Each entry gets a selector symbol that implies its facts, and one
        selector is true, so the clauses grow with the entries and facts
        instead of being multiplied out as Or(And(...), ...) would be.  A
        single entry adds its facts directly."""
        entries = []
        for decided in sorted(region_facts, key=repr):
            entries.append(
                [
                    equal if value else Not(equal)
                    for (equal, _, _, _), value in zip(self._region_equals, decided)
                    if value is not None
                ]
            )
        if len(entries) == 1:
            for fact in entries[0]:
                cnf.add_prop(fact)
            return
        selectors = []
        for n, facts in enumerate(entries):
            selector = Symbol(f"region:{n}")
            selectors.append(selector)
            for fact in facts:
                cnf.add_prop(Or(Not(selector), fact))
        cnf.add_prop(Or(*selectors))

    def _is_satisfiable(
        self, pins: frozenset[tuple[str, bool]], regional: bool
    ) -> bool:
        region_facts = self._region_facts if regional else frozenset()
        key = (region_facts, pins)
        if key not in self._satisfiable:
            answer = self._region_pins_hold(pins) if region_facts else None
            if answer is None:
                answer = bool(satisfiable(self._cnf_with(pins, region_facts)))
            self._satisfiable[key] = answer
        return self._satisfiable[key]

    def _region_pins_hold(self, pins: frozenset[tuple[str, bool]]) -> bool | None:
        """Whether ``pins`` are satisfiable under the region restriction,
        answered without the region clauses, or None when a pinned
        condition's expression is not known.

        Under an entry of _region_facts each pinned condition that reads the
        region reduces to an expression in the other symbols.  The pins hold
        under that entry when they hold without the restriction and each
        reduced expression has its condition's pin.  A condition the value
        constraints tie to the region through another Fn::Equals has no
        known expression, so the solver answers for it."""
        region_pins = [(n, v) for n, v in pins if n in self._region_conditions]
        if not region_pins:
            return self._is_satisfiable(pins, regional=False)
        if any(self._region_conditions[n] is None for n, _ in region_pins):
            return None
        for decided in self._region_facts:
            open_pins = []
            holds = True
            for name, pin in region_pins:
                expression = self._region_value(name, decided)
                if expression is None:
                    return None
                if isinstance(expression, bool):
                    holds = holds and expression == pin
                elif expression is not self._region_conditions[name][0]:
                    # An unreduced expression already has its pin through
                    # the condition's own clauses.
                    open_pins.append((expression, pin))
            if not holds:
                continue
            if open_pins:
                answer = self._is_satisfiable_with(pins, frozenset(open_pins))
                if answer is None:
                    return None
                if answer:
                    return True
            elif self._is_satisfiable(pins, regional=False):
                return True
        return False

    def _is_satisfiable_with(
        self, pins: frozenset[tuple[str, bool]], extra: frozenset[tuple[Any, bool]]
    ) -> bool | None:
        """Whether ``pins`` are satisfiable without the region restriction
        when each expression in ``extra`` also has its value, or None when an
        expression is too deep to encode."""
        key = (pins, extra)
        if key not in self._satisfiable_with:
            cnf = self._cnf_with(pins, frozenset())
            try:
                for n, (expression, value) in enumerate(sorted(extra, key=repr)):
                    if isinstance(expression, Symbol):
                        symbol = expression
                    else:
                        # A symbol for each expression keeps its clauses
                        # linear, as the condition definitions are (#4737).
                        symbol = Symbol(f"reduced:{n}")
                        add_equivalence(cnf, symbol, expression)
                    cnf.add_prop(symbol if value else Not(symbol))
            except RecursionError:
                self._satisfiable_with[key] = None
            else:
                self._satisfiable_with[key] = bool(satisfiable(cnf))
        return self._satisfiable_with[key]

    def _region_value(self, name: str, decided: tuple[bool | None, ...]) -> Any:
        """The condition's expression with the entry's values put in: True,
        False, what remains of it, or None when it is too deep to reduce."""
        expression, positions = self._region_conditions[name]
        values = tuple(decided[i] for i in positions)
        if all(value is None for value in values):
            return expression
        key = (name, values)
        if key not in self._reduced:
            try:
                expression = expression.subs(
                    {
                        self._region_equals[i][0]: value
                        for i, value in zip(positions, values)
                        if value is not None
                    }
                )
            except RecursionError:
                expression = None
            if expression is true:
                expression = True
            elif expression is false:
                expression = False
            self._reduced[key] = expression
        return self._reduced[key]

    @classmethod
    def create_from_instance(
        cls,
        conditions: Any,
        rules: dict[str, dict],
        parameters: dict[str, "Parameter"],
        mappings: Any = None,
    ) -> "Conditions":
        obj: dict[str, Condition] = {}
        if not isinstance(conditions, dict):
            raise ValueError("Conditions must be a object")
        for k, v in conditions.items():
            if not isinstance(k, str):
                # Condition logical IDs must be strings (rule E8001 reports
                # non-string names).  Skip them here so the sympy Symbol
                # table below never receives a non-string name, which would
                # raise TypeError before any rule gets to run.
                continue
            try:
                other_conditions = conditions.copy()
                del other_conditions[k]
                obj[k] = Condition.create_from_instance(v, other_conditions)
            except ValueError:
                obj[k] = Condition.create_from_instance(
                    {"Fn::Equals": [None, None]}, conditions
                )

        # Build EncodedCNF with a Symbol per condition name
        cnf = EncodedCNF()
        condition_symbols: dict[str, Symbol] = {}
        for name, cond in obj.items():
            sym = Symbol(name)
            condition_symbols[name] = sym
            # Add equivalence: Symbol(name) <-> condition's boolean expression
            add_equivalence(cnf, sym, cond.cnf)

        # A condition's equals includes those of every condition it references,
        # so visit each distinct Fn::Equals once (#4984).
        distinct_equals: dict[str, Equal] = {}
        for _, c_v in obj.items():
            for i in c_v.equals:
                distinct_equals.setdefault(i.hash, i)

        # A single-valued reference (a parameter, a pseudo-parameter such as
        # AWS::Region, or any expression compared to strings) takes one value,
        # so the Fn::Equals that depend on it are constrained together
        # (issues #4799, #5044).  The raw Mappings section is read: the
        # context Mappings drops non-string keys, and a dropped key could be
        # the one a Ref resolves to.
        if not isinstance(mappings, dict):
            mappings = {}
        equals_by_ref: dict[str, list[tuple[Symbol, frozenset[str]]]] = {}
        region_equals = []
        for i in distinct_equals.values():
            for ref_hash, values, domain in _true_values(i, mappings):
                equals_by_ref.setdefault(ref_hash, []).append((i.cnf, values))
                if ref_hash in (REF_REGION, REF_PARTITION):
                    region_equals.append(
                        (i.cnf, values, domain, ref_hash == REF_PARTITION)
                    )

        allowed_by_ref = _allowed_values_by_ref(parameters)
        for ref_hash, members in equals_by_ref.items():
            _add_value_constraints(cnf, ref_hash, members, allowed_by_ref.get(ref_hash))

        region_symbols = {equal for equal, _, _, _ in region_equals}
        tied_symbols = {
            equal
            for members in equals_by_ref.values()
            if any(equal in region_symbols for equal, _ in members)
            for equal, _ in members
            if equal not in region_symbols
        }
        region_conditions: dict[str, Any] | None = {}
        if region_symbols:
            try:
                region_conditions = _expand_region_conditions(
                    obj,
                    condition_symbols,
                    region_equals,
                    region_symbols,
                    tied_symbols,
                )
            except RecursionError:
                # Too deep to expand; the solver answers for these conditions.
                region_conditions = dict.fromkeys(obj)
        if region_conditions is None:
            # CloudFormation rejects a condition reference cycle, and its
            # clause can contradict a region, so the region is not
            # restricted for such a template.
            region_equals = []
            region_conditions = {}

        return cls(
            conditions=obj,
            _base_cnf=cnf,
            _condition_symbols=condition_symbols,
            _region_equals=tuple(region_equals),
            _region_conditions=region_conditions,
        )

    def evolve(self, status: dict[str, bool], assumed: bool = False) -> "Conditions":
        """Pin one or more conditions to a value.

        When ``assumed`` is True the pin is recorded only in the pins (used for
        pruning impossible scenarios) and not in the hard pins.  This is used by
        condition-scenario enumeration, which explores both values of a
        condition; those values are hypotheses, not facts, so a branch that
        merely disagrees with the scenario currently being enumerated must not
        be reported as unreachable.
        """

        if not status:
            return self

        all_same = True
        for condition, condition_status in status.items():
            if (
                condition in self.conditions
                and self.conditions[condition].status != condition_status
            ):
                all_same = False
                break
        if all_same:
            return self

        conditions: dict[str, Condition] = {}
        pins: set[tuple[str, bool]] = set()
        hard_pins = set(self._hard_pins)
        for condition, value in self.conditions.items():
            s = status.get(condition, value.status)
            try:
                conditions[condition] = value.evolve(status=s)
                if s is not None and condition in self._condition_symbols:
                    pins.add((condition, s))
                    # Only the conditions being pinned by *this* call, and only
                    # when they are facts (not enumeration hypotheses), join
                    # the hard pins.  Conditions carried over from a prior
                    # evolve are already there if they were facts, and must
                    # stay out if they were assumptions.
                    if not assumed and condition in status:
                        hard_pins.add((condition, s))
            except ValueError as e:
                raise Unsatisfiable(
                    new_status=status,
                    current_status=self.status,
                ) from e

        new_pins = frozenset(pins)
        if not self._is_satisfiable(new_pins, regional=True):
            raise Unsatisfiable(
                new_status=status,
                current_status=self.status,
            )

        return replace(
            self,
            conditions=conditions,
            _pins=new_pins,
            _hard_pins=frozenset(hard_pins),
        )

    def evolve_regions(self, regions: Iterable[str]) -> "Conditions":
        """Set the regions that AWS::Region can be.

        A resource Condition or Fn::If branch that no region in ``regions``
        can satisfy is then unsatisfiable.  Raises Unsatisfiable when the
        current pins cannot hold in any of ``regions``.  An empty ``regions``
        lifts the restriction.
        """
        if not self._region_equals:
            return self
        regions = tuple(regions)
        region_facts = self._facts_by_regions.get(regions)
        if region_facts is None:
            region_facts = frozenset(self._decide_for_region(r) for r in regions)
            self._facts_by_regions[regions] = region_facts
        if region_facts == self._region_facts:
            return self
        conditions = replace(self, _region_facts=region_facts)
        # Only the region can rule the pins out here: conditions that contradict
        # each other are validated as they are without the restriction.
        if not conditions._is_satisfiable(
            conditions._pins, regional=True
        ) and self._is_satisfiable(self._pins, regional=False):
            raise Unsatisfiable(new_status={}, current_status=self.status)
        return conditions

    def is_reachable(self, name: str, value: bool, regional: bool = False) -> bool:
        """Return whether ``name`` can take ``value`` given the forced facts.

        This is answered against the hard pins so that a condition merely being
        explored by scenario enumeration is not treated as impossible.  With
        ``regional`` the answer is for the regions being validated only.  An
        unknown condition is conservatively considered reachable.
        """
        if name not in self._condition_symbols:
            return True
        return self._is_satisfiable(self._hard_pins | {(name, value)}, regional)

    def _build_conditions(
        self, conditions: set[str], truncated: list[bool] | None = None
    ) -> Iterator["Conditions"]:
        """Yield up to ``_max_scenarios`` satisfiable scenarios.

        Conditions are pinned one at a time, True before False, so scenarios
        come in the same order as ``itertools.product``.  A set of pins that
        is unsatisfiable is skipped with every scenario that extends it.
        Every satisfiable set of pins extends to at least one scenario, so the
        first scenario is found within two pins per condition, and the search
        stops after ``_max_pin_attempts`` pins.
        """
        names = sorted(conditions)
        yielded = 0
        attempts = 0

        def scenarios(i: int, current: "Conditions") -> Iterator["Conditions"]:
            nonlocal yielded, attempts
            if i == len(names):
                yielded += 1
                yield current
                return
            name = names[i]
            for value in (True, False):
                # On occasions people will use a lot of non-related conditions
                # this is fail safe to limit the maximum number of responses
                # and the pins tried to find them
                if yielded >= self._max_scenarios or attempts >= self._max_pin_attempts:
                    if truncated is not None and not truncated:
                        truncated.append(True)
                    return
                attempts += 1
                try:
                    scenario = current.evolve({name: value}, assumed=True)
                except Unsatisfiable:
                    # evolve only returns satisfiable pins, so when one value
                    # is unsatisfiable the other is satisfiable and needs no
                    # solver call.  self may not have been solved yet.
                    if current is not self:
                        self._satisfiable[
                            (self._region_facts, current._pins | {(name, not value)})
                        ] = True
                    continue
                yield from scenarios(i + 1, scenario)

        yield from scenarios(0, self)

    def resolve_scenarios(
        self,
        instance: Any,
        context: "Context",
        conditions: Iterable[str],
        truncated: list[bool] | None = None,
    ) -> Iterator[tuple[Any, "Conditions"]]:
        """Yield ``(resolved_instance, scenario)`` for up to ``_max_scenarios``
        satisfiable assignments of ``conditions``, in sorted name order.
        """
        for scenario in self._build_conditions(set(conditions), truncated=truncated):
            yield (
                build_instance_from_scenario(
                    instance,
                    scenario.status,
                    is_root=True,
                    context=context,
                ),
                scenario,
            )

    def evolve_from_instance(
        self, instance: Any, context: "Context"
    ) -> Iterator[tuple[Any, "Conditions"]]:
        conditions = get_conditions_from_property(instance)

        for scenario in self._build_conditions(conditions):
            yield (
                build_instance_from_scenario(
                    instance,
                    scenario.status,
                    is_root=True,
                    context=context,
                ),
                scenario,
            )

    @property
    def status(self) -> dict[str, bool]:
        obj = {}
        for name, c in self.conditions.items():
            if c.status is not None:
                obj[name] = c.status

        return obj
