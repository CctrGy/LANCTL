from __future__ import annotations

import base64
import codecs
import hashlib
import hmac
import logging
import math
import re
import shutil
import socket
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass

from lanctl.shared.i18n import t

LEGACY_HOST_KEYS = {"ssh-rsa"}
LEGACY_KEX = {"diffie-hellman-group14-sha1"}
SSH_PROFILES = {
    "ssh_legacy_cisco_s300": {
        "profile": "ssh_legacy_cisco_s300",
        "port": 22,
        "driver": "cisco_s300",
        "hostKeyAlgorithms": ["ssh-rsa"],
        "kexAlgorithms": ["diffie-hellman-group14-sha1"],
        "legacyWarning": True,
    },
    "ssh_esp32_rack_monitor": {
        "profile": "ssh_esp32_rack_monitor",
        "port": 22,
        "driver": "generic",
        "hostKeyAlgorithms": [],
        "kexAlgorithms": [],
        "legacyWarning": False,
        "terminalAdapter": "esp32_rack_monitor",
        "role": "rack_manager_monitor",
    },
}


@dataclass(frozen=True)
class SshProfile:
    port: int = 22
    driver: str = "autodetect"
    host_key_algorithms: tuple[str, ...] = ()
    kex_algorithms: tuple[str, ...] = ()
    fingerprint: str = ""

    @classmethod
    def from_options(cls, options: dict) -> SshProfile:
        profile = cls(
            port=int(options.get("port", 22)),
            driver=str(options.get("driver", "autodetect")),
            host_key_algorithms=tuple(options.get("hostKeyAlgorithms", [])),
            kex_algorithms=tuple(options.get("kexAlgorithms", [])),
            fingerprint=str(options.get("hostFingerprint", "")),
        )
        if not 1 <= profile.port <= 65535:
            raise ValueError("el puerto SSH debe estar entre 1 y 65535")
        unknown_keys = set(profile.host_key_algorithms) - LEGACY_HOST_KEYS
        unknown_kex = set(profile.kex_algorithms) - LEGACY_KEX
        if unknown_keys or unknown_kex:
            raise ValueError("el perfil solicita algoritmos SSH heredados no autorizados")
        return profile

    def openssh_arguments(self, host: str, username: str) -> list[str]:
        arguments = ["ssh", "-p", str(self.port)]
        for algorithm in self.host_key_algorithms:
            arguments.append(f"-oHostKeyAlgorithms=+{algorithm}")
        for algorithm in self.kex_algorithms:
            arguments.append(f"-oKexAlgorithms=+{algorithm}")
        arguments.append(f"{username}@{host}")
        return arguments


def disabled_algorithms(profile: SshProfile) -> dict[str, list[str]]:
    """Bloquea SHA-1 salvo que un perfil heredado lo solicite expresamente."""
    return {
        "keys": sorted(LEGACY_HOST_KEYS - set(profile.host_key_algorithms)),
        # Estas operaciones usan contraseña; no necesitan firmas RSA/SHA-1 para
        # autenticar al usuario.
        "pubkeys": ["ssh-rsa", "ssh-dss"],
        "kex": sorted(LEGACY_KEX - set(profile.kex_algorithms)),
    }


