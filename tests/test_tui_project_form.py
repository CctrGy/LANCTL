"""Project form extraction keeps presentation and explicit input behavior."""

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


def modal(kind="project_create"):
    fields = [
        SettingField("name", "Name", "", "", "", description="Name description"),
        SettingField("path", "Path", "", "C:/fixture", "", description="Path description"),
        SettingField("note", "Note", "", "", "", description="Note description"),
    ]
    return ModalState(kind, "Project", ["Datos"], [[]], items=fields, editing=True)


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("kind", ["project_create", "project_edit"])
@pytest.mark.parametrize("width", [40, 53, 54, 80])
def test_form_rows_keep_selection_placeholders_and_state(languages, language, kind, width):
    state = modal(kind)
    state.selected = 1
    original = copy.deepcopy(state)
    with i18n.language_context(language):
        rows = main.LanctlTui._project_create_page(state, width)
    assert len([row for row in rows if row.startswith("◆")]) == 1
    assert any("(escribe un nombre)" in row for row in rows)
    assert any("C:/fixture" in row for row in rows)
    assert all(len(row) <= width for row in rows)
    assert state == original


def test_facade_resolves_callbacks_from_main(monkeypatch):
    fit = Mock(side_effect=lambda row, width: f"{width}:{row}")
    translate = Mock(return_value="translated sentinel")
    monkeypatch.setattr(main, "fit_text", fit)
    monkeypatch.setattr(main, "translate_label", translate)
    result = main.LanctlTui._project_create_page(modal(), 80)
    assert any("translated sentinel" in row for row in result)
    translate.assert_called_once_with("Name description")
    assert fit.call_count == len(result)


@pytest.mark.parametrize("selected,items", [(0, []), (3, None), (-4, None)])
def test_invalid_selection_preserves_index_error(selected, items):
    state = modal()
    state.selected = selected
    if items is not None:
        state.items = items
    with pytest.raises(IndexError):
        main.LanctlTui._project_create_page(state, 80)


@pytest.mark.parametrize("kind", ["project_create", "project_edit"])
def test_dispatcher_edits_discards_and_saves_only_explicitly(kind):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = modal(kind)
    tui.config = {"activeProject": "synthetic"}
    tui._submit_project_form = Mock()
    tui._manual_save = Mock()
    tui.show_project_manager = Mock()
    tui._action_for_key = lambda key: "save" if key == "CTRL_S" else None
    tui._handle_modal_key("x")
    assert tui.modal.items[0].value == "x"
    tui._handle_modal_key("TAB")
    assert tui.modal.selected == 1
    tui._handle_modal_key("ESC")
    tui.show_project_manager.assert_not_called()
    tui._handle_modal_key("ESC")
    tui.show_project_manager.assert_called_once()
    tui._submit_project_form.assert_not_called()
    tui._handle_key("CTRL_S")
    tui._submit_project_form.assert_called_once_with(tui.modal)
    tui._manual_save.assert_not_called()
    assert tui.config == {"activeProject": "synthetic"}


@pytest.mark.parametrize("kind", ["project_create", "project_edit"])
def test_enter_advances_then_submits_on_last_field(kind):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = modal(kind)
    tui._submit_project_form = Mock()
    tui._handle_modal_key("ENTER")
    assert tui.modal.selected == 1
    tui._submit_project_form.assert_not_called()
    tui.modal.selected = len(tui.modal.items) - 1
    tui._handle_modal_key("ENTER")
    tui._submit_project_form.assert_called_once_with(tui.modal)


def test_canonical_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.project_form; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
