"""Settings keyboard routing; configuration and remote actions are simulated."""

import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState


def make_tui():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("settings", "Settings", ["GENERAL", "EXIT"], [[], []], selected=3)
    tui._handle_settings_exit_key = Mock()
    tui._open_settings_exit = Mock()
    tui.show_remote_users = Mock()
    tui._save_settings = Mock()
    tui._action_for_key = lambda key: "save" if key == "CTRL_S" else None
    return tui


def test_exit_tab_skips_editor_and_translation(monkeypatch):
    tui = make_tui()
    tui.modal.tab_index = 1

    class Trap:
        def __getattribute__(self, name):
            if name == "__class__":
                return object.__getattribute__(self, name)
            raise AssertionError("editor must not be accessed")

    trap = Trap()
    assert not isinstance(trap, str)
    with pytest.raises(AssertionError, match="editor must not be accessed"):
        trap.handle_key
    translation = Mock(side_effect=AssertionError("translation must not run"))
    monkeypatch.setattr(main, "SettingsEditor", trap)
    monkeypatch.setattr(main, "t", translation)
    tui._handle_modal_key("ENTER")
    tui._handle_settings_exit_key.assert_called_once_with(tui.modal, "ENTER")
    translation.assert_not_called()
    tui.modal.tab_index = 0
    with pytest.raises(AssertionError, match="editor must not be accessed"):
        tui._handle_modal_key("ENTER")
    translation.assert_not_called()


def test_entering_exit_preserves_previous_tab_and_late_translation(monkeypatch):
    tui = make_tui()
    translated = Mock(return_value="updated fixture")

    class Editor:
        @staticmethod
        def handle_key(modal, key, close, open_remote_users):
            modal.tab_index = 1
            monkeypatch.setattr(main, "t", translated)

    monkeypatch.setattr(main, "SettingsEditor", Editor)
    tui._handle_modal_key("RIGHT")
    assert tui.modal.tab_selections[-1] == 0 and tui.modal.selected == 0
    assert tui.modal.footer == "updated fixture"
    translated.assert_called_once()


def test_callbacks_keep_late_close_and_captured_remote(monkeypatch):
    tui = make_tui()
    captured = {}
    original_remote = tui.show_remote_users

    class Editor:
        @staticmethod
        def handle_key(modal, key, close, open_remote_users):
            captured.update(close=close, remote=open_remote_users)

    monkeypatch.setattr(main, "SettingsEditor", Editor)
    tui._handle_modal_key("z")
    replacement_close, replacement_remote = Mock(), Mock()
    tui._open_settings_exit, tui.show_remote_users = replacement_close, replacement_remote
    captured["close"]()
    captured["remote"]()
    replacement_close.assert_called_once_with(tui.modal)
    original_remote.assert_called_once()
    replacement_remote.assert_not_called()


def test_translation_failure_preserves_prior_state(monkeypatch):
    tui = make_tui()

    class Editor:
        @staticmethod
        def handle_key(modal, key, close, open_remote_users):
            modal.tab_index = 1

    monkeypatch.setattr(main, "SettingsEditor", Editor)
    monkeypatch.setattr(main, "t", Mock(side_effect=RuntimeError("fixture")))
    with pytest.raises(RuntimeError, match="fixture"):
        tui._handle_modal_key("RIGHT")
    assert tui.modal.tab_selections[-1] == 0 and tui.modal.selected == 0


def test_invalid_tab_and_empty_tabs_keep_existing_order(monkeypatch):
    tui = make_tui()
    editor = Mock()
    monkeypatch.setattr(main, "SettingsEditor", editor)
    tui.modal.tab_index = 9
    with pytest.raises(IndexError):
        tui._handle_modal_key("z")
    editor.handle_key.assert_not_called()
    tui.modal.tabs = []
    tui._handle_modal_key("z")
    editor.handle_key.assert_called_once()


def test_ctrl_s_remains_intercepted_by_dispatcher():
    tui = make_tui()
    tui._handle_key("CTRL_S")
    tui._save_settings.assert_called_once_with(tui.modal)


def test_controller_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.settings_controller; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
