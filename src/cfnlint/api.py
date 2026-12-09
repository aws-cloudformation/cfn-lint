"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from __future__ import annotations

from pathlib import Path
from typing import List

from cfnlint.baseline import apply_baseline
from cfnlint.config import ConfigMixIn, ManualArgs
from cfnlint.decode.decode import decode_str
from cfnlint.helpers import REGION_PRIMARY, REGIONS
from cfnlint.rules import Match, Rules, RulesCollection
from cfnlint.runner import Runner, run_template_by_data

Matches = List[Match]


def lint(
    s: str,
    rules: Rules | RulesCollection | None = None,
    regions: list[str] | None = None,
    config: ManualArgs | None = None,
) -> list[Match]:
    """Validate a string template using the specified rules and regions.

    Parameters
    ----------
    s : str
        the template string
    rules : Rules | RulesCollection
        The rules to run against s. When omitted the full built-in rule set is
        loaded for this call; pass a prebuilt collection to reuse it across calls.
    regions : list[str]
        The regions to test against s

    Returns
    -------
    list
        a list of errors if any were found, else an empty list
    """
    template, errors = decode_str(s)
    if errors:
        return errors

    if template is None:
        return []

    if not regions:
        regions = [REGION_PRIMARY]

    if not config:
        config_mixin = ConfigMixIn(
            regions=regions,
        )
    else:
        config_mixin = ConfigMixIn(**config)

    if isinstance(rules, (Rules, RulesCollection)):
        return list(
            apply_baseline(
                run_template_by_data(
                    template,
                    config_mixin,
                    rules,  # type: ignore
                ),
                config_mixin.baseline_file,
                config_mixin.generate_baseline,
            )
        )

    runner = Runner(config_mixin)
    return list(runner.validate_template(template))


def lint_all(s: str) -> list[Match]:
    """Validate a string template against all regions and rules.

    Parameters
    ----------
    s : str
        the template string

    Returns
    -------
    list
        a list of errors if any were found, else an empty list
    """
    return lint(
        s=s,
        config=ManualArgs(
            include_checks=["I"], include_experimental=True, regions=REGIONS
        ),
    )


def lint_file(
    template: Path,
    config: ManualArgs | None = None,
) -> list[Match]:
    """Validate a template file using the configuration provided.

    Parameters
    ----------
    filename : str
        Path to the CloudFormation template file
    config : ManualArgs
        Configuration options for the linter

    Returns
    -------
    list
        a list of errors if any were found, else an empty list
    """

    if not template.exists():
        from cfnlint.rules.errors import ParseError

        return [
            Match.create(
                filename=str(template),
                rule=ParseError(),
                message=f"Template file not found: {str(template)}",
            )
        ]

    if not config:
        config_mixin = ConfigMixIn(["--template", str(template)])
    else:
        config_mixin = ConfigMixIn(["--template", str(template)], **config)

    runner = Runner(config_mixin)
    return list(runner.run())


def lint_by_config(config: ManualArgs) -> list[Match]:
    """Validate a template using a Config

    Parameters
    ----------
    config : ManualArgs
        Configuration options for the linter

    Returns
    -------
    list
        a list of errors if any were found, else an empty list
    """

    config_mixin = ConfigMixIn(**config)

    # Use the centralized validation logic
    try:
        config_mixin.validate()
    except ValueError as e:
        from cfnlint.rules.errors import ConfigError

        return [
            Match.create(
                message=str(e),
                filename="",
                rule=ConfigError(),
            )
        ]

    runner = Runner(config_mixin)
    return list(runner.run())


def graph(s: str) -> str | None:
    """Generate a DOT graph from a template string.

    Parameters
    ----------
    s : str
        the template string

    Returns
    -------
    str or None
        the DOT format string, or None if the graph could not be built
    """
    template, errors = decode_str(s)
    if errors or template is None:
        return None

    from cfnlint.template import Template

    cfn = Template("", template)
    if cfn.graph is None:
        return None

    return cfn.graph.to_dot_string()
