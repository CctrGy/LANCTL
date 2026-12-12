import argparse
import io
import json
import stat
import zipfile
from pathlib import Path
from unittest.mock import patch

import pytest

from lanctl.apps.ip.interfaces.cli.commands import plugin as cli
from lanctl.core.plugins import github
from lanctl.core.plugins.manager import PluginManager
from lanctl.core.plugins.models import PluginState
from lanctl.core.plugins.package import verify_package
from lanctl.core.plugins.repository_source import convert_archive, download_source
from lanctl.core.plugins.sources import PluginSources

REPO = "someone/LANCTL.plugin-example.hello"
SHA = "a" * 40
TEMPLATE = Path(__file__).resolve().parents[1] / "templates/plugin-repository/plugin"


def archive_bytes(*, nested=True, extra=None):
    stream = io.BytesIO()
    prefix = "repo-sha/plugin/" if nested else "repo-sha/"
    with zipfile.ZipFile(stream, "w") as archive:
        for path in TEMPLATE.rglob("*"):
            if path.is_file():
                archive.writestr(prefix + path.relative_to(TEMPLATE).as_posix(), path.read_bytes())
        archive.writestr("repo-sha/tools/build.py", "raise RuntimeError('must never execute')")
        archive.writestr(prefix + "assets/.env", "SECRET")
        archive.writestr(prefix + "assets/secret.key", "SECRET")
        archive.writestr(prefix + "lib/__pycache__/cached.pyc", "CACHE")
        archive.writestr(prefix + "assets/example.txt", "RESOURCE")
        for name, data in (extra or {}).items():
            item = zipfile.ZipInfo(name)
            item.filename = name
            archive.writestr(item, data)
    return stream.getvalue()


@pytest.mark.parametrize("nested", [True, False])
def test_source_converts_payload_and_excludes_development_files(tmp_path, nested):
    archive = tmp_path / "source.lcp"
    archive.write_bytes(archive_bytes(nested=nested))
    output = tmp_path / "output.lcp"
    convert_archive(archive, output, REPO)
    result = verify_package(output)
    assert result["manifest"].plugin_id == "lanctl.example.hello"
    assert result["signature"] == "UNSIGNED"
    with zipfile.ZipFile(output) as package:
        assert "assets/example.txt" in package.namelist()
        assert "api/api.map" in package.namelist()
        assert not any(
            "SECRET" in package.read(name).decode("utf-8") for name in package.namelist()
        )
        assert not any("tools/" in name or "__pycache__" in name for name in package.namelist())


@pytest.mark.parametrize(
    "extra",
    [
        {"repo-sha/../outside": "bad"},
        {"repo-sha/assets\\outside": "bad"},
        {"other-root/file": "bad"},
        {"repo-sha/plugin.info": "{}"},
        {"repo-sha/plugin/assets/NUL.txt": "bad"},
        {"repo-sha/plugin/assets/file.": "bad"},
    ],
)
def test_source_rejects_unsafe_or_ambiguous_archives(tmp_path, extra):
    archive = tmp_path / "source.lcp"
    archive.write_bytes(archive_bytes(extra=extra))
    with pytest.raises(ValueError):
        convert_archive(archive, tmp_path / "output.lcp", REPO)
    assert not (tmp_path / "output.lcp").exists()


def test_source_rejects_symlinks(tmp_path):
    archive = tmp_path / "source.lcp"
    archive.write_bytes(archive_bytes())
    with zipfile.ZipFile(archive, "a") as package:
        link = zipfile.ZipInfo("repo-sha/plugin/assets/link")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        package.writestr(link, "../../outside")
    with pytest.raises(ValueError, match="simbólicos"):
        convert_archive(archive, tmp_path / "output.lcp", REPO)


def test_source_requires_matching_manifest_and_entry(tmp_path):
    archive = tmp_path / "source.lcp"
    archive.write_bytes(archive_bytes())
    with pytest.raises(ValueError, match="identificador"):
        convert_archive(archive, tmp_path / "output.lcp", "someone/LANCTL.plugin-other.plugin")
    with zipfile.ZipFile(archive, "w") as package:
        manifest = json.loads((TEMPLATE / "plugin.info").read_text("utf-8"))
        package.writestr("root/plugin.info", json.dumps(manifest))
    with pytest.raises(ValueError, match="entryPoint"):
        convert_archive(archive, tmp_path / "output.lcp", REPO)


def test_download_pins_commit_and_cleans_up():
    with (
        patch.object(github, "_api", return_value={"sha": SHA}) as api,
        patch.object(github, "_read", return_value=archive_bytes()) as read,
    ):
        with download_source(REPO, ref="feature/test") as (path, commit):
            assert path.exists()
            assert commit == SHA
            assert api.call_args.args[0].endswith("feature%2Ftest")
            assert read.call_args.args[0].endswith(SHA)
        assert not path.exists()


def test_url_install_end_to_end_preserves_origin_and_stays_disabled(tmp_path, capsys):
    manager = PluginManager(tmp_path / "plugins", tmp_path / "plugins.registry")
    with (
        patch.object(github, "_api", return_value={"sha": SHA}),
        patch.object(github, "_read", return_value=archive_bytes()),
        patch.object(cli, "get_plugin_manager", return_value=manager),
    ):
        assert cli._install(argparse.Namespace(file=f"https://github.com/{REPO}", ref=None)) == 0
    plugin = manager.get("lanctl.example.hello")
    assert plugin.state == PluginState.DISABLED
    entry = PluginSources(tmp_path / "plugins.json").load()[plugin.manifest.plugin_id]
    assert entry["sourceCommit"] == SHA
    assert entry["sourceRef"] == "HEAD"
    assert entry["url"] == f"https://github.com/{REPO}"
    assert entry["installedVersion"] == plugin.manifest.version
    capsys.readouterr()


@pytest.mark.parametrize("sha,status", [(SHA, "up_to_date"), ("b" * 40, "source_changed")])
def test_source_updates_follow_the_recorded_ref(sha, status):
    with patch.object(github, "_api", return_value={"sha": sha}) as api:
        result = github.check_update(REPO, "1.0.0", source_commit=SHA, source_ref="stable")
    assert result["status"] == status
    assert api.call_args.args[0].endswith("/commits/stable")


def test_install_parser_accepts_url_and_ref():
    parser = argparse.ArgumentParser()
    cli.register_plugin_command(parser.add_subparsers())
    args = parser.parse_args(["plugin", "install", f"https://github.com/{REPO}", "--ref", "v1.0.0"])
    assert args.ref == "v1.0.0"
