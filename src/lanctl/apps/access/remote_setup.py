"""Local, privileged first-account terminal setup for an installed Windows service."""

from __future__ import annotations

import ctypes
import os
import stat
import sys
from pathlib import Path

from lanctl.apps.access.auth import AuthenticationService
from lanctl.apps.access.store import AccessStore
from lanctl.core.file_transaction import locked_file
from lanctl.core.local_permissions import require_admin
from lanctl.shared.i18n import t


def _program_data():
    # Ask Windows rather than accepting an inherited environment override.
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    query = shell.SHGetFolderPathW
    query.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_wchar_p,
    ]
    query.restype = ctypes.c_long
    buffer = ctypes.create_unicode_buffer(260)
    if query(None, 0x0023, None, 0, buffer) != 0 or not buffer.value:
        raise OSError("Windows no pudo resolver el directorio de datos del servicio")
    return Path(buffer.value)


def _reject_redirected_paths(paths):
    for path in paths:
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(
            stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400
        ):
            raise ValueError("El asistente no admite rutas de servicio redirigidas")


def _installed_store_path():
    require_admin()
    from lanctl.core.config import CONFIG_PATH, load_config
    from lanctl.core.paths import is_portable_install

    if os.name != "nt" or not getattr(sys, "frozen", False) or is_portable_install():
        raise ValueError("Este asistente requiere LANCTL instalado en Windows")
    root = _program_data() / "LANCTL"
    target = root / "access" / "users.dc"
    _reject_redirected_paths(
        [
            root,
            root / "config",
            root / "config/config.json",
            target.parent,
            target,
            target.with_name("users.json"),
            target.with_name("users.dc.lock"),
        ]
    )
    if not target.parent.is_dir():
        raise ValueError("Ejecuta Setup para preparar el directorio protegido del servicio")
    if CONFIG_PATH.resolve() != (root / "config/config.json").resolve():
        raise ValueError(
            "La configuración personalizada requiere el administrador de acceso existente"
        )
    configured = str(load_config()["accessUsers"]).replace("\\", "/")
    if configured not in {"data/lc/access/users.dc", "data/lc/access/users.json"} and (
        not Path(configured).is_absolute() or Path(configured).resolve() != target.resolve()
    ):
        raise ValueError("El almacén personalizado requiere el administrador de acceso existente")
    if os.environ.get("LANCTL_SECRET_DIR") or os.environ.get("LANCTL_DATA_DIR"):
        raise ValueError("El asistente requiere las rutas de servicio de la instalación")
    return target


class InitialRemoteAccount:
    """Never expose this service as a remote endpoint or grant OS privileges."""

    def __init__(self, path):
        self.path = Path(path)

    def status(self):
        require_admin()
        with locked_file(self.path):
            has_users = bool(AccessStore(self.path).users())
        return {
            "scope": "service",
            "storage": str(self.path),
            "hasUsers": has_users,
            "canCreate": not has_users,
            "roleLabel": "Administrador de LANACCESS",
            "message": "Ya existen cuentas; se conservan sin cambios."
            if has_users
            else "Crea la primera cuenta remota del servicio. Este paso no activa SSH ni HTTPS.",
        }

    def create(self, username, password, confirmation):
        require_admin()
        if not isinstance(username, str) or not 3 <= len(username.strip()) <= 64:
            raise ValueError("Indica un usuario remoto de entre 3 y 64 caracteres")
        if not isinstance(password, str) or not 12 <= len(password) <= 1024:
            raise ValueError("La contraseña debe tener entre 12 y 1024 caracteres")
        if not isinstance(confirmation, str) or password != confirmation:
            raise ValueError("Las contraseñas no coinciden")
        with locked_file(self.path):
            store = AccessStore(self.path)
            if store.users():
                raise ValueError(
                    "Ya existen cuentas; usa el administrador de acceso para modificarlas"
                )
            user = AuthenticationService(store).add_user(
                username, roles=("administrator",), password=password
            )
        return {
            "created": True,
            "username": user.username,
            "scope": "service",
            "message": "Cuenta creada. Configura el acceso remoto antes de habilitar SSH o HTTPS.",
        }


def run_remote_setup():
    from getpass import getpass

    service = InitialRemoteAccount(_installed_store_path())
    status = service.status()
    print(status["message"])
    if not status["canCreate"]:
        return 0
    username = input(t("LANCTL.ACCESS.SETUP.USERNAME"))
    password = getpass(t("LANCTL.ACCESS.SETUP.PASSWORD"))
    confirmation = getpass(t("LANCTL.ACCESS.SETUP.CONFIRM"))
    result = service.create(username, password, confirmation)
    print(result["message"])
    return 0
