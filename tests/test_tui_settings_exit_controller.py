"""Settings exit control with synthetic state and simulated saving."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState, SettingField


def make_tui():
    fields = [SettingField("a", "A", "", "one", "one")]
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("settings", "Settings", ["GENERAL", "EXIT"], [[], []], items=fields)
    tui._settings_field_indices = Mock(return_value=[0])
    tui._save_settings = Mock()
    tui.messages = []
    return tui


def test_open_editing_is_noop_and_missing_exit_remembers_tab():
    tui = make_tui()
    tui.modal.editing = True
    tui._open_settings_exit(tui.modal)
    assert tui.modal.tab_selections == {} and tui.modal.tab_index == 0
    tui.modal.editing = False
    tui.modal.tabs = ["GENERAL"]
    with pytest.raises(ValueError):
        tui._open_settings_exit(tui.modal)
    assert tui.modal.tab_selections[-1] == 0 and tui.modal.tab_index == 0


def test_leave_get_default_is_evaluated_even_if_index_is_remembered():
    tui = make_tui()

    class BadIndex:
        def __sub__(self, value):
            raise RuntimeError("default fixture")

    tui.modal.tab_index = BadIndex()
    tui.modal.tab_selections[-1] = 0
    with pytest.raises(RuntimeError, match="default fixture"):
        tui._leave_settings_exit(tui.modal)
    tui._settings_field_indices.assert_not_called()


def test_translation_rebinding_at_exit_and_return(monkeypatch):
    tui = make_tui()
    translated = Mock(return_value="updated fixture")

    class Tabs(list):
        def index(self, value):
            monkeypatch.setattr(main, "t", translated)
            return super().index(value)

    tui.modal.tabs = Tabs(tui.modal.tabs)
    tui._open_settings_exit(tui.modal)
    assert tui.modal.footer == "updated fixture"
    translated.assert_called_once()
    later = Mock(return_value="later fixture")

    def indices(modal):
        monkeypatch.setattr(main, "t", later)
        return [0]

    tui._settings_field_indices = indices
    tui._leave_settings_exit(tui.modal)
    assert tui.modal.footer == "later fixture" and tui.modal.selected == 0
    later.assert_called_once()


@pytest.mark.parametrize(
    "key,selected,action",
    [
        ("ENTER", 0, "save"),
        ("ENTER", 1, "discard"),
        ("ENTER", 2, "leave"),
        ("ESC", 0, "leave"),
        ("ENTER", 9, "leave"),
    ],
)
def test_actions_preserve_self_patchpoints(key, selected, action):
    tui = make_tui()
    state = tui.modal
    state.selected = selected
    tui._leave_settings_exit = Mock()
    tui._handle_settings_exit_key(state, key)
    if action == "save":
        tui._save_settings.assert_called_once_with(state)
    elif action == "discard":
        assert tui.modal is None and tui.messages == ["SETTINGS: cambios descartados."]
    else:
        tui._leave_settings_exit.assert_called_once_with(state)


@pytest.mark.parametrize("key,expected", [("UP", 2), ("DOWN", 1)])
def test_navigation_wraps_modulo_three(key, expected):
    tui = make_tui()
    tui._handle_settings_exit_key(tui.modal, key)
    assert tui.modal.selected == expected


def test_translation_error_after_state_changes(monkeypatch):
    tui = make_tui()
    monkeypatch.setattr(main, "t", Mock(side_effect=RuntimeError("fixture")))
    with pytest.raises(RuntimeError, match="fixture"):
        tui._open_settings_exit(tui.modal)
    assert tui.modal.tab_index == 1 and tui.modal.selected == 0 and tui.modal.scroll == 0


def test_facade_hints_and_pickle():
    for name in ("_open_settings_exit", "_leave_settings_exit", "_handle_settings_exit_key"):
        fn = getattr(main.LanctlTui, name)
        assert typing.get_type_hints(fn)["return"] is type(None)
        assert pickle.loads(pickle.dumps(fn)) is fn


def test_controller_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.settings_exit_controller; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
