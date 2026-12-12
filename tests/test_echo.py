"""LanEcho protocol, scan orchestration, persistence and settings regressions."""

import argparse
import importlib
import ipaddress
import json
import socket
import threading
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from test_launcher_gui import workspace as workspace

from lanctl.apps.ip.domain.models import Device
from lanctl.apps.ip.infrastructure.services.echo import EchoOptions, _reply, discover_echo
from lanctl.apps.ip.infrastructure.services.lan_scanner import LanScanner
from lanctl.apps.ip.interfaces.cli.commands.echo import run_echo_scan
from lanctl.apps.ip.interfaces.cli.commands.scan import register_scan_command
from lanctl.apps.ip.interfaces.cli.commands.settings import register_settings_command
from lanctl.apps.suite.settings import save_program_changes, settings_entries
from lanctl.core import config
from lanctl.core.database import DeviceDatabase
from lanctl.core.settings_policy import SettingsContext


def scan_args(*arguments):
    parser = argparse.ArgumentParser()
    register_scan_command(parser.add_subparsers())
    return parser.parse_args(["scan", "-echo", *arguments])


@pytest.fixture
def responder():
    stop = threading.Event()
    received = []
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    sock.settimeout(0.1)

    def serve():
        while not stop.is_set():
            try:
                data, peer = sock.recvfrom(1024)
            except TimeoutError:
                continue
            request = json.loads(data)
            received.append(request)
            if request["target"] not in ("*", "lab"):
                continue
            reply = {
                **request,
                "type": "response",
                "name": "test-host",
                "alias": "lab",
                "version": "0.1.0",
                "os": "Test",
                "description": "Descripción declarada por el equipo",
            }
            # A valid-looking response with a different nonce must be ignored.
            sock.sendto(json.dumps({**reply, "request_id": "wrong"}).encode(), peer)
            sock.sendto(json.dumps(reply).encode(), peer)

    thread = threading.Thread(target=serve)
    thread.start()
    try:
        yield sock.getsockname()[1], received
    finally:
        stop.set()
        thread.join(timeout=2)
        sock.close()
        assert not thread.is_alive()


def test_real_udp_nonce_and_filter(responder):
    port, requests = responder
    options = EchoOptions(port=port, timeout=0.1, attempts=1)
    assert (
        discover_echo(
            "127.0.0.1/32", ["127.0.0.1"], options, source_address="127.0.0.1", target="lab"
        )["127.0.0.1"]["alias"]
        == "lab"
    )
    assert not discover_echo("127.0.0.1/32", ["127.0.0.1"], options, target="other")
    assert len(requests) == 2


@pytest.mark.parametrize(
    "value",
    [
        {"port": 0},
        {"port": True},
        {"attempts": 0},
        {"attempts": 6},
        {"timeout": float("nan")},
        {"timeout": 0},
        {"enabled": "on"},
    ],
)
def test_invalid_options(value):
    with pytest.raises(ValueError):
        EchoOptions(**value)


def test_scope_and_disabled_do_not_open_socket():
    with patch("socket.socket") as sock:
        assert discover_echo("10.0.0.0/24", [], EchoOptions(enabled=False)) == {}
        with pytest.raises(ValueError):
            discover_echo("10.0.0.0/24", ["192.0.2.1"], EchoOptions())
        with pytest.raises(ValueError):
            discover_echo("10.0.0.0/24", ["10.0.0.1", "10.0.0.2"], EchoOptions(), max_hosts=1)
        sock.assert_not_called()


def test_protocol_rejects_malformed_and_terminal_controls():
    base = {
        "protocol": "lanecho/1",
        "type": "response",
        "request_id": "n",
        "name": "pc",
        "alias": "",
        "version": "1",
        "os": "Linux",
    }
    assert _reply(json.dumps(base).encode(), "n", "*")["name"] == "pc"
    assert "description" not in _reply(json.dumps(base).encode(), "n", "*")
    assert (
        _reply(json.dumps({**base, "description": "Oficina"}).encode(), "n", "*")["description"]
        == "Oficina"
    )
    for description in (None, "x" * 513, "\x1b[31m"):
        assert _reply(json.dumps({**base, "description": description}).encode(), "n", "*") is None
    for data in (
        b"[]",
        b"bad",
        b"\xff",
        json.dumps({**base, "name": "\x1b[31m"}).encode(),
        json.dumps({**base, "name": 42}).encode(),
    ):
        assert _reply(data, "n", "*") is None


