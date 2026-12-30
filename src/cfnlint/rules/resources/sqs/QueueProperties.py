"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import json
from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_sqs_queue
from cfnlint.helpers import is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class QueueProperties(CfnLintJsonSchema):
    id = "E3501"
    shortdesc = "Validate SQS queue properties are valid"
    description = (
        "Depending on if the queue is FIFO or not the "
        "properties and allowed values change. "
        "This rule validates properties and values based on the queue type."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-sqs-queue.html"
    tags = ["resources", "sqs"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::SQS::Queue/Properties",
            ],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_sqs_queue,
                filename="properties.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        for err in super().validate(validator, keywords, instance, schema):
            if err.schema is False:
                err.message = (
                    f"Additional properties are not allowed ({err.path[-1]!r} "
                    "was unexpected)"
                )

            yield err

        yield from self._validate_redrive_policy(instance)

    def _validate_redrive_policy(self, instance: Any) -> ValidationResult:
        # The schema extension checks maxReceiveCount on the object form.
        # deadLetterTargetArn being required cannot live in the schema:
        # an intrinsic function (Ref, Fn::If, ...) as the whole policy is
        # an object without that key, so it would false positive. Check
        # it here for both forms, and apply the maxReceiveCount range to
        # the JSON string form, which the schema cannot see into.
        if not isinstance(instance, dict):
            return
        policy = instance.get("RedrivePolicy")
        is_string = isinstance(policy, str)
        if is_string:
            try:
                policy = json.loads(policy)
            except json.JSONDecodeError:
                return
        if not isinstance(policy, dict):
            return
        if is_function(policy)[0] is not None:
            return

        if "deadLetterTargetArn" not in policy:
            yield ValidationError(
                "'deadLetterTargetArn' is a required property",
                rule=self,
                path=deque(["RedrivePolicy"]),
                validator="required",
            )

        if not is_string:
            return
        count = policy.get("maxReceiveCount")
        if isinstance(count, str):
            try:
                count = int(count)
            except ValueError:
                return
        if isinstance(count, bool) or not isinstance(count, int):
            return
        if count < 1:
            yield ValidationError(
                f"{count} is less than the minimum of 1",
                rule=self,
                path=deque(["RedrivePolicy", "maxReceiveCount"]),
                validator="minimum",
            )
        elif count > 1000:
            yield ValidationError(
                f"{count} is greater than the maximum of 1000",
                rule=self,
                path=deque(["RedrivePolicy", "maxReceiveCount"]),
                validator="maximum",
            )
