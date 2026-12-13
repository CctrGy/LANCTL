"""Convert a pinned GitHub source archive to LCP without running build scripts."""

from __future__ import annotations

import json
import re
import shutil
import stat
import zipfile
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.parse import quote

from lanctl.core.plugins import github
from lanctl.core.plugins.models import PluginManifest
from lanctl.core.plugins.package import MAX_TOTAL_SIZE, build_package, safe_package

PAYLOAD_FILES = {"plugin.info", "main.exec", "README.md", "LICENSE", "LICENSE.txt"}
PAYLOAD_DIRECTORIES = {"api", "assets", "config", "lib"}
EXCLUDED = {".git", ".github", "__pycache__", ".pytest_cache", ".venv", "node_modules"}


def convert_archive(archive_path: Path, output: Path, repo: str) -> dict:
    """Only copy the documented payload, rejecting links and unsafe ZIP paths."""
    repo = github.repository(repo)
    with TemporaryDirectory(prefix="lanctl-source-pack-") as temporary:
        staging = Path(temporary)
        with safe_package(archive_path) as archive:
            if len(archive.infolist()) > 10000:
                raise ValueError("El repositorio contiene demasiados archivos")
            roots = {PurePosixPath(item.filename).parts[0] for item in archive.infolist()}
            if len(roots) != 1:
                raise ValueError("El ZIP de GitHub debe contener una única raíz")
            root = next(iter(roots))
            names = set(archive.namelist())
            nested = f"{root}/plugin/plugin.info" in names
            if nested and f"{root}/plugin.info" in names:
                raise ValueError("Repositorio ambiguo: dos manifiestos de plugin")
            prefix = f"{root}/plugin/" if nested else f"{root}/"
            if prefix + "plugin.info" not in names:
                raise ValueError("Se requiere plugin/plugin.info o plugin.info en la raíz")
            for item in archive.infolist():
                if item.orig_filename != item.filename:
                    raise ValueError("Nombre de archivo no seguro en el ZIP")
                for part in PurePosixPath(item.filename).parts:
                    if (
                        re.search(r'[<>:"|?*\x00-\x1f]', part)
                        or part.endswith((".", " "))
                        or re.fullmatch(
                            r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", part.split(".", 1)[0], re.I
                        )
                    ):
                        raise ValueError("Nombre de archivo no portable en el ZIP")
                if stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("No se admiten enlaces simbólicos en el repositorio")
                if item.is_dir() or not item.filename.startswith(prefix):
                    continue
                relative = PurePosixPath(item.filename[len(prefix) :])
                if any(part in EXCLUDED or part.startswith(".") for part in relative.parts):
                    continue
                if relative.suffix.casefold() in {".pem", ".key", ".pyc", ".pyo"}:
                    continue
                if (
                    relative.as_posix() not in PAYLOAD_FILES
                    and relative.parts[0] not in PAYLOAD_DIRECTORIES
                ):
                    continue
                target = staging.joinpath(*relative.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(item) as source, target.open("wb") as destination:
                    shutil.copyfileobj(source, destination)
        manifest = PluginManifest.from_dict(
            json.loads((staging / "plugin.info").read_text("utf-8"))
        )
        expected = "lanctl." + repo.split("/", 1)[1][len("LANCTL.plugin-") :].lower()
        if manifest.plugin_id != expected:
            raise ValueError("El identificador del manifiesto no coincide con el repositorio")
        if not (staging / manifest.entry_point).is_file():
            raise ValueError("El entryPoint no existe en el contenido instalable")
        return build_package(staging, output)


@contextmanager
def download_source(value: str, *, ref: str | None = None):
    repo = github.repository(value)
    commit = github._api(f"repos/{repo}/commits/{quote(ref or 'HEAD', safe='')}")
    sha = commit.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("GitHub no devolvió un commit válido")
    data = github._read(f"https://codeload.github.com/{repo}/zip/{sha}", MAX_TOTAL_SIZE)
    with TemporaryDirectory(prefix="lanctl-github-source-") as temporary:
        root = Path(temporary)
        archive = root / "source.lcp"  # safe_package applies the existing ZIP limits.
        archive.write_bytes(data)
        output = root / "plugin.lcp"
        try:
            convert_archive(archive, output, repo)
        except (zipfile.BadZipFile, RuntimeError) as exc:
            raise ValueError("Archivo de código fuente de GitHub no válido") from exc
        yield output, sha