def test_broadcast_binds_exact_interface_and_rejects_other_sources(monkeypatch):
    nic = {"network": "10.0.0.0/24", "address": "10.0.0.10"}
    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", lambda: [nic])
    sock = Mock()

    def receive(size):
        request = json.loads(sock.sendto.call_args.args[0])
        response = {
            **request,
            "type": "response",
            "name": "pc",
            "alias": "",
            "version": "1",
            "os": "Linux",
        }
        return json.dumps(response).encode(), ("192.0.2.1", 47831)

    sock.recvfrom.side_effect = receive
    with patch("socket.socket") as factory:
        factory.return_value.__enter__.return_value = sock
        assert not discover_echo(
            "10.0.0.0/24", [], EchoOptions(broadcast=True, timeout=0.1, attempts=1)
        )
        sock.bind.assert_called_once_with(("10.0.0.10", 0))
        assert sock.sendto.call_args.args[1] == ("10.0.0.255", 47831)
        with pytest.raises(ValueError):
            discover_echo("10.0.0.0/25", [], EchoOptions(broadcast=True))


def test_scanner_echo_only_host_and_cancellation(workspace, monkeypatch):
    scanner = LanScanner(ipaddress.IPv4Network("10.0.0.0/30"), 1, 0.1, 4)
    monkeypatch.setattr(scanner, "_parallel_discovery", lambda *a: (set(), {}))
    monkeypatch.setattr(scanner, "_read_arp_table", dict)
    monkeypatch.setattr(scanner, "_include_local_device", lambda records: None)
    monkeypatch.setattr(scanner, "_include_special_devices", lambda records, entries: records)
    monkeypatch.setattr(scanner, "_enrich_records", lambda *a: None)
    with patch(
        "lanctl.apps.ip.infrastructure.services.echo.discover_echo", return_value={"10.0.0.2": {}}
    ) as discover:
        records = scanner.scan(discovery="arp", echo_options=EchoOptions())
        assert len(records) == 1 and records[0].ip == "10.0.0.2"
        assert scanner.is_confirmed(records[0])
        assert scanner.discovery_for(records[0]) == "ECHO"
        scanner.scan(discovery="arp", echo_options=EchoOptions(enabled=False))
        assert discover.call_count == 1
    with (
        patch(
            "lanctl.apps.ip.infrastructure.services.echo.discover_echo",
            side_effect=InterruptedError,
        ),
        pytest.raises(InterruptedError),
    ):
        scanner.scan(discovery="arp", echo_options=EchoOptions())


def test_scan_persists_history_without_overwriting_identity(
    workspace, responder, monkeypatch, capsys
):
    monkeypatch.setattr("lanctl.apps.ip.lab.LabRepository.active", lambda self: None)
    port, _ = responder
    db = DeviceDatabase(workspace["database"])
    db.upsert(
        [
            Device(
                ip="127.0.0.1",
                mac="00:11:22:33:44:55",
                alias="mine",
                name="Original",
                description="Descripción revisada en LANCTL",
                cnf="O",
                groups=["SERVERS"],
            )
        ]
    )
    assert run_echo_scan(scan_args("127.0.0.1", "--echo-port", str(port), "--json")) == 0
    reply = json.loads(capsys.readouterr().out)[0]
    assert reply["name"] == "test-host"
    assert reply["description"] == "Descripción declarada por el equipo"
    device = db.load()[0]
    assert device.alias == "mine" and device.name == "Original"
    assert device.description == "Descripción revisada en LANCTL"
    assert device.cnf == "O" and device.groups == ["SERVERS"]
    assert device.mac == "00:11:22:33:44:55" and "ECHO" in device.discovery_methods
    db.upsert([Device(ip="127.0.0.1", mac=device.mac, discovery_methods=["ICMP"])])
    assert "ECHO" in db.load()[0].discovery_methods


