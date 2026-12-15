"""Release gates must require complete acceptance on sources and native builds."""

import shlex
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github/workflows"
REUSABLE = "./.github/workflows/cli-acceptance.yml"
SCRIPT = "tools/test_cli_workflow.py"


def load(name):
    # Keep GitHub's YAML 1.2 `on` key and literal boolean strings unambiguous.
    return yaml.load((WORKFLOWS / name).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def dependencies(job):
    value = job.get("needs", [])
    return {value} if isinstance(value, str) else set(value)


def acceptance_step(job):
    steps = [step for step in job["steps"] if SCRIPT in step.get("run", "")]
    assert len(steps) == 1
    step = steps[0]
    assert not step.get("if")
    assert step.get("continue-on-error", "false") == "false"
    command = step["run"]
    assert "--quick" not in command and "--list" not in command
    assert "||" not in command and "exit 0" not in command
    return step


def test_source_matrix_runs_complete_plan_and_preserves_failed_results():
    workflow = load("cli-acceptance.yml")
    assert "workflow_call" in workflow["on"]
    job = workflow["jobs"]["acceptance"]
    assert job.get("continue-on-error", "false") == "false"
    matrix = job["strategy"]["matrix"]
    assert set(matrix["os"]) == {"ubuntu-24.04", "windows-2022"}
    assert set(matrix["python"]) == {"3.10", "3.11"}
    step = acceptance_step(job)
    assert shlex.split(step["run"])[:2] == ["python", SCRIPT]
    upload = next(step for step in job["steps"] if "upload-artifact@" in step.get("uses", ""))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == ".tool-reports/cli-acceptance/"


@pytest.mark.parametrize("name", ["ci.yml", "release.yml"])
def test_both_entrypoints_require_the_same_source_workflow(name):
    job = load(name)["jobs"]["cli-acceptance"]
    assert job["uses"] == REUSABLE
    assert not job.get("if")
    assert job.get("continue-on-error", "false") == "false"


@pytest.mark.parametrize("name", ["ci.yml", "release.yml"])
def test_both_entrypoints_require_native_windows_regressions(name):
    job = load(name)["jobs"]["windows-tests"]
    assert job["uses"] == "./.github/workflows/windows-regression.yml"
    assert not job.get("if")
    workflow = load("windows-regression.yml")
    assert "workflow_call" in workflow["on"]
    regression = workflow["jobs"]["regression"]
    assert set(regression["strategy"]["matrix"]["python-version"]) == {"3.10", "3.11"}
    step = next(s for s in regression["steps"] if "-m pytest" in s.get("run", ""))
    assert not step.get("if") and not step.get("continue-on-error")
    assert "||" not in step["run"]


@pytest.mark.parametrize("platform", ["windows", "linux"])
def test_native_build_cannot_bypass_source_or_frozen_acceptance(platform):
    job = load("release.yml")["jobs"][platform]
    assert {"prepare", "validate", "cli-acceptance", "windows-tests"} <= dependencies(job)
    assert job.get("continue-on-error", "false") == "false"
    step = acceptance_step(job)
    assert "--executable" in step["run"]
    assert ("dist/LANCTL.exe" if platform == "windows" else "dist/LANCTL") in step["run"]
    steps = job["steps"]
    build = next(i for i, item in enumerate(steps) if "scripts/build-" in item.get("run", ""))
    gate = steps.index(step)
    distribution_upload = next(
        i
        for i, item in enumerate(steps)
        if "upload-artifact@" in item.get("uses", "") and "dist/release" in item["with"]["path"]
    )
    assert build < gate < distribution_upload
    diagnostics = [
        item
        for item in steps
        if item.get("if") == "always()" and "cli-acceptance" in item.get("with", {}).get("path", "")
    ]
    assert len(diagnostics) == 1
    if platform == "windows":
        assert "$LASTEXITCODE -ne 0" in step["run"] and "throw" in step["run"]
    else:
        assert {item["arch"] for item in job["strategy"]["matrix"]["include"]} == {"amd64", "arm64"}


def test_publish_condition_rejects_failure_skip_and_cancelled_dependencies():
    job = load("release.yml")["jobs"]["release"]
    required = {"prepare", "validate", "cli-acceptance", "windows-tests", "windows", "linux"}
    assert required == dependencies(job)
    conditions = {condition.strip() for condition in job["if"].split("&&")}
    assert conditions == {"github.event_name == 'push'"} | {
        f"needs.{name}.result == 'success'" for name in required
    }
    assert job.get("continue-on-error", "false") == "false"
    # Default-success scheduling plus these literal predicates excludes every
    # failure/skip/cancellation path; no always() or OR alternative can bypass it.
    assert "always()" not in job["if"] and "||" not in job["if"]
