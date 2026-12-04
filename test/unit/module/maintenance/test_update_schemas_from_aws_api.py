"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import importlib.util
from pathlib import Path
from test.testlib.testcase import BaseTestCase
from unittest.mock import patch

_ENGINE_VERSIONS = [
    {"Engine": "mysql", "EngineVersion": "8.0.42", "Status": "available"},
    {"Engine": "mysql", "EngineVersion": "5.7.44", "Status": "deprecated"},
    {
        "Engine": "sqlserver-dev-ee",
        "EngineVersion": "15.00.4455.2.v1",
        "Status": "requires-custom-engine-version",
    },
    {"Engine": "postgres", "EngineVersion": "17.5"},
]


def _load_update_schemas_from_aws_api():
    path = Path(__file__).parents[4] / "scripts" / "update_schemas_from_aws_api.py"
    spec = importlib.util.spec_from_file_location("update_schemas_from_aws_api", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _EngineVersionsPaginator:
    def __init__(self, client):
        self._client = client

    def paginate(self, IncludeAll):
        return iter([{"DBEngineVersions": self._client.engine_versions}])


class _OrderablePaginator:
    def __init__(self, client):
        self._client = client

    def paginate(self, Engine, EngineVersion):
        self._client.orderable_calls.append((Engine, EngineVersion))
        return iter([{"OrderableDBInstanceOptions": []}])


class _StubRdsClient:
    """Stands in for the boto3 RDS client, recording the calls the script makes."""

    def __init__(self, engine_versions):
        self.engine_versions = engine_versions
        self.orderable_calls = []

    def get_paginator(self, operation_name):
        if operation_name == "describe_db_engine_versions":
            return _EngineVersionsPaginator(self)
        if operation_name == "describe_orderable_db_instance_options":
            return _OrderablePaginator(self)
        raise AssertionError(f"unexpected operation {operation_name!r}")


def _run_rds_api(module, engine_versions):
    client = _StubRdsClient(engine_versions)
    with (
        patch.object(module, "rds_client", client),
        patch.object(module, "write_db_cluster"),
        patch.object(module, "write_db_cluster_deprecated"),
        patch.object(module, "write_db_instance") as write_db_instance,
        patch.object(module, "write_db_instance_deprecated") as write_deprecated,
        patch.object(module, "write_db_instance_version_dbinstanceclass"),
    ):
        module.rds_api()

    return (
        client,
        write_db_instance.call_args.args[0],
        write_deprecated.call_args.args[0],
    )


class TestRdsEngineVersionStatus(BaseTestCase):
    """DescribeDBEngineVersions returns three statuses, not two."""

    def test_requires_custom_engine_version_is_not_collected(self):
        """Only available versions reach DescribeOrderableDBInstanceOptions."""
        module = _load_update_schemas_from_aws_api()

        client, _, _ = _run_rds_api(module, _ENGINE_VERSIONS)

        self.assertEqual(
            client.orderable_calls,
            [("mysql", "8.0.42"), ("postgres", "17.5")],
        )

    def test_available_and_deprecated_versions_are_unchanged(self):
        """Every status still reaches the enums, and only deprecated is deprecated."""
        module = _load_update_schemas_from_aws_api()

        _, results, deprecated_results = _run_rds_api(module, _ENGINE_VERSIONS)

        self.assertEqual(
            results,
            {
                "mysql": {"8.0.42": {}, "5.7.44": {}},
                "sqlserver-dev-ee": {"15.00.4455.2.v1": {}},
                "postgres": {"17.5": {}},
            },
        )
        self.assertEqual(deprecated_results, {"mysql": {"5.7.44": {}}})


class _StubShape:
    def __init__(self, enum):
        self.enum = enum


class _StubServiceModel:
    def __init__(self, enums):
        self._enums = enums

    def shape_for(self, name):
        return _StubShape(self._enums[name])


class _StubMeta:
    def __init__(self, service_model):
        self.service_model = service_model


class _StubSageMakerClient:
    """Stands in for the boto3 SageMaker client, serving shape enums."""

    def __init__(self, enums):
        self.meta = _StubMeta(_StubServiceModel(enums))


class TestSageMakerInstanceTypes(BaseTestCase):
    """The Price List omits instance types the SageMaker API accepts."""

    def test_every_mapped_shape_resolves(self):
        """A renamed shape must fail here, not silently shrink an enum."""
        module = _load_update_schemas_from_aws_api()

        service_model = module.sagemaker_client.meta.service_model
        for resource, shape in module._SAGEMAKER_INSTANCE_TYPE_SHAPES.items():
            instance_types = service_model.shape_for(shape).enum
            self.assertIn("ml.m5.large", instance_types, resource)

    def test_api_types_are_added_to_every_region(self):
        """Pricing values are kept and the API enum is added to each region."""
        module = _load_update_schemas_from_aws_api()
        enums = {
            shape: [f"ml.api.{shape}"]
            for shape in module._SAGEMAKER_INSTANCE_TYPE_SHAPES.values()
        }
        schema = {
            "description": "Automatically updated using update_specs_from_pricing",
            "us-east-1": {"enum": ["ml.priced.one"]},
            "eu-west-1": {"enum": ["ml.priced.two"]},
        }

        with (
            patch.object(module, "sagemaker_client", _StubSageMakerClient(enums)),
            patch.object(module, "read_output", return_value=schema),
            patch.object(module, "write_output") as write_output,
        ):
            module.sagemaker_api()

        outputs = {call.args[0]: call.args[2] for call in write_output.call_args_list}
        self.assertEqual(
            sorted(outputs), sorted(module._SAGEMAKER_INSTANCE_TYPE_SHAPES)
        )
        for resource, shape in module._SAGEMAKER_INSTANCE_TYPE_SHAPES.items():
            self.assertEqual(
                outputs[resource],
                {
                    "us-east-1": {"enum": sorted(["ml.priced.one", f"ml.api.{shape}"])},
                    "eu-west-1": {"enum": sorted(["ml.priced.two", f"ml.api.{shape}"])},
                },
                resource,
            )
            # write_output owns the description, so the pricing one must not persist
            self.assertNotIn("description", outputs[resource], resource)

    def test_retired_generations_are_dropped(self):
        """Retired P2 and P3 values never reach the enums (#5080)."""
        module = _load_update_schemas_from_aws_api()
        enums = {
            shape: ["ml.m5.large", "ml.p2.xlarge", "ml.p3.2xlarge"]
            for shape in module._SAGEMAKER_INSTANCE_TYPE_SHAPES.values()
        }
        schema = {
            "description": "Automatically updated using update_specs_from_pricing",
            "us-east-1": {"enum": ["ml.p2.8xlarge", "ml.priced.one"]},
        }

        with (
            patch.object(module, "sagemaker_client", _StubSageMakerClient(enums)),
            patch.object(module, "read_output", return_value=schema),
            patch.object(module, "write_output") as write_output,
        ):
            module.sagemaker_api()

        outputs = {call.args[0]: call.args[2] for call in write_output.call_args_list}
        for resource in module._SAGEMAKER_INSTANCE_TYPE_SHAPES:
            self.assertEqual(
                outputs[resource],
                {"us-east-1": {"enum": ["ml.m5.large", "ml.priced.one"]}},
                resource,
            )

    def test_main_collects_sagemaker(self):
        """sagemaker_api is wired into main."""
        module = _load_update_schemas_from_aws_api()

        with (
            patch.object(module, "configure_logging"),
            patch.object(module, "rds_api"),
            patch.object(module, "elasticache_api"),
            patch.object(module, "sagemaker_api") as sagemaker_api,
        ):
            module.main()

        sagemaker_api.assert_called_once_with()
