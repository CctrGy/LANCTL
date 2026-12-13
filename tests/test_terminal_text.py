"""Text layout stays compatible without loading terminal/platform integration."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from lanctl.core.terminal.text import fit_text, shrink_widths, wrapped_lines


@pytest.mark.parametrize("width,expected", [(-1, ""), (0, ""), (1, "…"), (2, "a…"), (3, "abc")])
def test_fit_text_keeps_existing_boundary_behavior(width, expected):
    assert fit_text("abc", width) == expected


def test_wrapping_and_width_allocation_keep_inputs_and_limits():
    assert wrapped_lines("", 0) == [""]
    assert wrapped_lines("abcd", 2) == ["ab", "cd"]
    assert wrapped_lines("á界", 1) == ["á", "界"]
    widths = {"IP": 10, "NAME": 20}
    result, overflow = shrink_widths(widths, {"IP": 10, "NAME": 5}, ["IP", "NAME"], 20, ["NAME"])
    assert widths == {"IP": 10, "NAME": 20}
    assert result == {"IP": 10, "NAME": 8} and not overflow
    result, overflow = shrink_widths(widths, {"IP": 10, "NAME": 5}, ["IP", "NAME"], 5, ["NAME"])
    assert result == {"IP": 10, "NAME": 5} and overflow
    result, overflow = shrink_widths(widths, {}, ["IP", "NAME"], None, [])
    assert result == widths and result is not widths and not overflow


@pytest.mark.parametrize("first", ["lanctl.core.terminal.text", "lanctl.core.layout"])
def test_clean_imports_hints_and_pickle_without_inverse_dependency(first, tmp_path):
    script = """
import importlib, pickle, sys, typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).name == '__init__.py'
assert 'lanctl.core.layout' not in sys.modules
assert 'lanctl.core.terminal.text' not in sys.modules
module = importlib.import_module(sys.argv[1])
if sys.argv[1] == 'lanctl.core.terminal.text':
    assert 'lanctl.core.layout' not in sys.modules
for name in ('fit_text', 'shrink_widths', 'wrapped_lines'):
    function = getattr(module, name)
    assert typing.get_type_hints(function)
    assert function.__module__ == 'lanctl.core.layout'
for name in ('fit_text', 'shrink_widths', 'wrapped_lines'):
    function = getattr(module, name)
    assert pickle.loads(pickle.dumps(function)) is function
old = importlib.import_module('lanctl.core.layout')
new = importlib.import_module('lanctl.core.terminal.text')
for name in ('fit_text', 'shrink_widths', 'wrapped_lines'):
    assert getattr(old, name) is getattr(new, name)
assert old.terminal_columns(type('Stream', (), {'isatty': lambda self: False})()) is None
assert old.terminal_rows(type('Stream', (), {'isatty': lambda self: False})()) is None
"""
    subprocess.run(
        [sys.executable, "-c", script, first],
        check=True,
        capture_output=True,
        timeout=10,
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")},
    )
