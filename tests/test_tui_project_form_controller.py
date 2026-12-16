"""Project form keyboard controller with simulated submit and manager."""

import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState, SettingField


def make_tui(kind="project_create"):
    fields = [
        SettingField("name", "Name", "", "old", "old"),
        SettingField("path", "Path", "", "fixture", "fixture"),
    ]
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState(kind, "Project", ["Datos"], [[]], items=fields, editing=True)
    tui.show_project_manager = Mock()
    tui._submit_project_form = Mock()
    tui._action_for_key = lambda key: "save" if key == "CTRL_S" else None
    return tui


@pytest.mark.parametrize("kind", ["project_create", "project_edit"])
def test_dirty_double_escape_and_any_other_key_clear_warning(kind):
    tui = make_tui(kind)
    tui.modal.items[0].value = "changed"
    tui._handle_modal_key("ESC")
    assert tui.modal.tab_selections[-2] == 1
    tui.show_project_manager.assert_not_called()
    tui._handle_modal_key("TAB")
    assert -2 not in tui.modal.tab_selections and tui.modal.selected == 1
    tui._handle_modal_key("ESC")
    tui._handle_modal_key("ESC")
    tui.show_project_manager.assert_called_once()
    tui._submit_project_form.assert_not_called()


@pytest.mark.parametrize("kind", ["project_create", "project_edit"])
def test_editing_enter_and_ctrl_s_only_submit_when_requested(kind):
    tui = make_tui(kind)
    tui.modal.editor_fresh = True
    tui._handle_modal_key("z")
    assert tui.modal.items[0].value == "z" and not tui.modal.editor_fresh
    tui._handle_modal_key("x")
    tui._handle_modal_key("BACKSPACE")
    assert tui.modal.items[0].value == "z"
    tui._handle_modal_key("DELETE")
    assert tui.modal.items[0].value == ""
    tui._handle_modal_key("ENTER")
    assert tui.modal.selected == 1 and tui.modal.editor_fresh
    tui._handle_modal_key("ENTER")
    tui._submit_project_form.assert_called_once_with(tui.modal)
    tui._submit_project_form.reset_mock()
    tui._handle_key("CTRL_S")
    tui._submit_project_form.assert_called_once_with(tui.modal)


def test_invalid_empty_and_selection_errors_are_unchanged():
    tui = make_tui()
    tui.modal.items = []
    with pytest.raises(ZeroDivisionError):
        tui._handle_modal_key("DOWN")
    with pytest.raises(IndexError):
        tui._handle_modal_key("ignored")
    tui.modal.items = [SettingField("a", "A", "", "", "")]
    tui.modal.selected = 9
    with pytest.raises(IndexError):
        tui._handle_modal_key("ignored")


def test_short_circuit_and_deferred_translation(monkeypatch):
    tui = make_tui()
    translate = Mock(return_value="updated fixture")

    class Changed:
        def __ne__(self, other):
            monkeypatch.setattr(main, "t", translate)
            return True

    class MustNotCompare:
        def __ne__(self, other):
            raise AssertionError("any must stop on first changed field")

    tui.modal.items[0].value = Changed()
    tui.modal.items[1].value = MustNotCompare()
    tui._handle_modal_key("ESC")
    assert tui.modal.footer == "updated fixture"
    translate.assert_called_once()


@pytest.mark.parametrize("stage", ["manager", "submit"])
def test_action_failures_propagate(stage):
    tui = make_tui()
    action = tui.show_project_manager if stage == "manager" else tui._submit_project_form
    action.side_effect = RuntimeError("synthetic failure")
    if stage == "submit":
        tui.modal.selected = 1
    with pytest.raises(RuntimeError, match="synthetic failure"):
        tui._handle_modal_key("ESC" if stage == "manager" else "ENTER")


def test_controller_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.project_form_controller; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
