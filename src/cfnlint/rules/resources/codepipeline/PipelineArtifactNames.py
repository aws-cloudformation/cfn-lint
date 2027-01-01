"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any, Iterator, NamedTuple

from cfnlint.context.conditions import Unsatisfiable
from cfnlint.jsonschema import ValidationResult, Validator
from cfnlint.jsonschema.exceptions import ValidationError
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


class _Artifact(NamedTuple):
    name: str
    stage: int
    action: int
    # None when the value isn't known, for example a Ref to a parameter
    run_order: int | None
    validator: Validator

    @property
    def path(self) -> tuple[str | int, ...]:
        return tuple(self.validator.context.path.path)


class PipelineArtifactNames(CfnLintKeyword):
    id = "E3701"
    shortdesc = "Validate input and output artifact names are used properly"
    description = (
        "When using AWS::CodePipeline::Pipeline InputArtifacts names "
        "have to be previously used OutputArtifact names. Additionally, "
        "the OutputArtifacts names have to be unique"
    )
    tags = ["resources", "codepipeline"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::CodePipeline::Pipeline/Properties/Stages"],
        )

    def _run_orders(
        self, validator: Validator, action: Any
    ) -> Iterator[tuple[int | None, Validator]]:
        for run_order, run_order_validator in get_value_from_path(
            validator, action, deque(["RunOrder"])
        ):
            # Keep the conditions of the RunOrder but go back to the action's path
            action_validator = run_order_validator.evolve(
                context=run_order_validator.context.evolve(path=validator.context.path)
            )
            if run_order is None:
                # CodePipeline uses 1 when there is no RunOrder
                yield 1, action_validator
                continue
            try:
                yield int(run_order), action_validator
            except (TypeError, ValueError):
                yield None, action_validator

    def _artifacts(
        self, validator: Validator, stages: Any, key: str
    ) -> Iterator[_Artifact]:
        for stage_idx, (stage, stage_validator) in enumerate(
            get_value_from_path(validator, stages, deque(["*"]))
        ):
            for action_idx, (action, action_validator) in enumerate(
                get_value_from_path(stage_validator, stage, deque(["Actions", "*"]))
            ):
                for run_order, run_order_validator in self._run_orders(
                    action_validator, action
                ):
                    for value, value_validator in get_value_from_path(
                        run_order_validator, action, deque([key, "*", "Name"])
                    ):
                        for name, name_validator, _ in value_validator.resolve_value(
                            value
                        ):
                            if validator.is_type(name, "string"):
                                yield _Artifact(
                                    name,
                                    stage_idx,
                                    action_idx,
                                    run_order,
                                    name_validator,
                                )

    def _runs_before(self, output: _Artifact, input: _Artifact) -> bool:
        if output.stage != input.stage:
            return output.stage < input.stage

        if (
            output.run_order is not None
            and input.run_order is not None
            and output.run_order != input.run_order
        ):
            return output.run_order < input.run_order

        return output.action < input.action

    def _is_satisfiable(self, first: _Artifact, second: _Artifact) -> bool:
        try:
            first.validator.context.conditions.evolve(
                second.validator.context.conditions.status
            )
            return True
        except Unsatisfiable:
            return False

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        outputs: list[_Artifact] = []
        reported: set[tuple[str, tuple[str | int, ...]]] = set()

        for artifact in self._artifacts(validator, instance, "OutputArtifacts"):
            # The same path can show up more than once, for example with a RunOrder
            # that uses an Fn::If. Only another path is a duplicate.
            if any(
                output.name == artifact.name
                and output.path != artifact.path
                and self._is_satisfiable(artifact, output)
                for output in outputs
            ):
                if (artifact.name, artifact.path) not in reported:
                    reported.add((artifact.name, artifact.path))
                    yield ValidationError(
                        f"{artifact.name!r} is already a defined 'OutputArtifact' Name",
                        rule=self,
                        path_override=deque(artifact.path),
                    )
            outputs.append(artifact)

        for artifact in self._artifacts(validator, instance, "InputArtifacts"):
            if any(
                output.name == artifact.name
                and self._runs_before(output, artifact)
                and self._is_satisfiable(artifact, output)
                for output in outputs
            ):
                continue
            if (artifact.name, artifact.path) not in reported:
                reported.add((artifact.name, artifact.path))
                yield ValidationError(
                    f"{artifact.name!r} is not previously defined as an "
                    "'OutputArtifact'",
                    rule=self,
                    path_override=deque(artifact.path),
                )
