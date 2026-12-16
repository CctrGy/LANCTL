"""Ports tab navigation with synthetic modal and no scan or persistence."""

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState


def make_tui(editing=False):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState(
        "info", "Info", ["Identidad", "Puertos"], [[], ["port 22"]], tab_index=1, editing=editing
    )
    return tui


@pytest.mark.parametrize(
    "key,expected", [("UP", -1), ("DOWN", 1), ("PGUP", -10), ("PGDN", 10), ("ignored", 0)]
)
def test_scroll_and_ignored_keys_are_not_clamped(key, expected):
    tui = make_tui()
    tui._handle_modal_key(key)
    assert tui.modal.scroll == expected


@pytest.mark.parametrize("editing", [False, True])
@pytest.mark.parametrize("key", ["ESC", "F2"])
def test_close_ports_without_scan_or_save(editing, key):
    tui = make_tui(editing)
    tui.database = Mock()
    tui._handle_modal_key(key)
    assert tui.modal is None
    tui.database.assert_not_called()


def test_f2_without_editing_does_not_read_tabs():
    tui = main.LanctlTui.__new__(main.LanctlTui)

    class Trap:
        def __getitem__(self, index):
            raise AssertionError("tab must not be read")

    state = SimpleNamespace(editing=False, tabs=Trap(), tab_index=0)
    tui.modal = state
    tui._handle_info_key(state, "F2")
    assert tui.modal is None


@pytest.mark.parametrize("key,delta", [("LEFT", -1), ("RIGHT", 1)])
def test_change_tab_exception_propagates(key, delta):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    state = SimpleNamespace(
        editing=True,
        tabs=["Puertos"],
        tab_index=0,
        change_tab=Mock(side_effect=RuntimeError("fixture")),
    )
    tui.modal = state
    with pytest.raises(RuntimeError, match="fixture"):
        tui._handle_info_key(state, key)
    state.change_tab.assert_called_once_with(delta)


def test_invalid_tab_lookup_remains_visible():
    tui = make_tui(editing=True)
    tui.modal.tab_index = 9
    with pytest.raises(IndexError):
        tui._handle_info_key(tui.modal, "DOWN")


def test_module_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.info_ports; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
