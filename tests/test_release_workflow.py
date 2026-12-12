"""Exercise the actual release resolver without publishing or building packages."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from lanctl import __version__

ROOT = Path(__file__).resolve().parents[1]


def bash_command():
    candidates = (
        [Path("C:/Program Files/Git/bin/bash.exe"), Path("C:/Program Files/Git/usr/bin/bash.exe")]
        if os.name == "nt"
        else []
    )
    bash = next((str(path) for path in candidates if path.is_file()), shutil.which("bash"))
    if not bash:
        pytest.skip("Bash is required to exercise the GitHub Actions resolver")
    return bash


@pytest.mark.parametrize(
    ("version", "expected"),
    [
        ("0.3.5-alpha.1", "0.3.5~alpha.1"),
        ("0.3.5-beta.10", "0.3.5~beta.10"),
        ("0.3.5-rc.2", "0.3.5~rc.2"),
        ("0.3.5", "0.3.5"),
    ],
)
def test_debian_version_keeps_literal_tilde_instead_of_expanding_home(version, expected):
    source = (ROOT / "scripts/package-linux.sh").read_text(encoding="utf-8")
    assignment = next(line for line in source.splitlines() if line.startswith("DEBIAN_VERSION="))
    result = subprocess.run(
        [bash_command(), "-e", "-c", assignment + '\nprintf "%s" "$DEBIAN_VERSION"'],
        cwd=ROOT,
        env=dict(os.environ, VERSION=version, HOME="/must-not-appear-in-package-version"),
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    assert result.stdout == expected


@pytest.mark.parametrize(
    ("event", "reference", "supplied_version", "stable", "success"),
    [
        ("pull_request", "refs/pull/42/merge", "", False, True),
        ("workflow_dispatch", "refs/heads/stabilization/candidate", __version__, False, True),
        ("push", f"refs/tags/v{__version__}", "", False, True),
        ("push", f"refs/heads/stable/{__version__}", "", True, True),
        ("push", "refs/heads/stable/99.0.0", "", True, False),
    ],
)
def test_release_resolver_validates_the_actual_sources(
    tmp_path, event, reference, supplied_version, stable, success
):
    workflow = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8"))
    step = next(
        step for step in workflow["jobs"]["prepare"]["steps"] if step.get("id") == "release"
    )
    script = tmp_path / "resolve.sh"
    script.write_text(step["run"], encoding="utf-8")
    output = tmp_path / "output"
    environment = dict(
        os.environ,
        GITHUB_EVENT_NAME=event,
        GITHUB_REF=reference,
        GITHUB_REF_NAME=reference.removeprefix("refs/heads/").removeprefix("refs/tags/"),
        GITHUB_OUTPUT=str(output),
        RELEASE_INPUT_VERSION=supplied_version,
    )
    result = subprocess.run(
        [bash_command(), "-e", str(script)],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert (result.returncode == 0) is success, (result.stdout, result.stderr)
    if success:
        assert output.read_text(encoding="utf-8").splitlines() == [
            f"version={__version__}",
            f"stable_branch={str(stable).lower()}",
        ]
    else:
        assert "version mismatch" in result.stderr
        assert not output.exists()
