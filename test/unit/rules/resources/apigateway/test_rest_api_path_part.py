"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque
from pathlib import Path

import pytest

from cfnlint.api import lint_file
from cfnlint.config import ManualArgs
from cfnlint.rules.resources.apigateway.RestApiPathPart import RestApiPathPart

_BODY = "Resources/AWS::ApiGateway::RestApi/Properties/Body"
_PATH_PART = "Resources/AWS::ApiGateway::Resource/Properties/PathPart"
_ALLOWED = (
    "only a-zA-Z0-9._,:- or a whole path variable "
    "such as '{id}' or '{proxy+}' is allowed"
)
_TEMPLATES = Path("test/fixtures/templates")
_TEMPLATE = {
    "Parameters": {"Stage": {"Type": "String"}},
    "Conditions": {"IsProd": {"Fn::Equals": [{"Ref": "Stage"}, "prod"]}},
}


@pytest.fixture(scope="module")
def rule():
    rule = RestApiPathPart()
    yield rule


def _invalid(path, part):
    return f"{path!r} has an invalid path part {part!r}, {_ALLOWED}"


def _greedy(path, part):
    return (
        f"{path!r} has the greedy path variable {part!r} before the "
        "end, a greedy path variable has to be the last path part"
    )


@pytest.mark.parametrize(
    "key",
    [
        "/",
        "/pets",
        "/pets/",
        "/a//b",
        "/v1.0/under_score/da-sh/a,b/items:batch-get",
        "/pets/{petId}",
        "/{a-b}",
        "/{a.b_c}",
        "/{proxy+}",
        "/{proxy+}/",
        "/pets/{petId}/{proxy+}",
        # Not OpenAPI paths
        "x-vendor-$extension",
        "pets/{$id}",
        "Fn::Transform",
        "Fn::ForEach::Paths",
        "Ref",
        # Resolved by CloudFormation
        "/{{resolve:ssm:/api/part}}",
        200,
    ],
)
def test_valid_body_path(key, rule, validator):
    errs = list(rule.validate(validator, _BODY, {"paths": {key: {}}}, {}))

    assert errs == [], f"Expected no errors got {errs}"


@pytest.mark.parametrize(
    "key,message",
    [
        ("/pets/{$id}", _invalid("/pets/{$id}", "{$id}")),
        ("/tiles/{y}.png", _invalid("/tiles/{y}.png", "{y}.png")),
        ("/pets/id-{id}", _invalid("/pets/id-{id}", "id-{id}")),
        ("/{a}{b}", _invalid("/{a}{b}", "{a}{b}")),
        ("/{id", _invalid("/{id", "{id")),
        ("/{}", _invalid("/{}", "{}")),
        ("/{+proxy}", _invalid("/{+proxy}", "{+proxy}")),
        ("/hello world/a", _invalid("/hello world/a", "hello world")),
        ("/~user", _invalid("/~user", "~user")),
        ("/a%20b", _invalid("/a%20b", "a%20b")),
        ("/pets?type=dog", _invalid("/pets?type=dog", "pets?type=dog")),
        ("/caf\u00e9", _invalid("/caf\u00e9", "caf\u00e9")),
        ("/pets\n", _invalid("/pets\n", "pets\n")),
        ("/{proxy+}/items", _greedy("/{proxy+}/items", "{proxy+}")),
        ("/{a+}/{b+}", _greedy("/{a+}/{b+}", "{a+}")),
    ],
)
def test_invalid_body_path(key, message, rule, validator):
    body = {"paths": {"/ok": {}, key: {}}}
    errs = list(rule.validate(validator, _BODY, body, {}))

    assert [(err.message, err.path) for err in errs] == [
        (message, deque(["paths", key]))
    ]


