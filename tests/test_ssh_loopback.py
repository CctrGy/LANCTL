"""Real SSH transport on an ephemeral loopback-only server; all identity/data are synthetic."""

import socket
import threading
from contextlib import contextmanager

import paramiko
import pytest

from lanctl.apps.ip.infrastructure.protocols.ssh import (
    SshProfile,
    _key_fingerprint,
    open_colored_interactive,
)
from lanctl.apps.ip.infrastructure.protocols.ssh_interactive import open_password_session


@pytest.mark.parametrize("mode", ["success", "status-nine", "changed-key", "wrong-password"])
@pytest.mark.parametrize("route", ["managed", "colored"])
def test_password_transport_against_synthetic_loopback_server(mode, route, capsys):
    key = paramiko.RSAKey.generate(2048)
    authenticated = []
    received = []
    failure = []
    ready = threading.Event()
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    listener.settimeout(5)
    port = listener.getsockname()[1]

    class Server(paramiko.ServerInterface):
        def check_auth_password(self, username, password):
            authenticated.append(username)
            return (
                paramiko.AUTH_SUCCESSFUL
                if password == "loopback-fixture-password"
                else paramiko.AUTH_FAILED
            )

        def get_allowed_auths(self, username):
            return "password"

        def check_channel_request(self, kind, channel_id):
            return (
                paramiko.OPEN_SUCCEEDED
                if kind == "session"
                else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
            )

        def check_channel_pty_request(
            self, channel, term, width, height, pixelwidth, pixelheight, modes
        ):
            return True

        def check_channel_shell_request(self, channel):
            ready.set()
            return True

    def serve():
        transport = connection = channel = None
        try:
            connection, _ = listener.accept()
            transport = paramiko.Transport(connection)
            transport.add_server_key(key)
            transport.start_server(server=Server())
            channel = transport.accept(3)
            if channel is not None:
                assert ready.wait(3)
                channel.sendall(b"synthetic remote prompt\r\n")
                channel.settimeout(3)
                received.append(channel.recv(1024))
                channel.sendall(b"synthetic goodbye\r\n")
                channel.send_exit_status(9 if mode == "status-nine" else 0)
                channel.shutdown_write()
                channel.close()
        except (EOFError, OSError, paramiko.SSHException) as error:
            if mode in {"success", "status-nine"}:
                failure.append(type(error).__name__)
        finally:
            for resource in (channel, transport, connection, listener):
                if resource is not None:
                    resource.close()

    thread = threading.Thread(target=serve, name="synthetic SSH loopback", daemon=True)
    thread.start()
    output = []

    class Terminal:
        sent = False

        def size(self):
            return 80, 24

        def write(self, data):
            output.append(data)

        def read(self):
            if output and not self.sent:
                self.sent = True
                return b"exit\r"
            return None

    @contextmanager
    def local():
        yield Terminal()

    pinned_key = paramiko.RSAKey.generate(2048) if mode == "changed-key" else key
    profile = SshProfile(port=port, fingerprint=_key_fingerprint(pinned_key))

    def connect(password):
        if route == "colored":
            return open_colored_interactive(
                "127.0.0.1", "fixture-user", password, profile, input_fn=lambda _: "exit"
            )
        return open_password_session(
            "127.0.0.1", "fixture-user", password, profile, terminal_factory=local
        )

    try:
        if mode in {"success", "status-nine"}:
            assert connect("loopback-fixture-password") == (9 if mode == "status-nine" else 0)
            assert authenticated == ["fixture-user"]
            assert received == [b"exit\n" if route == "colored" else b"exit\r"]
            if route == "managed":
                assert b"synthetic goodbye" in b"".join(output)
            else:
                assert "synthetic goodbye" in capsys.readouterr().out
        else:
            with pytest.raises(ValueError if mode == "changed-key" else PermissionError):
                connect("wrong-password")
            assert authenticated == ([] if mode == "changed-key" else ["fixture-user"])
    finally:
        listener.close()
        thread.join(6)
    assert not thread.is_alive() and failure == []
