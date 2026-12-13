"""History is a presentation flow: restoring a command never executes or saves it."""

from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui.main import LanctlTui
from lanctl.shared import i18n


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("history", [[], ["list --all", "project save"]])
def test_history_modal_preserves_context_and_only_restores_prompt(
    tmp_path, monkeypatch, language, history
):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)
    tui = LanctlTui.__new__(LanctlTui)
    tui.command_history = list(history)
    tui.command = "unsent command"
    tui.cursor = len(tui.command)
    tui.modal = None
    tui.messages = []
    tui._last_screen_lines = ["inventory background"]
    tui.view_state = "inventory"
    tui._manual_save = Mock(side_effect=AssertionError("history must not save"))
    tui.execute = Mock(side_effect=AssertionError("history must not execute"))
    with i18n.language_context(language):
        tui.show_command_history()
        assert tui.modal.background == ["inventory background"]
        assert tui.modal.pages[0] is not tui.command_history
        if history:
            tui._handle_modal_key("UP")
            tui._handle_modal_key("ENTER")
            assert tui.modal is None
            assert tui.command == "list --all" and tui.cursor == len("list --all")
        else:
            expected = "No hay comandos" if language == "es" else "No commands"
            assert expected in tui.modal.page[0]
            tui._handle_modal_key("ENTER")
            assert tui.modal is not None
            assert tui.command == "unsent command"
        tui.show_command_history()
        before_close = tui.command
        tui._handle_modal_key("ESC")
    assert tui.modal is None and tui.command == before_close
    assert tui.view_state == "inventory" and tui.command_history == history
    tui._manual_save.assert_not_called()
    tui.execute.assert_not_called()
