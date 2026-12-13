import argparse
import hashlib
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

import pytest

from lanctl.apps.ip.interfaces.cli.commands.plugin import register_plugin_command
from lanctl.core.plugins import github
from lanctl.core.resources import bundled_path

REPO = "CctrGy/LANCTL.plugin-network.wol"


@pytest.mark.parametrize(
    "url", ["file:///etc/passwd", "http://github.com/x", "https://127.0.0.1/x"]
)
def test_download_rejects_non_github_targets_before_network(url):
    with patch.object(github, "urlopen") as transport:
        with pytest.raises(ValueError, match="UNSAFE_URL"):
            github._read(url, 100)
        transport.assert_not_called()


def test_redirect_cannot_leave_trusted_https_hosts():
    request = github.Request(f"https://github.com/{REPO}")
    handler = github._GitHubRedirect()
    with pytest.raises(ValueError, match="UNSAFE_URL"):
        handler.redirect_request(request, None, 302, "Found", {}, "https://localhost/private")
    redirected = handler.redirect_request(
        request, None, 302, "Found", {}, "https://release-assets.githubusercontent.com/package"
    )
    assert redirected.full_url == "https://release-assets.githubusercontent.com/package"


def release(data):
    return {
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": "wol.lcp",
                "size": len(data),
                "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
                "browser_download_url": f"https://github.com/{REPO}/releases/download/v1/wol.lcp",
            }
        ],
    }


@pytest.mark.parametrize(
    "value", [REPO, f"https://github.com/{REPO}", f"https://github.com/{REPO}.git"]
)
def test_repository_formats(value):
    assert github.repository(value) == REPO


@pytest.mark.parametrize(
    "value",
    [
        "https://github.com.evil/a/b",
        "http://github.com/" + REPO,
        REPO + "/tree/main",
        "a/other",
        "a/LANCTL.plugin-x.y?q=x",
    ],
)
def test_repository_rejects_noncanonical_sources(value):
    with pytest.raises(ValueError):
        github.repository(value)


def test_official_requires_exact_allowlisted_repository():
    assert github.is_official(REPO)
    assert not github.is_official(REPO.replace("CctrGy", "another"))
    assert not github.is_official("CctrGy/LANCTL.plugin-other.example")
    assert len(github.official_catalog()) == 6


def test_search_filters_names_and_keeps_community_distinct():
    result = {
        "total_count": 3,
        "items": [
            {"name": "LANCTL.plugin-network.wol", "full_name": REPO},
            {"name": "LANCTL.plugin-network.wol", "full_name": REPO.replace("CctrGy", "someone")},
            {"name": "unrelated", "full_name": "someone/unrelated"},
        ],
    }
    with patch.object(github, "_api", return_value=result) as api:
        found = github.search("wol", page=2)
    assert [item["official"] for item in found["plugins"]] == [True, False]
    assert "page=2" in api.call_args.args[0]


def test_download_verifies_real_lcp_and_cleans_temporary_file():
    data = bundled_path("bundled/lanctl.network.wol.lcp").read_bytes()
    with (
        patch.object(github, "_api", return_value=release(data)),
        patch.object(github, "_read", return_value=data),
    ):
        with github.download_release(REPO) as path:
            assert path.read_bytes() == data
        assert not path.exists()


@pytest.mark.parametrize(
    "failure", ["digest", "size", "prerelease", "multiple", "url", "identity", "lcp"]
)
def test_bad_releases_are_rejected(failure):
    data = b"not an lcp"
    document = release(data)
    inspected = {"manifest": SimpleNamespace(plugin_id="lanctl.network.wol")}
    if failure == "digest":
        document["assets"][0]["digest"] = "sha256:wrong"
    elif failure == "size":
        document["assets"][0]["size"] += 1
    elif failure == "prerelease":
        document["prerelease"] = True
    elif failure == "multiple":
        document["assets"] *= 2
    elif failure == "url":
        document["assets"][0]["browser_download_url"] = "https://evil.example/plugin.lcp"
    elif failure == "identity":
        inspected["manifest"].plugin_id = "lanctl.other.plugin"
    with (
        patch.object(github, "_api", return_value=document),
        patch.object(github, "_read", return_value=data),
        patch.object(github, "verify_package", return_value=inspected) as verify,
    ):
        if failure == "lcp":
            verify.side_effect = ValueError("corrupt package")
        with pytest.raises(ValueError), github.download_release(REPO):
            pytest.fail("must reject before yielding")


