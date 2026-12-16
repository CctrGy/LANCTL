"""Project switching retains explicit save, discard and failure behavior."""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main, project_switch
from lanctl.apps.ip.interfaces.tui.modal import ModalState
from lanctl.core.projects import save_policy
from lanctl.shared import i18n


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def tui_with_modal():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState(
        "project_switch",
        "Switch",
        ["Switch"],
        [["Save", "Discard", "Cancel"]],
        items=["save", "discard", "cancel"],
    )
    tui.pending_project_path = "synthetic-target"
    tui.config = {"activeProject": "synthetic-current"}
    tui.show_project_manager = Mock()
    tui._activate_project_path = Mock()
    return tui


@pytest.mark.parametrize("language", ["en", "es"])
def test_modal_uses_real_language_resources_and_callback_order(languages, language):
    events = []

    def get_modal():
        events.append("modal")
        return ModalState

    def get_t():
        events.append("t")
        return main.t

    with i18n.language_context(language):
        state = project_switch.project_switch_modal(get_modal_type=get_modal, get_t=get_t)
    assert state.kind == "project_switch" and state.items == ["save", "discard", "cancel"]
    assert events == ["modal", "t", "t", "t", "t", "t", "t"]


@pytest.mark.parametrize("selected", [0, 1, 2])
def test_dispatcher_save_discard_cancel(monkeypatch, selected):
    tui = tui_with_modal()
    tui.modal.selected = selected
    save = Mock()
    monkeypatch.setattr(save_policy, "save_active_project", save)
    tui._handle_modal_key("ENTER")
    if selected == 0:
        save.assert_called_once_with(save_policy.SaveTrigger.CHANGE, force=True)
        tui._activate_project_path.assert_called_once_with(
            "synthetic-target", discard_changes=False
        )
    elif selected == 1:
        save.assert_not_called()
        tui._activate_project_path.assert_called_once_with("synthetic-target", discard_changes=True)
    else:
        save.assert_not_called()
        tui._activate_project_path.assert_not_called()
        tui.show_project_manager.assert_called_once()
    assert tui.pending_project_path is None and tui.config == {"activeProject": "synthetic-current"}


@pytest.mark.parametrize("error_type", [OSError, RuntimeError, ValueError, sqlite3.DatabaseError])
def test_caught_save_failure_restores_target_without_activation(monkeypatch, error_type):
    tui = tui_with_modal()
    monkeypatch.setattr(
        save_policy, "save_active_project", Mock(side_effect=error_type("synthetic failure"))
    )
    tui._handle_modal_key("ENTER")
    assert tui.pending_project_path == "synthetic-target"
    assert "synthetic failure" in tui.modal.footer
    tui._activate_project_path.assert_not_called()


def test_import_and_translation_failure_preserve_original_order():
    tui = tui_with_modal()
    state = tui.modal

    def import_failure():
        raise ImportError("synthetic import")

    with pytest.raises(ImportError, match="synthetic import"):
        project_switch.handle_project_switch(
            tui,
            state,
            "ENTER",
            get_save=import_failure,
            get_database_error=lambda: sqlite3.DatabaseError,
            get_t=lambda: main.t,
        )
    assert tui.pending_project_path is None
    tui._activate_project_path.assert_not_called()

    tui.pending_project_path = "synthetic-target"

    def save_failure(*args, **kwargs):
        raise OSError("synthetic disk")

    def bad_translation():
        raise RuntimeError("synthetic translation")

    with pytest.raises(RuntimeError, match="synthetic translation"):
        project_switch.handle_project_switch(
            tui,
            state,
            "ENTER",
            get_save=lambda: (save_policy.SaveTrigger, save_failure),
            get_database_error=lambda: sqlite3.DatabaseError,
            get_t=bad_translation,
        )
    assert tui.pending_project_path is None
    tui._activate_project_path.assert_not_called()


def test_navigation_invalid_selection_and_escape(monkeypatch):
    tui = tui_with_modal()
    save = Mock()
    monkeypatch.setattr(save_policy, "save_active_project", save)
    tui._handle_modal_key("UP")
    assert tui.modal.selected == 2
    tui._handle_modal_key("z")
    assert tui.pending_project_path == "synthetic-target"
    tui.modal.selected = 9
    with pytest.raises(IndexError):
        tui._handle_modal_key("ENTER")
    assert tui.pending_project_path == "synthetic-target"
    tui._handle_modal_key("ESC")
    assert tui.pending_project_path is None
    tui.show_project_manager.assert_called_once()
    save.assert_not_called()


def test_missing_target_and_uncaught_save_error(monkeypatch):
    tui = tui_with_modal()
    tui.pending_project_path = None
    tui._handle_modal_key("ENTER")
    tui.show_project_manager.assert_called_once()
    tui._activate_project_path.assert_not_called()
    tui.pending_project_path = "synthetic-target"
    monkeypatch.setattr(
        save_policy, "save_active_project", Mock(side_effect=LookupError("synthetic uncaught"))
    )
    with pytest.raises(LookupError, match="synthetic uncaught"):
        tui._handle_modal_key("ENTER")
    assert tui.pending_project_path is None
    tui._activate_project_path.assert_not_called()


def test_canonical_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.project_switch; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
