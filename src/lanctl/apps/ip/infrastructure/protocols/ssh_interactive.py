"""Pinned password authentication and a bidirectional terminal, without subprocess secrets."""

from __future__ import annotations

import codecs
import hmac
import os
import select
import shutil
import socket
import sys
import time
from contextlib import contextmanager

from lanctl.shared.i18n import t

IS_WINDOWS = os.name == "nt"
WINDOWS_KEYS = {
    ";": "\x1bOP",
    "<": "\x1bOQ",
    "=": "\x1bOR",
    ">": "\x1bOS",
    "?": "\x1b[15~",
    "@": "\x1b[17~",
    "A": "\x1b[18~",
    "B": "\x1b[19~",
    "C": "\x1b[20~",
    "D": "\x1b[21~",
    "\x85": "\x1b[23~",
    "\x86": "\x1b[24~",
    "H": "\x1b[A",
    "P": "\x1b[B",
    "M": "\x1b[C",
    "K": "\x1b[D",
    "G": "\x1b[H",
    "O": "\x1b[F",
    "S": "\x1b[3~",
    "R": "\x1b[2~",
    "I": "\x1b[5~",
    "Q": "\x1b[6~",
}


class LocalTerminal:
    def __init__(self):
        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")

    def size(self):
        size = shutil.get_terminal_size(fallback=(120, 30))
        return size.columns, size.lines

    def read(self):
        if IS_WINDOWS:
            import msvcrt

            if not msvcrt.kbhit():
                return None
            value = msvcrt.getwch()
            if value in ("\x00", "\xe0"):
                value = WINDOWS_KEYS.get(msvcrt.getwch(), "")
            return value.encode("utf-8", errors="replace") or None
        if select.select([sys.stdin], [], [], 0)[0]:
            return os.read(sys.stdin.fileno(), 4096)
        return None

    def write(self, data):
        sys.stdout.write(self.decoder.decode(data))
        sys.stdout.flush()

    def finish(self):
        sys.stdout.write(self.decoder.decode(b"", final=True))
        sys.stdout.flush()


@contextmanager
def terminal_session():
    terminal = LocalTerminal()
    previous = None
    if not IS_WINDOWS:
        import termios
        import tty

        descriptor = sys.stdin.fileno()
        previous = termios.tcgetattr(descriptor)
    try:
        if previous is not None:
            tty.setraw(descriptor)
        yield terminal
    finally:
        if previous is not None:
            termios.tcsetattr(descriptor, termios.TCSADRAIN, previous)
        terminal.finish()


def relay(channel, terminal):
    size = None
    input_closed = False
    while True:
        try:
            if size is None:
                size = terminal.size()
            drained = False
            # A noisy peer cannot starve local input, resize or disconnect.
            for _ in range(4):
                if not channel.recv_ready():
                    drained = True
                    break
                data = channel.recv(65535)
                if not data:
                    return channel.recv_exit_status() if channel.exit_status_ready() else 0
                terminal.write(data)
            remote_done = channel.closed or (
                getattr(channel, "eof_received", False) and channel.exit_status_ready()
            )
            if remote_done and drained:
                return channel.recv_exit_status() if channel.exit_status_ready() else 0
            current_size = terminal.size()
            if current_size != size and not remote_done:
                channel.resize_pty(width=current_size[0], height=current_size[1])
                size = current_size
            if not input_closed:
                data = terminal.read()
                if data is not None and b"\x1d" in data:
                    return 0
                if data == b"":
                    if not remote_done:
                        channel.shutdown_write()
                    input_closed = True
                elif data is not None and not remote_done:
                    channel.sendall(data)
            time.sleep(0.02)
        except KeyboardInterrupt:
            # Console SIGINT can arrive during recv/write/resize/sleep as well
            # as keyboard polling. Keep one policy throughout the active PTY.
            if not channel.closed:
                channel.sendall(b"\x03")


def open_password_session(
    host, username, password, profile, *, transport_factory=None, terminal_factory=None
):
    from lanctl.apps.ip.infrastructure.protocols.ssh import _key_fingerprint, disabled_algorithms

    if not profile.fingerprint:
        raise ValueError(t("LANCTL.SSH.ERROR.PIN_REQUIRED"))
    if terminal_factory is None and not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise OSError(t("LANCTL.SSH.ERROR.INTERACTIVE_REQUIRED"))
    try:
        import paramiko
    except ImportError:
        raise OSError(t("LANCTL.SSH.ERROR.DEPENDENCY_REQUIRED")) from None

    connection = transport = channel = None
    primary_failed = False
    try:
        connection = socket.create_connection((host, profile.port), timeout=15)
        factory = transport_factory or paramiko.Transport
        transport = factory(connection, disabled_algorithms=disabled_algorithms(profile))
        transport.banner_timeout = transport.auth_timeout = 15
        security = transport.get_security_options()
        if profile.host_key_algorithms:
            security.key_types = tuple(
                dict.fromkeys((*profile.host_key_algorithms, *security.key_types))
            )
        if profile.kex_algorithms:
            security.kex = tuple(dict.fromkeys((*profile.kex_algorithms, *security.kex)))
        transport.start_client(timeout=15)
        actual = _key_fingerprint(transport.get_remote_server_key())
        if not hmac.compare_digest(actual, profile.fingerprint):
            raise ValueError(
                t("LANCTL.SSH.ERROR.HOST_KEY_CHANGED", expected=profile.fingerprint, actual=actual)
            )
        transport.auth_password(username, password, fallback=False)
        if not transport.is_authenticated():
            raise paramiko.AuthenticationException()
        channel = transport.open_session(timeout=15)
        channel.settimeout(1)
        columns, lines = shutil.get_terminal_size(fallback=(120, 30))
        channel.get_pty(term="xterm-256color", width=columns, height=lines)
        channel.invoke_shell()
        print(t("LANCTL.SSH.TERMINAL.DISCONNECT"), file=sys.stderr)
        with (terminal_factory or terminal_session)() as terminal:
            return relay(channel, terminal)
    except paramiko.AuthenticationException:
        primary_failed = True
        raise PermissionError(t("LANCTL.SSH.ERROR.AUTHENTICATION_FAILED")) from None
    except (paramiko.SSHException, OSError, EOFError):
        primary_failed = True
        raise OSError(t("LANCTL.SSH.ERROR.CONNECTION_FAILED")) from None
    except BaseException:  # track this call's failure without inheriting the caller's except state
        primary_failed = True
        raise
    finally:
        failed = False
        cleanup_cancel = None
        for resource in (channel, transport, connection):
            if resource is not None:
                try:
                    resource.close()
                except BaseException as error:  # noqa: BLE001 - attempt all closes before preserving cancellation
                    failed = True
                    if not isinstance(error, Exception) and cleanup_cancel is None:
                        cleanup_cancel = error
        if not primary_failed:
            if cleanup_cancel is not None:
                raise cleanup_cancel
            if failed:
                raise OSError(t("LANCTL.SSH.ERROR.CONNECTION_FAILED")) from None