def test_rate_limit_has_actionable_error():
    with (
        patch.object(github, "urlopen", side_effect=HTTPError("url", 403, "limit", {}, None)),
        pytest.raises(ValueError, match="limitado"),
    ):
        github.search()


def test_cli_import_and_search_arguments():
    parser = argparse.ArgumentParser()
    register_plugin_command(parser.add_subparsers())
    args = parser.parse_args(["plugins", "import", REPO, "--tag", "v1", "--asset", "wol.lcp"])
    assert (args.repository, args.tag, args.asset) == (REPO, "v1", "wol.lcp")
    args = parser.parse_args(["plugins", "search", "network", "wol", "--page", "2"])
    assert args.query == ["network", "wol"]
    assert args.page == 2


@pytest.mark.parametrize(
    "installed,latest,status",
    [
        ("1.0.0", "v1.1.0", "update_available"),
        ("1.9.0", "v1.10.0", "update_available"),
        ("1.0.0-alpha.1", "v1.0.0", "update_available"),
        ("1.0.0", "v1.0.0", "up_to_date"),
        ("2.0.0", "v1.0.0", "up_to_date"),
        ("1.0.0", "release-new", "unknown_version"),
    ],
)
def test_update_comparison(installed, latest, status):
    document = release(b"lcp")
    document["tag_name"] = latest
    with patch.object(github, "_api", return_value=document):
        assert github.check_update(REPO, installed)["status"] == status


def test_update_requires_installable_release():
    with patch.object(github, "_api", return_value={"tag_name": "v9.0.0", "assets": []}):
        assert github.check_update(REPO, "1.0.0")["status"] == "no_package"


def test_sources_persist_and_validate_identity(tmp_path):
    from lanctl.core.plugins.sources import PluginSources

    path = tmp_path / "plugins.json"
    sources = PluginSources(path)
    assert sources.load() == {}
    sources.set("lanctl.network.wol", REPO)
    entry = PluginSources(path).load()["lanctl.network.wol"]
    assert entry["url"] == f"https://github.com/{REPO}"
    assert entry["repositoryOwner"] == "CctrGy"
    with pytest.raises(ValueError):
        sources.set("lanctl.wrong.plugin", REPO)
    sources.remove("lanctl.network.wol")
    assert sources.load() == {}


def test_manager_tracks_origin_through_install_replace_and_uninstall(tmp_path):
    from lanctl.core.plugins.manager import PluginManager
    from lanctl.core.plugins.sources import PluginSources

    manager = PluginManager(tmp_path / "packages", tmp_path / "plugins.registry")
    sources = PluginSources(tmp_path / "plugins.json")
    package = bundled_path("bundled/lanctl.network.wol.lcp")
    plugin = manager.install(package, source_url=REPO)
    entry = sources.load()[plugin.manifest.plugin_id]
    assert entry["url"] == f"https://github.com/{REPO}"
    assert entry["installedVersion"] == plugin.manifest.version
    assert entry["author"] == plugin.manifest.author
    assert entry["requestedPermissions"] == list(plugin.manifest.permissions)
    assert entry["checksum"] == plugin.checksum
    assert entry["installedAt"] == entry["lastInstalledAt"]
    manager.install(package)
    local = sources.load()[plugin.manifest.plugin_id]
    assert local["url"] is None
    assert not local["official"]
    assert local["installedAt"] == entry["installedAt"]
    manager.install(package, source_url=REPO)
    manager.uninstall(plugin.manifest.plugin_id)
    assert sources.load() == {}


