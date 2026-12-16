"""Help navigation controller; no command is executed."""

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import HelpCommand, ModalState


def make_tui(count=2):
    entries = [HelpCommand(f"fixture{i}", "Description", f"fixture{i}") for i in range(count)]
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("help", "Help", ["Commands", "Detail"], [[], []], items=entries)
    tui.command, tui.cursor, tui.messages = "old", 3, []
    tui.execute = Mock()
    return tui


def test_navigation_clamp_and_detail_scroll(monkeypatch):
    tui = make_tui()
    monkeypatch.setattr(main, "_help_command_detail", lambda entry: [entry.name])
    tui.modal.selected = 0
    tui._handle_modal_key("PGDN")
    assert tui.modal.selected == 1 and tui.modal.pages[1] == ["fixture1"]
    tui._handle_modal_key("ENTER")
    assert tui.modal.tab_index == 1 and tui.modal.scroll == 0
    tui._handle_modal_key("PGUP")
    assert tui.modal.scroll == -10
    tui._handle_modal_key("HOME")
    assert tui.modal.scroll == 0
    tui.execute.assert_not_called()


def test_detail_callable_is_captured_before_item_lookup(monkeypatch):
    tui = make_tui()
    original, replacement = Mock(return_value=["old"]), Mock(return_value=["new"])

    class Items(list):
        def __getitem__(self, index):
            monkeypatch.setattr(main, "_help_command_detail", replacement)
            return super().__getitem__(index)

    tui.modal.items = Items(tui.modal.items)
    monkeypatch.setattr(main, "_help_command_detail", original)
    tui._handle_modal_key("ENTER")
    assert tui.modal.pages[1] == ["old"]
    original.assert_called_once()
    replacement.assert_not_called()


def test_detail_failure_keeps_prior_mutations_only(monkeypatch):
    tui = make_tui()
    tui.modal.scroll = 7
    tui.modal.pages[1] = ["before"]
    monkeypatch.setattr(main, "_help_command_detail", Mock(side_effect=RuntimeError("fixture")))
    with pytest.raises(RuntimeError, match="fixture"):
        tui._handle_modal_key("DOWN")
    assert tui.modal.selected == 1 and tui.modal.pages[1] == ["before"] and tui.modal.scroll == 7


@pytest.mark.parametrize("tab", [0, 1])
def test_tab_prepares_command_without_execution(tab):
    tui = make_tui()
    tui.modal.tab_index = tab
    tui._handle_modal_key("TAB")
    assert tui.modal is None and tui.command == "fixture0 " and tui.cursor == len(tui.command)
    tui.execute.assert_not_called()


def test_invalid_pages_keep_existing_error_order(monkeypatch):
    tui = make_tui()
    tui.modal.pages = []
    detail = Mock(return_value=["detail"])
    monkeypatch.setattr(main, "_help_command_detail", detail)
    with pytest.raises(IndexError):
        tui._handle_modal_key("DOWN")
    assert tui.modal.selected == 1
    detail.assert_called_once()


def test_close_does_not_read_tabs_or_items():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    state = SimpleNamespace()
    tui.modal = state
    tui._handle_help_key(state, "F1")
    assert tui.modal is None


def test_controller_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.help_controller; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
