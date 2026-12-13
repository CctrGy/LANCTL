"""Exercise installer entry points without network access or elevation."""

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows PowerShell entry point")
@pytest.mark.parametrize("exit_code", [0, 7])
def test_windows_uninstall_preserves_native_exit_code(tmp_path, exit_code):
    powershell = shutil.which("pwsh") or shutil.which("powershell")
    assert powershell
    installed = tmp_path / "LANCTL"
    installed.mkdir()
    (installed / "unins000.exe").write_bytes(b"MZ")
    driver = tmp_path / "driver.ps1"
    driver.write_text(
        "function Start-Process {\n"
        "param($FilePath, $ArgumentList, [switch]$Wait, [switch]$PassThru, $WindowStyle)\n"
        "[pscustomobject]@{ ExitCode = [int]$env:LANCTL_TEST_EXIT }\n"
        "}\n$env:ProgramFiles = $env:LANCTL_TEST_PROGRAMFILES\n"
        "& $env:LANCTL_TEST_INSTALLER -Uninstall -Yes\nexit $LASTEXITCODE\n",
        encoding="utf-8",
    )
    environment = dict(os.environ)
    environment.update(
        LANCTL_TEST_PROGRAMFILES=str(tmp_path),
        LANCTL_TEST_EXIT=str(exit_code),
        LANCTL_TEST_INSTALLER=str(ROOT / "install.ps1"),
    )
    result = subprocess.run(
        [powershell, "-NoProfile", "-File", str(driver)],
        env=environment,
        capture_output=True,
        timeout=20,
    )
    assert result.returncode == exit_code, result.stderr


def shell_script(path, content):
    path.write_text("#!/bin/sh\n" + content, encoding="utf-8", newline="\n")
    path.chmod(0o755)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux bootstrap entry point")
@pytest.mark.parametrize("exit_code", [0, 5])
def test_linux_uninstall_honors_yes_and_native_exit_code(tmp_path, exit_code):
    shell_script(tmp_path / "sudo", 'exec "$@"\n')
    shell_script(
        tmp_path / "apt-get",
        'printf "%s\\n" "$@" > "$LANCTL_TEST_LOG"\nexit "$LANCTL_TEST_EXIT"\n',
    )
    log = tmp_path / "arguments.txt"
    result = subprocess.run(
        ["bash", str(ROOT / "install.sh"), "--uninstall", "--yes"],
        env=dict(
            os.environ,
            PATH=str(tmp_path) + os.pathsep + os.environ["PATH"],
            LANCTL_TEST_LOG=str(log),
            LANCTL_TEST_EXIT=str(exit_code),
        ),
        capture_output=True,
        timeout=15,
    )
    assert result.returncode == exit_code, result.stderr
    assert log.read_text().splitlines() == ["remove", "-y", "lanctl"]


@pytest.mark.skipif(sys.platform != "linux", reason="Linux bootstrap entry point")
def test_linux_bad_checksum_never_requests_elevation(tmp_path):
    arch = "arm64" if platform.machine() in {"aarch64", "arm64"} else "amd64"
    artifact = f"LANCTL-0.3.5-beta.3-linux-{arch}.tar.gz"
    (tmp_path / "release.json").write_text(json.dumps({"tag_name": "v0.3.5-beta.3"}))
    (tmp_path / artifact).write_bytes(b"not a tar archive")
    (tmp_path / "SHA256SUMS.txt").write_text("0" * 64 + "  " + artifact + "\n")
    shell_script(
        tmp_path / "curl",
        'url=""; output=""\n'
        'while [ "$#" -gt 0 ]; do\n'
        'case "$1" in -o) output="$2"; shift 2;; '
        'https://*) url="$1"; shift;; *) shift;; esac\ndone\n'
        'case "$url" in */tags/*) file=release.json;; *) file="${url##*/}";; esac\n'
        'cp "$LANCTL_TEST_FIXTURES/$file" "$output"\n',
    )
    marker = tmp_path / "elevated"
    shell_script(tmp_path / "sudo", 'touch "$LANCTL_TEST_ELEVATED"\nexit 99\n')
    result = subprocess.run(
        ["bash", str(ROOT / "install.sh"), "--version", "0.3.5-beta.3", "--tarball", "--yes"],
        env=dict(
            os.environ,
            PATH=str(tmp_path) + os.pathsep + os.environ["PATH"],
            LANCTL_TEST_FIXTURES=str(tmp_path),
            LANCTL_TEST_ELEVATED=str(marker),
        ),
        capture_output=True,
        timeout=15,
    )
    assert result.returncode != 0
    assert b"checksum" in result.stderr.lower()
    assert not marker.exists()
