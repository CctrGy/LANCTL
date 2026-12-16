"""Colored SSH authentication uses fixtures; no real user secrets or network."""

import builtins
import traceback
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import paramiko
import pytest

from lanctl.apps.ip.infrastructure.protocols import ssh
from lanctl.apps.ip.infrastructure.terminals.registry import _ssh_terminal
from lanctl.shared import i18n

SECRET = "synthetic-colored-password-never-visible"


@pytest.fixture(autouse=True)
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


@pytest.fixture
def session(monkeypatch):
    connection, transport, channel = Mock(), Mock(), Mock()
    create = Mock(return_value=connection)
    factory = Mock(return_value=transport)
    key = SimpleNamespace(asbytes=lambda: b"synthetic-colored-key")
    profile = ssh.SshProfile(fingerprint=ssh._key_fingerprint(key))
    transport.get_security_options.return_value = SimpleNamespace(
        key_types=("ssh-ed25519",), kex=("modern",)
    )
    transport.get_remote_server_key.return_value = key
    transport.is_authenticated.return_value = True
    transport.open_session.return_value = channel
    channel.closed = False
    channel.eof_received = False
    channel.recv_ready.return_value = False
    channel.exit_status_ready.return_value = False
    receive = Mock(return_value="")
    write = Mock()
    monkeypatch.setattr(ssh.socket, "create_connection", create)
    monkeypatch.setattr(paramiko, "Transport", factory)
    monkeypatch.setattr(ssh, "_receive_until_idle", receive)
    monkeypatch.setattr(ssh, "_write_colored", write)
    monkeypatch.setattr(ssh.subprocess, "call", Mock(side_effect=AssertionError("no subprocess")))
    return SimpleNamespace(
        connection=connection,
        transport=transport,
        channel=channel,
        create=create,
        factory=factory,
        receive=receive,
        write=write,
        profile=profile,
    )


def open_session(session, **kwargs):
    return ssh.open_colored_interactive(
        "fixture.invalid",
        "fixture-user",
        SECRET,
        kwargs.pop("profile", session.profile),
        input_fn=kwargs.pop("input_fn", Mock(side_effect=EOFError)),
        **kwargs,
    )


def assert_safe(error, capsys, caplog):
    assert SECRET not in str(error)
    assert SECRET not in "".join(traceback.format_exception(error))
    captured = capsys.readouterr()
    assert SECRET not in captured.out + captured.err + caplog.text


