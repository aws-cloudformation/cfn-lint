"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

import cfnlint.data.schemas.extensions.aws_elasticache_cachecluster
from cfnlint.jsonschema import ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class CacheClusterEngine(CfnLintJsonSchema):
    id = "E3695"
    shortdesc = "Validate Elasticache Cluster Engine and Engine Version"
    description = (
        "Validate the Elasticache cluster engine along with the engine version"
    )
    tags = ["resources"]
    source_url = "https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/supported-engine-versions.html"

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::ElastiCache::CacheCluster/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_elasticache_cachecluster,
                filename="engine_version.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        # ElastiCache accepts engine names regardless of case (for
        # example "Memcached") and reports them in lowercase, so
        # normalise before comparing against the lowercase enum and
        # the per-engine EngineVersion checks. This mirrors the RDS
        # engine rules.
        if validator.is_type(instance.get("Engine"), "string"):
            instance["Engine"] = instance["Engine"].lower()

        yield from super().validate(validator, keywords, instance, schema)
