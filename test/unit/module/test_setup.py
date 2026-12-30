"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import importlib.util
import io
import zipfile
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

import pytest

pytest.importorskip("setuptools")
from setuptools import Distribution  # noqa: E402

_SETUP_PY = Path(__file__).parents[3] / "setup.py"


@pytest.fixture
def setup_module():
    spec = importlib.util.spec_from_file_location("cfnlint_setup", _SETUP_PY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def command(setup_module, tmp_path):
    """The build command for a package that has no schemas bundled"""
    package = tmp_path / "src" / "cfnlint"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()

    cmd = setup_module.BuildPyWithSchemas(
        Distribution(
            {
                "script_name": "setup.py",
                "packages": ["cfnlint"],
                "package_dir": {"cfnlint": str(package)},
                "package_data": {"cfnlint": ["data/**/*.json"]},
            }
        )
    )
    cmd.ensure_finalized()
    cmd.build_lib = str(tmp_path / "build")
    return cmd


def _schemas_dir(command) -> Path:
    return Path(command.build_lib, "cfnlint", "data", "schemas")


def _urlopen(url, timeout):
    if url.endswith("version.json"):
        return io.BytesIO(b'{"schema_date": "2026-01-01"}')
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr("providers/us-east-1.json", '{"AWS::S3::Bucket": "abc"}')
        archive.writestr("resources/abc.json", '{"typeName": "AWS::S3::Bucket"}')
        archive.writestr("README.md", "ignored")
    return io.BytesIO(content.getvalue())


def _files(directory: Path) -> list[str]:
    return sorted(
        p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()
    )


def test_schemas_are_bundled(setup_module, command):
    with patch.object(setup_module, "urlopen", side_effect=_urlopen):
        command.run()

    assert _files(_schemas_dir(command)) == [
        "providers/us-east-1.json",
        "resources/abc.json",
        "version.json",
    ]


def test_bundled_schemas_are_kept(setup_module, command, tmp_path):
    providers = tmp_path / "src" / "cfnlint" / "data" / "schemas" / "providers"
    providers.mkdir(parents=True)
    (providers / "us-east-1.json").write_text("{}")

    with patch.object(setup_module, "urlopen") as mock_urlopen:
        command.run()

    mock_urlopen.assert_not_called()
    assert _files(_schemas_dir(command)) == ["providers/us-east-1.json"]


def test_editable_install_does_not_download(setup_module, command):
    command.editable_mode = True

    with patch.object(setup_module, "urlopen") as mock_urlopen:
        command.run()

    mock_urlopen.assert_not_called()


@pytest.mark.parametrize(
    "side_effect",
    [
        pytest.param(URLError("no network"), id="no network"),
        pytest.param(lambda url, timeout: io.BytesIO(b"not a zip"), id="bad zip"),
    ],
)
def test_build_succeeds_without_schemas(setup_module, command, side_effect):
    with patch.object(setup_module, "urlopen", side_effect=side_effect):
        command.run()

    assert not _schemas_dir(command).exists()