def test_updates_continues_after_one_repository_fails(tmp_path, capsys):
    import json

    from lanctl.apps.ip.interfaces.cli.commands import plugin as cli
    from lanctl.core.plugins.models import PluginManifest

    manager = SimpleNamespace(
        registry_path=tmp_path / "plugins.registry",
        list=lambda: [
            SimpleNamespace(
                manifest=PluginManifest.from_dict({"id": plugin_id, "version": "1.0.0"}),
                path=tmp_path / plugin_id,
                checksum="checksum",
                signature="UNSIGNED",
            )
            for plugin_id in ("lanctl.network.wol", "lanctl.discovery.mdns-ssdp")
        ],
    )
    cli._sources(manager).set("lanctl.network.wol", REPO)
    cli._sources(manager).set(
        "lanctl.discovery.mdns-ssdp", "other/LANCTL.plugin-discovery.mdns-ssdp"
    )
    with (
        patch.object(cli, "get_plugin_manager", return_value=manager),
        patch.object(
            github, "check_update", side_effect=[ValueError("offline"), {"status": "up_to_date"}]
        ),
    ):
        assert cli._updates(SimpleNamespace(plugin_id=None)) == 1
    assert [item["status"] for item in json.loads(capsys.readouterr().out)] == [
        "error",
        "up_to_date",
    ]
    entry = cli._sources(manager).load()["lanctl.network.wol"]
    assert entry["lastCheckError"] == "offline"
    assert entry["lastCheckedAt"]


def test_legacy_sources_enriched_from_manifest_without_inventing_dates(tmp_path):
    import json

    from lanctl.core.plugins.manager import PluginManager
    from lanctl.core.plugins.sources import PluginSources

    manager = PluginManager(tmp_path / "packages", tmp_path / "plugins.registry")
    plugin = manager.install(bundled_path("bundled/lanctl.network.wol.lcp"))
    path = tmp_path / "plugins.json"
    path.write_text(
        json.dumps(
            {
                "schemaVersion": 1,
                "plugins": {plugin.manifest.plugin_id: {"url": f"https://github.com/{REPO}"}},
            }
        ),
        encoding="utf-8",
    )
    sources = PluginSources(path)
    sources.sync([plugin])
    entry = sources.load()[plugin.manifest.plugin_id]
    assert entry["installedAt"] is None
    assert entry["lastInstalledAt"] is None
    assert entry["installedVersion"] == plugin.manifest.version
    assert entry["author"] == plugin.manifest.author
    assert entry["repositoryOwner"] == "CctrGy"
    assert entry["url"] == f"https://github.com/{REPO}"
    sources.set(plugin.manifest.plugin_id, REPO.replace("CctrGy", "another"))
    assert sources.load()[plugin.manifest.plugin_id]["author"] == plugin.manifest.author
    sources.record_check(plugin.manifest.plugin_id, entry["url"], {"status": "up_to_date"})
    assert "lastCheckedAt" not in sources.load()[plugin.manifest.plugin_id]


def test_cached_update_cleared_on_reinstallation(tmp_path):
    from lanctl.core.plugins.manager import PluginManager
    from lanctl.core.plugins.sources import PluginSources

    manager = PluginManager(tmp_path / "packages", tmp_path / "plugins.registry")
    sources = PluginSources(tmp_path / "plugins.json")
    package = bundled_path("bundled/lanctl.network.wol.lcp")
    plugin = manager.install(package, source_url=REPO)
    sources.record_check(
        plugin.manifest.plugin_id,
        f"https://github.com/{REPO}",
        {"status": "update_available", "latest": "v2.0.0"},
    )
    assert sources.load()[plugin.manifest.plugin_id]["latestVersion"] == "v2.0.0"
    manager.install(package, source_url=REPO)
    assert "updateStatus" not in sources.load()[plugin.manifest.plugin_id]
