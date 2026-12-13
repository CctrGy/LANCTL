"""Informational plugin inventory; manifests and authorization remain authoritative."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from lanctl.core.file_transaction import locked_file, update_json
from lanctl.core.plugins.github import is_official, repository

_PRESERVE_SOURCE = object()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class PluginSources:
    def __init__(self, path: Path):
        self.path = path

    @staticmethod
    def _validate(data: dict) -> dict:
        if (
            not isinstance(data, dict)
            or data.get("schemaVersion") != 1
            or not isinstance(data.get("plugins"), dict)
        ):
            raise ValueError("plugins.json no válido")
        for plugin_id, entry in data["plugins"].items():
            if not isinstance(entry, dict):
                raise ValueError("Origen de plugin no válido")
            url = entry.get("url")
            if url is not None:
                if not isinstance(url, str):
                    raise ValueError("Origen de plugin no válido")
                repo = repository(url)
                expected = "lanctl." + repo.split("/", 1)[1][len("LANCTL.plugin-") :].lower()
                if plugin_id != expected:
                    raise ValueError("El origen no coincide con el identificador del plugin")
        return data

    def load(self) -> dict:
        with locked_file(self.path):
            if not self.path.exists():
                return {}
            return self._validate(json.loads(self.path.read_text(encoding="utf-8")))["plugins"]

    def set(self, plugin_id: str, url: str) -> None:
        entry = {"url": f"https://github.com/{repository(url)}"}
        self._validate({"schemaVersion": 1, "plugins": {plugin_id: entry}})

        def mutate(data):
            plugins = self._validate(data)["plugins"]
            previous = plugins.setdefault(plugin_id, {})
            if previous.get("url") != entry["url"]:
                for key in (
                    "lastCheckedAt",
                    "latestVersion",
                    "updateStatus",
                    "lastCheckError",
                    "sourceCommit",
                    "sourceRef",
                    "latestCommit",
                ):
                    previous.pop(key, None)
            previous.update(entry)
            repo = repository(url)
            previous.update(repositoryOwner=repo.split("/", 1)[0], official=is_official(repo))

        update_json(self.path, lambda: {"schemaVersion": 1, "plugins": {}}, mutate)

    def record(
        self,
        plugin,
        *,
        source_url=_PRESERVE_SOURCE,
        installed: bool = False,
        source_commit: str | None = None,
        source_ref: str | None = None,
    ) -> None:
        """Refresh only descriptive data from a plugin inspected by the manager."""
        manifest = plugin.manifest

        def mutate(data):
            plugins = self._validate(data)["plugins"]
            previous = plugins.get(manifest.plugin_id, {})
            url = previous.get("url") if source_url is _PRESERVE_SOURCE else source_url
            repo = repository(url) if url else None
            entry = {
                **previous,
                "url": f"https://github.com/{repo}" if repo else None,
                "name": manifest.name,
                "installedVersion": manifest.version,
                "author": manifest.author,
                "description": manifest.description,
                "repositoryOwner": repo.split("/", 1)[0] if repo else None,
                "official": is_official(repo) if repo else False,
                "runtime": manifest.runtime,
                "capabilities": list(manifest.capabilities),
                "requestedPermissions": list(manifest.permissions),
                "dependencies": [
                    {"id": dep.plugin_id, "version": dep.version} for dep in manifest.dependencies
                ],
                "lanctl": {
                    "minimumVersion": manifest.minimum_lanctl,
                    "maximumVersion": manifest.maximum_lanctl,
                },
                "path": str(plugin.path),
                "checksum": plugin.checksum,
                "signature": plugin.signature,
                "installedAt": previous.get("installedAt"),
                "lastInstalledAt": previous.get("lastInstalledAt"),
            }
            if installed:
                now = _now()
                entry["installedAt"] = entry["installedAt"] or now
                entry["lastInstalledAt"] = now
                entry["sourceCommit"] = source_commit
                entry["sourceRef"] = source_ref
            elif previous.get("url") != entry["url"]:
                entry.pop("sourceCommit", None)
                entry.pop("sourceRef", None)
            if (
                installed
                or previous.get("url") != entry["url"]
                or previous.get("installedVersion") != manifest.version
            ):
                for key in (
                    "lastCheckedAt",
                    "latestVersion",
                    "updateStatus",
                    "lastCheckError",
                    "latestCommit",
                ):
                    entry.pop(key, None)
            self._validate({"schemaVersion": 1, "plugins": {manifest.plugin_id: entry}})
            plugins[manifest.plugin_id] = entry

        update_json(self.path, lambda: {"schemaVersion": 1, "plugins": {}}, mutate)

    def sync(self, plugins) -> dict:
        """Enrich legacy URL-only entries without inventing installation dates."""
        for plugin in plugins:
            self.record(plugin)
        return self.load()

    def record_check(self, plugin_id: str, url: str, result: dict) -> None:
        def mutate(data):
            entry = self._validate(data)["plugins"].get(plugin_id)
            # A concurrent source change invalidates this network response.
            if (
                entry is None
                or entry.get("url") != url
                or entry.get("installedVersion")
                != result.get("installed", entry.get("installedVersion"))
            ):
                return
            entry.update(
                lastCheckedAt=_now(),
                latestVersion=result.get("latest"),
                latestCommit=result.get("latestCommit"),
                updateStatus=result["status"],
                lastCheckError=result.get("error"),
            )

        update_json(self.path, lambda: {"schemaVersion": 1, "plugins": {}}, mutate)

    def remove(self, plugin_id: str) -> None:
        def mutate(data):
            self._validate(data)["plugins"].pop(plugin_id, None)

        update_json(self.path, lambda: {"schemaVersion": 1, "plugins": {}}, mutate)
