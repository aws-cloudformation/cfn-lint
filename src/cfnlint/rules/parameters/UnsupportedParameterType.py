"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from typing import Any

from cfnlint.helpers import VALID_PARAMETER_TYPES
from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema import CfnLintKeyword


class UnsupportedParameterType(CfnLintKeyword):
    """Check if Parameters use unsupported types"""

    id = "W2002"
    shortdesc = "Parameter type is not officially supported by CloudFormation"
    description = (
        "CloudFormation accepts any AWS::SSM::Parameter::Value<> or List<> pattern, "
        "but only validates specific types. Using unsupported types may work but "
        "CloudFormation will not validate the parameter values."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cloudformation-supplied-parameter-types.html"
    tags = ["parameters"]

    def __init__(self) -> None:
        super().__init__(keywords=["Parameters/*/Type"])

    def validate(
        self, validator: Validator, s: Any, instance: Any, schema: Any
    ) -> ValidationResult:
        if not validator.is_type(instance, "string"):
            return

        # Lists of Systems Manager parameter value types are covered by
        # E2002 with an error, since CloudFormation rejects them outright.
        # Do not also report them here: the "may accept" wording below
        # would be wrong for a type CloudFormation refuses.
        # List<AWS::SSM::Parameter::Name> is intentionally left out:
        # that form deploys, so W2002 may still warn about it below.
        if instance.startswith("List<") and instance.endswith(">"):
            inner = instance[5:-1]
            if inner == "AWS::SSM::Parameter::Value" or (
                inner.startswith("AWS::SSM::Parameter::Value<") and inner.endswith(">")
            ):
                return

        # Check if it's an SSM or List type but not in the supported list
        if (
            instance.startswith("AWS::SSM::Parameter::Value<")
            or instance.startswith("List<")
        ) and instance not in VALID_PARAMETER_TYPES:
            # E2002 rejects unrecognized unqualified base types. Do not also
            # suggest that CloudFormation might accept those invalid types.
            base_type = instance
            while True:
                if base_type.startswith(
                    "AWS::SSM::Parameter::Value<"
                ) and base_type.endswith(">"):
                    base_type = base_type[len("AWS::SSM::Parameter::Value<") : -1]
                elif base_type.startswith("List<") and base_type.endswith(">"):
                    base_type = base_type[len("List<") : -1]
                else:
                    break

            if "::" not in base_type and base_type not in (
                "String",
                "Number",
                "CommaDelimitedList",
            ):
                return

            yield ValidationError(
                f"{instance!r} is not an officially documented "
                "CloudFormation parameter type. While CloudFormation may "
                "accept this type, it will not validate the parameter value.",
                rule=self,
            )
