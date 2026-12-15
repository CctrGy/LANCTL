"""Ordered CLI acceptance checks using a fresh, isolated data directory."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@dataclass(frozen=True)
class Step:
    name: str
    arguments: tuple[str, ...]
    artifact: str | None = None


def help_steps():
    from generate_web_reference import ROOTS

    previous = os.environ.get("LANCTL_CANONICAL_HELP")
    os.environ["LANCTL_CANONICAL_HELP"] = "1"
    seen = set()

    def visit(parser, prefix):
        command = (*prefix, "--help")
        if command not in seen:
            seen.add(command)
            yield Step("help-" + "-".join(prefix or ("lanctl",)), command)
        for action in parser._actions:
            if not isinstance(action, argparse._SubParsersAction):
                continue
            children = set()
            for name, child in action.choices.items():
                if id(child) not in children:
                    children.add(id(child))
                    yield from visit(child, (*prefix, name))

    try:
        for names, factory, _ in ROOTS:
            prefix = tuple(name.lower() for name in names)
            if prefix[0] == "lanctl":
                prefix = prefix[1:]
            yield from visit(factory(), prefix)
    finally:
        if previous is None:
            os.environ.pop("LANCTL_CANONICAL_HELP", None)
        else:
            os.environ["LANCTL_CANONICAL_HELP"] = previous


def functional_steps():
    project = "{SANDBOX}/artifacts/acceptance.vlf"
    scenario = "{SANDBOX}/artifacts/scenario.json"
    inventory = "{SANDBOX}/artifacts/inventory.json"
    yield Step("initialize", ("setup-defaults", "--plugins", "none", "--language", "en"))
    yield Step("settings", ("settings", "--startup-interface", "cli", "--echo-scan", "off"))
    yield Step("languages", ("language", "list"))
    yield Step("plugins", ("plugin", "list"))
    yield Step("catalog", ("plugin", "catalog"))
    yield Step("metadata", ("plugin", "metadata"))
    yield Step(
        "project-create", ("lanip", "project", "create", project, "--name", "Acceptance"), project
    )
    yield Step("project-use", ("lanip", "project", "use", project))
    yield Step("project-status", ("lanip", "project", "status", "--json"))
    yield Step("project-verify", ("lanip", "project", "verify", project, "--json"))
    yield Step(
        "lab-generate",
        (
            "lanip",
            "lab",
            "generate",
            "--name",
            "acceptance",
            "--profile",
            "office",
            "--devices",
            "12",
            "--seed",
            "84521",
            "--active-percent",
            "100",
        ),
    )
    yield Step("lab-validate", ("lanip", "lab", "validate", "acceptance"))
    yield Step("lab-start", ("lanip", "lab", "start", "acceptance"))
    yield Step("lab-status", ("lanip", "lab", "status"))
    yield Step(
        "inventory-json",
        ("lanip", "list", "--no-echo-scan", "--format", "json", "--output", inventory),
        inventory,
    )
    yield Step(
        "inventory-csv",
        (
            "lanip",
            "list",
            "--no-echo-scan",
            "--format",
            "csv",
            "--output",
            "{SANDBOX}/artifacts/inventory.csv",
        ),
        "{SANDBOX}/artifacts/inventory.csv",
    )
    yield Step(
        "lab-export", ("lanip", "lab", "export", "acceptance", "--output", scenario), scenario
    )
    yield Step("lab-evolve", ("lanip", "lab", "evolve", "--seconds", "120"))
    yield Step(
        "lab-export-evolved",
        ("lanip", "lab", "export", "acceptance", "--output", "{SANDBOX}/artifacts/evolved.json"),
        "{SANDBOX}/artifacts/evolved.json",
    )
    yield Step("lab-stop", ("lanip", "lab", "stop"))
    yield Step("project-save", ("lanip", "project", "save"))
    yield Step("project-verify-saved", ("lanip", "project", "verify", project, "--json"))
    yield Step("backend-status", ("backend", "status"))
    yield Step("backend-tasks", ("backend", "tasks"))


def plan(quick=False):
    steps = []
    for launcher in ("", "lanip", "lanwire", "lanrack", "lanaccess", "lanmon"):
        prefix = (launcher,) if launcher else ()
        steps.append(Step("version-" + (launcher or "lanctl"), (*prefix, "--version")))
    steps.extend([Step("help", ("--help",))] if quick else help_steps())
    steps.extend(functional_steps())
    return steps


def environment(sandbox):
    result = {
        key: value for key, value in os.environ.items() if not key.startswith(("LANCTL_", "ALS_"))
    }
    home = sandbox / "home"
    for key in (
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "PROGRAMDATA",
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
    ):
        result[key] = str(home / key.lower())
        Path(result[key]).mkdir(parents=True, exist_ok=True)
    result.update(LANCTL_DATA_DIR=str(sandbox / "data"), LANCTL_DATA_SCOPE="user", PYTHONUTF8="1")
    return result


def run(steps, prefix, sandbox, timeout):
    from lanctl.apps.access.remote_process import bounded_run

    env = environment(sandbox)
    # This is a new test installation, not an upgrade of checkout/user data.
    config_directory = sandbox / "data/config"
    config_directory.mkdir(parents=True)
    (config_directory / "migration-v2.complete").write_text("LANCTL-DATA-V2\n", encoding="ascii")
    (sandbox / "artifacts").mkdir()
    logs = sandbox / "logs"
    logs.mkdir()
    results = []
    for index, step in enumerate(steps, 1):
        args = [arg.replace("{SANDBOX}", str(sandbox)) for arg in step.arguments]
        entry = {"index": index, "name": step.name, "command": [*prefix, *args], "expected": 0}
        try:
            # Every process receives an explicit environment and no interactive input.
            completed = bounded_run(
                [*prefix, *args], timeout=timeout, env=env, cwd=sandbox, max_output=1024 * 1024
            )
            (logs / f"{index:04d}.stdout.txt").write_text(completed.stdout, encoding="utf-8")
            (logs / f"{index:04d}.stderr.txt").write_text(completed.stderr, encoding="utf-8")
            entry.update(returncode=completed.returncode, truncated=completed.truncated)
            if completed.returncode != 0 or completed.truncated:
                raise ValueError("CLI_CHECK_FAILED")
            if "Traceback (most recent call last):" in completed.stdout + completed.stderr:
                raise ValueError("CLI_UNEXPECTED_TRACEBACK")
            if step.artifact:
                path = Path(step.artifact.replace("{SANDBOX}", str(sandbox)))
                if not path.is_file() or path.stat().st_size == 0:
                    raise ValueError("CLI_ARTIFACT_MISSING")
                if path.suffix == ".json":
                    document = json.loads(path.read_text(encoding="utf-8"))
                    if step.name == "lab-export" and len(document["devices"]) != 12:
                        raise ValueError("CLI_SCENARIO_DEVICE_COUNT")
                    if step.name == "inventory-json" and len(document) != 12:
                        raise ValueError("CLI_INVENTORY_DEVICE_COUNT")
                    if step.name == "lab-export-evolved" and document["clock"] != 120:
                        raise ValueError("CLI_SCENARIO_CLOCK")
                if path.suffix == ".csv":
                    with path.open(encoding="utf-8", newline="") as stream:
                        if len(list(csv.DictReader(stream))) != 12:
                            raise ValueError("CLI_CSV_DEVICE_COUNT")
            entry["status"] = "passed"
        except KeyboardInterrupt:
            entry.update(status="cancelled", error="KeyboardInterrupt")
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
            entry.update(status="failed", error=type(error).__name__, detail=str(error))
        results.append(entry)
        (sandbox / "results.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(
            json.dumps(
                {"step": index, "total": len(steps), "name": step.name, "status": entry["status"]}
            ),
            flush=True,
        )
        if entry["status"] != "passed":
            return 130 if entry["status"] == "cancelled" else 1
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--quick", action="store_true", help="Run the functional sequence with only root help."
    )
    parser.add_argument(
        "--list", action="store_true", help="Print the ordered plan without executing commands."
    )
    parser.add_argument(
        "--executable", type=Path, help="Test an installed or compiled LANCTL executable."
    )
    parser.add_argument("--results-dir", type=Path, default=ROOT / ".tool-reports/cli-workflow")
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args(argv)
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive")
    steps = plan(args.quick)
    if args.list:
        for index, step in enumerate(steps, 1):
            print(f"{index:04d} | lanctl {subprocess.list2cmdline(step.arguments)} | expected=0")
        return 0
    prefix = (
        [str(args.executable.resolve())]
        if args.executable
        else [sys.executable, str(ROOT / "lanctl.py")]
    )
    args.results_dir.mkdir(parents=True, exist_ok=True)
    sandbox = Path(tempfile.mkdtemp(prefix="run-", dir=args.results_dir.resolve()))
    # Absolute output paths also prevent dependence on the caller's working directory.
    print(json.dumps({"sandbox": str(sandbox)}), flush=True)
    return run(steps, prefix, sandbox, args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())
