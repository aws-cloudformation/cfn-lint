"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


def _as_int(value: Any) -> int | None:
    """Return the integer a literal value represents, or None if unknown.

    CloudFormation accepts integers written as strings, while intrinsic
    functions and other values cannot be resolved here. A bool is a
    subclass of int and is never a valid size.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


class NodegroupScalingConfig(CfnLintKeyword):
    id = "E3740"
    shortdesc = "Validate EKS node group ScalingConfig sizes are in order"
    description = (
        "The ScalingConfig of an AWS::EKS::Nodegroup sizes the Auto "
        "Scaling group behind the node group, so 'MinSize' cannot be "
        "greater than 'DesiredSize' and 'DesiredSize' cannot be greater "
        "than 'MaxSize'. Amazon EKS rejects a node group whose sizes are "
        "out of order at create and update time. Values that cannot be "
        "resolved are not checked."
    )
    source_url = (
        "https://docs.aws.amazon.com/eks/latest/APIReference/"
        "API_NodegroupScalingConfig.html"
    )
    tags = ["resources", "eks", "nodegroup"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::EKS::Nodegroup/Properties/ScalingConfig",
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        min_size = _as_int(instance.get("MinSize"))
        desired_size = _as_int(instance.get("DesiredSize"))
        max_size = _as_int(instance.get("MaxSize"))

        if (
            min_size is not None
            and desired_size is not None
            and min_size > desired_size
        ):
            yield ValidationError(
                f"'MinSize' of {min_size} cannot be greater than "
                f"'DesiredSize' of {desired_size}",
                path=["MinSize"],
            )

        if (
            desired_size is not None
            and max_size is not None
            and desired_size > max_size
        ):
            yield ValidationError(
                f"'DesiredSize' of {desired_size} cannot be greater than "
                f"'MaxSize' of {max_size}",
                path=["DesiredSize"],
            )

        if min_size is not None and max_size is not None and min_size > max_size:
            yield ValidationError(
                f"'MinSize' of {min_size} cannot be greater than "
                f"'MaxSize' of {max_size}",
                path=["MinSize"],
            )