def test_filter_keeps_historical_offline_echo():
    command = importlib.import_module("lanctl.apps.ip.interfaces.cli.commands.list")
    args = SimpleNamespace(
        connected=False,
        disconnected=False,
        cnf_state=None,
        group=None,
        dhcp_only=False,
        echo_only=True,
    )
    historical = Device(ip="10.0.0.2", discovery_methods=["ECHO"])
    assert command.filter_rows([historical, Device(ip="10.0.0.3")], [False, True], args) == [
        (historical, False)
    ]


@pytest.mark.parametrize("interface", ["cli", "tui", "gui"])
def test_settings_visible_validated_and_persisted(workspace, interface):
    context = SettingsContext(interface, "lanip")
    paths = {entry["path"] for entry in settings_entries(context)}
    assert {
        "ip.echoScan",
        "ip.echoBroadcast",
        "ip.echoPort",
        "ip.echoTimeout",
        "ip.echoAttempts",
    } <= paths
    save_program_changes({"ip.echoScan": False, "ip.echoBroadcast": True}, context)
    assert EchoOptions.configured(config.load_config()) == EchoOptions(
        enabled=False, broadcast=True
    )
    before = config.CONFIG_PATH.read_bytes()
    with pytest.raises(ValueError):
        save_program_changes({"ip.echoScan": True, "ip.echoTimeout": 0}, context)
    assert config.CONFIG_PATH.read_bytes() == before


def test_settings_active_disabled_flags(workspace):
    parser = argparse.ArgumentParser()
    register_settings_command(parser.add_subparsers())
    args = parser.parse_args(["settings", "--echo-scan", "DISABLED", "--echo-broadcast", "ACTIVE"])
    assert args.handler(args) == 0
    assert not config.load_config()["echoScan"]
    assert config.load_config()["echoBroadcast"]


def test_scanner_reports_echo_failure_and_keeps_l3(workspace):
    scanner = LanScanner(ipaddress.IPv4Network("10.0.0.0/30"), 1, 0.1, 4)
    records = [Device(ip="10.0.0.1")]
    with patch(
        "lanctl.apps.ip.infrastructure.services.echo.discover_echo",
        side_effect=OSError("socket unavailable"),
    ):
        scanner._discover_echo(records, ["10.0.0.1"], EchoOptions(), None)
    assert len(records) == 1
    assert scanner.echo_issues[0]["code"] == "SCANNER.ECHO.DISCOVERY"
    assert scanner.echo_issues[0]["details"]["exceptionType"] == "OSError"


def test_deep_scan_echo_override_and_response(workspace):
    from lanctl.apps.ip.infrastructure.services.deep_scan import run
    from lanctl.core.deep_scan import build_parser

    fake = Mock()
    fake.scan.return_value = [Device(ip="10.0.0.1")]
    fake.discovery_for.return_value = "ECHO"
    fake.echo_responses = {"10.0.0.1": {"name": "pc"}}
    fake.echo_issues = []
    with patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner", return_value=fake):
        report, _ = run(
            build_parser().parse_args(["--network", "10.0.0.0/30", "--echo-timeout", "1"])
        )
        assert report["devices"][0]["echo"] == {"name": "pc"}
        assert fake.scan.call_args.kwargs["echo_options"].timeout == 1
        run(build_parser().parse_args(["--network", "10.0.0.0/30", "--no-echo-scan"]))
        assert "echo_options" not in fake.scan.call_args.kwargs


def test_tui_echo_filter_and_query():
    from lanctl.apps.ip.interfaces.tui.main import LanctlTui, _parse_list_filter
    from lanctl.core.query import matches_query

    device = Device(ip="10.0.0.1", discovery_methods=["ECHO"])
    tui = object.__new__(LanctlTui)
    tui.list_filter = _parse_list_filter(["--echo"])
    tui.all_devices = [device, Device(ip="10.0.0.2")]
    assert tui._filtered_devices() == [device]
    assert matches_query(device, False, "echo and discovery=ECHO")
    assert not matches_query(tui.all_devices[1], True, "echo")


