"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import json
import re
from collections import deque
from copy import deepcopy
from typing import Any, Iterator

import cfnlint.data.schemas.other.step_functions
from cfnlint.helpers import is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails
from cfnlint.schema.resolver import RefResolver

# A DefinitionSubstitutions placeholder: ${key_name} or ${variable_1,variable_2}
_PLACEHOLDER = re.compile(r"\$\{([^}]*)\}")


class StateMachineDefinition(CfnLintJsonSchema):
    id = "E3601"
    shortdesc = "Validate the structure of a StateMachine definition"
    description = (
        "Validate the Definition or DefinitionString inside a "
        "AWS::StepFunctions::StateMachine resource"
    )
    source_url = "https://docs.aws.amazon.com/step-functions/latest/dg/amazon-states-language-state-machine-structure.html"
    tags = ["resources", "statemachine"]

    def __init__(self):
        super().__init__(
            keywords=[
                "Resources/AWS::StepFunctions::StateMachine/Properties",
                # https://github.com/aws-cloudformation/cfn-lint/issues/3518
                # Resources/AWS::StepFunctions::StateMachine/Properties/DefinitionString
            ],
            schema_details=SchemaDetails(
                cfnlint.data.schemas.other.step_functions, "statemachine.json"
            ),
            all_matches=True,
        )

        self.jsonata_schema = self._convert_schema_to_jsonata()
        self._add_state_level_jsonata(self.jsonata_schema)

        self.store = {
            "definition": self.schema,
        }

        self.resolver = RefResolver.from_schema(self.schema, store=self.store)

    def _fix_message(self, err: ValidationError) -> ValidationError:
        if len(err.path) > 1:
            # err.path may hold integer indices when the error sits inside
            # an array (e.g. a Catch entry), so stringify every element
            # before joining (fixes #4775)
            err.message = f"{err.message} at {'/'.join(str(p) for p in err.path)!r}"
        for i, c_err in enumerate(err.context):
            err.context[i] = self._fix_message(c_err)
        return err

    def _convert_schema_to_jsonata(self):
        schema = self.schema
        schema = deepcopy(schema)
        schema["definitions"]["common"] = deepcopy(schema["definitions"]["common"])
        schema["definitions"]["common"]["allOf"] = [
            {
                "properties": {
                    "QueryLanguage": {"const": "JSONata"},
                    "InputPath": False,
                    "OutputPath": False,
                    "Parameters": False,
                    "ResultPath": False,
                    "ResultSelector": False,
                },
            },
        ]
        schema["definitions"]["choice"]["allOf"] = [
            {
                "properties": {
                    "Choices": {
                        "items": {
                            "properties": {
                                "Comment": {"type": "string"},
                                "Condition": {"type": "string"},
                                "Next": {"pattern": "^.{1,128}$", "type": "string"},
                                "Assign": {"type": "object"},
                                "Output": {"type": ["string", "object"]},
                            },
                            "additionalProperties": False,
                            "required": ["Condition", "Next"],
                            "type": "object",
                        }
                    }
                }
            }
        ]
        # Numeric fields also accept a JSONata expression string, and their
        # *Path counterparts are JSONPath only
        for state_type, fields in {
            "map": [
                "MaxConcurrency",
                "ToleratedFailureCount",
                "ToleratedFailurePercentage",
            ],
            "task": ["HeartbeatSeconds", "TimeoutSeconds"],
            "wait": ["Seconds"],
        }.items():
            properties = schema["definitions"][state_type]["properties"]
            for field in fields:
                types = properties[field]["type"]
                if not isinstance(types, list):
                    types = [types]
                properties[field] = {**properties[field], "type": [*types, "string"]}
                properties[f"{field}Path"] = False
        schema["definitions"]["map"]["properties"]["ItemsPath"] = False
        schema["definitions"]["wait"]["properties"]["TimestampPath"] = False
        schema["definitions"]["map"]["properties"]["ItemSelector"] = {
            "type": ["string", "object"],
        }
        for state_type in ["choice", "fail", "map", "parallel", "pass", "task", "wait"]:
            schema["definitions"][state_type]["properties"]["Arguments"] = {
                "type": ["string", "object"],
            }
        return schema

    def _add_state_level_jsonata(self, jsonata_schema: dict[str, Any]) -> None:
        """
        Route a state that sets QueryLanguage to JSONata under a JSONPath
        state machine to a copy of its JSONata definition. Nested states
        do not inherit the parent state's QueryLanguage, so their $refs
        keep resolving against the base schema. The copies also keep the
        base #/definitions/common, whose JSONPath-only fields are
        themselves conditional on QueryLanguage; making common
        unconditional would stop the copies from rejecting InputPath.
        """
        definitions = self.schema["definitions"]
        routes = definitions["state"]["allOf"]
        for condition in list(routes):
            state_type = condition["then"]["$ref"].rsplit("/", 1)[-1]
            jsonata_type = f"jsonata_{state_type}"
            definitions[jsonata_type] = jsonata_schema["definitions"][state_type]
            type_check = condition["if"]["properties"]["Type"]
            condition["if"]["properties"]["QueryLanguage"] = {
                "not": {"const": "JSONata"}
            }
            routes.append(
                {
                    "if": {
                        "properties": {
                            "Type": type_check,
                            "QueryLanguage": {"const": "JSONata"},
                        },
                        "required": ["Type", "QueryLanguage"],
                    },
                    "then": {"$ref": f"#/definitions/{jsonata_type}"},
                }
            )

    def _clean_schema(self, validator: Validator, instance: Any):
        for ql, ql_validator in get_value_from_path(
            validator, instance, deque(["QueryLanguage"])
        ):
            if ql is None or ql == "JSONPath":
                yield self.schema, ql_validator

            if ql == "JSONata":
                yield self.jsonata_schema, ql_validator

    def _expand_states(self, states: Any) -> Iterator[dict[str, Any]]:
        """
        Yield each state dict a States value can resolve to.

        A plain States object yields itself. When States is an Fn::If,
        CloudFormation selects one branch before Step Functions sees the
        definition, so each branch is yielded separately (fixes #4882).
        A States value (or branch) that is any other function, such as
        a Ref, cannot be resolved statically and is skipped so it never
        produces a false positive.
        """
        fn_name, fn_value = is_function(states)
        if fn_name == "Fn::If":
            if isinstance(fn_value, list) and len(fn_value) == 3:
                for branch in fn_value[1:]:
                    yield from self._expand_states(branch)
            return
        if fn_name is not None:
            return
        if isinstance(states, dict):
            yield states

    def _validate_start_at(
        self,
        definition: Any,
        k: str,
        add_path_to_message: bool,
        path: deque | None = None,
    ) -> ValidationResult:
        """
        Per the Amazon States Language specification, 'StartAt must' reference
        a valid state name that exists in the States object.

        Reference: https://states-language.net/spec.html#toplevelfields
        """
        if not isinstance(definition, dict):
            return

        start_at = definition.get("StartAt")
        states = definition.get("States")

        # Check if StartAt is missing
        if not isinstance(start_at, str):
            return  # Early return to avoid further checks
        state_dicts = list(self._expand_states(states))
        if not state_dicts:
            return

        # Check if StartAt state exists in States object. With an Fn::If
        # States value, CloudFormation resolves the condition first, so
        # the machine is only valid when StartAt exists in every branch.
        if any(start_at not in state_dict for state_dict in state_dicts):
            if path is None:  # Top level StartAt
                error_path = deque([k, "StartAt"])
                display_path = "/StartAt"
            else:  # Nested StartAt like Parallel or Map
                error_path = deque([k] + list(path) + ["StartAt"])
                display_path = f"/{'/'.join(str(item) for item in path)}/StartAt"

            message = f"Missing 'Next' target '{start_at}' at {display_path}"

            yield ValidationError(message, path=error_path, rule=self)

        # Validate nested StartAt in Parallel and Map states
        base_path = deque() if path is None else deque(path)
        for state_dict in state_dicts:
            for state_name, state in state_dict.items():
                if not isinstance(state, dict):
                    continue
                state_type = state.get("Type")

                if state_type == "Parallel":
                    branches = state.get("Branches", [])
                    if not isinstance(branches, list):
                        continue
                    for idx, branch in enumerate(branches):
                        branch_path = deque(base_path)
                        branch_path.extend(["States", state_name, "Branches", idx])
                        yield from self._validate_start_at(
                            branch, k, add_path_to_message, branch_path
                        )

                if state_type == "Map":
                    # ItemProcessor (distributed/inline mode)
                    processor = state.get("ItemProcessor")
                    if isinstance(processor, dict):
                        processor_path = deque(base_path)
                        processor_path.extend(["States", state_name, "ItemProcessor"])
                        yield from self._validate_start_at(
                            processor, k, add_path_to_message, processor_path
                        )
                    # Iterator (classic map)
                    iterator = state.get("Iterator")
                    if isinstance(iterator, dict):
                        iterator_path = deque(base_path)
                        iterator_path.extend(["States", state_name, "Iterator"])
                        yield from self._validate_start_at(
                            iterator, k, add_path_to_message, iterator_path
                        )

    def _validate_step(
        self,
        validator: Validator,
        substitutions: Any,
        value: Any,
        add_path_to_message: bool,
        k: str,
    ) -> ValidationResult:
        for err in validator.iter_errors(value):
            if validator.is_type(err.instance, "string"):
                if (
                    err.instance.replace("${", "").replace("}", "").strip()
                    in substitutions
                ):
                    continue
                # CloudFormation replaces a placeholder anywhere in a string,
                # so the text before substitution can't be validated
                if any(
                    key.strip() in substitutions
                    for key in _PLACEHOLDER.findall(err.instance)
                ):
                    continue
            if add_path_to_message:
                err = self._fix_message(err)

            err.path.appendleft(k)
            if err.schema in [True, False]:
                err.message = (
                    f"Additional properties are not allowed ({err.path[-1]!r} "
                    "was unexpected)"
                )
            if not err.validator or (
                not err.validator.startswith("fn_") and err.validator not in ["cfnLint"]
            ):
                err.rule = self

            yield self._clean_error(err)

        # Validate StartAt exists
        yield from self._validate_start_at(value, k, add_path_to_message)

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        definition_keys = ["Definition"]
        if not validator.cfn.has_serverless_transform():
            definition_keys.append("DefinitionString")

        substitutions = []
        props_substitutions = instance.get("DefinitionSubstitutions", {})
        if validator.is_type(props_substitutions, "object"):
            substitutions = list(props_substitutions.keys())

        # First time child rules are configured against the rule
        # so we can run this now
        for k in definition_keys:
            value = instance.get(k)
            fn_name, _ = is_function(value)
            if fn_name:
                continue
            if not value:
                continue

            add_path_to_message = False
            if validator.is_type(value, "string"):
                try:
                    value = json.loads(value)
                    add_path_to_message = True
                    for schema, schema_validator in self._clean_schema(
                        validator, value
                    ):
                        resolver = RefResolver.from_schema(schema, store=self.store)
                        step_validator = schema_validator.evolve(
                            context=validator.context.evolve(
                                functions=[],
                            ),
                            resolver=resolver,
                            schema=self.schema,
                        )

                        yield from self._validate_step(
                            step_validator, substitutions, value, add_path_to_message, k
                        )
                except json.JSONDecodeError:
                    return
            else:
                for schema, schema_validator in self._clean_schema(validator, value):
                    resolver = RefResolver.from_schema(schema, store=self.store)
                    step_validator = schema_validator.evolve(
                        resolver=resolver,
                        schema=schema,
                    )
                    yield from self._validate_step(
                        step_validator, substitutions, value, add_path_to_message, k
                    )
