"""Managed SSH cleanup preserves its own failures and attempts every close."""

import traceback
from pathlib import Path

import paramiko
import pytest
from test_ssh_interactive import SECRET, open_session
from test_ssh_interactive import session as session

from lanctl.shared import i18n


@pytest.fixture(autouse=True)
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def safe(error, capsys, caplog):
    assert SECRET not in str(error)
    assert SECRET not in "".join(traceback.format_exception(error))
    captured = capsys.readouterr()
    assert SECRET not in captured.out + captured.err + caplog.text


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("resource", ["channel", "transport", "connection", "all"])
def test_close_failures_report_safely_and_attempt_every_resource(
    session, language, resource, capsys, caplog
):
    resources = [session.channel, session.transport, session.connection]
    for acquired in resources if resource == "all" else [getattr(session, resource)]:
        acquired.close.side_effect = RuntimeError(SECRET)
    with i18n.language_context(language), pytest.raises(OSError) as caught:
        open_session(session)
    for acquired in resources:
        acquired.close.assert_called_once()
    assert "terminal-restored" in session.events
    assert (
        "La conexión SSH gestionada" if language == "es" else "The managed SSH connection"
    ) in str(caught.value)
    safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("language", ["en", "es"])
def test_handled_caller_exception_does_not_hide_close_failure(session, language, capsys, caplog):
    session.channel.close.side_effect = OSError(SECRET)
    try:
        raise RuntimeError("already handled caller state")
    except RuntimeError:
        with i18n.language_context(language), pytest.raises(OSError) as caught:
            open_session(session)
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()
    safe(caught.value, capsys, caplog)


@pytest.mark.parametrize("resource", ["channel", "transport", "connection"])
@pytest.mark.parametrize("kind", [KeyboardInterrupt, SystemExit])
def test_close_cancellation_attempts_all_then_preserves_object(session, resource, kind):
    cancel = kind() if kind is KeyboardInterrupt else kind(7)
    getattr(session, resource).close.side_effect = cancel
    for acquired in (session.channel, session.transport, session.connection):
        if acquired is not getattr(session, resource):
            acquired.close.side_effect = OSError(SECRET)
    with pytest.raises(kind) as caught:
        open_session(session)
    assert caught.value is cancel
    for acquired in (session.channel, session.transport, session.connection):
        acquired.close.assert_called_once()
    assert "terminal-restored" in session.events
    assert SECRET not in "".join(traceback.format_exception(caught.value))


@pytest.mark.parametrize("kind", [KeyboardInterrupt, SystemExit])
def test_primary_cancellation_wins_over_close_failures(session, kind):
    cancel = kind() if kind is KeyboardInterrupt else kind(8)
    session.transport.start_client.side_effect = cancel
    session.transport.close.side_effect = SystemExit(9)
    session.connection.close.side_effect = RuntimeError(SECRET)
    with pytest.raises(kind) as caught:
        open_session(session)
    assert caught.value is cancel
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    session.channel.close.assert_not_called()
    assert SECRET not in "".join(traceback.format_exception(caught.value))


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("primary", ["pin", "auth", "channel"])
def test_primary_failure_survives_all_cleanup_failures(session, language, primary, capsys, caplog):
    if primary == "pin":
        session.profile = type(session.profile)(fingerprint="SHA256:wrong")
    elif primary == "auth":
        session.transport.auth_password.side_effect = paramiko.AuthenticationException(SECRET)
    else:
        session.channel.get_pty.side_effect = paramiko.SSHException(SECRET)
    session.channel.close.side_effect = KeyboardInterrupt()
    session.transport.close.side_effect = SystemExit(9)
    session.connection.close.side_effect = RuntimeError(SECRET)
    with (
        i18n.language_context(language),
        pytest.raises(
            ValueError if primary == "pin" else PermissionError if primary == "auth" else OSError
        ) as caught,
    ):
        open_session(session)
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
    if primary == "channel":
        session.channel.close.assert_called_once()
    else:
        session.channel.close.assert_not_called()
    safe(caught.value, capsys, caplog)


def test_first_close_cancellation_keeps_precedence(session):
    first = KeyboardInterrupt()
    session.channel.close.side_effect = first
    session.transport.close.side_effect = SystemExit(7)
    session.connection.close.side_effect = OSError(SECRET)
    with pytest.raises(KeyboardInterrupt) as caught:
        open_session(session)
    assert caught.value is first
    session.transport.close.assert_called_once()
    session.connection.close.assert_called_once()
