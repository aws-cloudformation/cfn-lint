"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.cloudfront.DistributionAliasesCertificate import (
    DistributionAliasesCertificate,
)

_MESSAGE = (
    "'Aliases' cannot be used when 'CloudFrontDefaultCertificate' is true, "
    "specify 'AcmCertificateArn' or 'IamCertificateId' in "
    "'ViewerCertificate' instead"
)
_DEFAULT_CERTIFICATE = {"ViewerCertificate": {"CloudFrontDefaultCertificate": True}}


@pytest.fixture(scope="module")
def rule():
    rule = DistributionAliasesCertificate()
    yield rule


@pytest.mark.parametrize(
    "instance,expected",
    [
        (
            {"Aliases": ["www.example.com"], **_DEFAULT_CERTIFICATE},
            [
                ValidationError(
                    _MESSAGE,
                    path=deque(["ViewerCertificate", "CloudFrontDefaultCertificate"]),
                )
            ],
        ),
        (
            {
                "Aliases": ["www.example.com", "example.com"],
                "ViewerCertificate": {"CloudFrontDefaultCertificate": "true"},
            },
            [
                ValidationError(
                    _MESSAGE,
                    path=deque(["ViewerCertificate", "CloudFrontDefaultCertificate"]),
                )
            ],
        ),
        (
            {
                "Aliases": [{"Ref": "DomainName"}],
                **_DEFAULT_CERTIFICATE,
            },
            [
                ValidationError(
                    _MESSAGE,
                    path=deque(["ViewerCertificate", "CloudFrontDefaultCertificate"]),
                )
            ],
        ),
        (
            {
                "Aliases": ["www.example.com"],
                "ViewerCertificate": {
                    "AcmCertificateArn": (
                        "arn:aws:acm:us-east-1:123456789012:certificate/"
                        "12345678-1234-1234-1234-123456789012"
                    ),
                    "MinimumProtocolVersion": "TLSv1.2_2021",
                    "SslSupportMethod": "sni-only",
                },
            },
            [],
        ),
        (
            {
                "Aliases": ["www.example.com"],
                "ViewerCertificate": {
                    "CloudFrontDefaultCertificate": False,
                    "IamCertificateId": "ASCA1234567890EXAMPLE",
                    "MinimumProtocolVersion": "TLSv1.2_2021",
                    "SslSupportMethod": "sni-only",
                },
            },
            [],
        ),
        ({"Aliases": ["www.example.com"]}, []),
        (_DEFAULT_CERTIFICATE, []),
        ({"Aliases": [], **_DEFAULT_CERTIFICATE}, []),
        (
            {"Aliases": [{"Ref": "AWS::NoValue"}], **_DEFAULT_CERTIFICATE},
            [],
        ),
        (
            {
                "Aliases": {"Ref": "DomainNames"},
                **_DEFAULT_CERTIFICATE,
            },
            [],
        ),
        (
            {
                "Aliases": ["www.example.com"],
                "ViewerCertificate": {"Ref": "ViewerCertificate"},
            },
            [],
        ),
        (
            {
                "Aliases": ["www.example.com"],
                "ViewerCertificate": {
                    "CloudFrontDefaultCertificate": {"Ref": "UseDefault"}
                },
            },
            [],
        ),
        ({}, []),
        ("not a dict", []),
    ],
)
def test_validate(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
