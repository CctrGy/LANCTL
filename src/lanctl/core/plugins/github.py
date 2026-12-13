"""GitHub discovery and bounded release downloads; never executes repository code."""

from __future__ import annotations

import hashlib
import json
import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from lanctl.core.plugins.package import MAX_TOTAL_SIZE, verify_package

OFFICIAL_OWNER = "CctrGy"
OFFICIAL_IDS = (
    "analysis.mac-vendor",
    "discovery.mdns-ssdp",
    "discovery.windows-smb",
    "integration.terminal",
    "lab.network-emulator",
    "network.wol",
)
REPOSITORY_NAME = re.compile(
    r"LANCTL\.plugin-[a-z0-9]+(?:-[a-z0-9]+)*\.[a-z0-9]+(?:[.-][a-z0-9]+)*", re.I
)


def _validate_download_url(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc.lower() not in {
        "api.github.com",
        "github.com",
        "codeload.github.com",
        "release-assets.githubusercontent.com",
        "objects.githubusercontent.com",
    }:
        raise ValueError("PLUGIN.DOWNLOAD.UNSAFE_URL")


class _GitHubRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        _validate_download_url(new_url)
        return super().redirect_request(request, response, code, message, headers, new_url)


urlopen = build_opener(_GitHubRedirect()).open


def repository(value: str) -> str:
    """Accept only an owner/repository or its canonical HTTPS GitHub URL."""
    if "://" in value:
        url = urlsplit(value)
        if url.scheme != "https" or url.netloc.lower() != "github.com" or url.query or url.fragment:
            raise ValueError("Se requiere una URL HTTPS de repositorio de github.com")
        value = url.path.strip("/")
    if value.endswith(".git"):
        value = value[:-4]
    parts = value.split("/")
    if (
        len(parts) != 2
        or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}", parts[0])
        or not REPOSITORY_NAME.fullmatch(parts[1])
    ):
        raise ValueError("Formato esperado: autor/LANCTL.plugin-categoria.nombre")
    return value


def is_official(repo: str) -> bool:
    return repo.casefold() in {
        f"{OFFICIAL_OWNER}/LANCTL.plugin-{item}".casefold() for item in OFFICIAL_IDS
    }


def official_catalog() -> list[dict]:
    return [
        {
            "repository": f"{OFFICIAL_OWNER}/LANCTL.plugin-{item}",
            "id": f"lanctl.{item}",
            "official": True,
            "url": f"https://github.com/{OFFICIAL_OWNER}/LANCTL.plugin-{item}",
            "releases": f"https://github.com/{OFFICIAL_OWNER}/LANCTL.plugin-{item}/releases",
        }
        for item in OFFICIAL_IDS
    ]


