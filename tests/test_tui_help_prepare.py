"""Preparation from help, with synthetic commands and no execution."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import HelpCommand, ModalState


def make_tui():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState(
        "help",
        "Help",
        ["Commands", "Detail"],
        [[], []],
        items=[HelpCommand("fixture", "desc", "usage")],
    )
    tui.command, tui.cursor, tui.messages = "old", 3, ["old message"]
    tui.execute = Mock()
    return tui


def test_prepare_sets_command_cursor_message_and_does_not_execute():
    tui = make_tui()
    tui._prepare_help_command(tui.modal)
    assert tui.command == "fixture " and tui.cursor == 8 and tui.modal is None
    assert tui.messages and "fixture" in tui.messages[0]
    tui.execute.assert_not_called()


def test_translation_lookup_after_first_name_and_before_second(monkeypatch):
    tui = make_tui()
    first = Mock(return_value="first translation")
    selected = Mock(return_value="selected translation")
    later = Mock(return_value="late translation")

    class Entry:
        calls = 0

        @property
        def name(self):
            self.calls += 1
            if self.calls == 1:
                monkeypatch.setattr(main, "t", selected)
                return "first"
            monkeypatch.setattr(main, "t", later)
            return "second"

    tui.modal.items = [Entry()]
    monkeypatch.setattr(main, "t", first)
    tui._prepare_help_command(tui.modal)
    assert tui.command == "first " and tui.cursor == 6 and tui.messages == ["selected translation"]
    selected.assert_called_once_with(
        "LANCTL.UI.MESSAGE.COMMAND_PREPARED_VALUE_COMPLETE_ITS_ARGUMENTS_AND_PRESS_ENTER",
        value0="second",
    )
    first.assert_not_called()
    later.assert_not_called()


def test_translation_failure_leaves_partial_state(monkeypatch):
    tui = make_tui()
    monkeypatch.setattr(main, "t", Mock(side_effect=RuntimeError("fixture")))
    with pytest.raises(RuntimeError, match="fixture"):
        tui._prepare_help_command(tui.modal)
    assert tui.command == "fixture " and tui.cursor == 8 and tui.modal is None
    assert tui.messages == ["old message"]


@pytest.mark.parametrize("failed", ["command", "cursor", "modal", "messages"])
def test_assignment_failures_propagate_with_prior_effects(failed):
    class Target:
        def __init__(self):
            object.__setattr__(self, "events", [])
            object.__setattr__(self, "fail", failed)

        def __setattr__(self, name, value):
            self.events.append(name)
            if name == self.fail:
                raise RuntimeError("fixture")
            object.__setattr__(self, name, value)

    target = Target()
    modal = SimpleNamespace(items=[HelpCommand("fixture", "desc", "usage")], selected=0)
    with pytest.raises(RuntimeError, match="fixture"):
        main.LanctlTui._prepare_help_command(target, modal)
    assert (
        target.events
        == ["command", "cursor", "modal", "messages"][
            : ["command", "cursor", "modal", "messages"].index(failed) + 1
        ]
    )


def test_invalid_selection_fails_before_changes():
    tui = make_tui()
    tui.modal.selected = 9
    state = tui.modal
    with pytest.raises(IndexError):
        tui._prepare_help_command(state)
    assert tui.modal is state and (tui.command, tui.cursor, tui.messages) == (
        "old",
        3,
        ["old message"],
    )


def test_dispatcher_respects_replaced_prepare_method():
    tui = make_tui()
    original_modal = tui.modal
    tui._prepare_help_command = Mock()
    tui._handle_modal_key("TAB")
    tui._prepare_help_command.assert_called_once_with(original_modal)
    assert tui.modal is original_modal
    tui.execute.assert_not_called()


def test_facade_type_hints_and_pickle():
    fn = main.LanctlTui._prepare_help_command
    assert typing.get_type_hints(fn)["return"] is type(None)
    assert pickle.loads(pickle.dumps(fn)) is fn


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
