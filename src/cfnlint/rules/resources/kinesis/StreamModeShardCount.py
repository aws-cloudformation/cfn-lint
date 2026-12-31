"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from typing import Any

import cfnlint.data.schemas.extensions.aws_kinesis_stream
from cfnlint.jsonschema import ValidationResult
from cfnlint.jsonschema.protocols import Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class StreamModeShardCount(CfnLintJsonSchema):
    id = "E3736"
    shortdesc = "ShardCount is only supported with the PROVISIONED stream mode"
    description = (
        "ShardCount can only be provided when the Kinesis stream mode is "
        "PROVISIONED. With the ON_DEMAND capacity mode, Kinesis Data Streams "
        "automatically manages the shards, so specifying ShardCount is "
        "rejected. Remove ShardCount or set StreamMode to PROVISIONED."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-stream.html"
    tags = ["resources", "kinesis", "stream"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::Kinesis::Stream/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_kinesis_stream,
                filename="stream_mode.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        for err in super().validate(validator, keywords, instance, schema):
            err.message = (
                "'ShardCount' can only be specified when 'StreamMode' is "
                "'PROVISIONED', not when it is 'ON_DEMAND'"
            )
            err.path = deque(["ShardCount"])
            yield err
