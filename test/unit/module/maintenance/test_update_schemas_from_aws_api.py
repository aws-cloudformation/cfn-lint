"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import importlib.util
from pathlib import Path
from test.testlib.testcase import BaseTestCase
from unittest.mock import patch

from botocore.exceptions import ClientError, ConnectTimeoutError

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
        patch.object(module, "write_docdb_cluster_engine_version"),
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


class TestDocDbEngineVersion(BaseTestCase):
    """DocumentDB versions come from the same DescribeDBEngineVersions call."""

    def test_rds_api_collects_docdb_versions(self):
        module = _load_update_schemas_from_aws_api()
        engine_versions = _ENGINE_VERSIONS + [
            {"Engine": "docdb", "EngineVersion": "8.0.3", "Status": "available"},
            {"Engine": "docdb", "EngineVersion": "5.0.0", "Status": "available"},
        ]
        client = _StubRdsClient(engine_versions)
        with (
            patch.object(module, "rds_client", client),
            patch.object(module, "write_db_cluster"),
            patch.object(module, "write_db_cluster_deprecated"),
            patch.object(module, "write_db_instance") as write_db_instance,
            patch.object(module, "write_db_instance_deprecated"),
            patch.object(module, "write_db_instance_version_dbinstanceclass"),
            patch.object(module, "write_docdb_cluster_engine_version") as write,
        ):
            module.rds_api()

        write.assert_called_once_with({"8.0.3", "5.0.0"})
        self.assertNotIn("docdb", write_db_instance.call_args.args[0])
        self.assertNotIn(("docdb", "8.0.3"), client.orderable_calls)

    def test_write_docdb_cluster_engine_version_adds_major_minor(self):
        module = _load_update_schemas_from_aws_api()
        with patch.object(module, "write_output") as write_output:
            module.write_docdb_cluster_engine_version({"8.0.3", "8.0.0", "5.0.2"})

        resource, filename, schema = write_output.call_args.args
        self.assertEqual(
            (resource, filename), ("aws_docdb_dbcluster", "engine_version")
        )
        self.assertEqual(
            schema["then"]["properties"]["EngineVersion"]["enum"],
            ["5.0", "5.0.2", "8.0", "8.0.0", "8.0.3"],
        )


class _NeptuneOrderablePaginator:
    def __init__(self, options):
        self._options = options

    def paginate(self, Engine):
        if Engine != "neptune":
            raise AssertionError(f"unexpected engine {Engine!r}")
        if isinstance(self._options, Exception):
            raise self._options
        return iter([{"OrderableDBInstanceOptions": self._options}])


class _StubNeptuneRdsClient:
    def __init__(self, options):
        self._options = options

    def get_paginator(self, operation_name):
        if operation_name == "describe_orderable_db_instance_options":
            return _NeptuneOrderablePaginator(self._options)
        raise AssertionError(f"unexpected operation {operation_name!r}")


