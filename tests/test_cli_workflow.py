"""The acceptance runner must isolate data and stop after unexpected failures."""

import json
import os
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools/test_cli_workflow.py"


@pytest.fixture
def workflow():
    return runpy.run_path(str(TOOL))


@pytest.mark.parametrize("timeout", ["0", "-1", "nan", "inf"])
def test_invalid_timeout_is_rejected(workflow, timeout):
    with pytest.raises(SystemExit) as error:
        workflow["main"](["--timeout", timeout, "--list"])
    assert error.value.code == 2


def test_environment_does_not_inherit_user_selection(workflow, tmp_path, monkeypatch):
    monkeypatch.setenv("LANCTL_DATA_DIR", str(tmp_path / "production"))
    monkeypatch.setenv("LANCTL_CANONICAL_HELP", "1")
    monkeypatch.setenv("LANCTL_DATA_SCOPE", "service")
    env = workflow["environment"](tmp_path / "sandbox")
    assert env["LANCTL_DATA_DIR"] == str(tmp_path / "sandbox/data")
    assert env["LANCTL_DATA_SCOPE"] == "user"
    assert "LANCTL_CANONICAL_HELP" not in env
    assert os.environ["LANCTL_DATA_DIR"] == str(tmp_path / "production")


def test_failure_stops_sequence_and_keeps_diagnostics(workflow, tmp_path, monkeypatch):
    calls = []

    def fail(command, **options):
        calls.append((command, options))
        assert (tmp_path / "data/config/migration-v2.complete").is_file()
        return SimpleNamespace(returncode=2, stdout="", stderr="expected fixture", truncated=False)

    monkeypatch.setattr("lanctl.apps.access.remote_process.bounded_run", fail)
    step = workflow["Step"]
    result = workflow["run"](
        [step("failure", ("one",)), step("must-not-run", ("two",))],
        ["fixture"],
        tmp_path,
        5,
    )
    assert result == 1 and len(calls) == 1
    assert calls[0][1]["cwd"] == tmp_path
    assert calls[0][1]["env"]["LANCTL_DATA_DIR"] == str(tmp_path / "data")
    assert (
        json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))[0]["status"] == "failed"
    )
    assert (tmp_path / "logs/0001.stderr.txt").read_text(encoding="utf-8") == "expected fixture"


def test_invalid_artifact_fails_even_with_exit_zero(workflow, tmp_path, monkeypatch):
    def malformed(command, **options):
        (tmp_path / "artifacts/scenario.json").write_text("{}", encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="", stderr="", truncated=False)

    monkeypatch.setattr("lanctl.apps.access.remote_process.bounded_run", malformed)
    step = workflow["Step"]("lab-export", (), "{SANDBOX}/artifacts/scenario.json")
    assert workflow["run"]([step], ["fixture"], tmp_path, 5) == 1
    result = json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))[0]
    assert result["returncode"] == 0 and result["status"] == "failed"


def test_cancellation_keeps_a_result_and_returns_130(workflow, tmp_path, monkeypatch):
    def cancel(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr("lanctl.apps.access.remote_process.bounded_run", cancel)
    step = workflow["Step"]("cancelled", ())
    assert workflow["run"]([step], ["fixture"], tmp_path, 5) == 130
    assert (
        json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))[0]["status"]
        == "cancelled"
    )
