"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from copy import deepcopy

import pytest

from cfnlint.helpers import lowercase_engine
from cfnlint.rules.resources.elasticache import (
    CacheClusterEngine,
    ReplicationGroupValkeyTransitEncryption,
)
from cfnlint.rules.resources.rds import (
    DbInstanceAuroraExclusive,
    DbInstanceBackupRetentionPeriod,
    DbInstanceDbInstanceClassEnum,
    DbInstanceDbInstanceClassWithEngine,
    DbInstanceEngineVersion,
    DbInstanceEngineVersionDeprecated,
    DbInstanceKmsKeyStorageEncrypted,
    DbInstanceReplicaMode,
)


@pytest.mark.parametrize(
    "module,instance,expected_count",
    [
        (CacheClusterEngine, {"Engine": "Redis", "EngineVersion": "1.0"}, 1),
        (ReplicationGroupValkeyTransitEncryption, {"Engine": "Valkey"}, 1),
        (
            DbInstanceAuroraExclusive,
            {"Engine": "Aurora-MySQL", "AllocatedStorage": "20"},
            1,
        ),
        (
            DbInstanceBackupRetentionPeriod,
            {"Engine": "Aurora-MySQL", "BackupRetentionPeriod": 40},
            0,
        ),
        (
            DbInstanceDbInstanceClassEnum,
            {
                "Engine": "MySQL",
                "DBInstanceClass": "db.example",
                "LicenseModel": "general-public-license",
            },
            1,
        ),
        (
            DbInstanceDbInstanceClassWithEngine,
            {
                "Engine": "MySQL",
                "EngineVersion": "8.0.40",
                "DBInstanceClass": "db.example",
            },
            1,
        ),
        (DbInstanceEngineVersion, {"Engine": "MySQL", "EngineVersion": "1.0"}, 1),
        (
            DbInstanceEngineVersionDeprecated,
            {"Engine": "MySQL", "EngineVersion": "8.0.36"},
            1,
        ),
        (
            DbInstanceKmsKeyStorageEncrypted,
            {"Engine": "Custom-Oracle-EE", "KmsKeyId": "alias/example"},
            0,
        ),
        (
            DbInstanceReplicaMode,
            {"Engine": "Oracle-EE", "ReplicaMode": "example"},
            1,
        ),
    ],
    ids=lambda value: getattr(value, "__name__", "").rpartition(".")[2] or None,
)
def test_engine_case(module, instance, expected_count, validator):
    rule = getattr(module, module.__name__.rpartition(".")[2])()
    original = deepcopy(instance)
    lowered = {**instance, "Engine": instance["Engine"].lower()}

    errs = list(rule.validate(validator, "", instance, {}))

    assert len(errs) == expected_count, errs
    assert errs == list(rule.validate(validator, "", lowered, {}))
    # The instance is the template, so changing it affects the rules run after
    assert instance == original


@pytest.mark.parametrize(
    "instance,expected",
    [
        ({"Engine": "MySQL", "Port": 1}, {"Engine": "mysql", "Port": 1}),
        ({"Engine": {"Ref": "Engine"}}, {"Engine": {"Ref": "Engine"}}),
        ({}, {}),
        ("MySQL", "MySQL"),
    ],
)
def test_lowercase_engine(instance, expected):
    original = deepcopy(instance)
    assert lowercase_engine(instance) == expected
    assert instance == original
