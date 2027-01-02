"""Validate that the root Marketplace action.yml and action/action.yml stay aligned."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
ROOT_ACTION = REPO_ROOT / "action.yml"
SUBPATH_ACTION = REPO_ROOT / "action" / "action.yml"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "action.yml"
PYPROJECT = REPO_ROOT / "pyproject.toml"


def _load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path.name}: expected a YAML mapping"
    return data


def _project_version() -> str:
    text = PYPROJECT.read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
    assert match, "Could not find project version in pyproject.toml"
    return match.group(1)


def test_action_manifests_match_interface():
    root = _load_yaml(ROOT_ACTION)
    sub = _load_yaml(SUBPATH_ACTION)

    for key in ("name", "description", "author", "branding", "inputs", "outputs"):
        assert root[key] == sub[key], f"action.yml and action/action.yml differ on '{key}'"


def test_action_default_package_version_matches_pyproject():
    expected = _project_version()
    for path in (ROOT_ACTION, SUBPATH_ACTION):
        data = _load_yaml(path)
        actual = data["inputs"]["package-version"]["default"]
        assert actual == expected, f"{path}: package-version default {actual!r} != {expected!r}"


def test_action_script_paths_exist():
    root = _load_yaml(ROOT_ACTION)
    sub = _load_yaml(SUBPATH_ACTION)

    root_run = root["runs"]["steps"][-1]["run"]
    sub_run = sub["runs"]["steps"][-1]["run"]

    assert "$PTC_ACTION_PATH/action/ptc_check.py" in root_run
    assert "$PTC_ACTION_PATH/ptc_check.py" in sub_run
    assert (REPO_ROOT / "action" / "ptc_check.py").is_file()
    assert (REPO_ROOT / "action" / "ptc_check.py").resolve() == (SUBPATH_ACTION.parent / "ptc_check.py").resolve()


def test_action_workflow_exercises_both_paths():
    workflow = _load_yaml(WORKFLOW)
    steps = workflow["jobs"]["smoke-test"]["steps"]
    uses = [step.get("uses") for step in steps]
    assert "./" in uses, "action workflow should test the root action (uses: ./)"
    assert "./action" in uses, "action workflow should test the subpath action (uses: ./action)"
