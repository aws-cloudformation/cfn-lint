"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_applicationautoscaling_scalingpolicy
from cfnlint.helpers import is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails

# A normalized value is a tuple of segments. Each segment is either
# ("lit", text) for literal text or ("sym", identity) for a value that is
# only known at deploy time, where identity names its source (for example
# "Ref:Table" or "Fn::GetAtt:Table.Arn"). Two values written in different
# forms, such as Fn::Sub "table/${Table}" and Fn::Join over the same Ref,
# normalize to the same segments.
_Segment = tuple[str, str]

_SUB_VARIABLE = re.compile(r"\$\{([^}]*)\}")


def _merge(segments: list[_Segment]) -> tuple[_Segment, ...]:
    merged: list[_Segment] = []
    for kind, text in segments:
        if kind == "lit" and not text:
            continue
        if merged and kind == "lit" and merged[-1][0] == "lit":
            merged[-1] = ("lit", merged[-1][1] + text)
        else:
            merged.append((kind, text))
    return tuple(merged)


def _normalize_sub(
    template: str, variables: dict[str, Any]
) -> tuple[_Segment, ...] | None:
    segments: list[_Segment] = []
    pos = 0
    for match in _SUB_VARIABLE.finditer(template):
        segments.append(("lit", template[pos : match.start()]))
        name = match.group(1).strip()
        if name.startswith("!"):
            # ${!Literal} is an escaped literal, not a variable.
            segments.append(("lit", "${" + name[1:] + "}"))
        elif name in variables:
            value = _normalize(variables[name])
            if value is None:
                return None
            segments.extend(value)
        elif "." in name:
            segments.append(("sym", f"Fn::GetAtt:{name}"))
        elif name:
            segments.append(("sym", f"Ref:{name}"))
        else:
            return None
        pos = match.end()
    segments.append(("lit", template[pos:]))
    return _merge(segments)


def _normalize(value: Any) -> tuple[_Segment, ...] | None:
    """Normalize a ResourceId value to comparable segments.

    Returns None for values that cannot be compared statically, such as
    Fn::If or Fn::ImportValue, so the rule stays silent on them.
    """
    if isinstance(value, str):
        return _merge([("lit", value)])
    if not isinstance(value, dict):
        return None

    fn_k, fn_v = is_function(value)
    if fn_k == "Ref" and isinstance(fn_v, str):
        return (("sym", f"Ref:{fn_v}"),)
    if fn_k == "Fn::GetAtt":
        if isinstance(fn_v, str) and "." in fn_v:
            return (("sym", f"Fn::GetAtt:{fn_v}"),)
        if (
            isinstance(fn_v, list)
            and len(fn_v) == 2
            and all(isinstance(part, str) for part in fn_v)
        ):
            return (("sym", f"Fn::GetAtt:{fn_v[0]}.{fn_v[1]}"),)
        return None
    if fn_k == "Fn::Sub":
        if isinstance(fn_v, str):
            return _normalize_sub(fn_v, {})
        if (
            isinstance(fn_v, list)
            and len(fn_v) == 2
            and isinstance(fn_v[0], str)
            and isinstance(fn_v[1], dict)
        ):
            return _normalize_sub(fn_v[0], fn_v[1])
        return None
    if fn_k == "Fn::Join":
        if (
            isinstance(fn_v, list)
            and len(fn_v) == 2
            and isinstance(fn_v[0], str)
            and isinstance(fn_v[1], list)
        ):
            segments: list[_Segment] = []
            for index, part in enumerate(fn_v[1]):
                if index:
                    segments.append(("lit", fn_v[0]))
                normalized = _normalize(part)
                if normalized is None:
                    return None
                segments.extend(normalized)
            return _merge(segments)
        return None
    return None


def _is_sub_or_join(value: Any) -> bool:
    fn_k, _ = is_function(value)
    return fn_k in ("Fn::Sub", "Fn::Join")


