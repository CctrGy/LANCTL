"""Information modal editor with synthetic devices and persistence doubles."""

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.modal import ModalState, SettingField
from lanctl.core import config, group_database


def make_tui(field_key="alias", value="changed", original="old"):
    field = SettingField(field_key, field_key, "", value, original, section="Identidad")
    modal = ModalState(
        "info",
        "Info",
        ["Identidad", "Clasificación", "Red", "Accesos", "Puertos"],
        [[], ["  Grupos: -"], [], ["  Protocolos: -"], []],
        items=[field],
        editing=True,
    )
    device = SimpleNamespace(
        device_id="synthetic", mac="", ip="192.0.2.1", groups=[], protocols=[], alias="old"
    )
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui.modal = modal
    tui.devices = [device]
    tui.index = 0
    tui.database = Mock()
    return tui, modal, field, device


@pytest.fixture
def fake_editor(monkeypatch):
    class Editor:
        @staticmethod
        def handle_key(modal, key, close, open_remote_users):
            if key in ("TAB", "SHIFT_TAB"):
                modal.editing = False

    monkeypatch.setattr(main, "SettingsEditor", Editor)


def test_alias_commit_uses_synthetic_database(fake_editor):
    tui, modal, field, device = make_tui()
    tui.database.edit_device.return_value = SimpleNamespace(alias="changed")
    tui._handle_info_key(modal, "TAB")
    tui.database.edit_device.assert_called_once_with("synthetic", "alias", "changed")
    assert (field.original, device.alias) == ("changed", "changed")


@pytest.mark.parametrize("value,expected", [("ssh", ("ssh", True)), ("del ssh", ("ssh", False))])
def test_protocol_add_and_remove(fake_editor, value, expected):
    tui, modal, field, device = make_tui("protocol", value, "")
    tui.database.set_protocol.return_value = SimpleNamespace(groups=[], protocols=["ssh"])
    tui._handle_info_key(modal, "TAB")
    tui.database.set_protocol.assert_called_once_with("synthetic", *expected)
    assert field.value == field.original == "" and device.protocols == ["ssh"]
    assert "ssh" in modal.pages[3][0]


def test_group_import_and_calls_are_simulated(fake_editor, monkeypatch):
    tui, modal, field, device = make_tui("group", "LAB", "")
    monkeypatch.setattr(config, "load_config", lambda: {"groups": "synthetic-path"})
    groups = Mock()
    groups.return_value.add.return_value = (None, SimpleNamespace(groups=["LAB"], protocols=[]))
    monkeypatch.setattr(group_database, "GroupDatabase", groups)
    tui._handle_info_key(modal, "TAB")
    groups.assert_called_once_with("synthetic-path", tui.database)
    groups.return_value.add.assert_called_once_with("LAB", "synthetic")
    assert device.groups == ["LAB"] and field.value == field.original == ""
    assert "LAB" in modal.pages[1][0]


@pytest.mark.parametrize("failure", [KeyError, OSError, ValueError])
def test_caught_database_errors_restore_previous_value(fake_editor, failure):
    tui, modal, field, _ = make_tui()
    tui.database.edit_device.side_effect = failure("fixture")
    tui._handle_info_key(modal, "TAB")
    assert field.value == "changed" and field.original == "old" and modal.footer


def test_uncaught_failure_and_selector_failure_propagate(fake_editor):
    tui, modal, _, _ = make_tui()
    tui.database.edit_device.side_effect = RuntimeError("fixture")
    with pytest.raises(RuntimeError, match="fixture"):
        tui._handle_info_key(modal, "TAB")
    tui, modal, _, _ = make_tui()
    tui.devices = []
    with pytest.raises(AttributeError):
        tui._handle_info_key(modal, "TAB")


def test_editor_rebinding_during_field_lookup(monkeypatch):
    tui, modal, field, _ = make_tui()
    replacement = Mock()

    class Items(list):
        def __getitem__(self, index):
            monkeypatch.setattr(main, "SettingsEditor", replacement)
            return super().__getitem__(index)

    modal.items = Items([field])
    tui._handle_info_key(modal, "z")
    replacement.handle_key.assert_called_once()
    tui.database.edit_device.assert_not_called()


def test_translation_rebinding_before_protocol_error(fake_editor, monkeypatch):
    tui, modal, field, _ = make_tui("protocol", "", "old")
    translated = Mock(return_value="updated fixture")

    class Value(str):
        def split(self, *args, **kwargs):
            monkeypatch.setattr(main, "t", translated)
            return []

    field.value = Value("fixture")
    tui._handle_info_key(modal, "TAB")
    translated.assert_called_once()
    assert modal.footer == "updated fixture" and field.value == "fixture"


def test_editor_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.info_editor; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
