"""Native SSH must not launch without binding the stored host fingerprint."""

import argparse
import importlib
import traceback
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import paramiko
import pytest

from lanctl.apps.ip.infrastructure.protocols import ssh
from lanctl.apps.ip.infrastructure.protocols import ssh_interactive as managed
from lanctl.apps.ip.infrastructure.terminals import registry
from lanctl.apps.ip.interfaces.cli.commands import terminal
from lanctl.shared import i18n

SECRET = "synthetic-native-test-secret"


@pytest.fixture(autouse=True)
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


@pytest.fixture
def blocked_io(monkeypatch):
    spawn = Mock(side_effect=AssertionError("unexpected client launch"))
    connect = Mock(side_effect=AssertionError("unexpected network connection"))
    monkeypatch.setattr(ssh.subprocess, "call", spawn)
    monkeypatch.setattr(ssh.socket, "create_connection", connect)
    return SimpleNamespace(spawn=spawn, connect=connect)


@pytest.fixture(scope="module")
def host_fingerprints():
    keys = [paramiko.RSAKey.generate(2048), paramiko.RSAKey.generate(2048)]
    fingerprints = {label: ssh._key_fingerprint(key) for label, key in zip(("A", "B"), keys)}
    assert fingerprints["A"] != fingerprints["B"]
    return {"unpinned": "", **fingerprints}


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("key", ["unpinned", "A", "B"])
def test_native_api_rejects_all_pins_before_argv_or_io(
    language, key, host_fingerprints, blocked_io, monkeypatch, capsys, caplog
):
    argv = Mock(side_effect=AssertionError("unexpected argument construction"))
    monkeypatch.setattr(ssh.SshProfile, "openssh_arguments", argv)
    with i18n.language_context(language), pytest.raises(ValueError) as caught:
        ssh.open_interactive(
            "fixture.invalid", SECRET, ssh.SshProfile(fingerprint=host_fingerprints[key])
        )
    message = str(caught.value)
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in message
    assert "lanip ssh ELEMENT" in message
    captured = capsys.readouterr()
    assert SECRET not in message + "".join(traceback.format_exception(caught.value))
    assert SECRET not in captured.out + captured.err + caplog.text
    argv.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_native_error_hides_ambient_exception_in_visible_traceback(
    language, blocked_io, monkeypatch, capsys, caplog
):
    argv = Mock(side_effect=AssertionError("unexpected argument construction"))
    monkeypatch.setattr(ssh.SshProfile, "openssh_arguments", argv)
    with i18n.language_context(language):
        try:
            raise RuntimeError(SECRET)
        except RuntimeError as ambient:
            with pytest.raises(ValueError) as caught:
                ssh.open_interactive("fixture.invalid", "user", ssh.SshProfile())
            assert caught.value.__context__ is ambient
    error = caught.value
    assert error.__suppress_context__
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in str(error)
    assert SECRET not in "".join(traceback.format_exception(error))
    captured = capsys.readouterr()
    assert SECRET not in str(error) + captured.out + captured.err + caplog.text
    argv.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("password", ["", SECRET])
def test_non_none_password_still_routes_to_managed_session(password, blocked_io, monkeypatch):
    handler = Mock(return_value=7)
    monkeypatch.setattr(managed, "open_password_session", handler)
    profile = ssh.SshProfile(fingerprint="SHA256:synthetic-A")
    assert ssh.open_interactive("fixture.invalid", "user", profile, password=password) == 7
    handler.assert_called_once_with("fixture.invalid", "user", password, profile)
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_native_registry_rejects_before_preflight(language, blocked_io, monkeypatch):
    preflight = Mock(side_effect=AssertionError("unexpected preflight"))
    colored = Mock(side_effect=AssertionError("unexpected fallback"))
    monkeypatch.setattr(ssh, "verify_pinned_host", preflight)
    monkeypatch.setattr(ssh, "open_colored_interactive", colored)
    device = SimpleNamespace(ip="fixture.invalid", protocol_options={"ssh": {}})
    with i18n.language_context(language), pytest.raises(ValueError):
        registry._ssh_terminal(
            device, {"username": "u", "password": SECRET}, {"nativeTerminal": True}
        )
    preflight.assert_not_called()
    colored.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("command", ["terminal", "cli"])
