"""Exercise the actual release resolver without publishing or building packages."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from lanctl import __version__

ROOT = Path(__file__).resolve().parents[1]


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
    candidates = (
        [Path("C:/Program Files/Git/bin/bash.exe"), Path("C:/Program Files/Git/usr/bin/bash.exe")]
        if os.name == "nt"
        else []
    )
    bash = next((str(path) for path in candidates if path.is_file()), shutil.which("bash"))
    if not bash:
        pytest.skip("Bash is required to exercise the GitHub Actions resolver")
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
        [bash, "-e", str(script)],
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
