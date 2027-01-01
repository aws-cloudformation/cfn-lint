"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from collections import deque
from ipaddress import ip_network
from typing import Any

from cfnlint.jsonschema import ValidationError, ValidationResult, Validator
from cfnlint.rules.functions._BaseFn import BaseFn


def _as_int(value: Any) -> int | None:
    """Return the integer value of a literal count or cidrBits, if any."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


class Cidr(BaseFn):
    """Check if Cidr values are correct"""

    id = "E1024"
    shortdesc = "Cidr validation of parameters"
    description = "Making sure the function CIDR is a list with valid values"
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-cidr.html"
    tags = ["functions", "cidr"]

    def __init__(self) -> None:
        super().__init__(
            "Fn::Cidr",
            ("array",),
            None,
        )
        self.fn_cidr = self.validate

    def validate(
        self,
        validator: Validator,
        s: Any,
        instance: Any,
        schema: Any,
    ) -> ValidationResult:
        errs = list(super().validate(validator, s, instance, schema))
        if errs:
            yield from errs
            return

        yield from self._validate_block_fit(instance)

    def _validate_block_fit(self, instance: Any) -> ValidationResult:
        """Check the requested blocks fit inside a literal ipBlock.

        cidrBits is the number of host bits in each generated block, so
        the generated prefix length is the address length minus cidrBits.
        The ipBlock has to contain count blocks of that size.
        """
        _, value = self.key_value(instance)
        if not isinstance(value, list) or len(value) != 3:
            return

        ip_block, count_value, cidr_bits_value = value
        count = _as_int(count_value)
        cidr_bits = _as_int(cidr_bits_value)
        if not isinstance(ip_block, str) or count is None or cidr_bits is None:
            return

        try:
            network = ip_network(ip_block, strict=False)
        except ValueError:
            return

        address_bits = network.max_prefixlen
        if cidr_bits > address_bits:
            yield ValidationError(
                f"'Fn::Cidr' cidrBits {cidr_bits} exceeds the {address_bits} "
                f"bits in IPv{network.version} ipBlock {ip_block!r}",
                path=deque(["Fn::Cidr"]),
                validator=self.fn.py,
            )
            return

        prefix_length = address_bits - cidr_bits
        if prefix_length < network.prefixlen:
            yield ValidationError(
                f"'Fn::Cidr' cidrBits {cidr_bits} creates /{prefix_length} "
                f"blocks, which are larger than ipBlock {ip_block!r}",
                path=deque(["Fn::Cidr"]),
                validator=self.fn.py,
            )
            return

        available = 1 << (prefix_length - network.prefixlen)
        if count > available:
            yield ValidationError(
                f"'Fn::Cidr' count {count} exceeds the {available} "
                f"/{prefix_length} blocks available in ipBlock {ip_block!r}",
                path=deque(["Fn::Cidr"]),
                validator=self.fn.py,
            )
