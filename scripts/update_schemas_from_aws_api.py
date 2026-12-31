#!/usr/bin/env python
"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0

Updates our dynamic patches from the pricing API
This script requires Boto3 and Credentials to call the Pricing API
"""

import json
import logging

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from cfnlint.helpers import REGIONS

LOGGER = logging.getLogger("cfnlint")

session = boto3.session.Session()
config = Config(retries={"max_attempts": 10})
# Regions the account has not opted in to can hang, so fail fast
regional_config = Config(connect_timeout=10, retries={"max_attempts": 3})
rds_client = session.client("rds", region_name="us-east-1", config=config)
elasticache_client = session.client(
    "elasticache", region_name="us-east-1", config=config
)
sagemaker_client = session.client("sagemaker", region_name="us-east-1", config=config)

_EC2_INSTANCE_TYPE = ("aws_ec2_instance", "instancetype_enum")
_GAMELIFT_INSTANCE_TYPE = ("aws_gamelift_fleet", "ec2instancetype_enum")

_ENGINE_SUPPORTED = [
    "aurora-mysql",
    "aurora-postgresql",
    "custom-oracle-ee",
    "custom-oracle-ee-cdb",
    "custom-sqlserver-ee",
    "custom-sqlserver-se",
    "custom-sqlserver-web",
    "db2-ae",
    "db2-se",
    "mariadb",
    "mysql",
    "neptune",
    "oracle-ee",
    "oracle-ee-cdb",
    "oracle-se2",
    "oracle-se2-cdb",
    "postgres",
    "sqlserver-dev-ee",
    "sqlserver-dev-se",
    "sqlserver-ee",
    "sqlserver-se",
    "sqlserver-ex",
    "sqlserver-web",
]


def configure_logging():
    """Setup Logging"""
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    LOGGER.setLevel(logging.INFO)
    log_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    ch.setFormatter(log_formatter)

    # make sure all other log handlers are removed before adding it back
    for handler in LOGGER.handlers:
        LOGGER.removeHandler(handler)
    LOGGER.addHandler(ch)


def read_output(resource, filename):
    filename = f"src/cfnlint/data/schemas/extensions/{resource}/{filename}.json"

    with open(filename, encoding="utf-8") as f:
        return json.load(f)


def write_output(resource, filename, obj):
    filename = f"src/cfnlint/data/schemas/extensions/{resource}/{filename}.json"
    obj["description"] = "Automatically updated using aws api"

    with open(filename, "w+", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True, separators=(",", ": "))
        f.write("\n")


def write_db_cluster(results):
    schema = {"allOf": []}

    engines = sorted(
        ["aurora-mysql", "aurora-postgresql", "mysql", "neptune", "postgres"]
    )

    schema["allOf"].append(
        {
            "if": {
                "properties": {
                    "Engine": {
                        "type": "string",
                    }
                },
                "required": ["Engine"],
            },
            "then": {
                "properties": {
                    "Engine": {
                        "enum": sorted(engines),
                    }
                }
            },
        }
    )

    for engine in engines:
        if not results.get(engine):
            continue

        engine_versions = sorted(results.get(engine).keys())
        if engine in ("aurora-mysql", "mysql"):
            for engine_version in engine_versions.copy():
                sub_engine_version = ".".join(engine_version.split(".")[0:2])
                if sub_engine_version not in engine_versions:
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)
        if engine == "aurora-postgresql":
            for engine_version in engine_versions.copy():
                sub_engine_version = engine_version.split(".")[0]
                if sub_engine_version not in engine_versions:
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)

        schema["allOf"].append(
            {
                "if": {
                    "properties": {
                        "Engine": {
                            "const": engine,
                        },
                        "EngineVersion": {"type": ["string", "number"]},
                    },
                    "required": ["Engine", "EngineVersion"],
                },
                "then": {"properties": {"EngineVersion": {"enum": engine_versions}}},
            }
        )

    write_output("aws_rds_dbcluster", "engine_version", schema)


def _has_available_version(available_versions, prefix):
    """Check if any available version falls under a shortened prefix.

    A major-only or major.minor value is usable as long as RDS still has
    an available release under it, since RDS resolves it to a recent
    release. Only a prefix with no available version under it is
    deprecated.
    """
    return any(
        version == prefix or version.startswith(f"{prefix}.")
        for version in available_versions
    )


def write_db_cluster_deprecated(deprecated_results, available_results):
    schema = {"allOf": []}

    engines = sorted(
        ["aurora-mysql", "aurora-postgresql", "mysql", "neptune", "postgres"]
    )

    for engine in engines:
        if not deprecated_results.get(engine):
            continue

        available_versions = available_results.get(engine, {})
        engine_versions = sorted(deprecated_results.get(engine).keys())
        if engine == "aurora-mysql":
            for engine_version in engine_versions.copy():
                sub_engine_version = ".".join(engine_version.split(".")[0:2])
                if sub_engine_version not in engine_versions and not (
                    _has_available_version(available_versions, sub_engine_version)
                ):
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)
        if engine == "aurora-postgresql":
            for engine_version in engine_versions.copy():
                sub_engine_version = engine_version.split(".")[0]
                if sub_engine_version not in engine_versions and not (
                    _has_available_version(available_versions, sub_engine_version)
                ):
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)

        if engine_versions:  # Only add if there are deprecated versions
            schema["allOf"].append(
                {
                    "if": {
                        "properties": {
                            "Engine": {
                                "const": engine,
                            },
                            "EngineVersion": {
                                "type": ["string", "number"],
                                "enum": engine_versions,
                            },
                        },
                        "required": ["Engine", "EngineVersion"],
                    },
                    "then": False,  # This will trigger the warning rule
                }
            )

    write_output("aws_rds_dbcluster", "engine_version_deprecated", schema)


def write_db_instance(results):
    schema = {"allOf": []}

    schema["allOf"].append(
        {
            "if": {
                "properties": {
                    "Engine": {
                        "type": "string",
                    }
                },
                "required": ["Engine"],
            },
            "then": {
                "properties": {
                    "Engine": {
                        "enum": sorted(_ENGINE_SUPPORTED),
                    }
                }
            },
        }
    )

    for engine, engine_details in sorted(results.items()):
        if not results.get(engine):
            continue

        engine_versions = sorted(list(engine_details.keys()))
        if engine == "postgres":
            for engine_version in engine_versions.copy():
                major_engine_version = ".".join(engine_version.split(".")[0:1])
                if major_engine_version not in engine_versions:
                    engine_versions.append(major_engine_version)
            engine_versions = sorted(engine_versions)
        if engine in ("aurora-mysql", "mariadb", "mysql") or engine.startswith(
            "sqlserver-"
        ):
            for engine_version in engine_versions.copy():
                sub_engine_version = ".".join(engine_version.split(".")[0:2])
                if sub_engine_version not in engine_versions:
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)
        schema["allOf"].append(
            {
                "if": {
                    "properties": {
                        "Engine": {
                            "const": engine,
                        },
                        "EngineVersion": {
                            "type": ["string", "number"],
                        },
                    },
                    "required": ["Engine", "EngineVersion"],
                },
                "then": {
                    "properties": {"EngineVersion": {"enum": sorted(engine_versions)}}
                },
            }
        )

    write_output("aws_rds_dbinstance", "engine_version", schema)


def write_db_instance_deprecated(deprecated_results, available_results):
    schema = {"allOf": []}

    engines = sorted(["aurora-mysql", "aurora-postgresql", "mysql", "postgres"])

    for engine in engines:
        if not deprecated_results.get(engine):
            continue

        available_versions = available_results.get(engine, {})
        engine_versions = sorted(list(deprecated_results.get(engine).keys()))
        if engine == "postgres":
            for engine_version in engine_versions.copy():
                major_engine_version = ".".join(engine_version.split(".")[0:1])
                if major_engine_version not in engine_versions and not (
                    _has_available_version(available_versions, major_engine_version)
                ):
                    engine_versions.append(major_engine_version)
            engine_versions = sorted(engine_versions)
        if engine == "aurora-mysql":
            for engine_version in engine_versions.copy():
                sub_engine_version = ".".join(engine_version.split(".")[0:2])
                if sub_engine_version not in engine_versions and not (
                    _has_available_version(available_versions, sub_engine_version)
                ):
                    engine_versions.append(sub_engine_version)
            engine_versions = sorted(engine_versions)

        if engine_versions:  # Only add if there are deprecated versions
            schema["allOf"].append(
                {
                    "if": {
                        "properties": {
                            "Engine": {
                                "const": engine,
                            },
                            "EngineVersion": {
                                "type": ["string", "number"],
                                "enum": engine_versions,
                            },
                        },
                        "required": ["Engine", "EngineVersion"],
                    },
                    "then": False,  # This will trigger the warning rule
                }
            )

    write_output("aws_rds_dbinstance", "engine_version_deprecated", schema)


def write_db_instance_version_dbinstanceclass(results):
    schema = {"allOf": []}

    def _create_schema(engine, engine_version, db_instance_classes):
        v_parts = engine_version.split(".")
        engine_pattern = (
            rf"^({v_parts[0]}\.{v_parts[1]}\..+|{v_parts[0]}\.{v_parts[1]})$"
        )
        return {
            "if": {
                "properties": {
                    "Engine": {
                        "type": "string",
                        "const": engine,
                    },
                    "EngineVersion": {
                        "type": ["string", "number"],
                        "pattern": engine_pattern,
                    },
                    "DBInstanceClass": {
                        "type": "string",
                    },
                },
                "required": ["Engine", "EngineVersion", "DBInstanceClass"],
            },
            "then": {
                "properties": {
                    "DBInstanceClass": {
                        "enum": sorted(db_instance_classes),
                    }
                }
            },
        }

    for engine, engine_details in sorted(results.items()):
        for engine_version, engine_version_details in sorted(engine_details.items()):
            db_instance_classes = engine_version_details.get("DBInstanceClass")
            if not db_instance_classes:
                continue
            if not results.get(engine):
                continue

            db_instance_classes = sorted(db_instance_classes)
            schema["allOf"].append(
                _create_schema(engine, engine_version, db_instance_classes)
            )

    write_output("aws_rds_dbinstance", "db_instance_class", schema)


def write_elasticache_engines(results):
    schema = {"allOf": []}

    engines = [
        "memcached",
        "redis",
        "valkey",
    ]

    schema["allOf"].append(
        {
            "if": {
                "properties": {
                    "Engine": {
                        "type": "string",
                    }
                },
                "required": ["Engine"],
            },
            "then": {
                "properties": {
                    "Engine": {
                        "enum": sorted(engines),
                    }
                }
            },
        }
    )

    for engine in engines:
        if not results.get(engine):
            continue

        engine_versions = sorted(results.get(engine))
        # ElastiCache resolves "6.x" to the latest Redis OSS 6 minor version
        if (
            engine == "redis"
            and "6.x" not in engine_versions
            and any(v.startswith("6.") for v in engine_versions)
        ):
            engine_versions.append("6.x")
        schema["allOf"].append(
            {
                "if": {
                    "properties": {
                        "Engine": {
                            "const": engine,
                        },
                        "EngineVersion": {
                            "type": ["string", "number"],
                        },
                    },
                    "required": ["Engine", "EngineVersion"],
                },
                "then": {
                    "properties": {"EngineVersion": {"enum": sorted(engine_versions)}}
                },
            }
        )

    write_output("aws_elasticache_cachecluster", "engine_version", schema)


def write_docdb_cluster_engine_version(engine_versions):
    # DocumentDB accepts major.minor (8.0) and picks a release under it
    versions = set(engine_versions)
    versions.update(".".join(v.split(".")[0:2]) for v in engine_versions)

    # An empty string deploys with the default version
    schema = {
        "if": {
            "properties": {
                "EngineVersion": {"type": ["string", "number"], "minLength": 1}
            },
            "required": ["EngineVersion"],
        },
        "then": {"properties": {"EngineVersion": {"enum": sorted(versions)}}},
    }

    write_output("aws_docdb_dbcluster", "engine_version", schema)


def rds_api():
    results = {}
    deprecated_results = {}
    available_results = {}
    docdb_versions = set()

    # Get all versions including deprecated ones
    for page in rds_client.get_paginator("describe_db_engine_versions").paginate(
        IncludeAll=True
    ):
        for version in page.get("DBEngineVersions"):
            engine = version.get("Engine")
            if engine == "docdb":
                docdb_versions.add(version.get("EngineVersion"))
                continue
            if engine not in _ENGINE_SUPPORTED:
                continue
            engine_version = version.get("EngineVersion")
            status = version.get("Status", "available")

            if engine not in results:
                results[engine] = {}
            results[engine][engine_version] = {}

            # Track deprecated versions separately
            if status == "deprecated":
                if engine not in deprecated_results:
                    deprecated_results[engine] = {}
                deprecated_results[engine][engine_version] = {}
            elif status == "available":
                # Track available versions for DB instance options
                if engine not in available_results:
                    available_results[engine] = {}
                available_results[engine][engine_version] = {}

    if docdb_versions:
        write_docdb_cluster_engine_version(docdb_versions)
    write_db_cluster(results)
    write_db_cluster_deprecated(deprecated_results, available_results)
    write_db_instance(results)
    write_db_instance_deprecated(deprecated_results, available_results)

    results_db_instance_class = {engine: {} for engine in available_results}
    for engine, versions in available_results.items():
        LOGGER.info(f"Starting RDS DB options collection for engine {engine!r}")
        for engine_version in versions.keys():
            minor_engine_verison = ".".join(engine_version.split(".")[:2])
            if minor_engine_verison in results_db_instance_class[engine]:
                results_db_instance_class[engine][minor_engine_verison][
                    "EngineVersions"
                ].add(engine_version)
            else:
                results_db_instance_class[engine][minor_engine_verison] = {
                    "EngineVersions": set([engine_version]),
                    "DBInstanceClass": set(),
                }

            for page in rds_client.get_paginator(
                "describe_orderable_db_instance_options"
            ).paginate(Engine=engine, EngineVersion=engine_version):
                for options in page.get("OrderableDBInstanceOptions"):
                    db_instance_class = options.get("DBInstanceClass")
                    results_db_instance_class[engine][minor_engine_verison][
                        "DBInstanceClass"
                    ].add(db_instance_class)

    write_db_instance_version_dbinstanceclass(results_db_instance_class)


def get_rds_client(region):
    return session.client("rds", region_name=region, config=regional_config)


def write_neptune_db_instance_class(results):
    schema = {}
    for region, instance_classes in sorted(results.items()):
        if instance_classes:
            schema[region] = {"enum": sorted(instance_classes)}

    write_output("aws_neptune_dbinstance", "dbinstanceclass_enum", schema)


def neptune_api():
    existing = read_output("aws_neptune_dbinstance", "dbinstanceclass_enum")
    results = {}
    for region in REGIONS:
        LOGGER.info(f"Starting Neptune DB options collection for region {region!r}")
        region_client = get_rds_client(region)
        classes = set()
        try:
            for page in region_client.get_paginator(
                "describe_orderable_db_instance_options"
            ).paginate(Engine="neptune"):
                for options in page.get("OrderableDBInstanceOptions", []):
                    db_instance_class = options.get("DBInstanceClass")
                    if db_instance_class:
                        classes.add(db_instance_class)
        except (BotoCoreError, ClientError) as err:
            LOGGER.warning(
                f"Failed to get Neptune DB options for region {region!r}: {err}"
            )
            # keep the existing values for a region that cannot be queried
            if region in existing:
                results[region] = set(existing[region]["enum"])
            continue
        if classes:
            results[region] = classes

    write_neptune_db_instance_class(results)


def get_ec2_instance_types(region):
    """Instance types EC2 offers in a region (#4748, #5072)"""
    client = session.client("ec2", region_name=region, config=config)
    instance_types = set()
    for page in client.get_paginator("describe_instance_type_offerings").paginate(
        LocationType="region"
    ):
        for offering in page.get("InstanceTypeOfferings", []):
            instance_types.add(offering["InstanceType"])
    return instance_types


def _replace_regional_enum(resource_file, get_types, label):
    """Replace a pricing derived regional enum with types read from an API.

    Regions come from the existing file. A region that cannot be queried
    (not opted in, cn-*, us-gov-*, us-iso*) or returns nothing gets the union
    of the types found in the regions queried in this run. A superset may let
    a type through that the region lacks, which is preferred to a false
    positive. If no region could be queried, the existing values stay.
    shortcut: a new region has to be added to the file by hand.
    """
    existing = read_output(*resource_file)
    existing.pop("description", None)

    results = {}
    fallback = []
    superset = set()
    for region, value in sorted(existing.items()):
        # "all" is a pricing placeholder, not a region
        if region == "all":
            results[region] = value
            continue
        try:
            instance_types = get_types(region)
        except (BotoCoreError, ClientError) as e:
            LOGGER.warning(f"Could not query {label} region {region!r}: {e}")
            instance_types = set()
        if instance_types:
            results[region] = {"enum": sorted(instance_types)}
            superset.update(instance_types)
        else:
            fallback.append(region)

    for region in fallback:
        if superset:
            results[region] = {"enum": sorted(superset)}
        else:
            results[region] = existing[region]
    if fallback:
        LOGGER.warning(
            f"Using the superset of {len(superset)} {label} instance types for "
            f"{len(fallback)} regions: {', '.join(fallback)}"
        )

    write_output(*resource_file, results)


def ec2_api():
    """Replace the pricing derived EC2 instance types with the offerings"""
    _replace_regional_enum(_EC2_INSTANCE_TYPE, get_ec2_instance_types, "EC2")


def get_gamelift_instance_types(region):
    """Instance types GameLift supports in a region (#4885)"""
    client = session.client("gamelift", region_name=region, config=config)
    response = client.describe_ec2_instance_limits()
    return {limit["EC2InstanceType"] for limit in response["EC2InstanceLimits"]}


def gamelift_api():
    """Replace the pricing derived GameLift instance types.

    The Price List marks some GameLift offers (c8i, m9g) as Local Zone rows
    and update_specs_from_pricing drops them.
    """
    _replace_regional_enum(
        _GAMELIFT_INSTANCE_TYPE, get_gamelift_instance_types, "GameLift"
    )


def elasticache_api():
    results = {}
    for page in elasticache_client.get_paginator(
        "describe_cache_engine_versions"
    ).paginate():
        for version in page.get("CacheEngineVersions"):
            engine = version.get("Engine")
            engine_version = version.get("EngineVersion")
            if engine not in results:
                results[engine] = []
            results[engine].append(engine_version)

    write_elasticache_engines(results)


_SAGEMAKER_INSTANCE_TYPE_SHAPES = {
    "aws_sagemaker_cluster": "ClusterInstanceType",
    "aws_sagemaker_hosting": "ProductionVariantInstanceType",
    "aws_sagemaker_processing": "ProcessingInstanceType",
    "aws_sagemaker_transform": "TransformInstanceType",
}

# SageMaker retired the P2 and P3 generations, but the service model still
# enumerates them, so unioning the shape enum admits values the service
# refuses (#5080). Families do not un-retire, so exclude by prefix rather
# than listing sizes. This is the smaller fix from #5080: it does not cover
# sizes a property does not offer (for example ml.c8i.large for processing),
# which needs the EC2 offerings and service quotas passes described there.
_RETIRED_SAGEMAKER_INSTANCE_PREFIXES = ("ml.p2.", "ml.p3.")


def sagemaker_api():
    """Add types the API accepts to the pricing derived enums (#4884).

    Runs after update_specs_from_pricing, which only sees priced products.
    Retired generations are dropped from the union (#5080): the service
    model enumerates every value the API has ever accepted, including ones
    the service now refuses.
    """
    service_model = sagemaker_client.meta.service_model

    for resource, shape in _SAGEMAKER_INSTANCE_TYPE_SHAPES.items():
        instance_types = set(service_model.shape_for(shape).enum)
        schema = read_output(resource, "instancetype_enum")
        write_output(
            resource,
            "instancetype_enum",
            {
                region: {
                    "enum": sorted(
                        value
                        for value in set(values["enum"]) | instance_types
                        if not value.startswith(_RETIRED_SAGEMAKER_INSTANCE_PREFIXES)
                    )
                }
                for region, values in schema.items()
                if region != "description"
            },
        )


def main():
    """main function"""
    configure_logging()
    LOGGER.info("Starting RDS data collection")
    rds_api()
    LOGGER.info("Starting Neptune data collection")
    neptune_api()
    LOGGER.info("Starting Elasticache data collection")
    elasticache_api()
    LOGGER.info("Starting EC2 data collection")
    ec2_api()
    LOGGER.info("Starting GameLift data collection")
    gamelift_api()
    LOGGER.info("Starting SageMaker data collection")
    sagemaker_api()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError) as e:
        LOGGER.error(e)