class TestNeptuneDbInstanceClass(BaseTestCase):
    """Neptune DBInstanceClass enums come from DescribeOrderableDBInstanceOptions."""

    def test_neptune_api_writes_per_region_instance_classes(self):
        """Each region gets only the DBInstanceClass values returned for that region."""
        module = _load_update_schemas_from_aws_api()
        region_options = {
            "us-east-1": [
                {"DBInstanceClass": "db.r6g.large"},
                {"DBInstanceClass": "db.x2iezn.2xlarge"},
                {"DBInstanceClass": "db.serverless"},
            ],
            "us-west-2": [
                {"DBInstanceClass": "db.r6g.large"},
                {"DBInstanceClass": "db.x2iezn.2xlarge"},
            ],
            "eu-west-1": [
                {"DBInstanceClass": "db.r6g.large"},
            ],
            "ap-southeast-1": [
                {"DBInstanceClass": "db.r6g.large"},
                {"DBInstanceClass": "db.x2iedn.xlarge"},
            ],
            "af-south-1": ClientError(
                {"Error": {"Code": "OptInRequired", "Message": "Opt-in required"}},
                "DescribeOrderableDBInstanceOptions",
            ),
        }

        with (
            patch.object(module, "REGIONS", list(region_options.keys())),
            patch.object(
                module,
                "get_rds_client",
                side_effect=lambda region: _StubNeptuneRdsClient(
                    region_options[region]
                ),
            ),
            patch.object(module, "read_output", return_value={}),
            patch.object(module, "write_output") as write_output,
        ):
            module.neptune_api()

        write_output.assert_called_once_with(
            "aws_neptune_dbinstance",
            "dbinstanceclass_enum",
            {
                "ap-southeast-1": {"enum": ["db.r6g.large", "db.x2iedn.xlarge"]},
                "eu-west-1": {"enum": ["db.r6g.large"]},
                "us-east-1": {
                    "enum": ["db.r6g.large", "db.serverless", "db.x2iezn.2xlarge"]
                },
                "us-west-2": {"enum": ["db.r6g.large", "db.x2iezn.2xlarge"]},
            },
        )

    def test_neptune_api_keeps_existing_data_for_unreachable_region(self):
        """A region that times out keeps its existing values and the run completes."""
        module = _load_update_schemas_from_aws_api()
        region_options = {
            "us-east-1": [{"DBInstanceClass": "db.r6g.large"}],
            "me-south-1": ConnectTimeoutError(
                endpoint_url="https://rds.me-south-1.amazonaws.com/"
            ),
            "af-south-1": ClientError(
                {"Error": {"Code": "InvalidClientTokenId", "Message": "bad token"}},
                "DescribeOrderableDBInstanceOptions",
            ),
        }
        existing = {
            "description": "Automatically updated using aws api",
            "us-east-1": {"enum": ["db.old"]},
            "me-south-1": {"enum": ["db.r5.large", "db.r6g.large"]},
        }

        with (
            patch.object(module, "REGIONS", list(region_options.keys())),
            patch.object(
                module,
                "get_rds_client",
                side_effect=lambda region: _StubNeptuneRdsClient(
                    region_options[region]
                ),
            ),
            patch.object(module, "read_output", return_value=existing),
            patch.object(module, "write_output") as write_output,
        ):
            module.neptune_api()

        write_output.assert_called_once_with(
            "aws_neptune_dbinstance",
            "dbinstanceclass_enum",
            {
                "me-south-1": {"enum": ["db.r5.large", "db.r6g.large"]},
                "us-east-1": {"enum": ["db.r6g.large"]},
            },
        )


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
            patch.object(module, "neptune_api"),
            patch.object(module, "elasticache_api"),
            patch.object(module, "ec2_api"),
            patch.object(module, "gamelift_api"),
            patch.object(module, "sagemaker_api") as sagemaker_api,
        ):
            module.main()

        sagemaker_api.assert_called_once_with()


class TestDbInstanceEngineVersionPrefixes(BaseTestCase):
    """RDS resolves a SQL Server major version to a recent release.

    write_db_instance must derive the major-only value (such as 16.00)
    for every sqlserver-* engine from its full versions, so E3691 does
    not flag it (issue 5174). RDS Custom engines keep full versions only.
    """

    def test_write_db_instance_sqlserver_major_versions(self):
        module = _load_update_schemas_from_aws_api()

        with patch.object(module, "write_output") as write_output:
            module.write_db_instance(
                {
                    "sqlserver-ex": {"16.00.4305.5.v1": {}, "15.00.4500.2.v1": {}},
                    "sqlserver-web": {"16.00.4305.5.v1": {}},
                    "custom-sqlserver-ee": {"16.00.4305.5.v1": {}},
                }
            )

        schema = write_output.call_args.args[2]
        enums = {}
        for entry in schema["allOf"]:
            engine = entry["if"]["properties"]["Engine"].get("const")
            if engine:
                enums[engine] = entry["then"]["properties"]["EngineVersion"]["enum"]

        self.assertEqual(
            enums["sqlserver-ex"],
            ["15.00", "15.00.4500.2.v1", "16.00", "16.00.4305.5.v1"],
        )
        self.assertEqual(enums["sqlserver-web"], ["16.00", "16.00.4305.5.v1"])
        self.assertEqual(enums["custom-sqlserver-ee"], ["16.00.4305.5.v1"])


