"""Synthetic transports prove pin-before-password and terminal cleanup without LAN access."""

import io
import sys
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock

import paramiko
import pytest

from lanctl.apps.ip.infrastructure.protocols import ssh
from lanctl.apps.ip.infrastructure.protocols import ssh_interactive as managed

SECRET = "synthetic-password-never-in-output"


@pytest.fixture
def session(monkeypatch):
    events = []
    connection = Mock()
    monkeypatch.setattr(managed.socket, "create_connection", Mock(return_value=connection))
    monkeypatch.setattr(ssh.subprocess, "call", Mock(side_effect=AssertionError("no subprocess")))
    monkeypatch.setattr(managed.time, "sleep", lambda seconds: None)
    channel = Mock()
    channel.closed = channel.eof_received = False
    channel.recv_ready.return_value = False
    channel.exit_status_ready.return_value = False
    key = SimpleNamespace(asbytes=lambda: b"synthetic-pinned-host-key")
    profile = ssh.SshProfile(fingerprint=ssh._key_fingerprint(key))
    transport = Mock()
    transport.get_security_options.return_value = SimpleNamespace(
        key_types=("ssh-ed25519",), kex=("modern",)
    )
    transport.start_client.side_effect = lambda **kwargs: events.append("handshake")
    transport.get_remote_server_key.side_effect = lambda: events.append("host-key") or key
    transport.auth_password.side_effect = lambda *a, **k: events.append("password")
    transport.is_authenticated.return_value = True
    transport.open_session.return_value = channel
    terminal = Mock()
    terminal.size.return_value = (120, 30)
    terminal.read.return_value = b"\x1d"

    @contextmanager
    def local():
        try:
            yield terminal
        finally:
            events.append("terminal-restored")

    factory = Mock(return_value=transport)
    return SimpleNamespace(
        events=events,
        connection=connection,
        channel=channel,
        transport=transport,
        terminal=terminal,
        local=local,
        factory=factory,
        profile=profile,
    )


def open_session(session):
    return managed.open_password_session(
        "192.0.2.10",
        "test-user",
        SECRET,
        session.profile,
        transport_factory=session.factory,
        terminal_factory=session.local,
    )


def test_pin_precedes_saved_password_and_local_disconnect_restores_resources(session, capsys):
    assert open_session(session) == 0
    assert session.events == ["handshake", "host-key", "password", "terminal-restored"]
    session.transport.auth_password.assert_called_once_with("test-user", SECRET, fallback=False)
    assert session.factory.call_args.kwargs["disabled_algorithms"] == ssh.disabled_algorithms(
        session.profile
    )
    session.channel.get_pty.assert_called_once()
    session.channel.invoke_shell.assert_called_once()
    session.channel.close.assert_called_once()
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    assert SECRET not in str(capsys.readouterr())
    ssh.subprocess.call.assert_not_called()


def test_changed_host_never_authenticates_or_opens_channel(session):
    session.profile = ssh.SshProfile(fingerprint="SHA256:different")
    with pytest.raises(ValueError):
        open_session(session)
    session.transport.auth_password.assert_not_called()
    session.transport.open_session.assert_not_called()
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()


@pytest.mark.parametrize("partial", [True, False])
def test_authentication_failure_never_prompts_or_leaks_server_exception(session, capsys, partial):
    if partial:
        session.transport.is_authenticated.return_value = False
    else:
        session.transport.auth_password.side_effect = paramiko.AuthenticationException(SECRET)
    with pytest.raises(PermissionError) as error:
        open_session(session)
    assert SECRET not in str(error.value) + str(capsys.readouterr())
    session.transport.open_session.assert_not_called()
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()


@pytest.mark.parametrize("stage", ["construct", "handshake", "pty", "relay"])
def test_connection_and_terminal_failures_close_resources_without_secret(session, stage):
    if stage == "construct":
        session.factory.side_effect = OSError(SECRET)
    elif stage == "handshake":
        session.transport.start_client.side_effect = paramiko.SSHException(SECRET)
    elif stage == "pty":
        session.channel.get_pty.side_effect = paramiko.SSHException(SECRET)
    else:
        session.terminal.read.side_effect = OSError(SECRET)
    with pytest.raises(OSError) as error:
        open_session(session)
    assert SECRET not in str(error.value)
    session.connection.close.assert_called_once()
    if stage != "construct":
        session.transport.close.assert_called_once()
    if stage in {"pty", "relay"}:
        session.channel.close.assert_called_once()
    if stage == "relay":
        assert "terminal-restored" in session.events


def test_missing_pin_and_noninteractive_streams_never_connect(session, monkeypatch):
    with pytest.raises(ValueError):
        managed.open_password_session("192.0.2.1", "user", SECRET, ssh.SshProfile())
    monkeypatch.setattr(managed.sys, "stdin", io.StringIO())
    monkeypatch.setattr(managed.sys, "stdout", io.StringIO())
    with pytest.raises(OSError):
        managed.open_password_session("192.0.2.1", "user", SECRET, session.profile)
    managed.socket.create_connection.assert_not_called()


