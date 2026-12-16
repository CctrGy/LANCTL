import json
import os
import subprocess
import sys
from unittest.mock import patch

from lanctl.bootstrap.lanctl import main
from lanctl.core.git_info import checkout_info, git_info


def test_real_checkout_identifies_commit_branch_and_dirty_state(tmp_path, monkeypatch):
    # This fixture owns its Git settings: inherited command-line config can be
    # incomplete after Windows environment restoration, and may contain helpers.
    for key in tuple(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    git_config = tmp_path.parent / f"{tmp_path.name}.gitconfig"
    git_config.write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(git_config))

    def git(*args):
        result = subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=False, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stderr
        return result.stdout.strip()

    git("init", "-b", "test-provenance")
    git(
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "--allow-empty",
        "-m",
        "test",
    )
    git("remote", "add", "origin", "https://user:secret@example.invalid/repo.git?token=hidden")
    info = checkout_info(tmp_path)
    assert info["commit"] == git("rev-parse", "HEAD")
    assert info["branch"] == "test-provenance"
    assert info["changes"] == "clean"
    assert info["repository"] == "https://example.invalid/repo.git"
    (tmp_path / "new.txt").write_text("change")
    assert checkout_info(tmp_path)["changes"] == "modified"
    git("checkout", "--detach")
    assert checkout_info(tmp_path)["branch"] == "HEAD detached"


def test_installed_binary_uses_embedded_metadata_without_git(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    (tmp_path / "build-git.json").write_text(json.dumps({"commit": "a" * 40, "branch": "main"}))
    with patch("lanctl.core.git_info._git", side_effect=AssertionError("must not query Git")):
        assert git_info()["commit"] == "a" * 40
        assert git_info()["source"] == "build"
        (tmp_path / "build-git.json").unlink()
        assert git_info()["commit"] == "unavailable"


def test_git_information_does_not_start_a_session_or_browser(capsys):
    with (
        patch("lanctl.core.session.Session", side_effect=AssertionError("must not start")),
        patch(
            "lanctl.core.official_links.webbrowser.open",
            side_effect=AssertionError("must not open"),
        ),
    ):
        assert main(["--git"]) == 0
    assert "commit:" in capsys.readouterr().out
