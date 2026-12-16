"""Shared metadata and encrypted credential transactions for CLI and TUI."""

import hashlib
from contextlib import contextmanager

from lanctl.core.credentials import CredentialStore
from lanctl.core.database import DeviceDatabase
from lanctl.core.file_transaction import atomic_write_bytes, locked_files
from lanctl.core.storage_paths import require_distinct_stores
from lanctl.shared.protocol_names import normalize_protocol


class CredentialService:
    def __init__(self, database_path: str, store_path: str) -> None:
        self.database = DeviceDatabase(database_path)
        self.store = CredentialStore(store_path)
        require_distinct_stores({"devices": self.database.path, "credentials": self.store.path})

    @contextmanager
    def _transaction(self):
        with locked_files([self.store.path, self.database.path]):
            originals = {
                path: path.read_bytes() if path.exists() else None
                for path in (self.database.path, self.store.path)
            }
            try:
                yield
            except BaseException:  # restore both files on cancellation as well as errors
                for path, payload in originals.items():
                    if payload is None:
                        path.unlink(missing_ok=True)
                    else:
                        atomic_write_bytes(path, payload)
                raise

    def list(self) -> list[dict[str, str]]:
        devices = {device.device_id: device for device in self.database.load()}
        rows = self.store.metadata()
        for row in rows:
            device = devices.get(row["deviceId"])
            row["element"] = (
                device.alias or device.name or device.ip or device.mac
                if device
                else row["deviceId"]
            )
        return rows

    def set_secret(self, selector: str, protocol: str, username: str, password: str) -> str:
        """Shared credential transaction; interactive callers obtain the secret separately."""
        normalized = normalize_protocol(protocol)
        if not password or not username.strip():
            raise ValueError("usuario y contraseña son obligatorios")
        with self._transaction():
            device = self.database.resolve(selector)
            identifier = self.store.set(device.device_id, normalized, username, password)
            self.database.bind_credential(device.device_id, normalized, identifier)
        return identifier

    def revision(self):
        """Opaque revision of ciphertext, never a digest of a plaintext secret."""
        return hashlib.sha256(
            self.store.path.read_bytes() if self.store.path.exists() else b""
        ).hexdigest()

    def update_secret(self, identifier, expected, username, password=None):
        """Update an existing identity without re-binding it or exposing its secret."""
        if not isinstance(username, str) or not username.strip():
            raise ValueError("El usuario es obligatorio.")
        if password is not None and (not isinstance(password, str) or not password):
            raise ValueError("La nueva contraseña no puede estar vacía.")
        with locked_files((self.store.path,)):
            if not isinstance(expected, str) or expected != self.revision():
                raise ValueError("El almacén cambió en otra sesión. Recarga antes de editar.")
            entry = self.store.get(identifier)
            if entry["username"] == username.strip() and (
                password is None or password == entry["password"]
            ):
                return identifier
            self.store.set(
                entry["deviceId"],
                entry["protocol"],
                username.strip(),
                entry["password"] if password is None else password,
            )
        return identifier

    def delete(self, identifier: str) -> bool:
        with self._transaction():
            if not any(row["credentialId"] == identifier for row in self.store.metadata()):
                return False
            for device in self.database.load():
                for protocol, reference in tuple(device.credentials.items()):
                    if reference == identifier:
                        self.database.unbind_credential(device.device_id, protocol)
            return self.store.delete(identifier)