@pytest.mark.parametrize("legacy", [False, True])
def test_policy_pin_before_password_and_memory_only(session, legacy):
    profile = session.profile
    if legacy:
        profile = ssh.SshProfile(
            fingerprint=profile.fingerprint,
            host_key_algorithms=("ssh-rsa",),
            kex_algorithms=("diffie-hellman-group14-sha1",),
        )
    assert open_session(session, profile=profile, theme="cisco") == 0
    session.factory.assert_called_once_with(
        session.connection, disabled_algorithms=ssh.disabled_algorithms(profile)
    )
    session.transport.auth_password.assert_called_once_with("fixture-user", SECRET, fallback=False)
    names = [call[0] for call in session.transport.mock_calls]
    assert (
        names.index("get_remote_server_key")
        < names.index("auth_password")
        < names.index("open_session")
    )
    assert session.transport.auth_timeout == session.transport.banner_timeout == 8.0
    session.channel.settimeout.assert_called_once_with(8.0)
    session.channel.close.assert_called_once()
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    assert all(call.args[1] == "cisco" for call in session.write.call_args_list)


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize(
    "phase",
    [
        "connect",
        "constructor",
        "options",
        "handshake",
        "key",
        "auth",
        "authenticated",
        "channel",
        "timeout",
        "pty",
        "shell",
        "receive",
        "send",
        "status",
    ],
)
def test_phase_failures_close_acquired_resources_and_hide_remote_text(
    session, phase, language, capsys, caplog
):
    targets = {
        "connect": session.create,
        "constructor": session.factory,
        "options": session.transport.get_security_options,
        "handshake": session.transport.start_client,
        "key": session.transport.get_remote_server_key,
        "auth": session.transport.auth_password,
        "authenticated": session.transport.is_authenticated,
        "channel": session.transport.open_session,
        "timeout": session.channel.settimeout,
        "pty": session.channel.get_pty,
        "shell": session.channel.invoke_shell,
        "receive": session.receive,
        "send": session.channel.sendall,
        "status": session.channel.recv_exit_status,
    }
    targets[phase].side_effect = (
        paramiko.AuthenticationException(SECRET)
        if phase == "auth"
        else OSError(SECRET)
        if phase in {"connect", "constructor"}
        else paramiko.SSHException(SECRET)
    )
    if phase == "status":
        session.channel.eof_received = True
        session.channel.exit_status_ready.return_value = True
    with (
        i18n.language_context(language),
        pytest.raises(PermissionError if phase == "auth" else OSError) as caught,
    ):
        open_session(session)
    assert_safe(caught.value, capsys, caplog)
    expected = (
        ("Falló la autenticación" if language == "es" else "SSH authentication failed")
        if phase == "auth"
        else ("La conexión SSH gestionada" if language == "es" else "The managed SSH connection")
    )
    assert expected in str(caught.value)
    if phase != "connect":
        session.connection.close.assert_called_once()
    if phase not in {"connect", "constructor"}:
        session.transport.close.assert_called_once()
    if phase in {"timeout", "pty", "shell", "receive", "send", "status"}:
        session.channel.close.assert_called_once()
    if phase in {"connect", "constructor", "options", "handshake", "key"}:
        session.transport.auth_password.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_partial_authentication_never_opens_channel(session, language, capsys, caplog):
    session.transport.auth_password.return_value = ["keyboard-interactive"]
    session.transport.is_authenticated.return_value = False
    with i18n.language_context(language), pytest.raises(PermissionError) as caught:
        open_session(session)
    with i18n.language_context(language):
        assert str(caught.value) == i18n.t("LANCTL.SSH.ERROR.AUTHENTICATION_FAILED")
    session.transport.open_session.assert_not_called()
    session.connection.close.assert_called_once()
    assert_safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("language", ["en", "es"])
def test_pin_mismatch_wins_over_cleanup_errors_and_sends_no_password(
    session, language, capsys, caplog
):
    session.transport.close.side_effect = OSError(SECRET)
    session.connection.close.side_effect = OSError(SECRET)
    with i18n.language_context(language), pytest.raises(ValueError) as caught:
        open_session(session, profile=ssh.SshProfile(fingerprint="SHA256:wrong"))
    session.transport.auth_password.assert_not_called()
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    assert_safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("resource", ["channel", "transport", "connection"])
@pytest.mark.parametrize("language", ["en", "es"])
def test_cleanup_failure_attempts_remaining_resources(session, resource, language, capsys, caplog):
    getattr(session, resource).close.side_effect = RuntimeError(SECRET)
    with i18n.language_context(language), pytest.raises(OSError) as caught:
        open_session(session)
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()
    assert_safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("phase", ["handshake", "cleanup"])
@pytest.mark.parametrize("kind", [KeyboardInterrupt, SystemExit])
def test_cancellation_survives_cleanup_and_remaining_resources_close(session, phase, kind):
    cancel = kind() if kind is KeyboardInterrupt else kind(7)
    if phase == "handshake":
        session.transport.start_client.side_effect = cancel
        session.transport.close.side_effect = OSError(SECRET)
    else:
        session.channel.close.side_effect = cancel
    session.connection.close.side_effect = OSError(SECRET)
    with pytest.raises(kind) as caught:
        open_session(session)
    assert caught.value is cancel
    assert SECRET not in "".join(traceback.format_exception(caught.value))
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()


def test_auth_error_stays_primary_and_visible_chain_is_suppressed(session, capsys, caplog):
    session.transport.auth_password.side_effect = paramiko.AuthenticationException(SECRET)
    session.transport.close.side_effect = RuntimeError(SECRET)
    session.connection.close.side_effect = RuntimeError(SECRET)
    with pytest.raises(PermissionError) as caught:
        open_session(session)
    assert caught.value.__suppress_context__
    # Suppressed display is not erasure of the raw internal exception object.
    assert caught.value.__context__ is not None
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    assert_safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("gesture", [EOFError, KeyboardInterrupt])
def test_previous_line_input_disconnect_gesture_is_preserved(session, gesture):
    assert open_session(session, input_fn=Mock(side_effect=gesture)) == 0
    session.channel.sendall.assert_called_once_with(b"exit\n")
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()


