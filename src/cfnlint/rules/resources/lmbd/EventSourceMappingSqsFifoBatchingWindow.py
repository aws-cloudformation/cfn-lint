"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_lambda_eventsourcemapping
from cfnlint.helpers import is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class EventSourceMappingSqsFifoBatchingWindow(CfnLintJsonSchema):
    id = "E3729"
    shortdesc = "Validate SQS FIFO queue EventSourceMapping has no batching window"
    description = (
        "When an EventSourceMapping references a FIFO SQS queue, "
        "MaximumBatchingWindowInSeconds must be omitted or 0, unless "
        "ProvisionedPollerConfig is set (provisioned mode). Lambda rejects "
        "the mapping with 'Batching window is not supported for FIFO queues'."
    )
    source_url = "https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html"
    tags = ["resources", "lambda", "sqs"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::Lambda::EventSourceMapping/Properties",
            ],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_lambda_eventsourcemapping,
                filename="event_source_sqs_fifo_batching_window.json",
            ),
        )

    def message(self, instance: Any, err: ValidationError) -> str:
        return (
            f"{err.message} when the event source is an SQS FIFO queue "
            "and ProvisionedPollerConfig is not set"
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            yield from super().validate(validator, keywords, instance, schema)
            return

        # ProvisionedPollerConfig may be set with Fn::If, so validate each
        # condition scenario with the value it has in that scenario.
        for value, value_validator in get_value_from_path(
            validator, instance, deque(["ProvisionedPollerConfig"])
        ):
            scenario_instance = dict(instance)
            fn_k, fn_v = is_function(value)
            if value is None or (fn_k == "Ref" and fn_v == "AWS::NoValue"):
                scenario_instance.pop("ProvisionedPollerConfig", None)
            else:
                scenario_instance["ProvisionedPollerConfig"] = value

            # Keep the condition status of the scenario, not the path
            # the value was read from.
            scenario_validator = validator.evolve(
                context=validator.context.evolve(
                    conditions=value_validator.context.conditions
                )
            )
            yield from super().validate(
                scenario_validator, keywords, scenario_instance, schema
            )
