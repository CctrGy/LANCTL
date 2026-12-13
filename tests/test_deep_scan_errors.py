"""Regression coverage using the normalized interface contract and real ErrorEvents."""

import json
from unittest.mock import MagicMock, patch

import pytest

from lanctl.apps.ip.infrastructure.services import deep_scan as service
from lanctl.core import deep_scan_errors as diagnostics
from lanctl.core.deep_scan import build_parser, collect_switch, main
from lanctl.core.errors import ErrorManager, make_error_id


@pytest.fixture(autouse=True)
def isolated_interfaces(monkeypatch):
    monkeypatch.setattr(
        "lanctl.core.network_interfaces.ipv4_interfaces", lambda: [{"network": "10.0.0.0/24"}]
    )


@pytest.fixture(autouse=True)
def isolated_errors(monkeypatch):
    records = []
    monkeypatch.setattr(diagnostics, "errors", ErrorManager(logger=records.append))
    return records


@pytest.fixture
def scanner():
    with (
        patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner,
        patch(
            "lanctl.core.network_interfaces.ipv4_interfaces",
            return_value=[{"network": "10.0.0.0/24"}],
        ),
    ):
        scanner.return_value.scan.return_value = []
        yield scanner


def test_default_network_uses_normalized_inventory(scanner, capsys):
    # This is the actual public contract; there is deliberately no `prefix` field.
    interface = {
        "id": "4:10.0.0.10",
        "address": "10.0.0.10",
        "prefixLength": 24,
        "network": "10.0.0.0/24",
        "index": 4,
        "name": "Ethernet",
    }
    with patch("lanctl.core.network_interfaces.ipv4_interfaces", return_value=[interface]):
        assert main([]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["scope"] == ["10.0.0.0/24"]
    assert report["issues"][0]["code"] == "DEEP_SCAN.COVERAGE"
    assert str(scanner.call_args.args[0]) == "10.0.0.0/24"


@pytest.mark.parametrize("effect", [KeyError("prefix"), OSError("private raw error")])
def test_interface_failure_has_public_identifier_and_no_traceback(scanner, capsys, effect):
    with patch("lanctl.core.network_interfaces.ipv4_interfaces", side_effect=effect):
        assert main([]) == 2
    output = capsys.readouterr()
    assert not output.out
    assert make_error_id("LANCTL.DeepScan.Interfaces", "DEEP_SCAN.INTERFACES") in output.err
    assert "Traceback" not in output.err and "private raw error" not in output.err
    scanner.assert_not_called()


def test_overlapping_networks_are_scanned_once(scanner, capsys):
    assert main(["--network", "10.0.0.0/24", "--network", "10.0.0.0/25"]) == 1
    assert scanner.call_count == 1
    assert json.loads(capsys.readouterr().out)["scope"] == ["10.0.0.0/24"]


def test_network_failure_keeps_next_network(scanner, capsys):
    scanner.return_value.scan.side_effect = [OSError("secret text"), []]
    assert main(["--network", "10.0.0.0/30", "--network", "10.0.1.0/30"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert scanner.call_count == 2
    assert report["issues"][0]["code"] == "DEEP_SCAN.NETWORK"
    assert "secret text" not in str(report)


def test_failed_output_retains_report(scanner, capsys, tmp_path):
    with patch(
        "lanctl.core.file_transaction.atomic_write_bytes", side_effect=PermissionError("secret")
    ):
        assert main(["--network", "10.0.0.0/30", "--output", str(tmp_path / "map.json")]) == 2
    output = capsys.readouterr()
    report = json.loads(output.out)
    assert report["status"] == "partial"
    assert report["issues"][-1]["code"] == "DEEP_SCAN.OUTPUT"
    assert report["issues"][-1]["errorId"] in output.err


def test_session_close_failure_retains_tables_and_no_secrets(isolated_errors):
    connector = MagicMock()
    connector.return_value.__enter__.return_value.send_command.return_value = []
    connector.return_value.__exit__.side_effect = RuntimeError("plain secret must not escape")
    result = collect_switch(
        "10.0.0.2", "cisco_ios", {"username": "u", "password": "plain secret"}, 2, connector
    )
    assert len(result["tables"]) == 9
    assert result["issues"][0]["code"] == "DEEP_SCAN.CONNECTION"
    assert "plain secret" not in str(result) + str(isolated_errors)


def test_table_failure_has_cataloged_event_and_continues(isolated_errors):
    connector = MagicMock()
    connector.return_value.__enter__.return_value.send_command.side_effect = [
        RuntimeError("private")
    ] + [[]] * 8
    result = collect_switch(
        "10.0.0.2", "cisco_ios", {"username": "u", "password": "p"}, 2, connector
    )
    assert len(result["tables"]) == 8
    assert result["issues"][0]["code"] == "DEEP_SCAN.TABLE"
    assert "private" not in str(isolated_errors)


@pytest.mark.parametrize(
    "arguments", [["--workers", "bad"], ["--unknown"], ["--net", "10.0.0.0/24"]]
)
def test_parser_failure_is_cataloged(arguments, scanner, capsys):
    assert main(arguments) == 2
    assert (
        make_error_id("LANCTL.DeepScan.Arguments", "DEEP_SCAN.ARGUMENTS") in capsys.readouterr().err
    )
    scanner.assert_not_called()


def test_unexpected_error_is_contained(capsys):
    with patch("lanctl.core.deep_scan.run", side_effect=KeyError("secret")):
        assert main([]) == 2
    output = capsys.readouterr()
    assert make_error_id("LANCTL.DeepScan.Unexpected", "DEEP_SCAN.UNEXPECTED") in output.err
    assert "secret" not in output.err and "Traceback" not in output.err


def test_cancel_is_distinct(capsys):
    with patch("lanctl.core.deep_scan.run", side_effect=KeyboardInterrupt):
        assert main([]) == 130
    assert (
        make_error_id("LANCTL.DeepScan.Cancelled", "DEEP_SCAN.CANCELLED") in capsys.readouterr().err
    )


def test_all_runtime_diagnostics_are_cataloged():
    from lanctl.core.error_catalog import find_error

    for name in (
        "arguments",
        "scope",
        "interfaces",
        "configuration",
        "network",
        "credential",
        "dependency",
        "connection",
        "table",
        "neighbor",
        "coverage",
        "output",
        "unexpected",
        "cancelled",
    ):
        event = getattr(diagnostics, name)()
        assert find_error(event.error_id) is not None, event.code


def test_conflicting_switch_drivers_fail_before_scan(scanner):
    args = build_parser().parse_args(
        [
            "--network",
            "10.0.0.0/24",
            "--switch",
            "10.0.0.2=cisco_ios",
            "--switch",
            "10.0.0.2=arista_eos",
        ]
    )
    from lanctl.core.errors import LanctlError

    with pytest.raises(LanctlError) as exc:
        service.resolve_scope(args)
    assert exc.value.event.code == "DEEP_SCAN.SCOPE"
    scanner.assert_not_called()


@pytest.mark.parametrize("bound", [True, False])
def test_authenticated_or_missing_credential_report(scanner, capsys, tmp_path, bound):
    device = MagicMock(device_id="sw1", credentials={"ssh": "ref"} if bound else {})
    credential = {"deviceId": "sw1", "protocol": "ssh", "username": "u", "password": "hidden"}
    snapshot = {"address": "10.0.0.2", "driver": "cisco_ios", "tables": {}, "issues": []}
    path = tmp_path / "topology.json"
    with (
        patch(
            "lanctl.core.config.load_config",
            return_value={"database": "unused-devices", "credentials": "unused-credentials"},
        ),
        patch("lanctl.core.database.DeviceDatabase") as database,
        patch("lanctl.core.credentials.CredentialStore") as store,
        patch.object(service, "collect_switch", return_value=snapshot) as collect,
    ):
        database.return_value.resolve.return_value = device
        store.return_value.get.return_value = credential
        assert main(
            ["--network", "10.0.0.0/24", "--switch", "10.0.0.2", "--output", str(path)]
        ) == (0 if bound else 1)
    report = json.loads(capsys.readouterr().out)
    assert json.loads(path.read_text(encoding="utf-8")) == report
    assert "hidden" not in str(report)
    if bound:
        collect.assert_called_once_with("10.0.0.2", "cisco_ios", credential, 10)
        assert report["status"] == "completed"
    else:
        collect.assert_not_called()
        assert report["issues"][0]["code"] == "DEEP_SCAN.CREDENTIAL"


def test_dependency_failure_has_specific_code():
    with patch.dict("sys.modules", {"netmiko": None}):
        snapshot = collect_switch("10.0.0.2", "cisco_ios", {"username": "u", "password": "p"}, 2)
    assert snapshot["issues"][0]["code"] == "DEEP_SCAN.DEPENDENCY"


def test_configuration_failure_has_specific_code(scanner, capsys):
    with patch("lanctl.core.config.load_config", side_effect=OSError("private")):
        assert main(["--network", "10.0.0.0/24", "--switch", "10.0.0.2"]) == 2
    assert (
        make_error_id("LANCTL.DeepScan.Configuration", "DEEP_SCAN.CONFIGURATION")
        in capsys.readouterr().err
    )
    scanner.assert_not_called()


@pytest.mark.parametrize("language", ["es", "en"])
def test_bilingual_diagnostics_and_help(language, tmp_path):
    from pathlib import Path

    from lanctl.shared.i18n import LanguageManager, language_context

    manager = LanguageManager(tmp_path)
    bundled = Path(__file__).resolve().parents[1] / "bundled/languages"
    manager.catalogs["es"] = manager.load_file(bundled / "spanish.lang")
    with (
        patch("lanctl.shared.i18n.get_language_manager", return_value=manager),
        language_context(language),
    ):
        help_text = build_parser().format_help()
        event = diagnostics.interfaces()
    assert "LANCTL.DEEP_SCAN" not in help_text + event.message
    assert ("interfaces IPv4" if language == "es" else "IPv4 interface") in event.message