@pytest.mark.parametrize("template", [_TEMPLATE], indirect=True)
@pytest.mark.parametrize(
    "instance,expected_paths",
    [
        ("not an object", []),
        ([], []),
        ({}, []),
        ({"paths": None}, []),
        ({"paths": "/{$id}"}, []),
        ({"paths": ["/{$id}"]}, []),
        ({"x-paths": {"/{$id}": {}}}, []),
        ({"components": {"paths": {"/{$id}": {}}}}, []),
        ({"paths": {"Ref": "Stage"}}, []),
        ({"paths": {"Fn::Transform": {"Name": "/{$id}"}}}, []),
        ({"Fn::Transform": {"Name": "AWS::Include"}}, []),
        ({"paths": {"/{$id}": {"Ref": "AWS::NoValue"}}}, []),
        (
            {
                "paths": {
                    "/{$id}": {
                        "Fn::If": [
                            "IsProd",
                            {"Ref": "AWS::NoValue"},
                            {"Ref": "AWS::NoValue"},
                        ]
                    }
                }
            },
            [],
        ),
        (
            {"paths": {"/{$id}": {"Fn::If": ["IsProd", {"Ref": "AWS::NoValue"}, {}]}}},
            [["paths", "/{$id}"]],
        ),
        # The path is removed in the only branch where its parent exists
        (
            {
                "paths": {
                    "Fn::If": [
                        "IsProd",
                        {
                            "/{$id}": {
                                "Fn::If": ["IsProd", {"Ref": "AWS::NoValue"}, {}]
                            }
                        },
                        {"/a": {}},
                    ]
                }
            },
            [],
        ),
        (
            {
                "paths": {
                    "Fn::If": [
                        "IsProd",
                        {
                            "/{$id}": {
                                "Fn::If": ["IsProd", {}, {"Ref": "AWS::NoValue"}]
                            }
                        },
                        {"/a": {}},
                    ]
                }
            },
            [["paths", "Fn::If", 1, "/{$id}"]],
        ),
        (
            {"paths": {"Fn::Transform": {"Name": "AWS::Include"}, "/{$id}": {}}},
            [["paths", "/{$id}"]],
        ),
        (
            {"paths": {"Fn::If": ["IsProd", {"/{$a}": {}}, {"/{$b}": {}}]}},
            [["paths", "Fn::If", 1, "/{$a}"], ["paths", "Fn::If", 2, "/{$b}"]],
        ),
        (
            {"paths": {"Fn::If": ["IsProd", {"Ref": "AWS::NoValue"}, {"/a": {}}]}},
            [],
        ),
    ],
)
def test_body(instance, expected_paths, rule, validator):
    errs = list(rule.validate(validator, _BODY, instance, {}))

    assert [list(err.path) for err in errs] == expected_paths


@pytest.mark.parametrize(
    "instance,valid",
    [
        ("pets", True),
        ("a,b.c_d-e:f", True),
        ("{petId}", True),
        ("{proxy+}", True),
        ("", True),
        ("{{resolve:ssm:/api/part}}", True),
        ({"Ref": "Part"}, True),
        ([], True),
        (1, True),
        ("{$petId}", False),
        ("{y}.png", False),
        ("pets/{petId}", False),
        ("/pets", False),
    ],
)
def test_path_part(instance, valid, rule, validator):
    errs = list(rule.validate(validator, _PATH_PART, instance, {}))

    expected = [] if valid else [f"{instance!r} is not a valid path part, {_ALLOWED}"]
    assert [err.message for err in errs] == expected


@pytest.mark.parametrize(
    "filename,expected",
    [
        ("good/resources/apigateway/rest_api_path_part.yaml", []),
        (
            "bad/resources/apigateway/rest_api_path_part.yaml",
            [
                (18, _invalid("/tiles/{y}.png", "{y}.png")),
                (19, _greedy("/{proxy+}/items", "{proxy+}")),
                (31, _invalid("/dev/{$id}", "{$id}")),
                (42, _invalid("/prod/id-{id}", "id-{id}")),
                (54, f"'pets/{{petId}}' is not a valid path part, {_ALLOWED}"),
                (60, f"'{{$id}}' is not a valid path part, {_ALLOWED}"),
            ],
        ),
        (
            "bad/resources/apigateway/rest_api_path_part_sam.yaml",
            [
                (
                    16,
                    _invalid("/clients/membership/{$clientId}", "{$clientId}"),
                )
            ],
        ),
    ],
)
def test_templates(filename, expected):
    matches = lint_file(_TEMPLATES / filename, config=ManualArgs(regions=["us-east-1"]))

    assert [(m.rule.id, m.linenumber, m.message) for m in matches] == [
        ("E3743", line, message) for line, message in expected
    ]