def tcp_available(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def arp_mac(host: str) -> str:
    """Devuelve la MAC observada en ARP sin alterar la identidad almacenada."""
    try:
        result = subprocess.run(
            ["arp", "-a", host],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    match = re.search(r"(?:[0-9a-fA-F]{2}[-:]){5}[0-9a-fA-F]{2}", result.stdout)
    return match.group(0).replace("-", ":").upper() if match else ""


def _negotiate_host_key(host: str, profile: SshProfile, timeout: float):
    """Negocia una clave pública y captura el algoritmo antes de cerrar."""
    try:
        import paramiko
    except ImportError as error:
        raise OSError("falta Paramiko para verificar la huella SSH") from error

    def negotiate(legacy: bool):
        connection = socket.create_connection((host, profile.port), timeout=timeout)
        transport = paramiko.Transport(connection)
        transport.banner_timeout = timeout
        security = transport.get_security_options()
        if legacy:
            security.key_types = tuple(
                dict.fromkeys((*profile.host_key_algorithms, *security.key_types))
            )
            security.kex = tuple(dict.fromkeys((*profile.kex_algorithms, *security.kex)))
        else:
            security.key_types = tuple(
                item for item in security.key_types if item not in LEGACY_HOST_KEYS
            )
            security.kex = tuple(item for item in security.kex if item not in LEGACY_KEX)
        try:
            transport.start_client(timeout=timeout)
            key = transport.get_remote_server_key()
            return key, getattr(transport, "host_key_type", None)
        finally:
            transport.close()

    legacy_used = False
    transport_logger = logging.getLogger("paramiko.transport")
    previous_level = transport_logger.level
    try:
        # El rechazo de algoritmos modernos es una rama esperada para perfiles
        # heredados. Paramiko lo registra desde su hilo interno aunque después
        # se pruebe el modo alternativo.
        transport_logger.setLevel(logging.CRITICAL)
        try:
            key, algorithm = negotiate(False)
        except (paramiko.SSHException, EOFError):
            if not profile.host_key_algorithms and not profile.kex_algorithms:
                raise
            key, algorithm = negotiate(True)
            legacy_used = True
    finally:
        transport_logger.setLevel(previous_level)
    return key, algorithm, legacy_used


def host_fingerprint(host: str, profile: SshProfile, timeout: float = 5.0) -> tuple[str, bool]:
    """Obtiene la huella; prueba algoritmos modernos antes del modo heredado."""
    key, _, legacy_used = _negotiate_host_key(host, profile, timeout)
    digest = base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip("=")
    return f"SHA256:{digest}", legacy_used


@dataclass(frozen=True)
class _VerifiedHostKey:
    key_blob: bytes
    key_format: str
    negotiated_algorithm: str
    legacy_used: bool


def _verified_host_key(host: str, profile: SshProfile, timeout: float = 5.0) -> _VerifiedHostKey:
    """Devuelve exclusivamente la identidad pública de un pin coincidente."""
    if not profile.fingerprint:
        raise ValueError(
            "la huella SSH no est\u00e1 fijada; usa primero 'run ssh ELEMENTO fingerprint' "
            "y despu\u00e9s 'run ssh ELEMENTO trust HUELLA'"
        )
    key, algorithm, legacy_used = _negotiate_host_key(host, profile, timeout)
    blob = bytes(key.asbytes())
    digest = base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")
    current = f"SHA256:{digest}"
    if current != profile.fingerprint:
        raise ValueError(
            f"ALERTA: la huella SSH ha cambiado (esperada {profile.fingerprint}, actual {current})"
        )
    key_format = key.get_name()
    if (
        not isinstance(algorithm, str)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9@._+-]*", algorithm)
        or "-cert-" in algorithm
        or not isinstance(key_format, str)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9@._+-]*", key_format)
        or "-cert-" in key_format
    ):
        raise ValueError("el algoritmo de clave SSH negociado no es válido para verificar el pin")
    return _VerifiedHostKey(blob, key_format, algorithm, legacy_used)


def verify_pinned_host(host: str, profile: SshProfile) -> bool:
    if not profile.fingerprint:
        raise ValueError(
            "la huella SSH no est\u00e1 fijada; usa primero 'run ssh ELEMENTO fingerprint' "
            "y despu\u00e9s 'run ssh ELEMENTO trust HUELLA'"
        )
    current, legacy_used = host_fingerprint(host, profile)
    if current != profile.fingerprint:
        raise ValueError(
            f"ALERTA: la huella SSH ha cambiado (esperada {profile.fingerprint}, actual {current})"
        )
    return legacy_used


