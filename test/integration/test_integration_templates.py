"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from test.integration import BaseCliTestCase

from cfnlint import ConfigMixIn


class TestQuickStartTemplates(BaseCliTestCase):
    """Test QuickStart Templates Parsing"""

    scenarios = [
        {
            "filename": (
                "test/fixtures/templates/integration/yaml-alias-amplification.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/yaml-alias-amplification_yaml.json"
            ),
            "exit_code": 2,
        },
        {
            "filename": "test/fixtures/templates/integration/yaml-alias.yaml",
            "results_filename": (
                "test/fixtures/results/integration/yaml-alias_yaml.json"
            ),
            "exit_code": 12,
        },
        {
            "filename": "test/fixtures/templates/integration/yaml-alias-scalar.yaml",
            "results_filename": (
                "test/fixtures/results/integration/yaml-alias-scalar_yaml.json"
            ),
            "exit_code": 12,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/resources-cloudformation-init.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/resources-cloudformation-init_yaml.json"
            ),
            "exit_code": 8,
        },
        {
            "filename": "test/fixtures/templates/integration/dynamic-references.yaml",
            "results_filename": (
                "test/fixtures/results/integration/dynamic-references_yaml.json"
            ),
            "exit_code": 14,
        },
        {
            "filename": "test/fixtures/templates/integration/ref-no-value.yaml",
            "results_filename": (
                "test/fixtures/results/integration/ref-no-value_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/rules-parameter-assertions.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/rules-parameter-assertions_yaml.json"
            ),
            "exit_code": 12,
        },
        {
            "filename": "test/fixtures/templates/integration/metdata.yaml",
            "results_filename": "test/fixtures/results/integration/metadata_yaml.json",
            "exit_code": 4,
        },
        {
            "filename": "test/fixtures/templates/integration/availability-zones.yaml",
            "results_filename": (
                "test/fixtures/results/integration/availability-zones_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/getatt-types.yaml",
            "results_filename": (
                "test/fixtures/results/integration/getatt-types_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/ref-types.yaml",
            "results_filename": "test/fixtures/results/integration/ref-types_yaml.json",
            "exit_code": 14,
        },
        {
            "filename": "test/fixtures/templates/integration/formats.yaml",
            "results_filename": "test/fixtures/results/integration/formats_yaml.json",
            "exit_code": 10,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/aws-ec2-networkinterface.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/aws-ec2-networkinterface_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/aws-ec2-instance.yaml",
            "results_filename": (
                "test/fixtures/results/integration/aws-ec2-instance_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/aws-ec2-launchtemplate.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/aws-ec2-launchtemplate_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/network-host-bits.yaml",
            "results_filename": (
                "test/fixtures/results/integration/network-host-bits_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/aws-ec2-subnet.yaml",
            "results_filename": (
                "test/fixtures/results/integration/aws-ec2-subnet_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/aws-dynamodb-table.yaml",
            "results_filename": (
                "test/fixtures/results/integration/aws-dynamodb-table_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/aws-lambda-function.yaml",
            "results_filename": (
                "test/fixtures/results/integration/aws-lambda-function_yaml.json"
            ),
            "exit_code": 8,
        },
        {
            "filename": "test/fixtures/templates/integration/cfn-gather.yaml",
            "results_filename": (
                "test/fixtures/results/integration/cfn-gather_yaml.json"
            ),
            "exit_code": 14,
        },
        {
            "filename": ("test/fixtures/templates/integration/get-stack-output.yaml"),
            "results_filename": (
                "test/fixtures/results/integration/get-stack-output_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/module-sub-resources.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/module-sub-resources_yaml.json"
            ),
            "exit_code": 0,
        },
        {
            "filename": "test/fixtures/templates/integration/creationpolicy.yaml",
            "results_filename": (
                "test/fixtures/results/integration/creationpolicy_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": "test/fixtures/templates/integration/updatepolicy.yaml",
            "results_filename": (
                "test/fixtures/results/integration/updatepolicy_yaml.json"
            ),
            "exit_code": 10,
        },
        {
            "filename": (
                "test/fixtures/templates/integration/findinmap-unreachable.yaml"
            ),
            "results_filename": (
                "test/fixtures/results/integration/findinmap-unreachable_yaml.json"
            ),
            "exit_code": 14,
        },
    ]

    def test_templates(self):
        """Test same templates using integration approach"""
        self.run_module_integration_scenarios(
            ConfigMixIn(
                [],
                include_checks=["I"],
                include_experimental=True,
            )
        )