def test_list_probes_last_and_preserves_echo_history(workspace, monkeypatch):
    from lanctl.apps.ip.interfaces.cli.main import build_parser

    command = importlib.import_module("lanctl.apps.ip.interfaces.cli.commands.list")
    monkeypatch.setattr("lanctl.apps.ip.lab.LabRepository.active", lambda self: None)
    monkeypatch.setattr(command, "local_ipv4", lambda network: ipaddress.IPv4Address("10.0.0.1"))
    monkeypatch.setattr(LanScanner, "_parallel_discovery", lambda *a: (set(), {}))
    monkeypatch.setattr(LanScanner, "_read_arp_table", lambda self: {})
    monkeypatch.setattr(LanScanner, "_include_local_device", lambda self, records: None)
    monkeypatch.setattr(
        LanScanner, "_include_special_devices", lambda self, records, entries: records
    )
    monkeypatch.setattr(LanScanner, "_enrich_records", lambda *a: None)
    args = build_parser().parse_args(
        ["list", "--network", "10.0.0.0/30", "--discovery", "arp", "--no-progress", "-echo"]
    )
    capture = Mock()
    args.result_callback = capture
    with patch(
        "lanctl.apps.ip.infrastructure.services.echo.discover_echo",
        return_value={"10.0.0.2": {"name": "pc"}},
    ):
        assert args.handler(args) == 0
    rows, activity = capture.call_args.args
    assert len(rows) == 1 and rows[0]["IP"] == "10.0.0.2" and activity == [True]
    assert "ECHO" in DeviceDatabase(workspace["database"]).load()[0].discovery_methods


def test_lab_and_invalid_echo_scope_do_not_probe(workspace, monkeypatch):
    monkeypatch.setattr(
        "lanctl.apps.ip.lab.LabRepository.active", lambda self: {"cidr": "10.0.0.0/24"}
    )
    with patch("socket.socket") as sock, pytest.raises(ValueError):
        run_echo_scan(scan_args("127.0.0.1"))
    sock.assert_not_called()


def test_desktop_exposes_echo_filter_and_settings(workspace):
    from lanctl.apps.ip.interfaces.gui.desktop import DesktopApi
    from lanctl.shared.i18n import language_context

    device = Device(ip="127.0.0.1", discovery_methods=["ECHO"])
    DeviceDatabase(workspace["database"]).upsert([device])
    with patch("lanctl.apps.ip.interfaces.gui.main.local_ipv4", return_value="127.0.0.1"):
        api = DesktopApi()
    assert api._serialize(device)["echoKnown"] is True
    for language in ("en", "es"):
        with language_context(language):
            fields = api.get_settings()["fields"]
            echo_fields = [field for field in fields if field["key"].startswith("echo")]
            assert len(echo_fields) == 5
            assert all(not field["label"].startswith("LANCTL.") for field in echo_fields)
    assert api.save_settings({"echoScan": "off", "echoBroadcast": "on"})["ok"]
    assert not config.load_config()["echoScan"]


def test_lanip_scan_alias_help_does_not_probe(workspace):
    from lanctl.bootstrap.lanip import main

    with patch("socket.socket") as sock, pytest.raises(SystemExit) as exc:
        main(["-scan", "--help"])
    assert exc.value.code == 0
    sock.assert_not_called()


def test_plugin_veto_precedes_echo_probe(workspace, monkeypatch):
    monkeypatch.setattr("lanctl.apps.ip.lab.LabRepository.active", lambda self: None)
    manager = Mock()
    manager.events.emit.return_value = (None, SimpleNamespace(allowed=False, reason="veto"))
    with (
        patch("lanctl.core.plugins.get_plugin_manager", return_value=manager),
        patch("lanctl.apps.ip.interfaces.cli.commands.echo.discover_echo") as probe,
        pytest.raises(ValueError, match="veto"),
    ):
        run_echo_scan(scan_args("127.0.0.1"))
    probe.assert_not_called()


@pytest.mark.parametrize("target", ["", "   ", "\x1b[31m"])
def test_empty_or_control_target_does_not_expand_to_network_scan(workspace, monkeypatch, target):
    monkeypatch.setattr("lanctl.apps.ip.lab.LabRepository.active", lambda self: None)
    with (
        patch("lanctl.apps.ip.interfaces.cli.commands.echo.discover_echo") as probe,
        pytest.raises(ValueError),
    ):
        run_echo_scan(scan_args("--target", target))
    probe.assert_not_called()
