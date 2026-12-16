"""Synthetic preflight identity; no user configuration, credentials or external hosts."""

import base64
import hashlib
import logging
import socket
import threading
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import Mock

import paramiko
import pytest

from lanctl.apps.ip.infrastructure.protocols import ssh


def fingerprint(blob):
    return "SHA256:" + base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")


def test_verified_identity_loopback_same_negotiation_without_authentication(monkeypatch):
    key_a = paramiko.RSAKey.generate(2048)
    key_b = paramiko.RSAKey.generate(2048)
    original_transport = paramiko.Transport
    for key, expected, matches in ((key_a, key_a, True), (key_b, key_a, False)):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(5)
        auth, errors = [], []
        server_started = threading.Event()
        client_finished = threading.Event()

        class ClientTransport(original_transport):
            def close(self):
                assert server_started.wait(5), "server did not complete key exchange"
                super().close()

        monkeypatch.setattr(paramiko, "Transport", ClientTransport)

        class Server(paramiko.ServerInterface):
            def check_auth_none(self, username):
                auth.append(username)
                return paramiko.AUTH_FAILED

        def serve():
            transport = None
            phase = "accept"
            try:
                connection, _ = listener.accept()
                phase = "start_server"
                transport = original_transport(connection)
                transport.add_server_key(key)
                transport.start_server(server=Server())
                phase = "await_client"
                server_started.set()
                if not client_finished.wait(5):
                    errors.append((phase, "timeout"))
            except Exception as error:
                errors.append((phase, type(error).__name__))
            finally:
                if transport is not None:
                    transport.close()
                listener.close()

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        profile = ssh.SshProfile(
            port=listener.getsockname()[1], fingerprint=fingerprint(expected.asbytes())
        )
        try:
            if matches:
                result = ssh._verified_host_key("127.0.0.1", profile)
                assert result.key_blob == key.asbytes()
                assert result.key_format == "ssh-rsa"
                assert result.negotiated_algorithm in {"rsa-sha2-512", "rsa-sha2-256"}
                assert result.negotiated_algorithm != result.key_format
                assert result.legacy_used is False
                with pytest.raises(FrozenInstanceError):
                    result.legacy_used = True
            else:
                with pytest.raises(ValueError, match="ALERTA: la huella SSH ha cambiado"):
                    ssh._verified_host_key("127.0.0.1", profile)
        finally:
            client_finished.set()
            thread.join(6)
            listener.close()
        assert not thread.is_alive() and auth == [] and errors == []


def test_missing_pin_is_rejected_before_io(monkeypatch):
    negotiate = Mock(side_effect=AssertionError("unexpected connection"))
    monkeypatch.setattr(ssh, "_negotiate_host_key", negotiate)
    with pytest.raises(ValueError, match="huella SSH no está fijada"):
        ssh._verified_host_key("invalid", ssh.SshProfile())
    negotiate.assert_not_called()


@pytest.mark.parametrize(
    "algorithm", [None, "", "ssh-rsa cert", "ssh-rsa\n", "é", "ssh-rsa-cert-v01@openssh.com"]
)
def test_private_identity_rejects_missing_or_unsafe_algorithm(monkeypatch, algorithm):
    key = SimpleNamespace(asbytes=lambda: b"public", get_name=lambda: "ssh-rsa")
    monkeypatch.setattr(ssh, "_negotiate_host_key", lambda *args: (key, algorithm, False))
    with pytest.raises(ValueError, match="algoritmo de clave SSH"):
        ssh._verified_host_key("host", ssh.SshProfile(fingerprint=fingerprint(b"public")))


@pytest.mark.parametrize("key_format", [None, "ssh-rsa\n", "ssh-rsa-cert-v01@openssh.com"])
def test_private_identity_rejects_unsafe_key_format(monkeypatch, key_format):
    key = SimpleNamespace(asbytes=lambda: b"public", get_name=lambda: key_format)
    monkeypatch.setattr(ssh, "_negotiate_host_key", lambda *args: (key, "rsa-sha2-512", False))
    with pytest.raises(ValueError, match="algoritmo de clave SSH"):
        ssh._verified_host_key("host", ssh.SshProfile(fingerprint=fingerprint(b"public")))


def test_private_identity_copies_public_blob_and_retains_legacy_flag(monkeypatch):
    blob = bytearray(b"public")
    key = SimpleNamespace(asbytes=lambda: blob, get_name=lambda: "ssh-rsa")
    monkeypatch.setattr(ssh, "_negotiate_host_key", lambda *args: (key, "ssh-rsa", True))
    result = ssh._verified_host_key("host", ssh.SshProfile(fingerprint=fingerprint(blob)))
    blob[0] = 0
    assert result.key_blob == b"public" and result.legacy_used is True


def test_public_wrappers_preserve_tuple_and_global_patchpoint(monkeypatch):
    key = SimpleNamespace(asbytes=lambda: b"public")
    monkeypatch.setattr(ssh, "_negotiate_host_key", lambda *args: (key, None, True))
    assert ssh.host_fingerprint("host", ssh.SshProfile(), 7) == (fingerprint(b"public"), True)
    fake = Mock(return_value=("SHA256:fixture", True))
    monkeypatch.setattr(ssh, "host_fingerprint", fake)
    assert ssh.verify_pinned_host("host", ssh.SshProfile(fingerprint="SHA256:fixture")) is True
    fake.assert_called_once()
    with pytest.raises(ValueError, match="ALERTA"):
        ssh.verify_pinned_host("host", ssh.SshProfile(fingerprint="SHA256:other"))
    fake.reset_mock()
    with pytest.raises(ValueError, match="huella SSH no está fijada"):
        ssh.verify_pinned_host("host", ssh.SshProfile())
    fake.assert_not_called()


@pytest.mark.parametrize(
    "legacy_enabled, first_failure", [(False, False), (True, False), (True, True), (False, True)]
)
def test_negotiation_legacy_order_close_and_logger(monkeypatch, legacy_enabled, first_failure):
    created = []
    key = SimpleNamespace(asbytes=lambda: b"public")

    class Transport:
        def __init__(self, connection):
            self.index = len(created)
            self.security = SimpleNamespace(
                key_types=("ssh-rsa", "rsa-sha2-512"), kex=("diffie-hellman-group14-sha1", "modern")
            )
            self.closed = False
            created.append(self)

        def get_security_options(self):
            return self.security

        def start_client(self, timeout):
            assert timeout == 8
            if self.index == 0 and first_failure:
                raise paramiko.SSHException("fixture")

        def get_remote_server_key(self):
            return key

        def close(self):
            self.closed = True

    monkeypatch.setattr(paramiko, "Transport", Transport)
    connect = Mock(return_value=object())
    monkeypatch.setattr(ssh.socket, "create_connection", connect)
    logger = logging.getLogger("paramiko.transport")
    level = logger.level
    profile = ssh.SshProfile(port=2200, host_key_algorithms=("ssh-rsa",) if legacy_enabled else ())
    if first_failure and not legacy_enabled:
        with pytest.raises(paramiko.SSHException, match="fixture"):
            ssh.host_fingerprint("host", profile, 8)
    else:
        assert ssh.host_fingerprint("host", profile, 8) == (fingerprint(b"public"), first_failure)
    assert logger.level == level and all(item.closed for item in created)
    assert connect.call_count == (2 if legacy_enabled and first_failure else 1)
    assert "ssh-rsa" not in created[0].security.key_types
    if len(created) == 2:
        assert created[1].security.key_types[0] == "ssh-rsa"
