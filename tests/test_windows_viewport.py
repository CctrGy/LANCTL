"""Win32 adapter fixtures never call the host's console APIs."""

import ctypes
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.core import layout
from lanctl.core.terminal import windows_viewport as native


@pytest.fixture
def console(monkeypatch):
    stdout = SimpleNamespace(isatty=lambda: True)
    stderr = SimpleNamespace(isatty=lambda: True)
    kernel = SimpleNamespace(GetStdHandle=Mock(return_value=1234))

    def info(handle, pointer):
        assert handle == 1234
        value = pointer._obj
        value.size.x, value.size.y = 200, 500
        value.window.left, value.window.top = 11, 13
        value.window.right, value.window.bottom = 90, 36
        return 1

    kernel.GetConsoleScreenBufferInfo = Mock(side_effect=info)
    fake = SimpleNamespace(
        Structure=ctypes.Structure,
        c_short=ctypes.c_short,
        c_ushort=ctypes.c_ushort,
        byref=ctypes.byref,
        windll=SimpleNamespace(kernel32=kernel),
    )
    monkeypatch.setattr(native, "ctypes", fake)
    monkeypatch.setattr(native, "os", SimpleNamespace(name="nt"))
    monkeypatch.setattr(native, "sys", SimpleNamespace(stdout=stdout, stderr=stderr))
    return stdout, stderr, kernel


@pytest.mark.parametrize("which,handle_id", [(0, -11), (1, -12)])
def test_visible_window_ignores_larger_buffer(console, which, handle_id):
    stream = console[which]
    assert native._windows_viewport(stream) == (80, 24)
    console[2].GetStdHandle.assert_called_once_with(handle_id)


def test_no_console_calls_for_non_windows_or_non_tty(console, monkeypatch):
    assert native._windows_viewport(SimpleNamespace(isatty=lambda: False)) is None
    monkeypatch.setattr(native, "os", SimpleNamespace(name="posix"))
    assert native._windows_viewport(console[0]) is None
    console[2].GetStdHandle.assert_not_called()


def test_false_console_result_returns_none(console):
    console[2].GetConsoleScreenBufferInfo.side_effect = None
    console[2].GetConsoleScreenBufferInfo.return_value = 0
    assert native._windows_viewport(console[0]) is None


@pytest.mark.parametrize("method", ["GetStdHandle", "GetConsoleScreenBufferInfo"])
@pytest.mark.parametrize("error", [AttributeError, OSError, ValueError])
def test_previous_exception_fallback_remains(console, method, error):
    getattr(console[2], method).side_effect = error("fixture failure")
    assert native._windows_viewport(console[0]) is None


def test_public_dimension_policy_keeps_legacy_substitution(monkeypatch):
    stream = SimpleNamespace(isatty=lambda: True)
    helper = Mock(return_value=(2, 1))
    monkeypatch.setattr(layout, "_windows_viewport", helper)
    assert layout.terminal_columns(stream) == 20
    assert layout.terminal_rows(stream) == 6
    helper.return_value = None
    size = Mock(return_value=os.terminal_size((77, 33)))
    monkeypatch.setattr(layout.shutil, "get_terminal_size", size)
    assert layout.terminal_columns(stream, fallback=91) == 77
    size.assert_called_with(fallback=(91, 24))
    assert layout.terminal_rows(stream, fallback=19) == 33
    size.assert_called_with(fallback=(120, 19))
    helper.reset_mock()
    assert layout.terminal_columns(SimpleNamespace(isatty=lambda: False)) is None
    assert layout.terminal_rows(SimpleNamespace(isatty=lambda: False)) is None
    helper.assert_not_called()


@pytest.mark.parametrize("first", ["canonical-only", "canonical", "legacy"])
def test_clean_imports_and_function_contract(tmp_path, first):
    code = r"""
import importlib,inspect,pickle,sys,typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).name=='__init__.py'
old_name='lanctl.core.layout'
new_name='lanctl.core.terminal.windows_viewport'
assert old_name not in sys.modules and new_name not in sys.modules
first=sys.argv[1]
module=importlib.import_module(old_name if first=='legacy' else new_name)
if first=='canonical-only':
    assert old_name not in sys.modules
function=module._windows_viewport
assert typing.get_type_hints(function)
assert function.__module__==old_name and function.__qualname__=='_windows_viewport'
if first=='canonical-only':
    assert old_name not in sys.modules
old=importlib.import_module(old_name)
new=importlib.import_module(new_name)
assert old._windows_viewport is new._windows_viewport
assert old.ctypes is new.ctypes and old.os is new.os and old.sys is new.sys
assert pickle.loads(pickle.dumps(function)) is function
assert inspect.signature(function)==inspect.signature(old._windows_viewport)
assert function(type('Stream',(),{'isatty':lambda self:False})()) is None
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(Path(__file__).resolve().parents[1] / "src"), env.get("PYTHONPATH", "")]
    )
    result = subprocess.run(
        [sys.executable, "-c", code, first],
        cwd=tmp_path,
        env=env,
        check=False,
        capture_output=True,
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
