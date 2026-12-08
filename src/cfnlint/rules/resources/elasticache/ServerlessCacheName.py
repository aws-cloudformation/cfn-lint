"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from typing import Any

from cfnlint.helpers import REGEX_SUB_PARAMETERS, is_function
from cfnlint.rules import CloudFormationLintRule, RuleMatch


class ServerlessCacheName(CloudFormationLintRule):
    id = "W3706"
    shortdesc = "ElastiCache Serverless cache names should be lowercase"
    description = (
        "ElastiCache stores ServerlessCacheName in lowercase. Uppercase letters "
        "in the template can cause references to the cache ARN to fail to match."
    )
    source_url = (
        "https://docs.aws.amazon.com/AmazonElastiCache/latest/APIReference/"
        "API_CreateServerlessCache.html"
    )
    tags = ["resources", "elasticache"]

    def __init__(self) -> None:
        super().__init__()
        self.resource_property_types = ["AWS::ElastiCache::ServerlessCache"]

    def match_resource_properties(self, properties, _, path, cfn):
        if self._has_uppercase(properties.get("ServerlessCacheName")):
            return [
                RuleMatch(
                    path + ["ServerlessCacheName"],
                    "Use a lowercase ServerlessCacheName because ElastiCache "
                    "stores the name in lowercase.",
                )
            ]
        return []

    def _has_uppercase(self, value: Any) -> bool:
        if isinstance(value, str):
            return any(character.isupper() for character in value)

        function, arguments = is_function(value)
        if function == "Fn::Sub":
            if isinstance(arguments, str):
                template, substitutions = arguments, {}
            elif (
                isinstance(arguments, list)
                and len(arguments) == 2
                and isinstance(arguments[0], str)
                and isinstance(arguments[1], dict)
            ):
                template, substitutions = arguments
            else:
                return False

            literal = REGEX_SUB_PARAMETERS.sub("", template)
            return self._has_uppercase(literal) or any(
                self._has_uppercase(substitutions.get(name))
                for name in REGEX_SUB_PARAMETERS.findall(template)
            )

        if function == "Fn::Join" and isinstance(arguments, list):
            if len(arguments) == 2 and isinstance(arguments[1], list):
                delimiter, parts = arguments
                return (
                    len(parts) > 1
                    and isinstance(delimiter, str)
                    and self._has_uppercase(delimiter)
                ) or any(self._has_uppercase(part) for part in parts)

        if function == "Fn::If" and isinstance(arguments, list) and len(arguments) == 3:
            return any(self._has_uppercase(branch) for branch in arguments[1:])

        return False