class ScalingPolicyScalingTargetConsistency(CfnLintJsonSchema):
    id = "E3726"
    shortdesc = (
        "ScalingTargetId and the ResourceId trio must agree when both are specified"
    )
    description = (
        "When an AWS::ApplicationAutoScaling::ScalingPolicy specifies both "
        "ScalingTargetId and ResourceId, the ResourceId, ScalableDimension, "
        "and ServiceNamespace must match the values of the "
        "AWS::ApplicationAutoScaling::ScalableTarget referenced by "
        "ScalingTargetId, mirroring the service-side validation that fails "
        "with 'ResourceId does not match ScalingTargetId'."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-applicationautoscaling-scalingpolicy.html"
    tags = ["resources", "applicationautoscaling"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::ApplicationAutoScaling::ScalingPolicy/Properties",
            ],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_applicationautoscaling_scalingpolicy,
                filename="scaling_policy_scaling_target_consistency.json",
            ),
            all_matches=True,
        )

    def message(self, instance: Any, err: ValidationError) -> str:
        prop = err.path[-1] if err.path else "property"
        return (
            f"{prop} {err.instance!r} does not match ScalingTargetId. "
            "When both ScalingTargetId and ResourceId are specified, "
            "ResourceId, ScalableDimension, and ServiceNamespace must agree "
            "with the referenced AWS::ApplicationAutoScaling::ScalableTarget."
        )

    def _clean_error(self, err: ValidationError):
        err = super()._clean_error(err)
        if err.rule == self:
            err.message = self.message(None, err)
        return err

    def validate(
        self,
        validator: Validator,
        keywords: Any,
        instance: Any,
        schema: dict[str, Any],
    ) -> ValidationResult:
        yield from super().validate(validator, keywords, instance, schema)
        yield from self._validate_resource_id_form(validator, instance)

    def _validate_resource_id_form(
        self, validator: Validator, instance: Any
    ) -> ValidationResult:
        """Compare ResourceId values written with Fn::Sub or Fn::Join.

        The gathered schema compares literal values only, so a target
        ResourceId such as !Sub table/${Table} is skipped there. Compare
        the normalized forms instead: equal forms written differently
        (Fn::Sub against Fn::Join over the same Ref) stay silent, while a
        literal or differently built ResourceId that does not resolve to
        the target's value is reported. Bare Ref and Fn::GetAtt values
        are left alone, since they can resolve to the literal at deploy
        time and the schema already covers the literal against literal
        case.
        """
        if not isinstance(instance, dict):
            return
        if "ScalingTargetId" not in instance or "ResourceId" not in instance:
            return

        template = validator.cfn.template
        resources = template.get("Resources")
        if not isinstance(resources, dict):
            return

        for target_ref, ref_validator in get_value_from_path(
            validator, instance, deque(["ScalingTargetId"])
        ):
            fn_k, fn_v = is_function(target_ref)
            if fn_k == "Ref" and isinstance(fn_v, str):
                target_name = fn_v
            elif fn_k == "Fn::GetAtt":
                if isinstance(fn_v, list) and fn_v and isinstance(fn_v[0], str):
                    target_name = fn_v[0]
                elif isinstance(fn_v, str):
                    target_name = fn_v.split(".")[0]
                else:
                    continue
            else:
                continue

            target = resources.get(target_name)
            if not isinstance(target, dict):
                continue
            if target.get("Type") != "AWS::ApplicationAutoScaling::ScalableTarget":
                continue
            target_properties = target.get("Properties")
            if not isinstance(target_properties, dict):
                continue
            if "ResourceId" not in target_properties:
                continue
            target_resource_id = target_properties["ResourceId"]

            for policy_resource_id, _ in get_value_from_path(
                ref_validator, instance, deque(["ResourceId"])
            ):
                if not (
                    _is_sub_or_join(policy_resource_id)
                    or _is_sub_or_join(target_resource_id)
                ):
                    continue
                policy_form = _normalize(policy_resource_id)
                target_form = _normalize(target_resource_id)
                if policy_form is None or target_form is None:
                    continue
                if policy_form == target_form:
                    continue
                err = ValidationError(
                    "",
                    validator="const",
                    rule=self,
                    path=deque(["ResourceId"]),
                    schema_path=deque(
                        [
                            "cfnGather",
                            "schema",
                            "then",
                            "properties",
                            "policy",
                            "properties",
                            "ResourceId",
                            "const",
                        ]
                    ),
                    instance=policy_resource_id,
                )
                err.message = self.message(None, err)
                yield err
