"""The suite exposes and packages only console interfaces."""

import ast
import re
from pathlib import Path

import pytest

from lanctl.core.config import DOCUMENT_DEFAULTS
from lanctl.core.shortcuts import MODES
from lanctl.shared.language_contract import INTERFACES

ROOT = Path(__file__).resolve().parents[1]


def test_supported_interface_contracts():
    assert {"cli", "tui"} == MODES
    assert INTERFACES == ("CLI", "TUI")
    assert DOCUMENT_DEFAULTS["startup"] == {"interface": "cli"}


def test_all_frozen_entrypoints_use_a_console():
    tree = ast.parse((ROOT / "LANCTL.spec").read_text(encoding="utf-8"))
    executables = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "EXE"
    ]
    assert len(executables) == 6
    for executable in executables:
        console = next(keyword.value for keyword in executable.keywords if keyword.arg == "console")
        assert isinstance(console, ast.Constant) and console.value is True


def test_optional_dependencies_only_include_development_tools():
    source = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    section = source.split("[project.optional-dependencies]", 1)[1].split("[project.scripts]", 1)[0]
    assert set(re.findall(r"^(\w+)\s*=", section, flags=re.MULTILINE)) == {"dev"}


@pytest.mark.parametrize(
    "launcher", ["lanctl", "lanip", "lanwire", "lanrack", "lanaccess", "lanmon"]
)
def test_each_launcher_keeps_explicit_console_modes(launcher, monkeypatch):
    from importlib import import_module

    monkeypatch.setenv("LANCTL_CANONICAL_HELP", "1")
    routes = {
        "lanctl": "lanctl.bootstrap.lanctl",
        "lanip": "lanctl.apps.ip.interfaces.cli.main",
        "lanwire": "lanctl.apps.wire.cli.main",
        "lanrack": "lanctl.apps.rack.cli",
        "lanaccess": "lanctl.apps.access.manager_cli",
        "lanmon": "lanctl.bootstrap.lanmon",
    }
    parser = import_module(routes[launcher]).build_parser()
    assert parser.parse_args(["--cli"]).cli
    assert parser.parse_args(["--tui"]).tui
