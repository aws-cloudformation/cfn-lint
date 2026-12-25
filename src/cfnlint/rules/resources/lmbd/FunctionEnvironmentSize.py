"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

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


def _resolve_region_find_in_map(
    validator: Validator, fn_v: Any, pick_fn: Callable[..., str]
) -> str | None:
    if not isinstance(fn_v, list) or len(fn_v) not in (3, 4):
        return None
    if (
        not validator.context.regions
        or not validator.context.resolve_pseudo_parameters
        or "AWS::Region" not in validator.context.pseudo_parameters
    ):
        return None

    top_k, top_v = is_function(fn_v[1])
    sec_k, sec_v = is_function(fn_v[2])
    top_is_region = top_k == "Ref" and top_v == "AWS::Region"
    sec_is_region = sec_k == "Ref" and sec_v == "AWS::Region"
    if not (top_is_region or sec_is_region):
        return None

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

    candidates: list[str] = []
    for region in validator.context.regions:
        top_keys = (
            [region]
            if top_is_region
            else [
                _format_scalar(r_val)
                for r_val, _, r_err in validator.resolve_value(fn_v[1])
                if r_err is None and isinstance(r_val, _SCALAR_TYPES)
            ]
        )
        sec_keys = (
            [region]
            if sec_is_region
            else [
                _format_scalar(r_val)
                for r_val, _, r_err in validator.resolve_value(fn_v[2])
                if r_err is None and isinstance(r_val, _SCALAR_TYPES)
            ]
        )
        for map_name in map_names:
            mapping = validator.context.mappings.maps.get(map_name)
            if mapping is None or mapping.is_transform:
                continue
            for tk in top_keys:
                top_node = mapping.keys.get(tk)
                if top_node is None or top_node.is_transform:
                    if default_val is not None:
                        candidates.append(default_val)
                    continue
                for sk in sec_keys:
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
        map_val = _resolve_region_find_in_map(validator, fn_v, pick_fn)
        if map_val is not None:
            return map_val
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

    def _max_size_for_region(self, validator: Validator, instance: Any) -> int:
        if _estimate_max_env_size(validator, instance) <= _MAX_ENV_SIZE:
            return 0

        base_ctx = validator.context
        all_names = sorted(
            name
            for name in _collect_condition_names(instance)
            if name in base_ctx.conditions.conditions
            and base_ctx.conditions.conditions[name].status is None
        )
        cond_scenarios = base_ctx.conditions.resolve_scenarios(
            instance, base_ctx, all_names
        )

        max_total_size = 0
        for scenario, evolved_conds in cond_scenarios:
            if not isinstance(scenario, dict):
                continue

            if evolved_conds.status and base_ctx.ref_values:
                try:
                    if not validator.cfn.conditions.satisfiable(
                        evolved_conds.status, base_ctx.ref_values
                    ):
                        continue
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
            total_size = len(
                json.dumps(variables, ensure_ascii=False, separators=(",", ":")).encode(
                    "utf-8"
                )
            )
            max_total_size = max(max_total_size, total_size)

        return max_total_size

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

            max_total_size = max(
                max_total_size,
                self._max_size_for_region(region_validator, instance),
            )

        if max_total_size > _MAX_ENV_SIZE:
            yield ValidationError(
                f"Lambda environment variables total size ({max_total_size}) "
                f"exceeds the 4 KB ({_MAX_ENV_SIZE} bytes) limit",
                rule=self,
            )