def run_show_command(
    host: str,
    username: str,
    password: str,
    profile: SshProfile,
    command: str,
    connector: Callable | None = None,
) -> str:
    """Ejecuta exclusivamente consultas `show` mediante Netmiko."""
    if not command.strip().casefold().startswith("show "):
        raise ValueError("solo se permiten comandos Cisco de consulta que empiecen por 'show '")
    if not profile.fingerprint:
        raise ValueError("la huella SSH debe estar fijada antes de operar")
    import paramiko

    class PinnedHostKeyPolicy(paramiko.MissingHostKeyPolicy):
        def missing_host_key(self, client, hostname, key):
            presented = _key_fingerprint(key)
            if not hmac.compare_digest(presented, profile.fingerprint):
                raise ValueError(
                    "ALERTA: la huella SSH ha cambiado "
                    f"(esperada {profile.fingerprint}, actual {presented})"
                )

    if connector is None:
        try:
            from netmiko import ConnectHandler
        except ImportError as error:
            raise OSError("falta Netmiko; instala las dependencias del proyecto") from error
        except AttributeError as error:
            if "serial" in str(error).casefold():
                raise OSError(
                    "Netmiko est\u00e1 cargando el paquete 'serial' incorrecto; "
                    "desinstala 'serial' y reinstala 'pyserial'"
                ) from error
            raise
        connector = ConnectHandler

    parameters = {
        "device_type": profile.driver,
        "host": host,
        "port": profile.port,
        "username": username,
        "password": password,
        "auto_connect": False,
        "ssh_strict": True,
        "system_host_keys": False,
        "alt_host_keys": False,
        # Un perfil heredado puede retirar una entrada concreta de esta lista;
        # la excepción queda acotada a esta conexión y a una huella fijada.
        "disabled_algorithms": disabled_algorithms(profile),
    }
    connection = connector(**parameters)
    try:
        # Netmiko 4.x permite separar construcción y conexión. Instalar la
        # política antes de _open garantiza validación antes de autenticar.
        connection.key_policy = PinnedHostKeyPolicy()
        connection._open()
        return str(connection.send_command(command))
    finally:
        connection.disconnect()


def run_remote_command(
    host: str,
    username: str,
    password: str,
    profile: SshProfile,
    command: str,
    *,
    timeout: float = 15.0,
    transport_factory=None,
) -> tuple[int, str, str]:
    """Ejecuta un comando explícito tras verificar la host key fijada.

    No abre una shell ni acepta algoritmos heredados fuera del perfil del
    dispositivo. El llamador sigue siendo responsable de permitir únicamente
    comandos previamente construidos o configurados por un administrador.
    """

    if not profile.fingerprint:
        raise ValueError("la huella SSH debe estar fijada antes de operar")
    try:
        import paramiko
    except ImportError as error:
        raise OSError("falta Paramiko para ejecutar la operación SSH") from error

    connection = socket.create_connection((host, profile.port), timeout=timeout)
    transport = (
        transport_factory(connection)
        if transport_factory is not None
        else paramiko.Transport(connection, disabled_algorithms=disabled_algorithms(profile))
    )
    security = transport.get_security_options()
    if profile.host_key_algorithms:
        security.key_types = tuple(
            dict.fromkeys((*profile.host_key_algorithms, *security.key_types))
        )
    if profile.kex_algorithms:
        security.kex = tuple(dict.fromkeys((*profile.kex_algorithms, *security.kex)))
    try:
        transport.start_client(timeout=timeout)
        presented = _key_fingerprint(transport.get_remote_server_key())
        if not hmac.compare_digest(presented, profile.fingerprint):
            raise ValueError(
                "ALERTA: la huella SSH ha cambiado "
                f"(esperada {profile.fingerprint}, actual {presented})"
            )
        transport.auth_password(username, password)
        channel = transport.open_session(timeout=timeout)
        channel.settimeout(timeout)
        # El comando procede exclusivamente de plantillas configuradas por un
        # administrador; nunca se concatena entrada libre del usuario remoto.
        channel.exec_command(command)  # nosec B601
        stdout = channel.makefile("r", -1).read()
        stderr = channel.makefile_stderr("r", -1).read()

        def decode(value):
            return (
                value.decode("utf-8", errors="replace") if isinstance(value, bytes) else str(value)
            )

        return channel.recv_exit_status(), decode(stdout), decode(stderr)
    finally:
        transport.close()


def _reject_native_ssh() -> None:
    raise ValueError(t("LANCTL.SSH.ERROR.NATIVE_UNAVAILABLE")) from None