def test_unicode_command_uses_complete_encoded_send_and_local_final_batch(session):
    assert open_session(session, input_fn=Mock(side_effect=["año🙂", EOFError])) == 0
    assert [call.args[0] for call in session.channel.sendall.call_args_list] == [
        "año🙂\n".encode(),
        b"exit\n",
    ]
    # Initial batch, command batch, exactly one local-disconnect final batch.
    assert session.receive.call_count == 3


def test_remote_end_observed_after_blocking_input_does_not_send_stale_command(session):
    def command(_):
        session.channel.eof_received = True
        session.channel.exit_status_ready.return_value = True
        session.channel.recv_exit_status.return_value = 9
        return "must not send"

    assert open_session(session, input_fn=command) == 9
    session.channel.sendall.assert_not_called()


@pytest.mark.parametrize("language", ["en", "es"])
def test_line_mode_notice_has_actual_language(session, language, capsys):
    with i18n.language_context(language):
        assert open_session(session) == 0
    assert (
        "one command at a time" if language == "en" else "un comando"
    ) in capsys.readouterr().err


@pytest.mark.parametrize("phase", ["write", "flush", "finish"])
@pytest.mark.parametrize("kind", [OSError, KeyboardInterrupt, SystemExit])
def test_output_failure_and_final_decoder_flush_never_prevent_resource_cleanup(
    session, monkeypatch, phase, kind
):
    cancel = (
        kind() if kind is KeyboardInterrupt else kind(7) if kind is SystemExit else kind(SECRET)
    )
    if phase == "write":
        session.write.side_effect = cancel
    elif phase == "flush":

        def write(value, theme, *, state):
            state.decoder.decode(b"\xc3")

        session.write.side_effect = write
        # At close, decoder tail takes the same writer path and fails there.
        original_close = ssh._ColoredOutputState.close

        def close(state):
            session.write.side_effect = cancel
            original_close(state)

        monkeypatch.setattr(ssh._ColoredOutputState, "close", close)
    else:
        monkeypatch.setattr(ssh._ColoredOutputState, "close", Mock(side_effect=cancel))
    with pytest.raises(OSError if kind is OSError else kind):
        open_session(session)
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()


def test_handled_caller_exception_does_not_hide_cleanup_failure(session, capsys, caplog):
    session.channel.close.side_effect = OSError(SECRET)
    try:
        raise RuntimeError("handled caller state")
    except RuntimeError:
        with pytest.raises(OSError) as caught:
            open_session(session)
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()
    assert_safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("language", ["en", "es"])
def test_missing_pin_and_dependency_fail_before_socket(
    session, monkeypatch, capsys, caplog, language
):
    with i18n.language_context(language), pytest.raises(ValueError) as missing:
        open_session(session, profile=ssh.SshProfile())
    assert str(missing.value).startswith("Fija " if language == "es" else "Pin ")
    original = builtins.__import__

    def importing(name, *args, **kwargs):
        if name == "paramiko":
            raise ImportError(SECRET)
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", importing)
    with i18n.language_context(language), pytest.raises(OSError) as caught:
        open_session(session)
    assert ("requiere Paramiko" if language == "es" else "Paramiko is required") in str(
        caught.value
    )
    session.create.assert_not_called()
    assert_safe(caught.value, capsys, caplog)


def test_registry_keeps_colored_and_rejects_native_routing(session, monkeypatch):
    device = SimpleNamespace(
        ip="fixture.invalid",
        protocol_options={"ssh": {"hostFingerprint": session.profile.fingerprint}},
    )
    credential = {"username": "fixture-user", "password": SECRET}
    colored, native = Mock(return_value=0), Mock(return_value=0)
    monkeypatch.setattr(ssh, "open_colored_interactive", colored)
    monkeypatch.setattr(ssh, "open_interactive", native)
    verify = Mock(return_value=False)
    monkeypatch.setattr(ssh, "verify_pinned_host", verify)
    assert _ssh_terminal(device, credential, {}) == 0
    assert colored.call_args.args[2] == SECRET
    with pytest.raises(ValueError):
        _ssh_terminal(device, credential, {"nativeTerminal": True})
    native.assert_not_called()
    verify.assert_not_called()