def test_cleanup_failure_still_closes_transport_and_socket_without_leaking(session):
    session.channel.close.side_effect = OSError(SECRET)
    with pytest.raises(OSError) as error:
        open_session(session)
    assert SECRET not in str(error.value)
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()


@pytest.mark.parametrize(
    "value,expected", [("á", b"\xc3\xa1"), ("\r", b"\r"), ("\xe0H", b"\x1b[A")]
)
def test_windows_input_preserves_characters_and_cursor_sequences(monkeypatch, value, expected):
    keys = iter(value)
    monkeypatch.setitem(
        sys.modules, "msvcrt", SimpleNamespace(kbhit=lambda: True, getwch=lambda: next(keys))
    )
    monkeypatch.setattr(managed, "IS_WINDOWS", True)
    assert managed.LocalTerminal().read() == expected


def test_relay_streams_both_directions_resizes_and_forwards_interrupt(session):
    session.channel.recv_ready.side_effect = [True, False, False, False]
    session.channel.recv.return_value = b"remote output"
    session.terminal.size.side_effect = [(80, 24), (100, 30), (100, 30), (100, 30)]
    session.terminal.read.side_effect = [b"show status\r", KeyboardInterrupt, b"\x1d"]
    assert managed.relay(session.channel, session.terminal) == 0
    session.terminal.write.assert_called_once_with(b"remote output")
    assert [call.args[0] for call in session.channel.sendall.call_args_list] == [
        b"show status\r",
        b"\x03",
    ]
    session.channel.resize_pty.assert_called_once_with(width=100, height=30)


def test_remote_eof_returns_status_after_draining_output(session):
    session.channel.recv_ready.side_effect = [True, False]
    session.channel.recv.return_value = b"final output"
    session.channel.eof_received = True
    session.channel.exit_status_ready.return_value = True
    session.channel.recv_exit_status.return_value = 7
    assert managed.relay(session.channel, session.terminal) == 7
    session.terminal.write.assert_called_once_with(b"final output")
    session.terminal.read.assert_not_called()


def test_local_input_eof_half_closes_then_drains_remote_status(session):
    session.terminal.read.return_value = b""

    def eof():
        session.channel.eof_received = True
        session.channel.exit_status_ready.return_value = True
        session.channel.recv_exit_status.return_value = 4

    session.channel.shutdown_write.side_effect = eof
    assert managed.relay(session.channel, session.terminal) == 4
    session.channel.shutdown_write.assert_called_once()
    session.terminal.read.assert_called_once()


def test_local_disconnect_inside_input_chunk_is_not_sent_remotely(session):
    session.terminal.read.return_value = b"unsent\x1d"
    assert managed.relay(session.channel, session.terminal) == 0
    session.channel.sendall.assert_not_called()


@pytest.mark.parametrize("phase", ["initial-size", "receive", "write", "resize", "sleep"])
def test_interrupt_outside_input_is_forwarded_without_closing_session(session, monkeypatch, phase):
    session.terminal.read.side_effect = [None, b"\x1d"]
    if phase == "initial-size":
        session.terminal.size.side_effect = [KeyboardInterrupt, (80, 24), (80, 24), (80, 24)]
    elif phase == "receive":
        session.channel.recv_ready.side_effect = [KeyboardInterrupt, False, False]
    elif phase == "write":
        session.channel.recv_ready.side_effect = [True, False, False]
        session.channel.recv.return_value = b"remote"
        session.terminal.write.side_effect = KeyboardInterrupt
    elif phase == "resize":
        session.terminal.size.side_effect = [(80, 24), KeyboardInterrupt, (80, 24), (80, 24)]
    else:
        monkeypatch.setattr(managed.time, "sleep", Mock(side_effect=[KeyboardInterrupt, None]))
    assert managed.relay(session.channel, session.terminal) == 0
    session.channel.sendall.assert_called_once_with(b"\x03")
    session.channel.close.assert_not_called()


def test_continuous_output_does_not_starve_local_disconnect_or_resize(session):
    session.channel.recv_ready.return_value = True
    session.channel.recv.return_value = b"continuous output"
    session.terminal.size.side_effect = [(80, 24), (100, 30)]
    session.terminal.read.return_value = b"\x1d"
    assert managed.relay(session.channel, session.terminal) == 0
    assert 0 < session.channel.recv.call_count <= 4
    session.terminal.read.assert_called_once()
    session.channel.resize_pty.assert_called_once_with(width=100, height=30)


def test_final_output_larger_than_one_budget_is_fully_drained(session):
    chunks = [b"final"] * 11
    session.channel.recv_ready.side_effect = lambda: bool(chunks)
    session.channel.recv.side_effect = lambda size: chunks.pop(0)
    session.channel.eof_received = True
    session.channel.exit_status_ready.return_value = True
    session.channel.recv_exit_status.return_value = 9
    session.terminal.read.return_value = None
    assert managed.relay(session.channel, session.terminal) == 9
    assert session.terminal.write.call_count == 11
    session.channel.sendall.assert_not_called()


