"""Settings exit presentation retains change counts and explicit actions."""

import copy
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState, SettingField
from lanctl.shared import i18n


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def modal():
    fields = [
        SettingField("a", "A", "", "one", "one"),
        SettingField("b", "B", "", "changed", "old"),
        SettingField("c", "C", "", "same", "same", visible="shown", original_visible="hidden"),
        SettingField("d", "D", "", "changed", "old", visible="shown", original_visible="hidden"),
    ]
    return ModalState("settings", "Settings", ["GENERAL", "EXIT"], [[], []], items=fields)


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("selected", [0, 1, 2, -1, 9])
def test_rows_count_changes_once_and_preserve_state(languages, language, selected):
    state = modal()
    state.selected = selected
    original = copy.deepcopy(state)
    with i18n.language_context(language):
        rows = main.LanctlTui._settings_exit_page(state)
    assert "3" in rows[1]
    assert sum("▶" in row for row in rows) == int(selected in (0, 1, 2))
    assert state == original


def test_translation_callback_is_resolved_from_main(monkeypatch):
    translate = Mock(side_effect=lambda key, **kwargs: key + str(kwargs))
    monkeypatch.setattr(main, "t", translate)
    result = main.LanctlTui._settings_exit_page(modal())
    assert len(result) == 8
    assert translate.call_count == 5
    assert any(call.kwargs == {"value0": "3"} for call in translate.call_args_list)


@pytest.mark.parametrize("choice", ["save", "discard", "return"])
def test_dispatcher_exit_choices_and_explicit_save(choice):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = modal()
    tui.config = {"activeProject": "synthetic"}
    tui.messages = []
    tui._save_settings = Mock()
    tui.show_remote_users = Mock()
    tui._action_for_key = lambda key: "save" if key == "CTRL_S" else None
    tui._handle_modal_key("TAB")
    assert tui.modal.editing
    tui._handle_modal_key("ESC")
    assert not tui.modal.editing and tui.modal.tab_index == 0
    tui._handle_modal_key("ESC")
    assert tui.modal.tabs[tui.modal.tab_index] == "EXIT"
    state = tui.modal
    assert tui._modal_page(state)
    tui._save_settings.assert_not_called()
    if choice == "discard":
        tui._handle_modal_key("DOWN")
    elif choice == "return":
        tui._handle_modal_key("UP")
    tui._handle_modal_key("ENTER")
    if choice == "save":
        tui._save_settings.assert_called_once_with(state)
    elif choice == "discard":
        assert tui.modal is None
        tui._save_settings.assert_not_called()
    else:
        assert tui.modal.tab_index == 0
        tui._save_settings.assert_not_called()
    tui.modal = state
    tui._save_settings.reset_mock()
    tui._handle_key("CTRL_S")
    tui._save_settings.assert_called_once_with(state)
    assert tui.config == {"activeProject": "synthetic"}


def test_canonical_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.settings_exit; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
