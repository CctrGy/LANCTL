"""Local checkout identity and immutable provenance embedded by PyInstaller."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from lanctl import __version__
from lanctl.core.official_links import get_official_links


def _git(root: Path, *arguments: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def _public_remote(value: str) -> str:
    # Never display credentials embedded in an HTTPS remote URL.
    if "://" in value:
        parsed = urlsplit(value)
        return urlunsplit((parsed.scheme, parsed.netloc.rsplit("@", 1)[-1], parsed.path, "", ""))
    return value.rsplit("@", 1)[-1]


def checkout_info(root: Path) -> dict:
    commit = _git(root, "rev-parse", "HEAD")
    status = _git(root, "status", "--porcelain", "--untracked-files=normal")
    return {
        "repository": _public_remote(_git(root, "remote", "get-url", "origin"))
        or get_official_links()["github"],
        "version": __version__,
        "branch": _git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
        or ("HEAD detached" if commit else "unavailable"),
        "commit": commit or "unavailable",
        "changes": ("modified" if status else "clean") if commit else "unavailable",
        "source": "checkout",
    }


def git_info() -> dict:
    if not getattr(sys, "frozen", False):
        return checkout_info(Path(__file__).resolve().parents[3])
    metadata = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "build-git.json"
    try:
        value = json.loads(metadata.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError("invalid build metadata")
        return {**value, "source": "build"}
    except (OSError, ValueError):
        return {
            "repository": get_official_links()["github"],
            "version": __version__,
            "branch": "unavailable",
            "commit": "unavailable",
            "changes": "unavailable",
            "source": "build",
        }


def print_git_info() -> None:
    for key, value in git_info().items():
        print(f"{key}: {value}")
