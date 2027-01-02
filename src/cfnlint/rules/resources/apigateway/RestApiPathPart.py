"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

from cfnlint.helpers import REGEX_DYN_REF
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.helpers import get_value_from_path
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword

_BODIES = [
    "Resources/AWS::ApiGateway::RestApi/Properties/Body",
    "Resources/AWS::Serverless::Api/Properties/DefinitionBody",
]
_PATH_PART = "Resources/AWS::ApiGateway::Resource/Properties/PathPart"

# Literal text, or a variable ({id} or greedy {proxy+}) that is the whole part
_VALID_PART = re.compile(r"[a-zA-Z0-9._,:-]+|\{[a-zA-Z0-9._,:-]+\+?\}")

_ALLOWED = (
    "only a-zA-Z0-9._,:- or a whole path variable "
    "such as '{id}' or '{proxy+}' is allowed"
)


class RestApiPathPart(CfnLintKeyword):
    id = "E3743"
    shortdesc = "Validate the path parts of an API Gateway REST API"
    description = (
        "Each part of a REST API path has to be literal text made of "
        "alphanumeric characters, underscores, hyphens, periods, commas and "
        "colons, or a path variable that is the whole part. A greedy path "
        "variable such as '{proxy+}' has to be the last part."
    )
    source_url = "https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-known-issues.html"
    tags = ["resources", "apigateway"]

    def __init__(self) -> None:
        super().__init__(keywords=[*_BODIES, _PATH_PART])

    def validate(
        self, validator: Validator, keywords: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if keywords == _PATH_PART:
            yield from self._validate_path_part(instance)
        else:
            yield from self._validate_body(validator, instance)

    def _validate_path_part(self, instance: Any) -> ValidationResult:
        if not isinstance(instance, str) or not instance:
            return
        if REGEX_DYN_REF.match(instance) or _VALID_PART.fullmatch(instance):
            return
        yield ValidationError(
            f"{instance!r} is not a valid path part, {_ALLOWED}", rule=self
        )

    def _validate_body(self, validator: Validator, instance: Any) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        depth = len(validator.context.path.path)
        for paths, paths_validator in get_value_from_path(
            validator, instance, deque(["paths"])
        ):
            if not isinstance(paths, dict):
                continue
            for path in paths:
                # OpenAPI paths start with a slash. This leaves out the x-
                # extensions and functions such as Fn::Transform.
                if not isinstance(path, str) or not path.startswith("/"):
                    continue
                if REGEX_DYN_REF.match(path):
                    continue
                message = self._path_error(path)
                if message and self._is_kept(paths_validator, paths, path):
                    yield ValidationError(
                        message,
                        path=[*list(paths_validator.context.path.path)[depth:], path],
                        rule=self,
                    )

    def _is_kept(self, validator: Validator, paths: dict[str, Any], path: str) -> bool:
        # AWS::NoValue removes the path, directly or from the Fn::If branches
        # that are possible under the current conditions
        return any(
            item is not None
            for item, _ in get_value_from_path(validator, paths, deque([path]))
        )

    def _path_error(self, path: str) -> str | None:
        # The documentation does not say that empty parts ('/', '/a/', '/a//b')
        # are rejected so they are ignored
        parts = [part for part in path.split("/") if part]
        for part in parts:
            if not _VALID_PART.fullmatch(part):
                return f"{path!r} has an invalid path part {part!r}, {_ALLOWED}"
        for part in parts[:-1]:
            if part.endswith("+}"):
                return (
                    f"{path!r} has the greedy path variable {part!r} before the "
                    "end, a greedy path variable has to be the last path part"
                )
        return None
