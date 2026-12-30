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


class DbInstanceMariadbDomain(CfnLintJsonSchema):
    id = "W3712"
    shortdesc = "Validate Active Directory domain properties are not used with mariadb"
    description = (
        "RDS for MariaDB does not currently support Kerberos authentication with "
        "an Active Directory domain. When 'Engine' is 'mariadb', setting "
        "'Domain', 'DomainAuthSecretArn', 'DomainDnsIps', 'DomainFqdn', "
        "or 'DomainOu' is rejected by RDS. An empty 'Domain' is accepted, so empty "
        "strings are not reported"
    )
    source_url = "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.RDS_Fea_Regions_DB-eng.Feature.KerberosAuthentication.html"
    tags = ["resources", "rds"]

    def __init__(self) -> None:
        super().__init__(
            keywords=["Resources/AWS::RDS::DBInstance/Properties"],
            schema_details=SchemaDetails(
                module=cfnlint.data.schemas.extensions.aws_rds_dbinstance,
                filename="mariadb_domain.json",
            ),
            all_matches=True,
        )

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not validator.is_type(instance, "object"):
            return

        for err in super().validate(
            validator, keywords, lowercase_engine(instance), schema
        ):
            if err.schema is False:
                # RDS accepts an empty Domain on mariadb and creates the
                # instance, so an empty string is not a finding. A function
                # that cfn-lint can't resolve may also give an empty string.
                if err.instance == "" or isinstance(err.instance, dict):
                    continue
                err.message = (
                    f"{err.path[0]!r} is not supported when 'Engine' is 'mariadb'"
                )
            yield err
