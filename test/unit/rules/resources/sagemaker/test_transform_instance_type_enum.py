"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import pytest

from cfnlint.rules.resources.sagemaker.TransformInstanceTypeEnum import (
    TransformInstanceTypeEnum,
)


@pytest.fixture(scope="module")
def rule():
    rule = TransformInstanceTypeEnum()
    yield rule


@pytest.mark.parametrize(
    "name,instance,regions,err_count",
    [
        ("Priced in every region", "ml.m5.large", ["us-east-2"], 0),
        ("API valid inf2", "ml.inf2.48xlarge", ["us-east-2"], 0),
        ("API valid trn1", "ml.trn1.32xlarge", ["us-east-2"], 0),
        ("Current GPU type, g5", "ml.g5.xlarge", ["us-east-1"], 0),
        ("Priced but absent from the API enum", "ml.g6f.large", ["us-east-2"], 0),
        # retired generations the service refuses (#5080)
        ("Retired P2, smallest", "ml.p2.xlarge", ["us-east-1"], 1),
        ("Retired P2, middle", "ml.p2.8xlarge", ["us-east-1"], 1),
        ("Retired P2, largest", "ml.p2.16xlarge", ["us-east-1"], 1),
        ("Retired P3, smallest", "ml.p3.2xlarge", ["us-east-1"], 1),
        ("Retired P3, middle", "ml.p3.8xlarge", ["us-east-1"], 1),
        ("Retired P3, largest", "ml.p3.16xlarge", ["us-east-1"], 1),
        # a region whose Price List carries only ten transform products
        ("Retired P2 in a thin region", "ml.p2.xlarge", ["ap-southeast-4"], 1),
        ("Size the API does not list", "ml.p3.24xlarge", ["us-east-2"], 1),
        ("Not a transform type", "ml.trn1.16xlarge", ["us-east-2"], 1),
    ],
)
def test_validate(name, instance, regions, err_count, rule, validator):
    validator = validator.evolve(context=validator.context.evolve(regions=regions))
    errors = list(rule.validate(validator, "", instance, {}))

    assert len(errors) == err_count, f"Test {name!r} got {errors!r}"
