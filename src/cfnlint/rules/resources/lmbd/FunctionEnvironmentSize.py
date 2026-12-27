"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import base64
import json
import re
from typing import Any, Callable

from cfnlint.conditions import UnknownSatisfisfaction
from cfnlint.context.conditions.exceptions import Unsatisfiable
from cfnlint.helpers import is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

_MAX_ENV_SIZE = 4096
_SCALAR_TYPES = (str, int, float, bool)
_SUB_TOKEN_RE = re.compile(r"\$\{([^}]+)\}")
_VARIABLE_STACK_PSEUDOS = frozenset({"AWS::StackName", "AWS::StackId"})


def _format_scalar(value: str | int | float | bool) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _json_str_len(value: str) -> int:
    return len(json.dumps(value, ensure_ascii=False).encode("utf-8"))


def _collect_condition_names(value: Any) -> set[str]:
    names: set[str] = set()
    if isinstance(value, list):
        for item in value:
            names.update(_collect_condition_names(item))
    elif isinstance(value, dict):
        fn_k, fn_v = is_function(value)
        if fn_k == "Fn::If" and isinstance(fn_v, list) and len(fn_v) == 3:
            if isinstance(fn_v[0], str):
                names.add(fn_v[0])
            names.update(_collect_condition_names(fn_v[1]))
            names.update(_collect_condition_names(fn_v[2]))
        else:
            for item in value.values():
                names.update(_collect_condition_names(item))
    return names


def _is_unbound_param_without_allowed(validator: Validator, expr: Any) -> bool:
    fn_k, fn_v = is_function(expr)
    if fn_k != "Ref" or not isinstance(fn_v, str):
        return False
    if fn_v in validator.context.ref_values or validator.context.parameter_sets:
        return False
    param = validator.context.parameters.get(fn_v)
    return param is not None and not param.allowed_values


def _resolve_variable_stack_pseudo(
    validator: Validator, name: str, pick_fn: Callable[..., str]
) -> str:
    if name in validator.context.ref_values:
        val = validator.context.ref_values[name]
        return _format_scalar(val) if isinstance(val, _SCALAR_TYPES) else ""
    if (
        not validator.context.resolve_pseudo_parameters
        or name not in validator.context.pseudo_parameters
    ):
        return ""
    if name == "AWS::StackName":
        # CloudFormation stack names can be as short as 1 character; using
        # the 9-character "teststack" mock over-counts maps near 4 KB.
        return "a"
    candidates = [
        _format_scalar(r_val).replace(":stack/teststack/", ":stack/a/")
        for r_val, _, r_err in validator.resolve_value({"Ref": "AWS::StackId"})
        if r_err is None and isinstance(r_val, _SCALAR_TYPES)
    ]
    return pick_fn(candidates, key=_json_str_len) if candidates else ""


def _resolve_param_ref(
    validator: Validator, name: str, pick_fn: Callable[..., str]
) -> str | None:
    if name in validator.context.ref_values:
        return None
    if name not in validator.context.parameters:
        return None
    if validator.context.parameter_sets:
        return None
    param = validator.context.parameters[name]
    if param.allowed_values:
        candidates = [
            _format_scalar(v)
            for v in param.allowed_values
            if isinstance(v, _SCALAR_TYPES)
        ]
        if candidates:
            return pick_fn(candidates, key=_json_str_len)
    # Parameter defaults can be overridden at deploy time, so treat a
    # parameter without AllowedValues as potentially empty.
    return ""


