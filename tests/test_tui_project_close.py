"""Project close flow preserves explicit decisions and failure ordering."""

import copy
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main, project_close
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
    tui.running = True
    tui.messages = []
    tui.config = {"activeProject": "synthetic"}
    tui.modal = ModalState(
        "project_close", "Close", ["Close"], [["Save", "Discard"]], items=["save", "discard"]
    )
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
        state = project_close.project_close_modal(get_modal_type=get_modal, get_t=get_t)
    assert state.kind == "project_close" and state.items == ["save", "discard"]
    assert events == ["modal", "t", "t", "t", "t", "t"]


@pytest.mark.parametrize(
    "key,expected", [("ENTER", "save"), ("s", "save"), ("Y", "save"), ("n", "discard")]
)
def test_dispatcher_records_only_explicit_decision(monkeypatch, key, expected):
    tui = tui_with_modal()
    record = Mock()
    monkeypatch.setattr(save_policy, "remember_close_answer", record)
    tui._handle_modal_key(key)
    record.assert_called_once_with(expected)
    assert tui.modal is None and not tui.running
    assert tui.config == {"activeProject": "synthetic"}


def test_navigation_cancel_and_ignored_key_do_not_save(monkeypatch):
    tui = tui_with_modal()
    record = Mock()
    monkeypatch.setattr(save_policy, "remember_close_answer", record)
    tui._handle_modal_key("DOWN")
    assert tui.modal.selected == 1
    before = copy.deepcopy(tui.modal)
    tui._handle_modal_key("z")
    assert tui.modal == before and tui.running
    tui._handle_modal_key("ESC")
    assert tui.modal is None and tui.running
    record.assert_not_called()


def test_remember_failure_and_invalid_selection_leave_close_open(monkeypatch):
    tui = tui_with_modal()
    state = tui.modal
    record = Mock(side_effect=RuntimeError("synthetic remember failure"))
    monkeypatch.setattr(save_policy, "remember_close_answer", record)
    with pytest.raises(RuntimeError, match="synthetic remember failure"):
        tui._handle_modal_key("ENTER")
    assert tui.modal is state and tui.running
    state.selected = 9
    with pytest.raises(IndexError):
        tui._handle_modal_key("ENTER")
    assert tui.modal is state and tui.running
    assert record.call_count == 1


def test_remember_lookup_precedes_invalid_selection_and_is_lazy():
    tui = tui_with_modal()
    state = tui.modal
    events = []

    def get_remember():
        events.append("lookup")
        return lambda value: events.append(value)

    project_close.handle_project_close(
        tui, state, "z", get_t=lambda: main.t, get_remember=get_remember
    )
    assert events == []
    state.selected = 9
    with pytest.raises(IndexError):
        project_close.handle_project_close(
            tui, state, "ENTER", get_t=lambda: main.t, get_remember=get_remember
        )
    assert events == ["lookup"] and tui.modal is state and tui.running


@pytest.mark.parametrize(
    "mode,active,dirty,expect_modal",
    [
        ("manual", "x", True, False),
        ("manual.consultToClose", "", True, False),
        ("manual.consultToClose", "x", False, False),
        ("manual.consultToClose", "x", True, True),
    ],
)
def test_begin_close_keeps_policy(monkeypatch, mode, active, dirty, expect_modal):
    tui = tui_with_modal()
    tui.modal = None
    tui._last_screen_lines = ["background"]
    monkeypatch.setattr(
        main, "load_config", lambda: {"projectSaveMode": mode, "activeProject": active}
    )
    monkeypatch.setattr(save_policy, "workspace_is_dirty", lambda _: dirty)
    tui._begin_close()
    assert (tui.modal is not None) == expect_modal
    assert tui.running == expect_modal
    if expect_modal:
        assert tui.modal.background == ["background"]


def test_canonical_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.project_close; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