def _read(url: str, limit: int) -> bytes:
    _validate_download_url(url)
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "LANCTL-plugin-manager",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            data = response.read(limit + 1)
    except HTTPError as exc:
        if exc.code in (403, 429):
            raise ValueError("GitHub ha limitado las consultas; inténtalo más tarde") from exc
        if exc.code == 404:
            raise ValueError("Repositorio o release estable no encontrado en GitHub") from exc
        raise ValueError(f"GitHub devolvió HTTP {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise ValueError("No se pudo conectar con GitHub; comprueba la conexión") from exc
    if len(data) > limit:
        raise ValueError("La respuesta de GitHub supera el tamaño permitido")
    return data


def _api(path: str):
    return json.loads(_read(f"https://api.github.com/{path}", 4 * 1024 * 1024))


def search(query: str = "", *, page: int = 1, limit: int = 20) -> dict:
    if not 1 <= page <= 50 or not 1 <= limit <= 100:
        raise ValueError("Página entre 1 y 50; límite entre 1 y 100")
    if query and not re.fullmatch(r"[\w .-]{1,100}", query):
        raise ValueError("Busca por palabras, categoría o nombre del plugin")
    params = urlencode(
        {
            "q": f"LANCTL.plugin- {query} in:name archived:false fork:false",
            "per_page": limit,
            "page": page,
            "sort": "updated",
        }
    )
    result = _api(f"search/repositories?{params}")
    items = []
    for item in result.get("items", []):
        if not REPOSITORY_NAME.fullmatch(item.get("name", "")):
            continue
        repo = repository(item["full_name"])
        items.append(
            {
                "repository": repo,
                "official": is_official(repo),
                "url": f"https://github.com/{repo}",
                "description": item.get("description"),
            }
        )
    return {
        "page": page,
        "total_candidates": result.get("total_count", 0),
        "incomplete": result.get("incomplete_results", False),
        "plugins": items,
    }


def check_update(
    url: str,
    installed_version: str,
    *,
    source_commit: str | None = None,
    source_ref: str | None = None,
) -> dict:
    repo = repository(url)
    if source_commit:
        commit = _api(f"repos/{repo}/commits/{quote(source_ref or 'HEAD', safe='')}")
        sha = commit.get("sha", "")
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ValueError("GitHub no devolvió un commit válido")
        return {
            "url": f"https://github.com/{repo}",
            "installed": installed_version,
            "latestCommit": sha,
            "latest": None,
            "status": "source_changed" if sha != source_commit else "up_to_date",
        }
    release = _api(f"repos/{repo}/releases/latest")
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Solo se admiten releases estables publicadas")
    tag = release.get("tag_name", "")
    result = {
        "url": f"https://github.com/{repo}",
        "installed": installed_version,
        "latest": tag,
        "release_url": f"https://github.com/{repo}/releases",
    }
    if not any(item.get("name", "").endswith(".lcp") for item in release.get("assets", [])):
        return {**result, "status": "no_package"}
    # Unknown tag formats must never be treated as an upgrade or downgrade.
    pattern = (
        r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?"
    )
    current = re.fullmatch(pattern, installed_version)
    latest = re.fullmatch(pattern, tag)
    if not current or not latest or latest[4]:
        return {**result, "status": "unknown_version"}
    old = tuple(int(current[i]) for i in (1, 2, 3))
    new = tuple(int(latest[i]) for i in (1, 2, 3))
    newer = new > old or (new == old and bool(current[4]))
    return {**result, "status": "update_available" if newer else "up_to_date"}


@contextmanager
def download_release(value: str, *, tag: str | None = None, asset: str | None = None):
    repo = repository(value)
    endpoint = "latest" if tag is None else f"tags/{quote(tag, safe='')}"
    release = _api(f"repos/{repo}/releases/{endpoint}")
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Solo se admiten releases estables publicadas")
    candidates = [
        item
        for item in release.get("assets", [])
        if item.get("name", "").endswith(".lcp") and (asset is None or item["name"] == asset)
    ]
    if len(candidates) != 1:
        raise ValueError("La release debe contener un .lcp único; usa --asset NOMBRE si hay varios")
    selected = candidates[0]
    url = selected.get("browser_download_url", "")
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.netloc.lower() != "github.com"
        or not parsed.path.casefold().startswith(f"/{repo}/releases/download/".casefold())
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("URL de descarga de GitHub no válida")
    if not 0 < selected.get("size", 0) <= MAX_TOTAL_SIZE:
        raise ValueError("Tamaño del paquete no permitido")
    data = _read(url, MAX_TOTAL_SIZE)
    if len(data) != selected["size"]:
        raise ValueError("Descarga incompleta: el tamaño no coincide")
    digest = selected.get("digest")
    if digest and digest != f"sha256:{hashlib.sha256(data).hexdigest()}":
        raise ValueError("El SHA-256 de GitHub no coincide con la descarga")
    with TemporaryDirectory(prefix="lanctl-github-") as temporary:
        path = Path(temporary) / "plugin.lcp"
        path.write_bytes(data)
        inspected = verify_package(path)
        expected = "lanctl." + repo.split("/", 1)[1][len("LANCTL.plugin-") :].lower()
        if inspected["manifest"].plugin_id != expected:
            raise ValueError("El identificador del LCP no coincide con el repositorio")
        yield path
