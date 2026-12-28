"""Smoke test: the package imports, and its version is the same in both places."""

import tomllib
from pathlib import Path

import agent_reviewer

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def test_package_has_version() -> None:
    project = tomllib.loads(PYPROJECT.read_text())["project"]
    assert agent_reviewer.__version__ == project["version"]
