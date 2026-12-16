"""Remote-user keyboard control; all accounts and effects are synthetic."""

import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState


def make_tui(items):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("remote_users", "Users", ["Users"], [[]], items=items)
    tui._remote_access_capture = Mock(return_value=(0, "fixture"))
    tui._read_text = Mock()
    tui._finish_remote_user_action = Mock()
    return tui


@pytest.mark.parametrize(
    "key,prompts,items,expected",
    [
        (
            "N",
            ["synthetic", ""],
            [],
            ["user", "add", "synthetic", "--role", "operator", "--password-auth", "on"],
        ),
        ("n", ["", "unused"], [], None),
        ("P", [], [{"username": "alice"}], ["user", "rotate-password", "alice"]),
        ("ENTER", [], [{"username": "alice"}], ["user", "rotate-password", "alice"]),
        ("R", [""], [{"username": "alice"}], None),
        (
            "R",
            ["manager"],
            [{"username": "alice"}],
            ["user", "set-role", "alice", "--role", "manager"],
        ),
        ("E", [], [{"username": "alice", "enabled": False}], ["user", "enable", "alice"]),
        ("DELETE", ["eliminar"], [{"username": "alice"}], None),
        ("DELETE", ["ELIMINAR"], [{"username": "alice"}], ["user", "delete", "alice"]),
    ],
)
def test_actions_and_cancellation_use_only_simulated_calls(key, prompts, items, expected):
    tui = make_tui(items)
    tui._read_text.side_effect = prompts
    tui._handle_remote_users_key(tui.modal, key)
    if expected is None:
        tui._remote_access_capture.assert_not_called()
        tui._finish_remote_user_action.assert_not_called()
    else:
        tui._remote_access_capture.assert_called_once_with(expected)
        tui._finish_remote_user_action.assert_called_once_with(0, "fixture")


def test_navigation_and_selection_error_remain_observable():
    tui = make_tui([{"username": "alice"}, {"username": "bob"}])
    tui._handle_remote_users_key(tui.modal, "UP")
    assert (tui.modal.selected, tui.modal.scroll) == (1, 0)
    tui._handle_remote_users_key(tui.modal, "DOWN")
    assert (tui.modal.selected, tui.modal.scroll) == (0, 0)
    tui.modal.selected = 9
    with pytest.raises(IndexError):
        tui._handle_remote_users_key(tui.modal, "ignored")
    tui.modal.items = [{}]
    tui.modal.selected = 0
    with pytest.raises(KeyError):
        tui._handle_remote_users_key(tui.modal, "ignored")


@pytest.mark.parametrize("stage", ["prompt", "capture", "finish"])
def test_exceptions_are_propagated_without_new_recovery(stage):
    tui = make_tui([{"username": "alice"}])
    method = {
        "prompt": tui._read_text,
        "capture": tui._remote_access_capture,
        "finish": tui._finish_remote_user_action,
    }[stage]
    method.side_effect = RuntimeError("synthetic failure")
    key = "r" if stage == "prompt" else "p"
    with pytest.raises(RuntimeError, match="synthetic failure"):
        tui._handle_remote_users_key(tui.modal, key)
    if stage != "finish":
        tui._finish_remote_user_action.assert_not_called()


def test_translation_lookup_precedes_username_formatting(monkeypatch):
    tui = make_tui([])
    replacement = Mock(return_value="late translation")
    original = Mock(return_value="original translation")

    class Name:
        def __format__(self, spec):
            monkeypatch.setattr(main, "t", replacement)
            return "synthetic"

    tui.modal.items = [{"username": Name()}]
    tui._read_text.return_value = "no"
    monkeypatch.setattr(main, "t", original)
    tui._handle_remote_users_key(tui.modal, "DELETE")
    original.assert_called_once()
    replacement.assert_not_called()
    tui._read_text.assert_called_once_with("original translation")


def test_translation_rebinding_during_key_processing(monkeypatch):
    tui = make_tui([])
    replacement = Mock(return_value="updated translation")

    class Key:
        def casefold(self):
            monkeypatch.setattr(main, "t", replacement)
            return "n"

    tui._read_text.return_value = ""
    tui._handle_remote_users_key(tui.modal, Key())
    replacement.assert_called_once()
    tui._read_text.assert_called_once_with("updated translation")


def test_ignored_key_preserves_casefold_call_count():
    tui = make_tui([{"username": "alice"}])

    class Key:
        def __init__(self):
            self.calls = 0

        def casefold(self):
            self.calls += 1
            return "x"

    key = Key()
    tui._handle_remote_users_key(tui.modal, key)
    assert key.calls == 4
    tui._remote_access_capture.assert_not_called()


def test_controller_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.remote_users_controller; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
