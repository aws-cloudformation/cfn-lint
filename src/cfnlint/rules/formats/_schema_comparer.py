"""
Helpers for loading resources, managing specs, constants, etc.

Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import logging
from typing import Any, Callable

from cfnlint.jsonschema.exceptions import ValidationError

_keyword = "format"

LOGGER = logging.getLogger(__name__)


# A strict network value is also a valid non-strict network value, so
# it can flow into a property that canonicalises host bits. The reverse
# does not hold: a non-strict value may carry host bits a strict
# property rejects.
_COMPATIBLE_FORMATS: dict[str, str] = {
    "ipv4-network": "ipv4-network-non-strict",
    "ipv6-network": "ipv6-network-non-strict",
}


def _formats_match(source: str, destination: Any) -> bool:
    if destination is None:
        return False
    return bool(source == destination or _COMPATIBLE_FORMATS.get(source) == destination)


def _any_of(
    source: str,
    any_ofs: list[dict[str, Any]],
) -> tuple[bool, list[str]]:
    """Compare the source schema with the destination schema and
    return a ValidationError if they don't match.

    Args:
        source (str): The source schema to compare.
        destination (list[dict[str, Any]]): The anyOf schemas

    Returns:
        tuple[bool, list[str]]: A bool value if format matches and a
                                list of format values if they don't match.
    """
    formats = []
    for subschema in any_ofs:
        if _keyword in subschema:
            if _formats_match(source, subschema[_keyword]):
                return True, []

            formats.append(subschema[_keyword])

    return False, formats


_schema_composition: dict[str, Callable] = {
    "anyOf": _any_of,
}


def _backwards_compatibility(format: Any) -> Any:
    if format == "AWS::EC2::SecurityGroup.GroupId":
        LOGGER.warning(
            f"{format!r} is deprecated. Use 'AWS::EC2::SecurityGroup.Id' instead"
        )
        return "AWS::EC2::SecurityGroup.Id"
    return format


def _compare_schemas(
    source: str,
    destination: dict[str, Any],
) -> tuple[bool, list[str]]:
    """Compare two schemas and return a ValidationError if they don't match.

    Args:
        source (str): The source schema to compare.
        destination (dict[str, Any]): The destination schema to compare against.

    Returns:
        tuple[bool, list[str]]: True/False if the format keyword matches
    """

    dest_f = _backwards_compatibility(destination.get(_keyword))
    if _formats_match(source, dest_f):
        return True, [dest_f]  # Nothing else matters to be on the safe side

    all_formats = [dest_f] if dest_f else []
    for composition_key in _schema_composition:
        if composition_key in destination:
            match, formats = _schema_composition[composition_key](
                source, destination[composition_key]
            )
            if match:
                return True, []
            all_formats.extend(formats)

    return False, all_formats


def compare_schemas(
    source: dict[str, Any],
    destination: dict[str, Any],
) -> ValidationError | None:
    """Compare two schemas and return a ValidationError if they don't match.

    Args:
        source (dict[str, Any]): The source schema to compare.
        destination (dict[str, Any]): The destination schema to compare against.

    Returns:
        ValidationError: A ValidationError if the schemas don't match, otherwise None.
    """

    f = _backwards_compatibility(source.get(_keyword))

    if f is None:
        # A property may accept any of several formats (anyOf). It is
        # compatible when the destination matches ANY of them; only report
        # when none match.
        source_formats = [
            _backwards_compatibility(subschema.get(_keyword))
            for subschema in source.get("anyOf", [])
            if subschema.get(_keyword) is not None
        ]
        if not source_formats:
            return None

        dest_formats: list[str] = []
        for source_format in source_formats:
            match, dest_formats = _compare_schemas(source_format, destination)
            if match:
                return None

        if dest_formats:
            return ValidationError(
                f"{source_formats!r} format is incompatible with "
                f"formats {dest_formats!r}",
                schema={"format": source_formats},
                instance=dest_formats,
            )

        return ValidationError(
            f"{source_formats!r} format is incompatible",
            schema={"format": source_formats},
            instance=None,
        )

    match, formats = _compare_schemas(f, destination)
    if match:
        return None

    if formats:
        return ValidationError(
            f"{f!r} format is incompatible with formats {formats!r}",
            schema={"format": f},
            instance=formats,
        )

    return ValidationError(
        f"{f!r} format is incompatible",
        schema={"format": f},
        instance=None,
    )
