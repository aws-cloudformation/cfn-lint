"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

from cfnlint.helpers import REGEX_SUB_PARAMETERS, is_function
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

# Services that offer a Gateway endpoint. This list can grow, which is why
# the check is a warning.
_GATEWAY_SERVICES = frozenset(["dynamodb", "s3", "s3express"])

# An AWS service endpoint name: com.amazonaws.<region>.<service>, with the
# cn. prefix used in the China Regions. The Region may be written literally
# or as a Fn::Sub variable such as ${AWS::Region}.
_SERVICE_NAME = re.compile(
    r"^(?:cn\.)?com\.amazonaws\."
    r"(?:[a-z]{2}(?:-[a-z]+)+-\d+|\$\{[^}]+\})\."
    r"(?P<service>[a-z0-9-]+(?:\.[a-z0-9-]+)*)$"
)


class VpcEndpointGatewayServiceName(CfnLintKeyword):
    id = "W3067"
    shortdesc = "Validate a Gateway VPC endpoint uses a gateway service"
    description = (
        "A VPC endpoint with VpcEndpointType Gateway (the default) can only "
        "be created for services that offer a gateway endpoint, such as "
        "Amazon S3 and Amazon DynamoDB. Other services only offer an "
        "Interface endpoint."
    )
    source_url = (
        "https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html"
    )
    tags = ["resources", "ec2", "vpc"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::EC2::VPCEndpoint/Properties",
            ],
        )

    @staticmethod
    def _service(value: Any) -> str | None:
        """Return the service part of a ServiceName, or None when it
        cannot be read without resolving a parameter or attribute."""
        if isinstance(value, str):
            name = value
        else:
            fn_k, fn_v = is_function(value)
            if fn_k != "Fn::Sub":
                return None
            variables: Any = {}
            if isinstance(fn_v, list) and fn_v:
                if len(fn_v) > 1:
                    variables = fn_v[1]
                fn_v = fn_v[0]
            if not isinstance(fn_v, str) or not isinstance(variables, dict):
                return None
            # Put in the variables from the map that are plain strings
            name = REGEX_SUB_PARAMETERS.sub(
                lambda m: (
                    variables[m.group(1)]
                    if isinstance(variables.get(m.group(1)), str)
                    else m.group(0)
                ),
                fn_v,
            )

        match = _SERVICE_NAME.match(name)
        if not match:
            return None
        # A service part with a variable left in it does not match
        return match.group("service")

    def validate(
        self,
        validator: Validator,
        keywords: Any,
        instance: Any,
        schema: dict[str, Any],
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        for endpoint_type, type_validator in get_value_from_path(
            validator, instance, deque(["VpcEndpointType"])
        ):
            # VpcEndpointType defaults to Gateway when it is not set
            if endpoint_type is not None and endpoint_type != "Gateway":
                continue

            # Keep the conditions of the type, not the path it was read from
            type_validator = validator.evolve(
                context=validator.context.evolve(
                    conditions=type_validator.context.conditions
                )
            )
            for service_name, svc_validator in get_value_from_path(
                type_validator, instance, deque(["ServiceName"])
            ):
                service = self._service(service_name)
                if service is None or service in _GATEWAY_SERVICES:
                    continue

                path = list(svc_validator.context.path.path)[
                    len(validator.context.path.path) :
                ]
                yield ValidationError(
                    f"{service!r} does not offer a Gateway VPC endpoint. "
                    "Gateway endpoints are available for "
                    f"{', '.join(repr(s) for s in sorted(_GATEWAY_SERVICES))}; "
                    "use 'VpcEndpointType' 'Interface' for other services",
                    path=deque(path),
                    instance=service_name,
                    rule=self,
                )