def _deprecated_enums(write_output, engine):
    """Return the deprecated EngineVersion enums written for one engine."""
    enums = []
    for call in write_output.call_args_list:
        schema = call.args[2]
        for entry in schema["allOf"]:
            properties = entry["if"]["properties"]
            if properties.get("Engine", {}).get("const") != engine:
                continue
            enums.append(properties["EngineVersion"]["enum"])
    return enums


class TestDeprecatedEngineVersionPrefixes(BaseTestCase):
    """A shortened prefix is deprecated only when nothing available remains.

    RDS resolves a major-only or major.minor EngineVersion to a recent
    release, so the deprecated writers must not add the shortened prefix
    while an available release still falls under it (issue 4840).
    """

    def test_has_available_version(self):
        module = _load_update_schemas_from_aws_api()

        cases = [
            # An available release under the prefix keeps it usable.
            ({"16.11": {}}, "16", True),
            # Exact match counts as available.
            ({"16": {}}, "16", True),
            # The dot boundary matters: 160 is not under prefix 16.
            ({"160.1": {}}, "16", False),
            # No available version at all.
            ({}, "16", False),
            # A different major is unrelated.
            ({"15.4": {}}, "16", False),
        ]
        for available_versions, prefix, expected in cases:
            with self.subTest(available=available_versions, prefix=prefix):
                self.assertEqual(
                    module._has_available_version(available_versions, prefix),
                    expected,
                )

    def test_write_db_instance_deprecated_prefixes(self):
        module = _load_update_schemas_from_aws_api()

        # postgres 16.1 is deprecated but 16.11 is still available, so the
        # shortened prefix 16 must not be marked deprecated. postgres 15
        # has no available release left, so prefix 15 stays deprecated.
        with patch.object(module, "write_output") as write_output:
            module.write_db_instance_deprecated(
                {"postgres": {"16.1": {}, "15.4": {}}},
                {"postgres": {"16.11": {}}},
            )

        (enum,) = _deprecated_enums(write_output, "postgres")
        self.assertNotIn("16", enum)
        self.assertIn("15", enum)
        self.assertIn("16.1", enum)
        self.assertIn("15.4", enum)

    def test_write_db_instance_deprecated_aurora_mysql_prefix(self):
        module = _load_update_schemas_from_aws_api()

        with patch.object(module, "write_output") as write_output:
            module.write_db_instance_deprecated(
                {"aurora-mysql": {"8.0.36": {}}},
                {"aurora-mysql": {"8.0.39": {}}},
            )

        (enum,) = _deprecated_enums(write_output, "aurora-mysql")
        self.assertNotIn("8.0", enum)
        self.assertIn("8.0.36", enum)

        with patch.object(module, "write_output") as write_output:
            module.write_db_instance_deprecated(
                {"aurora-mysql": {"8.0.36": {}}},
                {"aurora-mysql": {}},
            )

        (enum,) = _deprecated_enums(write_output, "aurora-mysql")
        self.assertIn("8.0", enum)
        self.assertIn("8.0.36", enum)

    def test_write_db_cluster_deprecated_prefixes(self):
        module = _load_update_schemas_from_aws_api()

        # aurora-postgresql 16.1 is deprecated but 16.2 is still
        # available, so the major-only prefix 16 must not be marked
        # deprecated.
        with patch.object(module, "write_output") as write_output:
            module.write_db_cluster_deprecated(
                {"aurora-postgresql": {"16.1": {}}},
                {"aurora-postgresql": {"16.2": {}}},
            )

        (enum,) = _deprecated_enums(write_output, "aurora-postgresql")
        self.assertNotIn("16", enum)
        self.assertIn("16.1", enum)

        with patch.object(module, "write_output") as write_output:
            module.write_db_cluster_deprecated(
                {"aurora-postgresql": {"16.1": {}}},
                {"aurora-postgresql": {}},
            )

        (enum,) = _deprecated_enums(write_output, "aurora-postgresql")
        self.assertIn("16", enum)
        self.assertIn("16.1", enum)