def _resolve_find_in_map(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str | None:
    if not isinstance(fn_v, list) or len(fn_v) not in (3, 4):
        return None

    top_k, top_v = is_function(fn_v[1])
    sec_k, sec_v = is_function(fn_v[2])
    region_enabled = bool(
        validator.context.regions
        and validator.context.resolve_pseudo_parameters
        and "AWS::Region" in validator.context.pseudo_parameters
    )
    top_is_region = region_enabled and top_k == "Ref" and top_v == "AWS::Region"
    sec_is_region = region_enabled and sec_k == "Ref" and sec_v == "AWS::Region"
    map_unconstrained = _is_unbound_param_without_allowed(validator, fn_v[0])
    top_unconstrained = _is_unbound_param_without_allowed(validator, fn_v[1])
    sec_unconstrained = _is_unbound_param_without_allowed(validator, fn_v[2])
    if not (
        top_is_region
        or sec_is_region
        or map_unconstrained
        or top_unconstrained
        or sec_unconstrained
    ):
        return None

    if map_unconstrained:
        map_names = list(validator.context.mappings.maps.keys())
    else:
        map_names = [
            r_val
            for r_val, _, r_err in validator.resolve_value(fn_v[0])
            if r_err is None and isinstance(r_val, str)
        ]
    if not map_names:
        return ""

    default_val: str | None = None
    if len(fn_v) == 4 and isinstance(fn_v[3], dict) and "DefaultValue" in fn_v[3]:
        dv = fn_v[3]["DefaultValue"]
        if isinstance(dv, _SCALAR_TYPES):
            default_val = _format_scalar(dv)
        elif is_function(dv)[0] is not None:
            default_val = _resolve_string(validator, dv, pick_fn)

    regions: list[str | None] = (
        list(validator.context.regions) if (top_is_region or sec_is_region) else [None]
    )
    candidates: list[str] = []
    for region in regions:
        if top_is_region and region is not None:
            top_keys: list[str] | None = [region]
        elif top_unconstrained:
            top_keys = None
        else:
            top_keys = [
                _format_scalar(r_val)
                for r_val, _, r_err in validator.resolve_value(fn_v[1])
                if r_err is None and isinstance(r_val, _SCALAR_TYPES)
            ]
        if sec_is_region and region is not None:
            sec_keys: list[str] | None = [region]
        elif sec_unconstrained:
            sec_keys = None
        else:
            sec_keys = [
                _format_scalar(r_val)
                for r_val, _, r_err in validator.resolve_value(fn_v[2])
                if r_err is None and isinstance(r_val, _SCALAR_TYPES)
            ]
        for map_name in map_names:
            mapping = validator.context.mappings.maps.get(map_name)
            if mapping is None or mapping.is_transform:
                continue
            iter_top_keys = list(mapping.keys.keys()) if top_keys is None else top_keys
            for tk in iter_top_keys:
                top_node = mapping.keys.get(tk)
                if top_node is None or top_node.is_transform:
                    if default_val is not None:
                        candidates.append(default_val)
                    continue
                iter_sec_keys = (
                    list(top_node.keys.keys()) if sec_keys is None else sec_keys
                )
                for sk in iter_sec_keys:
                    if sk not in top_node.keys:
                        if default_val is not None:
                            candidates.append(default_val)
                        continue
                    for val in mapping.find_in_map(tk, sk):
                        if isinstance(val, _SCALAR_TYPES):
                            candidates.append(_format_scalar(val))
    if candidates:
        return pick_fn(candidates, key=_json_str_len)
    return default_val if default_val is not None else ""


def _resolve_list(
    validator: Validator, expr: Any, pick_fn: Callable[..., str]
) -> list[str] | None:
    if isinstance(expr, list):
        return [_resolve_item_string(validator, item, pick_fn) for item in expr]
    fn_k, fn_v = is_function(expr)
    if fn_k == "Fn::Split" and isinstance(fn_v, list) and len(fn_v) == 2:
        delim = _resolve_item_string(validator, fn_v[0], pick_fn)
        source = _resolve_item_string(validator, fn_v[1], pick_fn)
        if not delim:
            return [source]
        return source.split(delim)
    return None


def _resolve_select_string(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str | None:
    if not isinstance(fn_v, list) or len(fn_v) != 2:
        return ""
    idx_raw = _resolve_item_string(validator, fn_v[0], pick_fn)
    try:
        idx = int(idx_raw)
    except ValueError:
        return ""

    list_expr = fn_v[1]
    list_k, list_v = is_function(list_expr)
    if list_k == "Fn::If" and isinstance(list_v, list) and len(list_v) == 3:
        return _resolve_if_string(
            validator,
            [
                list_v[0],
                {"Fn::Select": [fn_v[0], list_v[1]]},
                {"Fn::Select": [fn_v[0], list_v[2]]},
            ],
            pick_fn,
        )
    if (
        list_k == "Ref"
        and isinstance(list_v, str)
        and list_v not in validator.context.ref_values
        and not validator.context.parameter_sets
        and list_v in validator.context.parameters
    ):
        param = validator.context.parameters[list_v]
        if param.type == "CommaDelimitedList" or param.type.startswith("List<"):
            if param.allowed_values:
                candidates: list[str] = []
                for allowed in param.allowed_values:
                    if isinstance(allowed, list) and 0 <= idx < len(allowed):
                        item = allowed[idx]
                        if isinstance(item, _SCALAR_TYPES):
                            candidates.append(_format_scalar(item))
                if candidates:
                    return pick_fn(candidates, key=_json_str_len)
            # Treat unconstrained list parameter defaults as potentially empty.
            return ""

    items = _resolve_list(validator, list_expr, pick_fn)
    if items is not None:
        return items[idx] if 0 <= idx < len(items) else ""
    return None


def _resolve_item_string(
    validator: Validator, value: Any, pick_fn: Callable[..., str]
) -> str:
    if isinstance(value, _SCALAR_TYPES):
        return _format_scalar(value)
    if is_function(value)[0] is not None:
        return _resolve_string(validator, value, pick_fn)
    return ""


def _resolve_join_string(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str:
    if not isinstance(fn_v, list) or len(fn_v) != 2:
        return ""
    delimiter, values = fn_v
    delim_str = (
        delimiter
        if isinstance(delimiter, str)
        else (
            _resolve_string(validator, delimiter, pick_fn)
            if is_function(delimiter)[0] is not None
            else ""
        )
    )
    if not isinstance(values, list):
        return ""
    return delim_str.join(
        _resolve_item_string(validator, item, pick_fn) for item in values
    )


def _resolve_sub_string(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str:
    if isinstance(fn_v, str):
        pattern = fn_v
        local_map: dict[str, Any] = {}
    elif (
        isinstance(fn_v, list)
        and len(fn_v) == 2
        and isinstance(fn_v[0], str)
        and isinstance(fn_v[1], dict)
    ):
        pattern = fn_v[0]
        local_map = fn_v[1]
    else:
        return ""

    def _replace(match: re.Match[str]) -> str:
        token = match.group(1)
        if token.startswith("!"):
            return f"${{{token[1:]}}}"
        name = token.strip()
        if name in local_map:
            return _resolve_item_string(validator, local_map[name], pick_fn)
        if "." not in name:
            return _resolve_string(validator, {"Ref": name}, pick_fn)
        return ""

    return _SUB_TOKEN_RE.sub(_replace, pattern)


def _resolve_if_string(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str:
    if not isinstance(fn_v, list) or len(fn_v) != 3:
        return ""
    cond_name = fn_v[0]
    branch_values: list[str] = []
    check_sat = pick_fn is min
    for idx, is_true in ((1, True), (2, False)):
        if check_sat and isinstance(cond_name, str):
            try:
                conds = validator.context.conditions.evolve({cond_name: is_true})
            except Unsatisfiable:
                continue
            branch_validator = validator.evolve(
                context=validator.context.evolve(conditions=conds)
            )
        else:
            branch_validator = validator
        branch_values.append(_resolve_item_string(branch_validator, fn_v[idx], pick_fn))
    if not branch_values:
        return ""
    return pick_fn(branch_values, key=_json_str_len)


def _resolve_string(
    validator: Validator, value: Any, pick_fn: Callable[..., str]
) -> str:
    if isinstance(value, _SCALAR_TYPES):
        return _format_scalar(value)

    fn_k, fn_v = is_function(value)
    if fn_k == "Ref" and isinstance(fn_v, str):
        if fn_v in _VARIABLE_STACK_PSEUDOS:
            return _resolve_variable_stack_pseudo(validator, fn_v, pick_fn)
        param_val = _resolve_param_ref(validator, fn_v, pick_fn)
        if param_val is not None:
            return param_val
    elif fn_k == "Fn::FindInMap":
        map_val = _resolve_find_in_map(validator, fn_v, pick_fn)
        if map_val is not None:
            return map_val
    elif fn_k == "Fn::Select":
        sel_val = _resolve_select_string(validator, fn_v, pick_fn)
        if sel_val is not None:
            return sel_val
    elif fn_k == "Fn::Base64":
        inner = _resolve_item_string(validator, fn_v, pick_fn)
        return base64.b64encode(inner.encode("utf-8")).decode("ascii")
    elif fn_k == "Fn::Join":
        return _resolve_join_string(validator, fn_v, pick_fn)
    elif fn_k == "Fn::Sub":
        return _resolve_sub_string(validator, fn_v, pick_fn)
    elif fn_k == "Fn::If":
        return _resolve_if_string(validator, fn_v, pick_fn)

    candidates = [
        _format_scalar(r_val)
        for r_val, _, r_err in validator.resolve_value(value)
        if r_err is None and isinstance(r_val, _SCALAR_TYPES)
    ]
    if candidates:
        return pick_fn(candidates, key=_json_str_len)
    return ""


def _estimate_max_env_size(validator: Validator, instance: Any) -> int:
    fn_k, fn_v = is_function(instance)
    if fn_k == "Fn::If" and isinstance(fn_v, list) and len(fn_v) == 3:
        return max(
            _estimate_max_env_size(validator, fn_v[1]),
            _estimate_max_env_size(validator, fn_v[2]),
        )
    if not isinstance(instance, dict):
        return 0

    entry_bytes = 0
    for key, value in instance.items():
        if not isinstance(key, str):
            continue
        val_fn_k, val_fn_v = is_function(value)
        if val_fn_k == "Ref" and val_fn_v == "AWS::NoValue":
            continue
        if isinstance(value, _SCALAR_TYPES) or val_fn_k is not None:
            resolved = _resolve_string(validator, value, max)
            entry_bytes += _json_str_len(key) + 1 + _json_str_len(resolved) + 1
    return 1 + entry_bytes if entry_bytes else 2


def _estimate_branch_max_bytes(validator: Validator, branch: Any) -> int:
    fn_k, fn_v = is_function(branch)
    if fn_k == "Ref" and fn_v == "AWS::NoValue":
        return 0
    if isinstance(branch, dict) and fn_k is None:
        return _estimate_max_env_size(validator, branch)
    if isinstance(branch, _SCALAR_TYPES) or fn_k is not None:
        return _json_str_len(_resolve_string(validator, branch, max))
    return 0


def _collect_condition_bias(
    validator: Validator, value: Any, scores: dict[str, int]
) -> None:
    if isinstance(value, list):
        for item in value:
            _collect_condition_bias(validator, item, scores)
    elif isinstance(value, dict):
        fn_k, fn_v = is_function(value)
        if fn_k == "Fn::If" and isinstance(fn_v, list) and len(fn_v) == 3:
            cond_name, t_branch, f_branch = fn_v
            if isinstance(cond_name, str):
                t_bytes = _estimate_branch_max_bytes(validator, t_branch)
                f_bytes = _estimate_branch_max_bytes(validator, f_branch)
                scores[cond_name] = scores.get(cond_name, 0) + (t_bytes - f_bytes)
            _collect_condition_bias(validator, t_branch, scores)
            _collect_condition_bias(validator, f_branch, scores)
        else:
            for item in value.values():
                _collect_condition_bias(validator, item, scores)


class FunctionEnvironmentSize(CfnLintKeyword):
    """Check Lambda environment variables total size does not exceed 4 KB"""

    id = "E3697"
    shortdesc = "Validate Lambda environment variables do not exceed 4 KB"
    description = (
        "AWS Lambda limits the total size of all environment variables "
        "to 4 KB. If this limit is exceeded, the deployment will fail. "
        "This rule measures the size of the compact JSON encoding of the "
        "variables and validates the total does not exceed 4096 bytes."
    )
    source_url = (
        "https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html"
    )
    tags = ["resources", "lambda"]

    def __init__(self):
        """Init"""
        super().__init__(
            ["Resources/AWS::Lambda::Function/Properties/Environment/Variables"]
        )

    def _measure_resolved_scenario(
        self, validator: Validator, scenario: dict[str, Any], evolved_conds: Any
    ) -> int | None:
        base_ctx = validator.context
        if evolved_conds.status and base_ctx.ref_values:
            try:
                if not validator.cfn.conditions.satisfiable(
                    evolved_conds.status, base_ctx.ref_values
                ):
                    return None
            except UnknownSatisfisfaction:
                pass

        ctx = base_ctx.evolve(conditions=evolved_conds)
        if (
            ctx.resolve_pseudo_parameters
            and "AWS::StackName" in ctx.pseudo_parameters
            and "AWS::StackName" not in ctx.ref_values
        ):
            ctx = ctx.evolve(ref_values={"AWS::StackName": "a"})
        scenario_validator = validator.evolve(context=ctx)
        variables: dict[str, str] = {}
        for key, value in scenario.items():
            if not isinstance(key, str):
                continue
            if isinstance(value, _SCALAR_TYPES):
                variables[key] = _format_scalar(value)
            elif is_function(value)[0] is not None:
                variables[key] = _resolve_string(scenario_validator, value, min)

        # Lambda measures the variables as compact JSON, so the structural
        # characters (quotes, colons, commas and braces) count toward the
        # limit. Measure the UTF-8 byte length of the compact encoding
        # instead of summing key and value lengths.
        return len(
            json.dumps(variables, ensure_ascii=False, separators=(",", ":")).encode(
                "utf-8"
            )
        )

    def _build_worst_case_conditions(
        self, validator: Validator, instance: Any, all_names: list[str]
    ) -> Any | None:
        if not all_names:
            return None
        scores: dict[str, int] = {}
        _collect_condition_bias(validator, instance, scores)
        preferred = {name: (scores.get(name, 0) >= 0) for name in all_names}
        base_conds = validator.context.conditions
        try:
            return base_conds.evolve(preferred, assumed=True)
        except Unsatisfiable:
            worst = base_conds
            for name in sorted(all_names, key=lambda n: (-abs(scores.get(n, 0)), n)):
                want = preferred[name]
                for val in (want, not want):
                    try:
                        worst = worst.evolve({name: val}, assumed=True)
                        break
                    except Unsatisfiable:
                        continue
            return worst

    def _evaluate_region(
        self, validator: Validator, instance: Any
    ) -> tuple[int, int, bool]:
        estimate = _estimate_max_env_size(validator, instance)
        if estimate <= _MAX_ENV_SIZE:
            return 0, estimate, False

        base_ctx = validator.context
        all_names = sorted(
            name
            for name in _collect_condition_names(instance)
            if name in base_ctx.conditions.conditions
            and base_ctx.conditions.conditions[name].status is None
        )

        max_total_size = 0
        worst_conds = self._build_worst_case_conditions(validator, instance, all_names)
        if worst_conds is not None:
            for scenario, _ in worst_conds.resolve_scenarios(instance, base_ctx, ()):
                if isinstance(scenario, dict):
                    size = self._measure_resolved_scenario(
                        validator, scenario, worst_conds
                    )
                    if size is not None:
                        max_total_size = max(max_total_size, size)

        truncated: list[bool] = []
        for scenario, evolved_conds in base_ctx.conditions.resolve_scenarios(
            instance, base_ctx, all_names, truncated=truncated
        ):
            if not isinstance(scenario, dict):
                continue
            total_size = self._measure_resolved_scenario(
                validator, scenario, evolved_conds
            )
            if total_size is not None:
                max_total_size = max(max_total_size, total_size)

        return max_total_size, estimate, bool(truncated)

    def validate(
        self,
        validator: Validator,
        keywords: Any,
        instance: Any,
        schema: dict[str, Any],
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        regions: list[str | None] = (
            list(validator.context.regions) if validator.context.regions else [None]
        )
        max_total_size = 0
        max_truncated_estimate = 0
        for region in regions:
            if region is not None:
                ctx = validator.context.evolve(regions=[region])
                if (
                    ctx.resolve_pseudo_parameters
                    and "AWS::Region" in ctx.pseudo_parameters
                    and "AWS::Region" not in ctx.ref_values
                ):
                    ctx = ctx.evolve(ref_values={"AWS::Region": region})
                region_validator = validator.evolve(context=ctx)
            else:
                region_validator = validator

            total, estimate, was_truncated = self._evaluate_region(
                region_validator, instance
            )
            max_total_size = max(max_total_size, total)
            if was_truncated and total <= _MAX_ENV_SIZE and estimate > _MAX_ENV_SIZE:
                max_truncated_estimate = max(max_truncated_estimate, estimate)

        if max_total_size > _MAX_ENV_SIZE:
            yield ValidationError(
                f"Lambda environment variables total size ({max_total_size}) "
                f"exceeds the 4 KB ({_MAX_ENV_SIZE} bytes) limit",
                rule=self,
            )
        elif max_truncated_estimate > _MAX_ENV_SIZE:
            yield ValidationError(
                "Lambda environment variables total size may exceed the 4 KB "
                f"({_MAX_ENV_SIZE} bytes) limit (worst-case estimate "
                f"{max_truncated_estimate} bytes; condition enumeration cap reached)",
                rule=self,
            )