@pytest.mark.parametrize("protocol", [[], ["-p", "ssh"], ["--protocol", "ssh"]])
def test_native_cli_rejects_before_credential_store(
    language, command, protocol, blocked_io, monkeypatch, capsys, caplog
):
    device = SimpleNamespace(
        ip="fixture.invalid",
        alias="fixture",
        protocols=["ssh"],
        credentials={"ssh": "fixture-reference"},
        discovery_methods=[],
        protocol_options={"ssh": {"hostFingerprint": "SHA256:synthetic-A"}},
    )
    database = Mock()
    database.resolve.return_value = device
    store = Mock(side_effect=AssertionError("unexpected credential store"))
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    monkeypatch.setattr(terminal, "DeviceDatabase", Mock(return_value=database))
    monkeypatch.setattr(terminal, "CredentialStore", store)
    parser = argparse.ArgumentParser()
    terminal.register_terminal_command(parser.add_subparsers(dest="command"))
    args = parser.parse_args([command, "fixture", "--native", *protocol])
    with i18n.language_context(language), pytest.raises(ValueError) as caught:
        args.handler(args)
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in str(
        caught.value
    )
    store.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()
    captured = capsys.readouterr()
    assert SECRET not in str(caught.value) + captured.out + captured.err + caplog.text


def test_native_flag_does_not_change_tr064_dispatch(blocked_io, monkeypatch):
    device = SimpleNamespace(
        ip="fixture.invalid",
        alias="fixture",
        protocols=["tr-064"],
        credentials={"tr-064": "fixture-reference"},
        discovery_methods=[],
        protocol_options={},
    )
    database = Mock()
    database.resolve.return_value = device
    store = Mock()
    store.get.return_value = {"username": "u", "password": SECRET}
    dispatch = Mock(return_value=9)
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    monkeypatch.setattr(terminal, "DeviceDatabase", Mock(return_value=database))
    monkeypatch.setattr(terminal, "CredentialStore", Mock(return_value=store))
    monkeypatch.setattr(terminal, "open_terminal", dispatch)
    args = SimpleNamespace(
        selector="fixture", protocol="tr-064", database="fixture", store="fixture", native=True
    )
    assert terminal.run_terminal(args) == 9
    assert dispatch.call_args.args[1] == "tr-064"
    assert dispatch.call_args.args[3]["nativeTerminal"] is True
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("launcher", ["lanip", "ip", "suite-lanip"])
def test_launcher_reports_native_error_with_nonzero_status(
    language, launcher, blocked_io, monkeypatch, capsys, caplog
):
    cli = importlib.import_module("lanctl.apps.ip.interfaces.cli.main")
    suite = importlib.import_module("lanctl.bootstrap.lanctl")
    direct = importlib.import_module("lanctl.bootstrap.lanip")
    plugins = importlib.import_module("lanctl.core.plugins")
    declarative = importlib.import_module("lanctl.core.plugins.declarative_commands")
    migration = importlib.import_module("lanctl.core.data_migration")
    icons = importlib.import_module("lanctl.shared.assets.icons")
    save = importlib.import_module("lanctl.core.projects.save_policy")
    context = importlib.import_module("lanctl.core.project_context")

    device = SimpleNamespace(
        ip="fixture.invalid",
        alias="fixture",
        protocols=["ssh"],
        credentials={"ssh": "fixture-reference"},
        discovery_methods=[],
        protocol_options={"ssh": {"hostFingerprint": "SHA256:synthetic-A"}},
    )
    database = Mock()
    database.resolve.return_value = device
    store = Mock(side_effect=AssertionError("unexpected credential store"))
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    monkeypatch.setattr(terminal, "DeviceDatabase", Mock(return_value=database))
    monkeypatch.setattr(terminal, "CredentialStore", store)
    monkeypatch.setattr(cli, "main", cli.main.__wrapped__)
    monkeypatch.setattr(cli, "configure_utf8_stdio", lambda: None)
    monkeypatch.setattr(cli, "run_automatic_log_cleanup", lambda: None)
    monkeypatch.setattr(cli, "load_plugin_safe_mode", lambda: True)
    monkeypatch.setattr(cli, "write_log", lambda *args, **kwargs: None)
    monkeypatch.setattr(cli, "_should_close_active_project", lambda *args: False)
    monkeypatch.setattr(suite, "configure_utf8_stdio", lambda: None)
    monkeypatch.setattr(suite, "initialize_language", lambda: None)
    monkeypatch.setattr(i18n, "initialize_language", lambda: None)
    monkeypatch.setattr(migration, "ensure_data_layout", lambda: None)
    monkeypatch.setattr(icons, "initialize_icons", lambda: None)
    monkeypatch.setattr(plugins, "get_plugin_manager", Mock(return_value=Mock()))
    monkeypatch.setattr(declarative, "register_declarative_commands", lambda parser: None)
    monkeypatch.setattr(save, "start_autosave_scheduler", lambda: None)
    monkeypatch.setattr(context, "project_operation", nullcontext)
    args = ["terminal", "fixture", "--native", "-p", "ssh"]
    with i18n.language_context(language):
        if launcher == "lanip":
            code = direct.main(args)
        else:
            code = suite.main.__wrapped__(["ip" if launcher == "ip" else "lanip", *args])
    assert code == 2
    output = capsys.readouterr()
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in (
        output.out + output.err
    )
    assert SECRET not in output.out + output.err + caplog.text
    store.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_tui_selected_terminal_shows_block_and_preserves_selection(
    language, blocked_io, monkeypatch
):
    tui_module = importlib.import_module("lanctl.apps.ip.interfaces.tui.main")
    device = SimpleNamespace(
        ip="192.0.2.10",
        mac="02:00:00:00:00:01",
        alias="fixture",
        protocols=["ssh"],
        credentials={"ssh": "fixture-reference"},
        discovery_methods=[],
        protocol_options={"ssh": {"hostFingerprint": "SHA256:synthetic-A"}},
    )
    database = Mock()
    database.resolve.return_value = device
    store = Mock(side_effect=AssertionError("unexpected credential store"))
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    monkeypatch.setattr(terminal, "DeviceDatabase", Mock(return_value=database))
    monkeypatch.setattr(terminal, "CredentialStore", store)
    parser = argparse.ArgumentParser()
    terminal.register_terminal_command(parser.add_subparsers(dest="command"))
    forwarded = []

    def capture(parts):
        forwarded.append(parts)
        args = parser.parse_args(parts)
        try:
            return args.handler(args), ""
        except ValueError as error:
            return 2, str(error)

    tui = tui_module.LanctlTui.__new__(tui_module.LanctlTui)
    tui.devices = [device]
    tui.index = 0
    tui.command = "terminal --native"
    tui.cursor = len(tui.command)
    tui._capture = capture
    tui.reload = Mock()
    with i18n.language_context(language):
        tui.execute()
    assert forwarded == [["terminal", device.mac, "--native"]]
    assert tui.selected is device
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in " ".join(
        tui.messages
    )
    assert tui.command == "" and tui.cursor == 0
    store.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_contextual_cli_rejects_native_and_keeps_selection(language, blocked_io, monkeypatch):
    modes = importlib.import_module("lanctl.apps.ip.interfaces.cli.commands.modes")
    device = SimpleNamespace(
        ip="192.0.2.10",
        mac="02:00:00:00:00:01",
        alias="fixture",
        protocols=["ssh"],
        credentials={"ssh": "fixture-reference"},
        discovery_methods=[],
        protocol_options={"ssh": {"hostFingerprint": "SHA256:synthetic-A"}},
    )
    database = Mock()
    database.resolve.return_value = device
    selection_database = Mock()
    selection_database.resolve.side_effect = ValueError("not a selector")
    store = Mock(side_effect=AssertionError("unexpected credential store"))
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    monkeypatch.setattr(terminal, "DeviceDatabase", Mock(return_value=database))
    monkeypatch.setattr(terminal, "CredentialStore", store)
    parser = argparse.ArgumentParser()
    terminal.register_terminal_command(parser.add_subparsers(dest="command"))
    observed = []

    def execute(parts):
        args = parser.parse_args(parts)
        try:
            return args.handler(args)
        except ValueError as error:
            observed.append((parts, str(error)))
            return 2

    selection = modes.CliSelection(selector=device.mac, label=device.alias)
    history = []
    with i18n.language_context(language):
        stop, after = modes._run_global_command(
            "terminal --native", selection, selection_database, history, execute
        )
    assert not stop and after is selection and history == ["terminal --native"]
    assert observed[0][0] == ["terminal", device.mac, "--native"]
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in observed[0][
        1
    ]
    store.assert_not_called()
    blocked_io.spawn.assert_not_called()
    blocked_io.connect.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_native_help_and_colored_banner_do_not_offer_openssh(language, monkeypatch, capsys):
    monkeypatch.setattr(
        terminal, "load_config", lambda: {"database": "fixture", "credentials": "fixture"}
    )
    parser = argparse.ArgumentParser()
    with i18n.language_context(language):
        terminal.register_terminal_command(parser.add_subparsers(dest="command"))
        with pytest.raises(SystemExit) as caught:
            parser.parse_args(["terminal", "--help"])
        help_text = capsys.readouterr().out
        banner = i18n.t("LANCTL.UI.PROMPT.LANCTL_COLOR_LAYER_ACTIVE_USE_NATIVE_FOR_DIRECT_OPENSSH")
    assert caught.value.code == 0
    assert ("temporarily unavailable" if language == "en" else "no está disponible") in help_text
    assert "lanip ssh ELEMENT" in " ".join(help_text.split())
    assert "--native" not in banner and "OpenSSH" not in banner
