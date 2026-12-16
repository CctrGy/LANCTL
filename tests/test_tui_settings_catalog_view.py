"""General, appearance and column definitions with synthetic preferences."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_appearance_definitions


def translate(key, **values):
    return f"{key}:{values.get('value0', '')}"


def test_first_definitions_and_column_order():
    bindings = {"t": translate, "DEFAULT_COLUMN_SPECS": {"IP": {}, "MAC": {}, "NAME": {}}}
    definitions = settings_appearance_definitions(bindings.__getitem__)
    assert [row[1] for row in definitions] == [
        "listColumns",
        "startupInterface",
        "tuiTheme",
        "tuiPanelLayout",
        "tuiCliHeightPercent",
        "tuiColumn.IP",
        "tuiColumn.MAC",
        "tuiColumn.NAME",
    ]
    assert [row[4] for row in definitions[-3:]] == ["caracteres", "caracteres", "peso %"]


def test_translation_and_mapping_rebinding_before_column_iteration():
    calls = []
    bindings = {"DEFAULT_COLUMN_SPECS": {"OLD": {}}}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        bindings["DEFAULT_COLUMN_SPECS"] = {"IP": {}, "NAME": {}}
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_appearance_definitions(bindings.__getitem__)
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])
    assert [row[1] for row in definitions[-2:]] == ["tuiColumn.IP", "tuiColumn.NAME"]


def test_active_column_iterator_is_not_replaced_by_rebinding():
    bindings = {"t": translate}

    class Specs:
        def __iter__(self):
            yield "IP"
            bindings["DEFAULT_COLUMN_SPECS"] = {"OTHER": {}}
            yield "MAC"

    bindings["DEFAULT_COLUMN_SPECS"] = Specs()
    definitions = settings_appearance_definitions(bindings.__getitem__)
    assert [row[1] for row in definitions[-2:]] == ["tuiColumn.IP", "tuiColumn.MAC"]


def test_translation_failure_does_not_create_fields_or_open_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(*args, **kwargs):
        raise ValueError("synthetic translation")

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_show_settings_facade_type_hints_and_pickle():
    fn = main.LanctlTui.show_settings
    assert typing.get_type_hints(fn)["return"] is type(None)
    assert pickle.loads(pickle.dumps(fn)) is fn


def test_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.settings_catalog_view; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")


def test_network_scan_definitions_keep_order_and_literals():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import (
        settings_network_scan_definitions,
    )

    definitions = settings_network_scan_definitions(lambda: translate)
    assert [row[0] for row in definitions] == ["RED"] * 3 + ["ESCANEO"] * 10
    assert [row[1] for row in definitions] == [
        "range",
        "dhcpRange",
        "discovery",
        "scanProfile",
        "scanOrder",
        "workers",
        "timeout",
        "maxHosts",
        "progress",
        "serviceIdentification",
        "disconnectedRetention",
        "disconnectedRetentionTarget",
        "disconnectedRetentionScope",
    ]
    assert definitions[2][2] == "Descubrimiento"
    assert definitions[5][2] == "Workers" and definitions[6][2] == "Timeout"


def test_network_scan_resolves_translation_again_after_rebinding():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import (
        settings_network_scan_definitions,
    )

    calls = []
    bindings = {}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_network_scan_definitions(lambda: bindings["t"])
    assert len(definitions) == 13
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_network_translation_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(key, **values):
        if key == "LANCTL.UI.TEXT.SCAN_PROFILE":
            raise ValueError("synthetic scan translation")
        return translate(key, **values)

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic scan translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_management_definitions_keep_order_and_sections():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_management_definitions

    definitions = settings_management_definitions(lambda: translate)
    assert [row[0] for row in definitions] == ["PROYECTOS"] * 3 + ["AVANZADO"] * 2 + [
        "ALMACENAMIENTO"
    ] * 3 + ["LOGS"] * 4
    assert [row[1] for row in definitions] == [
        "projectsDirectory",
        "projectSaveMode",
        "projectSaveIntervalMinutes",
        "cliPromptSaveOnCommandExit",
        "cliCommandChaining",
        "database",
        "physicalDatabase",
        "groups",
        "log",
        "logCleanupEnabled",
        "logRetentionDays",
        "errorLogLevel",
    ]


def test_management_resolves_translation_again_after_rebinding():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_management_definitions

    calls = []
    bindings = {}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_management_definitions(lambda: bindings["t"])
    assert len(definitions) == 12
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_management_translation_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(key, **values):
        if key == "LANCTL.UI.SCREEN.ELEMENT_DATABASE":
            raise ValueError("synthetic management translation")
        return translate(key, **values)

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic management translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_remote_definitions_keep_order_and_section():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_remote_definitions

    definitions = settings_remote_definitions(lambda: translate)
    assert [row[0] for row in definitions] == ["REMOTE ACCESS"] * 8
    assert [row[1] for row in definitions] == [
        "remoteAccessEnabled",
        "remoteAccessBind",
        "remoteAccessCidr",
        "remoteAccessPort",
        "remoteAccessPasswordAuthentication",
        "remoteAccessBackend",
        "remoteAccessForcedView",
        "remoteAccessUsers",
    ]


def test_remote_definitions_resolve_translation_after_rebinding():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_remote_definitions

    calls = []
    bindings = {}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_remote_definitions(lambda: bindings["t"])
    assert len(definitions) == 8
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_remote_translation_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(key, **values):
        if key == "LANCTL.UI.SCREEN.REMOTE_USERS":
            raise ValueError("synthetic remote translation")
        return translate(key, **values)

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic remote translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_keyboard_definitions_keep_all_action_order_and_literal_labels():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_keyboard_definitions

    definitions = settings_keyboard_definitions(lambda: translate)
    assert len(definitions) == 32 and all(row[0] == "TECLADO" for row in definitions)
    assert [row[1] for row in definitions] == [
        "tuiKey.help",
        "tuiKey.info",
        "tuiKey.ping",
        "tuiKey.refresh",
        "tuiKey.plugins",
        "tuiKey.projects",
        "tuiKey.settings",
        "tuiKey.history",
        "tuiKey.search",
        "tuiKey.reload",
        "tuiKey.edit",
        "tuiKey.groups",
        "tuiKey.ports",
        "tuiKey.open",
        "tuiKey.save",
        "tuiKey.differences",
        "tuiKey.copyLine",
        "tuiKey.copyJson",
        "tuiKey.console",
        "tuiKey.quit",
        "tuiKey.deviceHistory",
        "tuiKey.scanSelected",
        "tuiKey.filterActive",
        "tuiKey.filterDisconnected",
        "tuiKey.filterAll",
        "tuiKey.ssh",
        "tuiKey.terminal",
        "tuiKey.credentials",
        "tuiKey.wakeOnLan",
        "tuiKey.copyIp",
        "tuiKey.copyMac",
        "tuiKey.projectStatus",
    ]
    assert definitions[2][2] == "Ping" and definitions[25][2] == "SSH"


def test_keyboard_resolves_translation_again_after_rebinding():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_keyboard_definitions

    calls = []
    bindings = {}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_keyboard_definitions(lambda: bindings["t"])
    assert len(definitions) == 32 and len(calls) == 60
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_last_keyboard_translation_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(key, **values):
        if key == "LANCTL.UI.SCREEN.SHOW_ACTIVE_PROJECT_STATE_AND_POLICY":
            raise ValueError("synthetic keyboard translation")
        return translate(key, **values)

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic keyboard translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_footer_definitions_filter_in_candidate_order():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_footer_definitions

    calls = []

    def log_t(key, **values):
        calls.append(key)
        return translate(key, **values)

    bindings = {"t": log_t, "FOOTER_ACTIONS": {"help", "info", "select"}}
    definitions = settings_footer_definitions(bindings.__getitem__)
    assert [row[1] for row in definitions] == [
        "tuiFooter.help",
        "tuiFooter.info",
        "tuiFooter.select",
    ]
    assert len(calls) == 29 + 2 * 3


def test_footer_filter_rebinding_changes_subsequent_candidates():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_footer_definitions

    bindings = {"FOOTER_ACTIONS": {"help", "info"}}

    def translating(key, **values):
        if key == "LANCTL.UI.DETAIL.SHOW_VALUE":
            bindings["FOOTER_ACTIONS"] = {"save"}
        return translate(key, **values)

    bindings["t"] = translating
    definitions = settings_footer_definitions(bindings.__getitem__)
    assert [row[1] for row in definitions] == ["tuiFooter.help", "tuiFooter.save"]


def test_footer_contains_can_rebind_translation_after_iterable():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_footer_definitions

    calls = []
    bindings = {}

    def first(key, **values):
        calls.append("first")
        return translate(key, **values)

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    class Actions:
        def __contains__(self, value):
            bindings["t"] = later
            return value == "help"

    bindings.update(t=first, FOOTER_ACTIONS=Actions())
    definitions = settings_footer_definitions(bindings.__getitem__)
    assert len(definitions) == 1 and calls == ["first"] * 29 + ["later"] * 2


def test_footer_membership_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    class Actions:
        def __contains__(self, value):
            raise ValueError("synthetic footer filter")

    monkeypatch.setattr(main, "FOOTER_ACTIONS", Actions())
    with pytest.raises(ValueError, match="synthetic footer filter"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_echo_definitions_keep_order_and_options():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_echo_definitions

    definitions = settings_echo_definitions(lambda: translate)
    assert [row[0] for row in definitions] == ["ESCANEO"] * 5
    assert [row[1] for row in definitions] == [
        "echoScan",
        "echoBroadcast",
        "echoPort",
        "echoTimeout",
        "echoAttempts",
    ]
    assert [row[3] for row in definitions] == [
        "--echo-scan",
        "--echo-broadcast",
        "--echo-port",
        "--echo-timeout",
        "--echo-attempts",
    ]
    assert [row[4] for row in definitions] == ["on | off", "on | off", "1-65535", "0.1-10", "1-5"]


def test_echo_resolves_translation_again_after_rebinding():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_echo_definitions

    calls = []
    bindings = {}

    def later(key, **values):
        calls.append("later")
        return translate(key, **values)

    def first(key, **values):
        calls.append("first")
        bindings["t"] = later
        return translate(key, **values)

    bindings["t"] = first
    definitions = settings_echo_definitions(lambda: bindings["t"])
    assert len(definitions) == 5 and len(calls) == 10
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_last_echo_translation_failure_precedes_fields_and_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui._open_modal = Mock()
    monkeypatch.setattr(main, "load_config", dict)
    fields = Mock()
    monkeypatch.setattr(main, "SettingField", fields)

    def fail(key, **values):
        if key == "LANCTL.ECHO.HELP.ATTEMPTS":
            raise ValueError("synthetic echo translation")
        return translate(key, **values)

    monkeypatch.setattr(main, "t", fail)
    with pytest.raises(ValueError, match="synthetic echo translation"):
        tui.show_settings()
    fields.assert_not_called()
    tui._open_modal.assert_not_called()


def test_settings_fields_convert_synthetic_values_and_keep_fixed_controls():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_fields

    definitions = [
        ("GENERAL", "enabled", "Enabled", "", "", ""),
        ("GENERAL", "names", "Names", "", "", ""),
        ("GENERAL", "missing", "Missing", "", "", ""),
        ("TECLADO", "tuiKey.help", "Help", "", "", ""),
        ("TECLADO", "tuiFooter.select", "Mostrar Select", "", "", ""),
        ("TECLADO", "tuiFooter.help", "Mostrar Help", "", "", ""),
        ("COLUMNAS", "tuiColumn.IP", "IP", "", "", ""),
        ("REMOTE ACCESS", "remoteAccessUsers", "Users", "", "", ""),
    ]

    class Config(dict):
        def get(self, key, default=None):
            assert key != "remoteAccessUsers"
            return super().get(key, default)

    config = Config(enabled=True, names=["a", "b"], tuiColumnWidths={"IP": 12})
    bindings = {"t": translate, "SettingField": main.SettingField, "DEFAULT_COLUMN_SPECS": {}}
    fields = settings_fields(
        definitions, config, {"help": "CTRL_H"}, ["help", "select"], bindings.__getitem__
    )
    assert [field.key for field in fields] == [
        "enabled",
        "names",
        "missing",
        "tuiKey.help",
        "tuiFixed.select",
        "tuiColumn.IP",
        "remoteAccessUsers",
    ]
    assert [field.value for field in fields[:4]] == ["on", "a,b", "", "CTRL+H"]
    assert fields[4].visible == "ON" and fields[5].value == "12"
    assert fields[-1].value.startswith("LANCTL.UI.SCREEN.OPEN_LIST")
    assert config == {"enabled": True, "names": ["a", "b"], "tuiColumnWidths": {"IP": 12}}


def test_settings_fields_resolve_column_default_even_when_config_contains_value():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_fields

    events = []
    bindings = {
        "t": translate,
        "SettingField": main.SettingField,
        "DEFAULT_COLUMN_SPECS": {"IP": "default"},
    }

    def get_binding(name):
        events.append(name)
        return bindings[name]

    fields = settings_fields(
        [("COLUMNAS", "tuiColumn.IP", "IP", "", "", "")],
        {"tuiColumnWidths": {"IP": 10}},
        {},
        [],
        get_binding,
    )
    assert fields[0].value == "10" and "DEFAULT_COLUMN_SPECS" in events


def test_settings_field_callable_is_captured_before_label_argument():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_fields

    calls = []
    bindings = {"t": translate, "DEFAULT_COLUMN_SPECS": {}}

    def first(*args, **kwargs):
        calls.append("first")
        return main.SettingField(*args, **kwargs)

    def later(*args, **kwargs):
        calls.append("later")
        return main.SettingField(*args, **kwargs)

    class Label(str):
        def removeprefix(self, prefix):
            bindings["SettingField"] = later
            return super().removeprefix(prefix)

    bindings["SettingField"] = first
    definitions = [
        ("TECLADO", "tuiFooter.select", Label("Mostrar Select"), "", "", ""),
        ("GENERAL", "x", "X", "", "", ""),
    ]
    settings_fields(definitions, {}, {}, [], bindings.__getitem__)
    assert calls == ["first", "later"]


def test_settings_users_translation_can_rebind_following_field_constructor():
    from lanctl.apps.ip.interfaces.tui.settings_catalog_view import settings_fields

    calls = []
    bindings = {"DEFAULT_COLUMN_SPECS": {}}

    def first(*args, **kwargs):
        calls.append("first")
        return main.SettingField(*args, **kwargs)

    def later(*args, **kwargs):
        calls.append("later")
        return main.SettingField(*args, **kwargs)

    def translating(key, **values):
        bindings["SettingField"] = later
        return translate(key, **values)

    bindings.update(t=translating, SettingField=first)
    settings_fields(
        [("REMOTE ACCESS", "remoteAccessUsers", "Users", "", "", "")],
        {},
        {},
        [],
        bindings.__getitem__,
    )
    assert calls == ["later"]
