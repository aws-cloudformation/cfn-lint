"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import regex as re

from cfnlint.context.conditions import Unsatisfiable
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

_REFERENCE_PATTERN = re.compile(r"#\{([A-Za-z0-9@_-]+)\.([A-Za-z0-9@_-]+)\}")
_NAMESPACE_PATTERN = re.compile(r"[A-Za-z0-9@_-]+")
_RESERVED_NAMESPACES = {"codepipeline", "variables"}
_ABSENT = object()


class PipelineVariableNamespaces(CfnLintKeyword):
    id = "W3708"
    shortdesc = "Validate CodePipeline variable namespaces"
    description = (
        "CodePipeline variable references in action configurations must use a "
        "reserved namespace or a literal Namespace declared by an action in the "
        "pipeline."
    )
    source_url = (
        "https://docs.aws.amazon.com/codepipeline/latest/userguide/"
        "reference-variables.html"
    )
    tags = ["resources", "codepipeline"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::CodePipeline::Pipeline/Properties/Stages",
            ],
        )

    @staticmethod
    def _descend(validator: Validator, path: str | int) -> Validator:
        return validator.evolve(
            context=validator.context.evolve(
                path=validator.context.path.descend(path=path)
            )
        )

    def _expand_if(
        self, validator: Validator, instance: Any
    ) -> Iterator[tuple[Any, Validator]]:
        if isinstance(instance, dict) and set(instance) == {"Fn::If"}:
            if_value = instance["Fn::If"]
            if (
                isinstance(if_value, list)
                and len(if_value) == 3
                and isinstance(if_value[0], str)
            ):
                function_validator = self._descend(validator, "Fn::If")
                for index in (1, 2):
                    try:
                        branch_validator = function_validator.evolve(
                            context=function_validator.context.evolve(
                                conditions=function_validator.context.conditions.evolve(
                                    status={if_value[0]: index == 1},
                                ),
                                path=function_validator.context.path.descend(
                                    path=index
                                ),
                            )
                        )
                        yield from self._expand_if(branch_validator, if_value[index])
                    except Unsatisfiable:
                        pass
                return

        if instance == {"Ref": "AWS::NoValue"}:
            yield _ABSENT, validator
            return

        yield instance, validator

    @staticmethod
    def _has_function_key(instance: dict[str, Any]) -> bool:
        return any(isinstance(key, str) and key.startswith("Fn::") for key in instance)

    def _stage_actions(
        self, validator: Validator, stage: Any
    ) -> list[tuple[dict[str, Any], Validator]] | None:
        actions: list[tuple[dict[str, Any], Validator]] = []
        for stage_value, stage_validator in self._expand_if(validator, stage):
            if stage_value is _ABSENT:
                continue
            if not isinstance(stage_value, dict) or self._has_function_key(stage_value):
                return None
            if "Actions" not in stage_value:
                return None

            actions_validator = self._descend(stage_validator, "Actions")
            for action_values, action_values_validator in self._expand_if(
                actions_validator, stage_value["Actions"]
            ):
                if action_values is _ABSENT:
                    continue
                if not isinstance(action_values, list):
                    return None
                for index, action in enumerate(action_values):
                    action_validator = self._descend(action_values_validator, index)
                    for value, value_validator in self._expand_if(
                        action_validator, action
                    ):
                        if value is _ABSENT:
                            continue
                        if not isinstance(value, dict) or self._has_function_key(value):
                            return None
                        actions.append((value, value_validator))
        return actions

    def _actions(
        self, validator: Validator, instance: Any
    ) -> list[tuple[dict[str, Any], Validator]] | None:
        actions: list[tuple[dict[str, Any], Validator]] = []
        for stages, stages_validator in self._expand_if(validator, instance):
            if stages is _ABSENT:
                continue
            if not isinstance(stages, list):
                return None
            for index, stage in enumerate(stages):
                stage_actions = self._stage_actions(
                    self._descend(stages_validator, index), stage
                )
                if stage_actions is None:
                    return None
                actions.extend(stage_actions)
        return actions

    def _namespaces(
        self, actions: list[tuple[dict[str, Any], Validator]]
    ) -> set[str] | None:
        namespaces = set(_RESERVED_NAMESPACES)
        for action, action_validator in actions:
            if "Namespace" not in action:
                continue
            namespace_validator = self._descend(action_validator, "Namespace")
            for namespace, _ in self._expand_if(
                namespace_validator, action["Namespace"]
            ):
                if namespace is _ABSENT:
                    continue
                if not isinstance(namespace, str) or not _NAMESPACE_PATTERN.fullmatch(
                    namespace
                ):
                    return None
                namespaces.add(namespace)
        return namespaces

    def _literal_strings(
        self, validator: Validator, instance: Any
    ) -> Iterator[tuple[str, Validator]]:
        for value, value_validator in self._expand_if(validator, instance):
            if isinstance(value, str):
                yield value, value_validator

    def _sub_strings(
        self, validator: Validator, instance: Any
    ) -> Iterator[tuple[str, Validator]]:
        if isinstance(instance, str):
            yield instance, validator
            return
        if not isinstance(instance, list) or not instance:
            return

        yield from self._literal_strings(self._descend(validator, 0), instance[0])

    def _join_strings(
        self, validator: Validator, instance: Any
    ) -> Iterator[tuple[str, Validator]]:
        if not isinstance(instance, list) or len(instance) < 2:
            return
        parts = instance[1]
        if not isinstance(parts, list):
            return
        parts_validator = self._descend(validator, 1)
        for index, part in enumerate(parts):
            yield from self._literal_strings(
                self._descend(parts_validator, index), part
            )

    def _configuration_strings(
        self, validator: Validator, instance: Any
    ) -> Iterator[tuple[str, Validator]]:
        for value, value_validator in self._expand_if(validator, instance):
            if value is _ABSENT:
                continue
            if isinstance(value, str):
                yield value, value_validator
                continue
            if isinstance(value, list):
                for index, item in enumerate(value):
                    yield from self._configuration_strings(
                        self._descend(value_validator, index), item
                    )
                continue
            if not isinstance(value, dict):
                continue

            for key, item in value.items():
                item_validator = self._descend(value_validator, key)
                if key == "Fn::Sub":
                    yield from self._sub_strings(item_validator, item)
                elif key == "Fn::Join":
                    yield from self._join_strings(item_validator, item)
                elif isinstance(key, str) and key.startswith("Fn::"):
                    continue
                else:
                    yield from self._configuration_strings(item_validator, item)

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        actions = self._actions(validator, instance)
        if actions is None:
            return

        namespaces = self._namespaces(actions)
        if namespaces is None:
            return

        for action, action_validator in actions:
            if "Configuration" not in action:
                continue
            configuration_validator = self._descend(action_validator, "Configuration")
            for value, value_validator in self._configuration_strings(
                configuration_validator, action["Configuration"]
            ):
                reported = set()
                for match in _REFERENCE_PATTERN.finditer(value):
                    namespace = match.group(1)
                    if namespace in namespaces or namespace in reported:
                        continue
                    reported.add(namespace)
                    reference = match.group(0)
                    yield ValidationError(
                        f"{namespace!r} is not the 'Namespace' of any action in "
                        f"this pipeline (in {reference!r})",
                        rule=self,
                        path_override=value_validator.context.path.path,
                    )