def open_interactive(
    host: str, username: str, profile: SshProfile, *, password: str | None = None
) -> int:
    """Use a pinned managed session; reject unbound native SSH connections."""
    if password is not None:
        from lanctl.apps.ip.infrastructure.protocols.ssh_interactive import open_password_session

        return open_password_session(host, username, password, profile)
    _reject_native_ssh()


def open_colored_interactive(
    host: str,
    username: str,
    password: str,
    profile: SshProfile,
    *,
    theme: str = "generic",
    input_fn: Callable[[str], str] = input,
) -> int:
    """Terminal SSH lineal cuyo flujo de salida puede decorar LANCTL."""
    if not profile.fingerprint:
        raise ValueError(t("LANCTL.SSH.ERROR.PIN_REQUIRED")) from None
    try:
        import paramiko
    except ImportError:
        raise OSError(t("LANCTL.SSH.ERROR.DEPENDENCY_REQUIRED")) from None

    connection = transport = channel = output_state = None
    primary_failed = False
    try:
        connection = socket.create_connection((host, profile.port), timeout=8.0)
        transport = paramiko.Transport(connection, disabled_algorithms=disabled_algorithms(profile))
        transport.banner_timeout = transport.auth_timeout = 8.0
        security = transport.get_security_options()
        if profile.host_key_algorithms:
            security.key_types = tuple(
                dict.fromkeys((*profile.host_key_algorithms, *security.key_types))
            )
        if profile.kex_algorithms:
            security.kex = tuple(dict.fromkeys((*profile.kex_algorithms, *security.kex)))
        transport.start_client(timeout=8.0)
        presented = _key_fingerprint(transport.get_remote_server_key())
        if not hmac.compare_digest(presented, profile.fingerprint):
            raise ValueError(
                t(
                    "LANCTL.SSH.ERROR.HOST_KEY_CHANGED",
                    expected=profile.fingerprint,
                    actual=presented,
                )
            ) from None
        transport.auth_password(username, password, fallback=False)
        if not transport.is_authenticated():
            raise paramiko.AuthenticationException()
        channel = transport.open_session(timeout=8.0)
        channel.settimeout(8.0)
        size = shutil.get_terminal_size(fallback=(120, 30))
        channel.get_pty(term="xterm-256color", width=size.columns, height=size.lines)
        channel.invoke_shell()
        output_state = _ColoredOutputState(theme)
        print(t("LANCTL.SSH.TERMINAL.LINE_MODE"), file=sys.stderr)
        _write_colored(
            _receive_until_idle(channel, idle=0.8, state=output_state), theme, state=output_state
        )
        while True:
            output_state.observe_end(channel)
            if output_state.final_deadline is not None:
                return _finish_colored(channel, output_state)
            try:
                command = input_fn("")
            except (EOFError, KeyboardInterrupt):
                output_state.observe_end(channel)
                if output_state.final_deadline is None:
                    channel.sendall(b"exit\n")
                print()
                _write_colored(
                    _receive_until_idle(channel, state=output_state), theme, state=output_state
                )
                return channel.recv_exit_status() if channel.exit_status_ready() else 0
            output_state.observe_end(channel)
            if output_state.final_deadline is not None:
                return _finish_colored(channel, output_state)
            channel.sendall((command + "\n").encode("utf-8"))
            _write_colored(
                _receive_until_idle(channel, state=output_state), theme, state=output_state
            )
    except paramiko.AuthenticationException:
        primary_failed = True
        raise PermissionError(t("LANCTL.SSH.ERROR.AUTHENTICATION_FAILED")) from None
    except (paramiko.SSHException, OSError, EOFError):
        primary_failed = True
        raise OSError(t("LANCTL.SSH.ERROR.CONNECTION_FAILED")) from None
    except BaseException:  # mark only this call's failure, then preserve it
        primary_failed = True
        raise
    finally:
        cleanup_failed = False
        cleanup_cancel = None
        for resource in (output_state, channel, transport, connection):
            if resource is not None:
                try:
                    resource.close()
                except BaseException as error:  # noqa: BLE001 - finish cleanup, then preserve cancellation
                    cleanup_failed = True
                    if not isinstance(error, Exception) and cleanup_cancel is None:
                        cleanup_cancel = error
        if not primary_failed:
            if cleanup_cancel is not None:
                raise cleanup_cancel
            if cleanup_failed:
                raise OSError(t("LANCTL.SSH.ERROR.CONNECTION_FAILED")) from None


