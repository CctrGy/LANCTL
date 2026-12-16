"""Reproductions of data crossing, identity collisions and retired preferences."""

import hashlib
import json
import os
import shutil
import subprocess
from contextlib import contextmanager
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from lanctl.apps.access.credential_service import CredentialService
from lanctl.apps.access.vault_service import audit_bindings, transfer
from lanctl.apps.ip.domain.models import Device
from lanctl.core import config
from lanctl.core.credentials import CredentialStore
from lanctl.core.database import DeviceDatabase
from lanctl.core.deep_scan import build_parser
from lanctl.core.errors import ErrorManager, LanctlError
from lanctl.core.projects.vlf import create_project
from lanctl.core.projects.workspace import ProjectChangesPendingError, prepare_project_workspace
from lanctl.core.storage_paths import require_distinct_stores


@pytest.fixture(autouse=True)
def isolated_data(tmp_path, monkeypatch):
    monkeypatch.setenv("LANCTL_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(config, "CONFIG_PATH", tmp_path / "config.json")
    manager = ErrorManager(logger=lambda _line: None, minimum_level=1)
    monkeypatch.setattr("lanctl.core.errors.errors", manager)
    monkeypatch.setattr("lanctl.core.storage_paths.errors", manager)


def manager_at(root):
    database = DeviceDatabase(root / "devices.json")
    database.save_devices(
        [
            Device(ip="192.0.2.1", mac="02:00:00:00:00:01", alias="first"),
            Device(ip="192.0.2.2", mac="02:00:00:00:00:02", alias="second"),
        ]
    )
    manager = CredentialService(str(database.path), str(root / "vault"))
    manager.store._protect = lambda value: value
    manager.store._unprotect = lambda value: value
    return manager


@pytest.mark.parametrize("second_id", ["identity", "IDENTITY"])
def test_duplicate_ids_are_rejected_on_read(second_id):
    rows = [
        Device(ip="192.0.2.1", device_id="identity").to_dict(),
        Device(ip="192.0.2.2", device_id=second_id).to_dict(),
    ]
    with pytest.raises(ValueError):
        DeviceDatabase.validate_document(rows)


def test_duplicate_ids_never_replace_existing_inventory(tmp_path):
    store = DeviceDatabase(tmp_path / "devices.json")
    store.save_devices([Device(ip="192.0.2.1", device_id="unique")])
    before = store.path.read_bytes()
    with pytest.raises(ValueError):
        store.save_devices(
            [Device(ip="192.0.2.1", device_id="same"), Device(ip="192.0.2.2", device_id="same")]
        )
    assert store.path.read_bytes() == before


def test_colliding_configuration_paths_do_not_replace_configuration(tmp_path):
    current = config.load_config()
    config.save_config(current)
    before = config.CONFIG_PATH.read_bytes()
    current["groups"] = current["database"]
    with pytest.raises(ValueError):
        config.save_config(current)
    assert config.CONFIG_PATH.read_bytes() == before


def test_hard_link_alias_is_not_a_distinct_store(tmp_path):
    source, alias = tmp_path / "first", tmp_path / "second"
    source.write_bytes(b"inventory")
    try:
        os.link(source, alias)
    except OSError:
        pytest.skip("Filesystem cannot create hard links")
    with pytest.raises(ValueError):
        require_distinct_stores({"devices": source, "vault": alias})


def test_vault_cannot_share_the_inventory_path(tmp_path):
    path = tmp_path / "shared.json"
    with pytest.raises(ValueError):
        CredentialService(str(path), str(path))
    assert not path.exists()


def test_protocol_separator_cannot_collide_with_device_identifier(tmp_path):
    store = CredentialStore(
        str(tmp_path / "vault"), protect=lambda value: value, unprotect=lambda value: value
    )
    store.set("one:two", "ssh", "u", "secret")
    before = store.path.read_bytes()
    with pytest.raises(ValueError):
        store.set("one", "two:ssh", "v", "other")
    assert store.path.read_bytes() == before


def test_hash_collision_does_not_replace_another_device_secret(tmp_path, monkeypatch):
    store = CredentialStore(
        str(tmp_path / "vault"), protect=lambda value: value, unprotect=lambda value: value
    )
    monkeypatch.setattr(store, "identifier", lambda *_args: "cred_collision")
    store.set("first", "ssh", "u", "secret")
    before = store.path.read_bytes()
    with pytest.raises(ValueError):
        store.set("second", "ssh", "u", "other")
    assert store.path.read_bytes() == before


def test_legacy_protocol_case_preserves_the_existing_reference(tmp_path):
    store = CredentialStore(
        str(tmp_path / "vault"), protect=lambda value: value, unprotect=lambda value: value
    )
    reference = "cred_" + hashlib.sha256(b"device:SSH").hexdigest()[:24]
    store._save(
        {
            "version": 1,
            "entries": {
                reference: {
                    "deviceId": "device",
                    "protocol": "SSH",
                    "username": "u",
                    "password": "old",
                }
            },
        }
    )
    assert store.set("device", "ssh", "u", "new") == reference
    assert store.get(reference)["protocol"] == "ssh"
    assert store.get(reference)["password"] == "new"
    assert len(store.metadata()) == 1


def test_identity_is_resolved_inside_the_pair_lock(tmp_path, monkeypatch):
    manager = manager_at(tmp_path)
    from lanctl.apps.access import credential_service

    real_lock = credential_service.locked_files
    real_resolve = manager.database.resolve
    locked = False

    @contextmanager
    def lock(*args, **kwargs):
        nonlocal locked
        with real_lock(*args, **kwargs):
            locked = True
            yield
            locked = False

    def resolve(selector):
        assert locked
        return real_resolve(selector)

    monkeypatch.setattr(credential_service, "locked_files", lock)
    monkeypatch.setattr(manager.database, "resolve", resolve)
    with patch.object(
        manager.database, "bind_credential", wraps=manager.database.bind_credential
    ) as bind:
        reference = manager.set_secret("first", "ssh", "u", "secret")
    identity = manager.store.get(reference)["deviceId"]
    assert bind.call_args.args[0] == identity


@pytest.mark.parametrize("operation", ["set", "delete", "cancel"])
def test_credential_failure_restores_both_files(tmp_path, operation):
    manager = manager_at(tmp_path)
    reference = manager.set_secret("first", "ssh", "u", "secret")
    before = {path: path.read_bytes() for path in (manager.database.path, manager.store.path)}
    if operation == "set":
        with (
            patch.object(manager.database, "bind_credential", side_effect=RuntimeError("injected")),
            pytest.raises(RuntimeError),
        ):
            manager.set_secret("second", "ssh", "u", "other")
    elif operation == "delete":
        with (
            patch.object(manager.store, "delete", side_effect=OSError("injected")),
            pytest.raises(OSError),
        ):
            manager.delete(reference)
    else:
        with (
            patch.object(manager.store, "delete", side_effect=KeyboardInterrupt),
            pytest.raises(KeyboardInterrupt),
        ):
            manager.delete(reference)
    assert {path: path.read_bytes() for path in before} == before


def test_audit_detects_secret_owned_by_another_identity(tmp_path):
    manager = manager_at(tmp_path)
    reference = manager.set_secret("second", "ssh", "u", "not-for-first")
    manager.database.bind_credential("first", "ssh", reference)
    result = audit_bindings(manager, repair=True)
    assert len(result["mismatchedSecrets"]) == 1
    assert manager.database.resolve("first").credentials["ssh"] == reference
    assert "not-for-first" not in json.dumps(result)


@pytest.mark.parametrize("dirty", [True, False])
def test_cloned_project_identity_cannot_share_a_workspace(tmp_path, dirty):
    manager = manager_at(tmp_path)
    groups = tmp_path / "groups.json"
    groups.write_text("[]", encoding="utf-8")
    source = tmp_path / "first.vlf"
    create_project(
        source,
        name="first",
        config={
            "database": str(manager.database.path),
            "groups": str(groups),
            "credentials": str(manager.store.path),
            "physicalDatabase": str(tmp_path / "physical.db"),
        },
        initialize_reserved=False,
    )
    clone = tmp_path / "copy.vlf"
    shutil.copyfile(source, clone)
    workspace = prepare_project_workspace(source, root=tmp_path / "workspaces")
    if dirty:
        DeviceDatabase(workspace.database).edit_device("first", "alias", "pending")
    before = workspace.database.read_bytes()
    with pytest.raises(ProjectChangesPendingError):
        prepare_project_workspace(
            clone, root=tmp_path / "workspaces", refresh=True, discard_changes=True
        )
    assert workspace.database.read_bytes() == before


def test_retired_preferences_are_normalized_without_touching_unknown_domains():
    original = deepcopy(config.DOCUMENT_DEFAULTS)
    original.update(gui={"theme": "forest"}, futureApplication={"enabled": True})
    original["startup"].update(interface="gui", closeGuiOnLaunch=True)
    original["access"]["remote"]["forcedView"] = "gui"
    cleaned = config.canonical_config(original)
    assert cleaned["startup"] == {"interface": "cli"}
    assert "gui" not in cleaned
    assert cleaned["access"]["remote"]["forcedView"] == "off"
    assert cleaned["futureApplication"] == original["futureApplication"]
    assert original["startup"]["interface"] == "gui"


def test_deep_scan_output_cannot_overwrite_a_store_before_probing(tmp_path):
    from lanctl.apps.ip.infrastructure.services import deep_scan

    target = tmp_path / "devices.json"
    target.write_bytes(b"[]")
    args = build_parser().parse_args(["--network", "192.0.2.0/30", "--output", str(target)])
    with (
        patch("lanctl.core.config.load_config", return_value={"database": str(target)}),
        patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner,
        pytest.raises(LanctlError),
    ):
        deep_scan.run(args)
    assert target.read_bytes() == b"[]"
    scanner.assert_not_called()


def test_vault_transfer_rejects_an_alias_of_its_own_file(tmp_path):
    source = CredentialStore(
        str(tmp_path / "vault"), protect=lambda value: value, unprotect=lambda value: value
    )
    source.set("device", "ssh", "u", "secret")
    alias = tmp_path / "vault-alias"
    try:
        os.link(source.path, alias)
    except OSError:
        pytest.skip("Filesystem cannot create hard links")
    before = source.path.read_bytes()
    with pytest.raises(ValueError):
        transfer(source, CredentialStore(str(alias)), move=True)
    assert source.path.read_bytes() == alias.read_bytes() == before


def test_deep_scan_uses_one_project_snapshot(tmp_path):
    from lanctl.apps.ip.infrastructure.services import deep_scan
    from lanctl.core.project_context import operation_config

    args = build_parser().parse_args(["--network", "192.0.2.0/30", "--switch", "192.0.2.1"])
    settings = {
        "database": str(tmp_path / "first.json"),
        "credentials": str(tmp_path / "first.vault"),
    }
    with (
        patch(
            "lanctl.core.config.load_config",
            side_effect=[settings, AssertionError("second project snapshot")],
        ) as load,
        patch("lanctl.core.database.DeviceDatabase") as database,
        patch("lanctl.core.credentials.CredentialStore") as store,
        patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner,
        patch(
            "lanctl.core.network_interfaces.ipv4_interfaces",
            return_value=[{"network": "192.0.2.0/30"}],
        ) as interfaces,
        patch.object(
            deep_scan,
            "collect_switch",
            return_value={"address": "192.0.2.1", "tables": {}, "issues": []},
        ),
    ):
        database.return_value.resolve.return_value = SimpleNamespace(
            device_id="device", credentials={"ssh": "ref"}
        )
        store.return_value.get.return_value = {
            "deviceId": "device",
            "protocol": "ssh",
            "username": "u",
            "password": "hidden",
        }
        scanner.return_value.scan.return_value = []
        scanner.return_value.echo_issues = []
        report, code = deep_scan.run(args)
    assert code == 0 and report["status"] == "completed"
    assert load.call_count == 1
    interfaces.assert_called_once_with()
    assert operation_config() is None
    database.assert_called_once_with(settings["database"])
    store.assert_called_once_with(settings["credentials"])


def test_deep_scan_snapshot_survives_interface_timeout_and_logging(tmp_path):
    from lanctl.apps.ip.infrastructure.services import deep_scan
    from lanctl.core.project_context import operation_config

    args = build_parser().parse_args(["--network", "192.0.2.0/30", "--switch", "192.0.2.1"])
    settings = {
        "database": str(tmp_path / "first.json"),
        "credentials": str(tmp_path / "first.vault"),
    }
    later_settings = {
        "database": str(tmp_path / "other.json"),
        "credentials": str(tmp_path / "other.vault"),
        "errorLogLevel": 1,
    }
    snapshots = []
    logged = []

    def load_config():
        snapshots.append(operation_config())
        if len(snapshots) == 1:
            return settings
        if len(snapshots) == 2:
            return later_settings
        raise AssertionError("unexpected additional configuration read")

    manager = ErrorManager(logger=logged.append)
    with (
        patch("lanctl.core.config.load_config", side_effect=load_config) as load,
        patch.object(deep_scan.diagnostics, "errors", manager),
        patch(
            "lanctl.core.network_interfaces.ipv4_interfaces",
            side_effect=subprocess.TimeoutExpired("synthetic-interface-sentinel", 10),
        ) as interfaces,
        patch("lanctl.core.database.DeviceDatabase") as database,
        patch("lanctl.core.credentials.CredentialStore") as store,
        patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner,
        patch.object(
            deep_scan,
            "collect_switch",
            return_value={"address": "192.0.2.1", "tables": {}, "issues": []},
        ),
    ):
        database.return_value.resolve.return_value = SimpleNamespace(
            device_id="device", credentials={"ssh": "ref"}
        )
        store.return_value.get.return_value = {
            "deviceId": "device",
            "protocol": "ssh",
            "username": "u",
            "password": "hidden",
        }
        scanner.return_value.scan.return_value = []
        scanner.return_value.echo_issues = []
        report, code = deep_scan.run(args)
    assert code == 1 and report["status"] == "partial"
    # The second configuration read is for logging, inside the original project snapshot.
    assert load.call_count == 2 and snapshots == [None, settings]
    assert operation_config() is None
    interfaces.assert_called_once_with()
    database.assert_called_once_with(settings["database"])
    store.assert_called_once_with(settings["credentials"])
    assert report["issues"][0]["code"] == "DEEP_SCAN.INTERFACES"
    assert report["issues"][0]["details"]["exceptionType"] == "TimeoutExpired"
    assert report["scope"] == ["192.0.2.0/30"] and report["devices"] == []
    assert report["scan_modes"][0]["link_local"] is False
    assert report["scan_modes"][0]["echo_broadcast"] is False
    scanner.return_value.scan.assert_called_once()
    assert scanner.return_value.scan.call_args.kwargs["discovery"] == "icmp"
    assert scanner.return_value.scan.call_args.kwargs["link_local"] is False
    assert scanner.return_value.scan.call_args.kwargs["include_arp_cache"] is False
    assert scanner.return_value.scan.call_args.kwargs["resolve_names"] is False
    assert len(logged) == 1 and "DEEP_SCAN.INTERFACES" in logged[0]
    assert "synthetic-interface-sentinel" not in json.dumps(report) + "".join(logged)


def test_deep_scan_interface_timeout_without_explicit_scope_aborts():
    from lanctl.apps.ip.infrastructure.services import deep_scan
    from lanctl.core.project_context import operation_config

    args = build_parser().parse_args([])
    snapshots = []
    logged = []

    def logging_config():
        snapshots.append(operation_config())
        return {"errorLogLevel": 1}

    manager = ErrorManager(logger=logged.append)
    with (
        patch("lanctl.core.config.load_config", side_effect=logging_config) as load,
        patch.object(deep_scan.diagnostics, "errors", manager),
        patch(
            "lanctl.core.network_interfaces.ipv4_interfaces",
            side_effect=subprocess.TimeoutExpired("synthetic-interface-sentinel", 10),
        ) as interfaces,
        patch("lanctl.core.database.DeviceDatabase") as database,
        patch("lanctl.core.credentials.CredentialStore") as store,
        patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner,
        pytest.raises(LanctlError) as caught,
    ):
        deep_scan.run(args)
    assert caught.value.event.code == "DEEP_SCAN.INTERFACES"
    assert caught.value.event.details["exceptionType"] == "TimeoutExpired"
    assert load.call_count == 1 and snapshots == [None]
    assert operation_config() is None
    interfaces.assert_called_once_with()
    database.assert_not_called()
    store.assert_not_called()
    scanner.assert_not_called()
    assert len(logged) == 1 and "DEEP_SCAN.INTERFACES" in logged[0]
    assert "synthetic-interface-sentinel" not in str(caught.value) + "".join(logged)
