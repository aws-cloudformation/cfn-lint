"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from typing import Any

import regex as re

from cfnlint._typing import RuleMatches
from cfnlint.rules import CloudFormationLintRule, RuleMatch
from cfnlint.template import Template


class SubNeeded(CloudFormationLintRule):
    """Check if a substitution string exists without a substitution function"""

    id = "E1029"
    shortdesc = "Sub is required if a variable is used in a string"
    description = (
        "If a substitution variable exists in a string but isn't wrapped with the"
        " Fn::Sub function the deployment will fail."
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-sub.html"
    tags = ["functions", "sub"]

    exceptions = ["TemplateBody"]

    # CloudFormation doesn't evaluate intrinsic functions in these template
    # sections, so a "${...}" there is plain text and Fn::Sub can't be used
    excluded_sections = ["Description", "Parameters", "Mappings"]

    def __init__(self):
        """Init"""
        super().__init__()
        self.config_definition = {"custom_excludes": {"default": "", "type": "string"}}
        self.configure()
        self.subParameterRegex = re.compile(r"(\$\{[A-Za-z0-9_:\.]+\})")

    def _match_values(self, cfnelem, path):
        """Recursively search for values matching the searchRegex"""
        values = []
        if isinstance(cfnelem, dict):
            for key in cfnelem:
                pathprop = path[:]
                pathprop.append(key)
                values.extend(self._match_values(cfnelem[key], pathprop))
        elif isinstance(cfnelem, list):
            for index, item in enumerate(cfnelem):
                pathprop = path[:]
                pathprop.append(index)
                values.extend(self._match_values(item, pathprop))
        else:
            # Leaf node
            if isinstance(cfnelem, str):  # and re.match(searchRegex, cfnelem):
                for variable in re.findall(self.subParameterRegex, cfnelem):
                    values.append(path + [variable])

        return values

    def match_values(self, cfn):
        """
        Search for values in all parts of the templates that match the searchRegex
        """
        results = []
        results.extend(self._match_values(cfn.template, []))
        # Globals are removed during a transform.  They need to be checked manually
        results.extend(self._match_values(cfn.template.get("Globals", {}), []))
        return results

    # API Gateway resolves these variables itself when it imports an
    # OpenAPI definition, so they need no Fn::Sub inside an API body
    # https://docs.aws.amazon.com/apigateway/latest/developerguide/import-api-aws-variables.html
    _api_gateway_variables = ["AWS::AccountId", "AWS::Partition", "AWS::Region"]

    # Resource type to the property holding its OpenAPI body
    _api_gateway_body_keys = {
        "AWS::ApiGateway::RestApi": "Body",
        "AWS::ApiGatewayV2::Api": "Body",
        "AWS::Serverless::Api": "DefinitionBody",
        "AWS::Serverless::HttpApi": "DefinitionBody",
    }

    # Functions that pass their result into the API body, so a variable
    # inside them is still resolved by API Gateway on import. Any other
    # Fn:: function between the body key and the string (Fn::Transform,
    # Fn::ImportValue) is read by CloudFormation itself first, so the
    # variable still needs Fn::Sub.
    _api_gateway_body_functions = (
        "Fn::If",
        "Fn::Join",
        "Fn::Select",
        "Fn::Split",
        "Fn::ToJsonString",
    )

    def _is_apigateway_body(self, path: list[Any], cfn: Template) -> bool:
        """Check if a path sits inside an API Gateway OpenAPI body"""
        if len(path) < 4 or path[0] != "Resources" or path[2] != "Properties":
            return False
        resources = cfn.template.get("Resources")
        if not isinstance(resources, dict):
            return False
        resource = resources.get(path[1])
        if not isinstance(resource, dict):
            return False
        resource_type = resource.get("Type")
        if not isinstance(resource_type, str):
            return False
        body_key = self._api_gateway_body_keys.get(resource_type)
        if not body_key:
            return False
        # Walk past Fn::If branches under Properties. The first real
        # key must be the body property itself, not a key nested deeper
        # inside another property.
        index = 3
        while index < len(path) - 1:
            if path[index] == "Fn::If" and isinstance(path[index + 1], int):
                index += 2
                continue
            if path[index] != body_key:
                return False
            return not any(
                isinstance(key, str)
                and key.startswith("Fn::")
                and key not in self._api_gateway_body_functions
                for key in path[index + 1 : -1]
            )
        return False

    def _in_dynamic_reference(self, value: str, path: list[Any], cfn: Template) -> bool:
        """Check if a variable sits inside a {{resolve:...}} dynamic reference

        CloudFormation resolves dynamic references itself before API Gateway
        imports the body, so a variable inside one is never resolved by
        API Gateway and still needs Fn::Sub.
        """
        node: Any = cfn.template
        try:
            for key in path[:-1]:
                node = node[key]
        except (KeyError, IndexError, TypeError):
            return False
        if not isinstance(node, str):
            return False
        return bool(
            re.search(
                r"\{\{resolve:[^}]*" + re.escape(value) + r"[^}]*\}\}",
                node,
            )
        )

    def _api_exceptions(self, value: str, path: list[Any], cfn: Template) -> bool:
        """Variables API Gateway resolves without Fn::Sub"""
        exempt = False
        if re.match(r"^\$\{stageVariables\..*\}$", value):
            # stageVariables is only an API Gateway variable inside an
            # API body. Elsewhere it can be a real GetAtt target (a
            # resource literally named stageVariables) or a Step
            # Functions DefinitionString variable, so it still needs
            # Fn::Sub there.
            exempt = self._is_apigateway_body(path, cfn)
        elif value[2:-1].strip() in self._api_gateway_variables:
            exempt = self._is_apigateway_body(path, cfn)
        if exempt:
            # A variable inside a {{resolve:...}} dynamic reference is
            # resolved by CloudFormation itself, not by API Gateway,
            # so the exemption does not apply to it.
            return not self._in_dynamic_reference(value, path, cfn)
        return False

    def _variable_custom_excluded(self, value):
        """User-defined exceptions for variables, anywhere in the file"""
        custom_excludes = self.config["custom_excludes"]
        if custom_excludes:
            custom_search = re.compile(custom_excludes)
            return re.match(custom_search, value)
        return False

    def _validate_step_functions(self, var, parameter_string_path, cfn) -> bool:
        # Step Function State Machine has a Definition Substitution
        # that allows usage of special variables outside of a !Sub
        # https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-properties-stepfunctions-statemachine-definitionsubstitutions.html

        for key in ["DefinitionString", "Definition"]:
            if key in parameter_string_path:
                index = parameter_string_path.index(key)
                node: Any = cfn.template
                for segment in parameter_string_path[:index]:
                    if isinstance(node, dict) and segment in node:
                        node = node[segment]
                    elif (
                        isinstance(node, list)
                        and isinstance(segment, int)
                        and not isinstance(segment, bool)
                        and 0 <= segment < len(node)
                    ):
                        node = node[segment]
                    else:
                        node = None
                        break

                if isinstance(node, dict):
                    substitutions = node.get("DefinitionSubstitutions")
                    if isinstance(substitutions, dict) and var[2:-1] in substitutions:
                        return True

        return False

    def _parent_key(self, path: list[Any]) -> Any:
        """
        Return the key holding the string, looking through Fn::If branches
        so a value picked by a condition is treated like the value itself
        """
        index = len(path) - 2
        while index >= 2 and path[index - 1] == "Fn::If" and path[index] in (1, 2):
            index -= 2
        return path[index]

    def _is_macro_parameter(self, path: list[Any], cfn: Template) -> bool:
        """
        Fn::Transform passes its parameters to the macro without evaluating
        them, except for AWS::Include, whose Location can use Fn::Sub
        """
        if "Fn::Transform" not in path:
            return False
        index = path.index("Fn::Transform") + 1
        # Fn::Transform can also hold a list of transforms
        if index < len(path) and isinstance(path[index], int):
            index += 1
        transform: Any = cfn.template
        try:
            for key in path[:index]:
                transform = transform[key]
        except (KeyError, IndexError, TypeError):
            return True
        return not (
            isinstance(transform, dict) and transform.get("Name") == "AWS::Include"
        )

    def match(self, cfn: Template) -> RuleMatches:
        matches = []

        refs = cfn.get_valid_refs()
        getatts = cfn.get_valid_getatts()

        # Get a list of paths to every leaf node
        # string containing at least one ${parameter}
        parameter_string_paths = self.match_values(cfn)
        # We want to search all of the paths to check if each
        # one contains an 'Fn::Sub'
        for parameter_string_path in parameter_string_paths:
            # Get variable
            var = parameter_string_path[-1]

            if parameter_string_path[0] in self.excluded_sections:
                continue

            if self._is_macro_parameter(parameter_string_path, cfn):
                continue

            if self._validate_step_functions(var, parameter_string_path, cfn):
                continue

            # Exclude variables that match custom exclude filters, if configured
            # (for third-party tools that pre-process templates
            # before uploading them to AWS)
            if self._variable_custom_excluded(var):
                continue

            # Exclude variables API Gateway resolves itself when it
            # imports an OpenAPI definition
            if self._api_exceptions(var, parameter_string_path, cfn):
                continue

            # Exclude literals (https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference-sub.html)
            if var.startswith("${!"):
                continue

            var_stripped = var[2:-1].strip()
            # If we didn't find an 'Fn::Sub' it means a string
            # containing a ${parameter} may not be evaluated correctly
            if (
                "Fn::Sub" not in parameter_string_path
                and self._parent_key(parameter_string_path) not in self.exceptions
            ):
                try:
                    if (
                        var_stripped in refs
                        or getatts.match(cfn.regions[0], var_stripped)
                    ) or "DefinitionString" in parameter_string_path:
                        # Remove the last item (the variable) to prevent
                        # multiple errors on 1 line errors
                        path = parameter_string_path[:-1]
                        message = (
                            f'Found an embedded parameter "{var}" outside of an'
                            f' "Fn::Sub" at {"/".join(map(str, path))}'
                        )
                        matches.append(RuleMatch(path, message))
                except (ValueError, TypeError):
                    if "DefinitionString" in parameter_string_path:
                        path = parameter_string_path[:-1]
                        message = (
                            f'Found an embedded parameter "{var}" outside of an'
                            f' "Fn::Sub" at {"/".join(map(str, path))}'
                        )
                        matches.append(RuleMatch(path, message))

        return matches
