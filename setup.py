"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import io
import logging
import zipfile
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

from setuptools import setup
from setuptools.command.build_py import build_py

LOGGER = logging.getLogger(__name__)

# Keep in sync with src/cfnlint/schema/manager.py. The package can't be imported
# here because its dependencies aren't installed in an isolated build.
_SCHEMAS_URL = (
    "https://github.com/aws-cloudformation/"
    "resource-provider-enhanced-schemas/releases/download/latest/"
)


def _download(name: str) -> bytes:
    with urlopen(_SCHEMAS_URL + name, timeout=60) as res:
        content: bytes = res.read()
        return content


class BuildPyWithSchemas(build_py):
    """Bundle the provider schemas when the source tree doesn't have them.

    PyPI releases ship with the schemas, but installs from git (which is what
    pre-commit does) don't. Without this they are downloaded on the first run,
    which fails when the network is only available at install time.
    """

    def run(self) -> None:
        super().run()
        if self.editable_mode:
            return

        schemas_dir = Path(self.build_lib, "cfnlint", "data", "schemas")
        if any(schemas_dir.glob("providers/*.json")):
            return

        # Read everything before writing so a failure can't leave a partial bundle
        try:
            files = {"version.json": _download("version.json")}
            with zipfile.ZipFile(
                io.BytesIO(_download("schemas-cfn-lint.zip"))
            ) as archive:
                for name in archive.namelist():
                    folder = name.split("/")[0]
                    if folder in ("providers", "resources") and name.endswith(".json"):
                        files[f"{folder}/{Path(name).name}"] = archive.read(name)
        except (OSError, HTTPException, zipfile.BadZipFile) as e:
            LOGGER.warning(
                "Schemas not bundled, they will be downloaded on first use: %s", e
            )
            return

        for name, content in files.items():
            path = schemas_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)


if __name__ == "__main__":
    setup(cmdclass={"build_py": BuildPyWithSchemas})
