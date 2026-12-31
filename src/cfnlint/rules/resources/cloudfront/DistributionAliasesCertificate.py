"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


def _as_bool(value: Any) -> bool | None:
    """Return the boolean a literal value represents, or None if unknown.

    CloudFormation accepts booleans written as strings, while intrinsic
    functions and other values cannot be resolved here.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
    return None


class DistributionAliasesCertificate(CfnLintKeyword):
    id = "E3738"
    shortdesc = "Aliases cannot be used with the default CloudFront certificate"
    description = (
        "A CloudFront distribution that uses Aliases (alternate domain "
        "names) must attach a trusted certificate that covers those names. "
        "The default CloudFront certificate only covers the CloudFront "
        "domain name, so CloudFront rejects a distribution that combines "
        "Aliases with 'CloudFrontDefaultCertificate' set to true. Specify "
        "'AcmCertificateArn' or 'IamCertificateId' in 'ViewerCertificate' "
        "instead."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-properties-cloudfront-distribution-viewercertificate.html"
    tags = ["resources", "cloudfront"]

    def __init__(self) -> None:
        super().__init__(
            keywords=[
                "Resources/AWS::CloudFront::Distribution/Properties/DistributionConfig"
            ]
        )

    def validate(
        self, validator: Validator, _: Any, instance: Any, schema: dict[str, Any]
    ) -> ValidationResult:
        if not isinstance(instance, dict):
            return

        aliases = instance.get("Aliases")
        if not isinstance(aliases, list):
            return
        # An alias that resolves to AWS::NoValue is removed by
        # CloudFormation, so it does not count as an alternate domain name.
        if not any(alias != {"Ref": "AWS::NoValue"} for alias in aliases):
            return

        viewer_certificate = instance.get("ViewerCertificate")
        if not isinstance(viewer_certificate, dict):
            return

        if _as_bool(viewer_certificate.get("CloudFrontDefaultCertificate")) is True:
            yield ValidationError(
                "'Aliases' cannot be used when 'CloudFrontDefaultCertificate' "
                "is true, specify 'AcmCertificateArn' or 'IamCertificateId' "
                "in 'ViewerCertificate' instead",
                path=["ViewerCertificate", "CloudFrontDefaultCertificate"],
            )
