"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema import ValidationError
from cfnlint.rules.resources.kms.KeyRotation import KeyRotation


@pytest.fixture(scope="module")
def rule():
    rule = KeyRotation()
    yield rule


def _key_spec_error(key_spec):
    return ValidationError(
        "'EnableKeyRotation' cannot be true when 'KeySpec' is "
        f"'{key_spec}', automatic rotation is only supported for "
        "symmetric encryption keys (KeySpec 'SYMMETRIC_DEFAULT')",
        path=deque(["EnableKeyRotation"]),
    )


def _origin_error():
    return ValidationError(
        "'EnableKeyRotation' cannot be true when 'Origin' is "
        "'EXTERNAL', automatic rotation is only supported for "
        "symmetric encryption keys (KeySpec 'SYMMETRIC_DEFAULT')",
        path=deque(["EnableKeyRotation"]),
    )


@pytest.mark.parametrize(
    "instance,expected",
    [
        # Symmetric encryption keys support automatic rotation.
        (
            {"KeySpec": "SYMMETRIC_DEFAULT", "EnableKeyRotation": True},
            [],
        ),
        # An absent KeySpec defaults to a symmetric encryption key.
        (
            {"EnableKeyRotation": True},
            [],
        ),
        (
            {"Origin": "AWS_KMS", "EnableKeyRotation": True},
            [],
        ),
        # Rotation off or absent is always fine.
        (
            {"KeySpec": "RSA_2048", "EnableKeyRotation": False},
            [],
        ),
        (
            {"KeySpec": "RSA_2048"},
            [],
        ),
        (
            {"Origin": "EXTERNAL", "EnableKeyRotation": "false"},
            [],
        ),
        (
            {},
            [],
        ),
        (
            [],
            [],
        ),
        # Values behind intrinsic functions cannot be resolved here.
        (
            {
                "KeySpec": {"Ref": "KeySpecParam"},
                "EnableKeyRotation": True,
            },
            [],
        ),
        (
            {
                "KeySpec": "RSA_2048",
                "EnableKeyRotation": {"Ref": "RotationParam"},
            },
            [],
        ),
        (
            {
                "Origin": {"Fn::If": ["IsExternal", "EXTERNAL", "AWS_KMS"]},
                "EnableKeyRotation": True,
            },
            [],
        ),
        (
            {
                "KeySpec": {"Fn::GetAtt": ["OtherKey", "KeySpec"]},
                "EnableKeyRotation": True,
            },
            [],
        ),
        # Asymmetric and HMAC keys do not support automatic rotation.
        (
            {"KeySpec": "RSA_2048", "EnableKeyRotation": True},
            [_key_spec_error("RSA_2048")],
        ),
        (
            {"KeySpec": "ECC_NIST_P256", "EnableKeyRotation": True},
            [_key_spec_error("ECC_NIST_P256")],
        ),
        (
            {"KeySpec": "HMAC_256", "EnableKeyRotation": True},
            [_key_spec_error("HMAC_256")],
        ),
        # The string form of true is accepted by CloudFormation.
        (
            {"KeySpec": "RSA_4096", "EnableKeyRotation": "true"},
            [_key_spec_error("RSA_4096")],
        ),
        # External key material does not support automatic rotation.
        (
            {"Origin": "EXTERNAL", "EnableKeyRotation": True},
            [_origin_error()],
        ),
        (
            {
                "KeySpec": "SYMMETRIC_DEFAULT",
                "Origin": "EXTERNAL",
                "EnableKeyRotation": True,
            },
            [_origin_error()],
        ),
        # Both problems are reported.
        (
            {
                "KeySpec": "HMAC_512",
                "Origin": "EXTERNAL",
                "EnableKeyRotation": True,
            },
            [_key_spec_error("HMAC_512"), _origin_error()],
        ),
    ],
)
def test_key_rotation(instance, expected, rule, validator):
    errs = list(rule.validate(validator, "", instance, {}))

    assert errs == expected, f"Expected {expected} got {errs}"
