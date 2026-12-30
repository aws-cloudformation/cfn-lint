"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import importlib.util
import json
from pathlib import Path

import boto3
import pytest
from botocore.stub import Stubber

_SCRIPT = (
    Path(__file__).resolve().parents[3] / "scripts" / "update_schemas_from_aws_api.py"
)
_OUTPUT = Path("src/cfnlint/data/schemas/extensions/aws_ec2_instance")


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location(
        "update_schemas_from_aws_api", _SCRIPT
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _offerings(*instance_types):
    return {
        "InstanceTypeOfferings": [
            {"InstanceType": t, "LocationType": "region", "Location": "x"}
            for t in instance_types
        ]
    }


@pytest.fixture
def ec2(script, tmp_path, monkeypatch):
    """Per region stubbed EC2 clients and a data file with existing values"""
    monkeypatch.chdir(tmp_path)
    (tmp_path / _OUTPUT).mkdir(parents=True)

    class Ec2:
        stubbers = {}

        def existing(self, data):
            (tmp_path / _OUTPUT / "instancetype_enum.json").write_text(json.dumps(data))

        def region(self, region, *responses, error=None):
            client = boto3.client(
                "ec2",
                region_name=region,
                aws_access_key_id="x",
                aws_secret_access_key="x",
            )
            stubber = Stubber(client)
            for response in responses:
                stubber.add_response("describe_instance_type_offerings", response)
            if error:
                stubber.add_client_error(
                    "describe_instance_type_offerings", service_error_code=error
                )
            stubber.activate()
            self.stubbers[region] = (client, stubber)

        def result(self):
            return json.loads(
                (tmp_path / _OUTPUT / "instancetype_enum.json").read_text()
            )

    fake = Ec2()

    class Session:
        def client(self, service, region_name, config=None):
            assert service == "ec2"
            return fake.stubbers[region_name][0]

    monkeypatch.setattr(script, "session", Session())
    return fake


def test_pagination_sorting_and_shape(script, ec2):
    ec2.existing({"description": "old", "us-east-1": {"enum": ["old.large"]}})
    ec2.region(
        "us-east-1",
        {**_offerings("t3.micro", "p5e.48xlarge"), "NextToken": "n"},
        _offerings("t3.micro", "a1.large"),
    )

    script.ec2_api()

    assert ec2.result() == {
        "description": "Automatically updated using aws api",
        "us-east-1": {"enum": ["a1.large", "p5e.48xlarge", "t3.micro"]},
    }
    ec2.stubbers["us-east-1"][1].assert_no_pending_responses()


def test_failed_and_empty_regions_use_superset(script, ec2):
    ec2.existing(
        {
            "us-east-1": {"enum": ["old.large"]},
            "eu-west-1": {"enum": ["old.large"]},
            "af-south-1": {"enum": ["old.large"]},
            "cn-north-1": {"enum": ["old.large"]},
        }
    )
    ec2.region("us-east-1", _offerings("t3.micro", "a1.large"))
    ec2.region("eu-west-1", _offerings("t3.micro", "p5e.48xlarge"))
    ec2.region("af-south-1", error="AuthFailure")
    ec2.region("cn-north-1", _offerings())

    script.ec2_api()

    result = ec2.result()
    assert result["us-east-1"] == {"enum": ["a1.large", "t3.micro"]}
    assert result["eu-west-1"] == {"enum": ["p5e.48xlarge", "t3.micro"]}
    superset = {"enum": ["a1.large", "p5e.48xlarge", "t3.micro"]}
    assert result["af-south-1"] == superset
    assert result["cn-north-1"] == superset


def test_nothing_queryable_keeps_existing(script, ec2):
    ec2.existing(
        {
            "us-east-1": {"enum": ["keep.large"]},
            "af-south-1": {"enum": ["keep2.large"]},
        }
    )
    ec2.region("us-east-1", error="AuthFailure")
    ec2.region("af-south-1", _offerings())

    script.ec2_api()

    result = ec2.result()
    assert result["us-east-1"] == {"enum": ["keep.large"]}
    assert result["af-south-1"] == {"enum": ["keep2.large"]}


def test_all_placeholder_is_not_queried(script, ec2):
    ec2.existing({"all": {"enum": []}, "us-east-1": {"enum": ["old.large"]}})
    ec2.region("us-east-1", _offerings("t3.micro"))

    script.ec2_api()

    assert ec2.result()["all"] == {"enum": []}


@pytest.fixture
def gamelift(script, tmp_path, monkeypatch):
    """Per region stubbed GameLift clients and a data file with existing values"""
    monkeypatch.chdir(tmp_path)
    output = tmp_path / "src/cfnlint/data/schemas/extensions/aws_gamelift_fleet"
    output.mkdir(parents=True)

    class GameLift:
        clients = {}

        def existing(self, data):
            (output / "ec2instancetype_enum.json").write_text(json.dumps(data))

        def region(self, region, *instance_types, error=None):
            client = boto3.client(
                "gamelift",
                region_name=region,
                aws_access_key_id="x",
                aws_secret_access_key="x",
            )
            stubber = Stubber(client)
            if error:
                stubber.add_client_error(
                    "describe_ec2_instance_limits", service_error_code=error
                )
            else:
                stubber.add_response(
                    "describe_ec2_instance_limits",
                    {
                        "EC2InstanceLimits": [
                            {"EC2InstanceType": t} for t in instance_types
                        ]
                    },
                )
            stubber.activate()
            self.clients[region] = client

        def result(self):
            return json.loads((output / "ec2instancetype_enum.json").read_text())

    fake = GameLift()

    class Session:
        def client(self, service, region_name, config=None):
            assert service == "gamelift"
            return fake.clients[region_name]

    monkeypatch.setattr(script, "session", Session())
    return fake


def test_gamelift_types_replace_pricing_types(script, gamelift):
    gamelift.existing(
        {
            "description": "old",
            "all": {"enum": ["c3.large"]},
            "us-east-1": {"enum": ["old.large"]},
            "cn-north-1": {"enum": ["old.large"]},
            "af-south-1": {"enum": ["old.large"]},
        }
    )
    gamelift.region("us-east-1", "m9g.large", "c8i.large", "c5.large")
    gamelift.region("cn-north-1", error="AuthFailure")
    gamelift.region("af-south-1")

    script.gamelift_api()

    superset = {"enum": ["c5.large", "c8i.large", "m9g.large"]}
    assert gamelift.result() == {
        "description": "Automatically updated using aws api",
        "all": {"enum": ["c3.large"]},
        "us-east-1": superset,
        "cn-north-1": superset,
        "af-south-1": superset,
    }


def test_gamelift_nothing_queryable_keeps_existing(script, gamelift):
    gamelift.existing(
        {"all": {"enum": ["c3.large"]}, "us-east-1": {"enum": ["keep.large"]}}
    )
    gamelift.region("us-east-1", error="AuthFailure")

    script.gamelift_api()

    assert gamelift.result()["us-east-1"] == {"enum": ["keep.large"]}
