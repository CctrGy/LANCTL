"""Terminal dimensions keep lazy layout dependency lookup and legacy facades."""

import inspect
import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.core import layout


@pytest.mark.parametrize(
    "name,minimum,fallback", [("terminal_columns", 20, 91), ("terminal_rows", 6, 19)]
)
def test_non_tty_and_viewport_are_lazy(monkeypatch, name, minimum, fallback):
    viewport = Mock(return_value=(4, 3))
    size = Mock(side_effect=AssertionError("fallback must stay lazy"))
    monkeypatch.setattr(layout, "_windows_viewport", viewport)
    monkeypatch.setattr(layout, "shutil", SimpleNamespace(get_terminal_size=size))
    fn = getattr(layout, name)
    assert fn(SimpleNamespace(isatty=lambda: False), fallback) is None
    viewport.assert_not_called()
    assert fn(SimpleNamespace(isatty=lambda: True), fallback) == minimum
    size.assert_not_called()


@pytest.mark.parametrize(
    "name,expected,expected_fallback",
    [("terminal_columns", 77, (91, 24)), ("terminal_rows", 33, (120, 19))],
)
def test_rebindings_during_isatty_and_viewport_are_observed(
    monkeypatch, name, expected, expected_fallback
):
    events = []

    def size(*, fallback):
        events.append(("size", fallback))
        return SimpleNamespace(columns=77, lines=33)

    def viewport(stream):
        events.append("viewport")
        monkeypatch.setattr(layout, "shutil", SimpleNamespace(get_terminal_size=size))
        return None

    def isatty():
        events.append("isatty")
        monkeypatch.setattr(layout, "_windows_viewport", viewport)
        return True

    stream = SimpleNamespace(isatty=isatty)
    monkeypatch.setattr(layout, "sys", SimpleNamespace(stdout=stream))
    monkeypatch.setattr(layout, "_windows_viewport", Mock(side_effect=AssertionError("stale")))
    monkeypatch.setattr(layout, "shutil", SimpleNamespace(get_terminal_size=Mock()))
    fallback = 91 if name == "terminal_columns" else 19
    assert getattr(layout, name)(None, fallback) == expected
    assert events == ["isatty", "viewport", ("size", expected_fallback)]


@pytest.mark.parametrize(
    "name,signature",
    [
        ("terminal_columns", "(stream=None, fallback: 'int' = 120) -> 'int | None'"),
        ("terminal_rows", "(stream=None, fallback: 'int' = 24) -> 'int | None'"),
    ],
)
def test_facade_metadata_and_pickle(name, signature):
    fn = getattr(layout, name)
    assert str(inspect.signature(fn)) == signature
    assert fn.__module__ == "lanctl.core.layout" and fn.__qualname__ == name
    assert typing.get_type_hints(fn) == {"fallback": int, "return": int | None}
    assert fn.__doc__ and pickle.loads(pickle.dumps(fn)) is fn


def test_canonical_import_does_not_load_layout_or_device(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.core.terminal.dimensions; "
        "assert 'lanctl.core.layout' not in sys.modules; "
        "assert 'lanctl.apps.ip.domain.models.device' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
