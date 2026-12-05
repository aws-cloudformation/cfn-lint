"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

import logging
from json.decoder import JSONDecodeError
from typing import Any, Callable, Dict, List, Tuple, Union

from yaml import YAMLError
from yaml.parser import ParserError
from yaml.reader import ReaderError
from yaml.scanner import ScannerError

from cfnlint.decode import cfn_json, cfn_yaml
from cfnlint.match import Match

LOGGER = logging.getLogger(__name__)

Matches = List[Match]
Decode = Tuple[Union[Dict[str, Any], None], Matches]


def decode_str(s: str) -> Decode:
    """Decode the string s into an object."""
    return _decode(cfn_yaml.loads, cfn_json.loads, s, None)


def decode(filename: str | None) -> Decode:
    """Decode filename into an object."""
    return _decode(cfn_yaml.load, cfn_json.load, filename, filename)


def _decode(
    yaml_f: Callable, json_f: Callable, payload: str | None, filename: str | None
) -> Decode:
    """Decode payload using yaml_f and json_f, using filename for log output."""
    template = None
    matches: Matches = []
    try:
        template = yaml_f(payload)
    except IOError as e:
        if e.errno == 2:
            LOGGER.error("Template file not found: %s", filename)
            matches.append(
                create_match_file_error(
                    filename, f"Template file not found: {filename}"
                )
            )
        elif e.errno == 21:
            LOGGER.error("Template references a directory, not a file: %s", filename)
            matches.append(
                create_match_file_error(
                    filename, f"Template references a directory, not a file: {filename}"
                )
            )
        elif e.errno == 13:
            LOGGER.error("Permission denied when accessing template file: %s", filename)
            matches.append(
                create_match_file_error(
                    filename,
                    f"Permission denied when accessing template file: {filename}",
                )
            )

        if matches:
            return (None, matches)
    except UnicodeDecodeError:
        LOGGER.error("Cannot read file contents: %s", filename)
        matches.append(
            create_match_file_error(filename, "Cannot read file contents: {filename}")
        )
    except cfn_yaml.CfnParseError as err:
        matches = err.matches
    except ParserError as err:
        matches = [create_match_yaml_parser_error(err, filename)]
    except ScannerError as err:
        if err.problem and (
            err.problem
            in [
                "found character '\\t' that cannot start any token",
                "found unknown escape character",
            ]
            or err.problem.startswith("found unknown escape character")
        ):

            def yaml_match(scanner_err: ScannerError = err) -> Match:
                return create_match_yaml_parser_error(scanner_err, filename)

            # Prefer the text cfn_yaml already read: re-reading stdin
            # would give an empty stream (#5101).
            text = getattr(err, "cfn_yaml_text", None)
            if isinstance(text, str):
                template, matches = _json_fallback(
                    cfn_json.loads, text, filename, err, yaml_match
                )
            else:
                template, matches = _json_fallback(
                    json_f, payload, filename, err, yaml_match
                )
        else:
            matches = [create_match_yaml_parser_error(err, filename)]
    except ReaderError as err:
        # cfn_yaml only lets ReaderError through for characters JSON
        # allows raw in strings (U+007F and U+0080 to U+009F), so retry
        # as JSON before reporting the reader error.
        def reader_match(reader_err: ReaderError = err) -> Match:
            return create_match_file_error(
                filename, f"Template could not be parsed: {reader_err}"
            )

        # Parse the text cfn_yaml already read instead of reading again:
        # stdin is exhausted by the time the error arrives (#5101).  Skip
        # the retry when U+FFFE or U+FFFF appears anywhere in the text,
        # since CloudFormation rejects both and the YAML reader only
        # reports the first character it rejected.
        text = getattr(err, "cfn_yaml_text", None)
        if isinstance(text, str) and ("\ufffe" in text or "\uffff" in text):
            matches = [reader_match()]
        elif isinstance(text, str):
            template, matches = _json_fallback(
                cfn_json.loads, text, filename, err, reader_match
            )
        else:
            template, matches = _json_fallback(
                json_f, payload, filename, err, reader_match
            )
    except (YAMLError, Exception) as err:
        matches = [create_match_file_error(filename, str(err))]

    if matches:
        return None, matches
    return template, matches


def _json_fallback(
    json_f: Callable,
    payload: str | None,
    filename: str | None,
    yaml_err: Exception,
    yaml_match: Callable[[], Match],
) -> Decode:
    """Retry payload as JSON after a YAML parse failure.

    yaml_match builds the match to report when the payload does not parse
    as JSON either; it is only called in that case.
    """
    try:
        return json_f(payload), []
    except cfn_json.JSONDecodeError as json_errs:
        return None, [
            Match(
                message=json_err.message,
                filename=filename,
                linenumber=json_err.linenumber,
                columnnumber=json_err.columnnumber,
                linenumberend=json_err.linenumberend,
                columnnumberend=json_err.columnnumberend,
                rule=json_err.rule,
                parent_id=json_err.parent_id,
            )
            for json_err in json_errs.matches
        ]
    except JSONDecodeError as json_err:
        if hasattr(json_err, "msg"):
            if json_err.msg in [
                "No JSON object could be decoded",
                "Expecting value",
            ]:  # pylint: disable=no-member
                return None, [yaml_match()]
            return None, [create_match_json_parser_error(json_err, filename)]
        return None, []
    except Exception as json_err:  # pylint: disable=W0703
        LOGGER.error("Template %s is malformed: %s", filename, yaml_err)
        LOGGER.error(
            "Tried to parse %s as JSON but got error: %s",
            filename,
            str(json_err),
        )
        return (
            None,
            [
                create_match_file_error(
                    filename,
                    f"Tried to parse {filename} as JSON but got error: {str(json_err)}",
                )
            ],
        )


def create_match_yaml_parser_error(parser_error, filename):
    """Create a Match for a parser error"""
    # pylint: disable=import-outside-toplevel
    from cfnlint.rules.errors import ParseError

    lineno = parser_error.problem_mark.line + 1
    colno = parser_error.problem_mark.column + 1
    msg = parser_error.problem
    return Match.create(
        message=msg,
        rule=ParseError(),
        filename=filename,
        linenumber=lineno,
        columnnumber=colno,
    )


def create_match_file_error(filename, msg):
    """Create a Match for a parser error"""
    # pylint: disable=import-outside-toplevel
    from cfnlint.rules.errors import ParseError

    return Match.create(
        filename=filename,
        rule=ParseError(),
        message=msg,
    )


def create_match_json_parser_error(parser_error, filename):
    """Create a Match for a parser error"""
    # pylint: disable=import-outside-toplevel
    from cfnlint.rules.errors import ParseError

    lineno = parser_error.lineno
    colno = parser_error.colno
    msg = parser_error.msg
    return Match.create(
        filename=filename,
        rule=ParseError(),
        message=msg,
        linenumber=lineno,
        columnnumber=colno,
    )
