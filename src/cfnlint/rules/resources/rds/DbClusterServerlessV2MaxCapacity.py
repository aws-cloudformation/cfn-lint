"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

# The highest MaxCapacity Aurora Serverless v2 accepts for any engine version
_MAX_CAPACITY = 384.0

# Minimum engine version for each capacity ceiling, from
# https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.how-it-works.html#aurora-serverless-v2.how-it-works.capacity
# Keys are the version line (Aurora MySQL 3.x or 8.4, Aurora PostgreSQL
# major). Each entry is a list of (minimum version, ceiling), highest first.
# A version below every entry is left alone, as it may not support
# Aurora Serverless v2 at all. The docs list no 256 ACU floor for
# Aurora MySQL 8.4, so 8.4.0 is assumed; every 8.4 version supports
# at least 256.
# shortcut: update this table when Aurora raises the ceiling for a version
_CEILINGS: dict[str, dict[tuple[int, ...], list[tuple[tuple[int, ...], float]]]] = {
    "aurora-mysql": {
        (3,): [((3, 14, 0), 384.0), ((3, 6, 0), 256.0), ((3, 2, 0), 128.0)],
        (8, 4): [((8, 4, 10), 384.0), ((8, 4, 0), 256.0)],
    },
    "aurora-postgresql": {
        (13,): [((13, 13), 256.0), ((13, 6), 128.0)],
        (14,): [((14, 23), 384.0), ((14, 10), 256.0), ((14, 3), 128.0)],
        (15,): [((15, 18), 384.0), ((15, 5), 256.0), ((15, 2), 128.0)],
        (16,): [((16, 14), 384.0), ((16, 1), 256.0)],
        (17,): [((17, 10), 384.0), ((17, 4), 256.0)],
        (18,): [((18, 4), 384.0), ((18, 3), 256.0)],
    },
}

_MYSQL_VERSION = re.compile(r"^\d+\.\d+\.mysql_aurora\.(\d+(?:\.\d+)*)$")
_POSTGRESQL_VERSION = re.compile(r"^(\d+)\.(\d+)$")


def _parse_version(engine: str, engine_version: str) -> tuple[int, ...] | None:
    if engine == "aurora-mysql":
        match = _MYSQL_VERSION.match(engine_version)
        if not match:
            return None
        return tuple(int(part) for part in match.group(1).split("."))
    match = _POSTGRESQL_VERSION.match(engine_version)
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)))


def _ceiling(engine: str, engine_version: Any) -> float | None:
    """
    Return the highest MaxCapacity for a full engine version, or None
    when the version is not a known Aurora Serverless v2 version.
    """
    if not isinstance(engine_version, str):
        return None
    version = _parse_version(engine, engine_version)
    if version is None:
        return None
    for line, ceilings in _CEILINGS[engine].items():
        if version[: len(line)] != line:
            continue
        for minimum, ceiling in ceilings:
            if version >= minimum:
                return ceiling
    return None


class DbClusterServerlessV2MaxCapacity(CfnLintKeyword):
    id = "W3695"
    shortdesc = (
        "Validate Aurora Serverless v2 MaxCapacity is supported by the engine version"
    )
    description = (
        "The highest 'ServerlessV2ScalingConfiguration.MaxCapacity' Aurora "
        "accepts depends on the engine version (128, 256 or 384 ACUs). "
        "A value above the ceiling for the 'EngineVersion' fails at deployment."
    )
    source_url = "https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.how-it-works.html#aurora-serverless-v2.how-it-works.capacity"
    tags = ["resources", "rds"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::RDS::DBCluster/Properties"],
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        for max_capacity, capacity_validator in get_value_from_path(
            validator,
            instance,
            path=deque(["ServerlessV2ScalingConfiguration", "MaxCapacity"]),
        ):
            if isinstance(max_capacity, bool):
                continue
            try:
                value = float(max_capacity)
            except (TypeError, ValueError):
                continue

            # Look up Engine and EngineVersion under the same condition
            # scenario as MaxCapacity, starting from the Properties path
            properties_validator = capacity_validator.evolve(
                context=capacity_validator.context.evolve(
                    path=validator.context.path,
                )
            )
            for engine, engine_validator in get_value_from_path(
                properties_validator, instance, path=deque(["Engine"])
            ):
                if not isinstance(engine, str):
                    continue
                engine = engine.lower()
                if engine not in _CEILINGS:
                    continue

                if value > _MAX_CAPACITY:
                    yield ValidationError(
                        f"{max_capacity!r} is greater than the maximum "
                        f"of {_MAX_CAPACITY:g} ACUs",
                        validator="maximum",
                        rule=self,
                        path_override=capacity_validator.context.path.path,
                    )
                    continue

                engine_validator = engine_validator.evolve(
                    context=engine_validator.context.evolve(
                        path=validator.context.path,
                    )
                )
                for engine_version, _ in get_value_from_path(
                    engine_validator, instance, path=deque(["EngineVersion"])
                ):
                    ceiling = _ceiling(engine, engine_version)
                    if ceiling is not None and value > ceiling:
                        yield ValidationError(
                            f"{max_capacity!r} is greater than the maximum "
                            f"of {ceiling:g} ACUs for {engine!r} "
                            f"version {engine_version!r}",
                            validator="maximum",
                            rule=self,
                            path_override=capacity_validator.context.path.path,
                        )
