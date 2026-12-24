"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

import cfnlint.data.schemas.extensions.aws_rds_dbinstance
from cfnlint.helpers import lowercase_engine
from cfnlint.jsonschema import ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class DbInstanceEngineVersionDeprecated(CfnLintJsonSchema):
    id = "W3691"
    shortdesc = "Validate DB Instance Engine Version is not deprecated"
    description = (
        "Validate the DB Instance engine version is not deprecated and can be "
        "used to create new instances"
    )
    tags = ["resources"]
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-rds-dbinstance.html#cfn-rds-dbinstance-engineversion"

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::RDS::DBInstance/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_rds_dbinstance,
                filename="engine_version_deprecated.json",
            ),
            all_matches=False,
        )

    def message(self, instance, err):
        engine = instance.get("Engine", "")
        engine_version = instance.get("EngineVersion", "")
        return (
            f"Engine version '{engine_version}' for engine '{engine}' is "
            f"deprecated and cannot be used to create new RDS DB instances"
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        yield from super().validate(
            validator, keywords, lowercase_engine(instance), schema
        )