def _key_fingerprint(key) -> str:
    digest = base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip("=")
    return f"SHA256:{digest}"


class _ColoredOutputState:
    def __init__(self, theme: str):
        self.theme = theme
        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.ansi_passthrough = False
        self.eof_seen = False
        self.final_deadline: float | None = None
        self.finished = False

    def observe_end(self, channel, now=None):
        if self.final_deadline is None and (
            self.eof_seen
            or channel.closed
            or getattr(channel, "eof_received", False)
            or channel.exit_status_ready()
        ):
            self.final_deadline = (time.monotonic() if now is None else now) + 8.0

    def close(self):
        if self.finished:
            return
        self.finished = True
        tail = self.decoder.decode(b"", final=True)
        if tail:
            _write_colored(tail, self.theme, state=self)


def _receive_until_idle(
    channel,
    idle: float = 0.35,
    *,
    state: _ColoredOutputState | None = None,
    max_bytes: int = 262144,
    max_seconds: float = 1.0,
) -> str:
    try:
        valid = (
            type(max_bytes) is int
            and max_bytes > 0
            and type(idle) in (int, float)
            and type(max_seconds) in (int, float)
            and math.isfinite(idle)
            and math.isfinite(max_seconds)
            and idle >= 0
            and max_seconds > 0
        )
    except (OverflowError, TypeError, ValueError):
        valid = False
    if not valid:
        raise ValueError(t("LANCTL.SSH.ERROR.RECEIVE_LIMITS")) from None
    chunks: list[bytes] = []
    received = 0
    started = time.monotonic()
    deadline = started + max_seconds
    idle_deadline = started + idle
    while True:
        now = time.monotonic()
        if state is not None:
            state.observe_end(channel, now)
            if state.final_deadline is not None:
                deadline = min(deadline, state.final_deadline)
        if received >= max_bytes or now >= deadline:
            break
        if channel.recv_ready():
            chunk = channel.recv(min(65535, max_bytes - received))
            if not chunk:
                if state is not None:
                    state.eof_seen = True
                    state.observe_end(channel)
                break
            chunks.append(chunk)
            received += len(chunk)
            idle_deadline = time.monotonic() + idle
            continue
        if (
            channel.closed
            or getattr(channel, "eof_received", False)
            or (state is not None and state.eof_seen)
            or now >= idle_deadline
        ):
            break
        time.sleep(0.015)
    raw = b"".join(chunks)
    return state.decoder.decode(raw) if state is not None else raw.decode("utf-8", errors="replace")


def _finish_colored(channel, state: _ColoredOutputState) -> int:
    state.observe_end(channel)
    while True:
        now = time.monotonic()
        if state.final_deadline is None or now >= state.final_deadline:
            raise OSError(t("LANCTL.SSH.ERROR.CONNECTION_FAILED")) from None
        if channel.recv_ready():
            _write_colored(
                _receive_until_idle(
                    channel, state=state, max_seconds=min(1.0, state.final_deadline - now)
                ),
                state.theme,
                state=state,
            )
            continue
        ready = channel.exit_status_ready()
        if channel.closed:
            return channel.recv_exit_status() if ready else -1
        if (state.eof_seen or getattr(channel, "eof_received", False)) and ready:
            return channel.recv_exit_status()
        value = _receive_until_idle(
            channel, state=state, max_seconds=min(1.0, state.final_deadline - now)
        )
        _write_colored(value, state.theme, state=state)
        if not value:
            time.sleep(0.015)


def _write_colored(value: str, theme: str, *, state: _ColoredOutputState | None = None) -> None:
    if not value:
        return
    from lanctl.apps.ip.infrastructure.terminals.ssh_color import colorize_ssh_output

    if state is not None and "\x1b" in value:
        state.ansi_passthrough = True
    sys.stdout.write(
        value if state is not None and state.ansi_passthrough else colorize_ssh_output(value, theme)
    )
    sys.stdout.flush()