def test_utf8_decoder_preserves_split_multibyte_output(monkeypatch):
    output = io.StringIO()
    monkeypatch.setattr(managed.sys, "stdout", output)
    terminal = managed.LocalTerminal()
    terminal.write(b"\xe7\x95")
    terminal.write(b"\x8c\xc3\xa1")
    terminal.finish()
    assert output.getvalue() == "界á"


def test_posix_raw_mode_is_restored_on_failure(monkeypatch):
    termios = SimpleNamespace(tcgetattr=Mock(return_value=["saved"]), tcsetattr=Mock(), TCSADRAIN=1)
    tty = SimpleNamespace(setraw=Mock())
    monkeypatch.setitem(sys.modules, "termios", termios)
    monkeypatch.setitem(sys.modules, "tty", tty)
    monkeypatch.setattr(managed, "IS_WINDOWS", False)
    monkeypatch.setattr(managed.sys, "stdin", SimpleNamespace(fileno=lambda: 23))
    monkeypatch.setattr(managed.LocalTerminal, "finish", Mock())
    with pytest.raises(RuntimeError), managed.terminal_session():
        raise RuntimeError("synthetic relay error")
    tty.setraw.assert_called_once_with(23)
    termios.tcsetattr.assert_called_once_with(23, 1, ["saved"])


def test_cli_open_reuses_bound_store_credential(tmp_path, monkeypatch):
    from lanctl.apps.ip.interfaces.cli.commands import ssh as command
    from lanctl.core.credentials import CredentialStore
    from lanctl.core.database import DeviceDatabase

    database = DeviceDatabase(tmp_path / "devices.json")
    database.upsert([{"IP": "192.0.2.10", "MAC": "02:00:00:00:00:10", "ALIAS": "fixture"}])
    database.configure_protocol("fixture", "ssh", {"hostFingerprint": "SHA256:fixture"})
    store = CredentialStore(
        str(tmp_path / "credentials"),
        protect=lambda value: b"test:" + value[::-1],
        unprotect=lambda value: value.removeprefix(b"test:")[::-1],
    )
    reference = store.set(database.resolve("fixture").device_id, "ssh", "saved-user", SECRET)
    database.bind_credential("fixture", "ssh", reference)
    monkeypatch.setattr(command, "CredentialStore", lambda path: store)
    monkeypatch.setattr(command, "verify_pinned_host", Mock(return_value=False))
    terminal = Mock(return_value=0)
    monkeypatch.setattr(command, "open_interactive", terminal)
    args = SimpleNamespace(
        database=str(database.path),
        store=str(store.path),
        selector="fixture",
        action="open",
        host=None,
        remote_command=[],
    )
    assert command.run_ssh(args) == 0
    assert terminal.call_args.args[:2] == ("192.0.2.10", "saved-user")
    assert terminal.call_args.kwargs == {"password": SECRET}
    assert SECRET.encode() not in store.path.read_bytes()


def test_public_open_routes_password_only_in_memory(session, monkeypatch):
    handler = Mock(return_value=3)
    monkeypatch.setattr(managed, "open_password_session", handler)
    assert ssh.open_interactive("192.0.2.10", "user", session.profile, password=SECRET) == 3
    handler.assert_called_once_with("192.0.2.10", "user", SECRET, session.profile)
    ssh.subprocess.call.assert_not_called()


def test_explicit_external_openssh_signature_stays_compatible(session, monkeypatch):
    runner = Mock(return_value=4)
    monkeypatch.setattr(ssh.subprocess, "call", runner)
    assert ssh.open_interactive("192.0.2.10", "user", session.profile) == 4
    runner.assert_called_once_with(session.profile.openssh_arguments("192.0.2.10", "user"))
    assert SECRET not in str(runner.call_args)


def test_declared_legacy_algorithms_do_not_relax_other_profiles(session):
    session.profile = ssh.SshProfile(
        fingerprint=session.profile.fingerprint,
        host_key_algorithms=("ssh-rsa",),
        kex_algorithms=("diffie-hellman-group14-sha1",),
    )
    assert open_session(session) == 0
    security = session.transport.get_security_options.return_value
    assert security.key_types[0] == "ssh-rsa"
    assert security.kex[0] == "diffie-hellman-group14-sha1"
    assert session.factory.call_args.kwargs["disabled_algorithms"]["keys"] == []
    assert ssh.disabled_algorithms(ssh.SshProfile())["keys"] == ["ssh-rsa"]


@pytest.mark.parametrize("language", ["en", "es"])
def test_authentication_errors_use_selected_language_without_remote_secret(
    session, tmp_path, monkeypatch, language
):
    from pathlib import Path

    from lanctl.shared import i18n

    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)
    session.transport.auth_password.side_effect = paramiko.AuthenticationException(SECRET)
    with i18n.language_context(language), pytest.raises(PermissionError) as error:
        open_session(session)
    expected = "Falló la autenticación SSH" if language == "es" else "SSH authentication failed"
    assert expected in str(error.value) and SECRET not in str(error.value)
