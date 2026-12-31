"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import cfnlint.data.schemas.extensions.aws_docdb_dbcluster
from cfnlint.rules.jsonschema.CfnLintJsonSchema import CfnLintJsonSchema, SchemaDetails


class DBClusterEngineVersion(CfnLintJsonSchema):
    id = "W3716"
    shortdesc = "Validate DocDB DB Cluster Engine Version"
    description = (
        "Validate the DocumentDB cluster engine version against the "
        "versions returned by the DocumentDB API"
    )
    tags = ["resources", "docdb"]
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-docdb-dbcluster.html#cfn-docdb-dbcluster-engineversion"

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::DocDB::DBCluster/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_docdb_dbcluster,
                filename="engine_version.json",
            ),
            all_matches=True,
        )
