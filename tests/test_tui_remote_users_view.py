"""Remote user rows use synthetic data and leave action handling unchanged."""

import copy
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main, remote_users_view
from lanctl.apps.ip.interfaces.tui.modal import ModalState, SettingField
from lanctl.shared import i18n

SENTINEL = "synthetic-password-hash-not-for-display"


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def users():
    return [
        {
            "username": "alice",
            "roles": ["viewer"],
            "enabled": True,
            "passwordConfigured": True,
            "passwordHash": SENTINEL,
        },
        {"username": "bob", "roles": ["operator", "viewer"], "enabled": False},
    ]


@pytest.mark.parametrize("language", ["en", "es"])
def test_rows_and_empty_fallback_preserve_input(languages, language):
    data = users()
    original = copy.deepcopy(data)
    with i18n.language_context(language):
        rows = remote_users_view.remote_users_rows(data, get_t=lambda: main.t)
        empty = remote_users_view.remote_users_rows([], get_t=lambda: main.t)
    assert len(rows) == 2 and "alice" in rows[0] and "operator,viewer" in rows[1]
    assert "ACTIVO" in rows[0] and "DESACTIVADO" in rows[1]
    assert SENTINEL not in "\n".join(rows)
    assert len(empty) == 1 and empty[0]
    assert data == original


def test_fallback_translation_is_resolved_after_iteration(monkeypatch):
    replacement = Mock(return_value="translated sentinel")

    def empty_users():
        monkeypatch.setattr(main, "t", replacement)
        yield from ()

    assert remote_users_view.remote_users_rows(empty_users(), get_t=lambda: main.t) == [
        "translated sentinel"
    ]
    replacement.assert_called_once()


@pytest.mark.parametrize("payload", [[{}], [{"username": "x", "roles": [None]}], [None]])
def test_invalid_user_errors_remain_visible(payload):
    with pytest.raises((KeyError, TypeError, AttributeError)):
        remote_users_view.remote_users_rows(payload, get_t=lambda: main.t)


def test_open_preserves_items_and_does_not_render_secret(monkeypatch):
    data = users()
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui._last_screen_lines = ["background"]
    tui._remote_access_capture = Mock(return_value=(0, "synthetic-json"))
    monkeypatch.setattr(main.json, "loads", lambda _: data)
    tui.show_remote_users()
    assert tui.modal.items is data and tui.modal.items[0]["passwordHash"] == SENTINEL
    assert SENTINEL not in "\n".join(tui.modal.page)
    tui._remote_access_capture.assert_called_once_with(["user", "list"])


def test_capture_failure_and_invalid_json_keep_existing_behavior():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui._last_screen_lines = []
    tui.modal = None
    tui._remote_access_capture = Mock(return_value=(1, "synthetic failure"))
    tui.show_remote_users()
    assert tui.modal is None and tui.messages == ["synthetic failure"]
    tui._remote_access_capture.return_value = (0, "not-json")
    tui.show_remote_users()
    assert tui.modal.items == [] and len(tui.modal.page) == 1


@pytest.mark.parametrize(
    "key,prompts,expected",
    [
        (
            "n",
            ["new-user", "viewer"],
            ["user", "add", "new-user", "--role", "viewer", "--password-auth", "on"],
        ),
        ("p", [], ["user", "rotate-password", "alice"]),
        ("r", ["manager"], ["user", "set-role", "alice", "--role", "manager"]),
        ("e", [], ["user", "disable", "alice"]),
        ("DELETE", ["ELIMINAR"], ["user", "delete", "alice"]),
    ],
)
def test_dispatcher_actions_use_simulated_capture(key, prompts, expected):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("remote_users", "Users", ["Users"], [[]], items=users())
    tui._remote_access_capture = Mock(return_value=(0, "ok"))
    tui._read_text = Mock(side_effect=prompts)
    tui._finish_remote_user_action = Mock()
    tui._handle_modal_key(key)
    tui._remote_access_capture.assert_called_once_with(expected)
    tui._finish_remote_user_action.assert_called_once_with(0, "ok")


def test_delete_cancel_and_escape_return_to_settings():
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = ModalState("remote_users", "Users", ["Users"], [[]], items=users())
    tui._remote_access_capture = Mock()
    tui._read_text = Mock(return_value="no")
    tui._handle_modal_key("DELETE")
    tui._remote_access_capture.assert_not_called()
    field = SettingField("remoteAccessUsers", "Users", "", "", "", section="REMOTE ACCESS")
    settings = ModalState(
        "settings", "Settings", ["GENERAL", "REMOTE ACCESS"], [[], []], items=[field]
    )
    tui.show_settings = lambda: setattr(tui, "modal", settings)
    tui._handle_modal_key("ESC")
    assert tui.modal is settings and settings.tabs[settings.tab_index] == "REMOTE ACCESS"


def test_canonical_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.apps.ip.interfaces.tui.remote_users_view; "
        "assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
