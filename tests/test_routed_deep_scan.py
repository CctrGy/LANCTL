"""Explicit routed scope uses the existing engine without L2 probes or invented LAN rows."""

import ipaddress
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.infrastructure.services import deep_scan as service
from lanctl.apps.ip.infrastructure.services import lan_scanner as scanner_module
from lanctl.apps.ip.infrastructure.services.echo import EchoOptions
from lanctl.core import deep_scan_errors as diagnostics
from lanctl.core.deep_scan import build_parser, main
from lanctl.core.errors import ErrorManager, LanctlError


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    monkeypatch.setattr(
        "lanctl.core.network_interfaces.ipv4_interfaces", lambda: [{"network": "192.0.2.0/24"}]
    )
    monkeypatch.setattr(diagnostics, "errors", ErrorManager(logger=lambda event: None))
    monkeypatch.setattr(scanner_module.LanScanner, "_ping", lambda self, ip: ip.endswith(".1"))
    monkeypatch.setattr(scanner_module.LanScanner, "_include_local_device", Mock())
    for name in ("_arp", "_read_arp_table"):
        monkeypatch.setattr(
            scanner_module.LanScanner, name, Mock(side_effect=AssertionError("no routed ARP"))
        )
    monkeypatch.setattr(
        scanner_module, "discover_services", Mock(side_effect=AssertionError("no routed multicast"))
    )


def args_for(*networks):
    arguments = [word for network in networks for word in ("--network", network)]
    return build_parser().parse_args(arguments)


def test_routed_icmp_host_without_mac_is_reported_without_structural_gateway():
    args = args_for("198.51.100.0/30")
    report, status = service._run(
        args, [ipaddress.IPv4Network(args.network[0])], [], {"echoScan": False}
    )
    assert status == 1  # No managed-switch coverage claimed.
    assert [row["ip"] for row in report["devices"]] == ["198.51.100.1"]
    assert report["devices"][0]["mac"] == ""
    assert report["devices"][0]["evidence"] == "ICMP"
    assert report["scan_modes"] == [
        {"network": "198.51.100.0/30", "link_local": False, "echo_broadcast": False}
    ]
    scanner_module.LanScanner._arp.assert_not_called()
    scanner_module.LanScanner._read_arp_table.assert_not_called()
    scanner_module.LanScanner._include_local_device.assert_not_called()


def test_routed_policy_overrides_l2_cache_services_and_broadcast():
    scanner = scanner_module.LanScanner(ipaddress.IPv4Network("198.51.100.0/30"), 1, 0.1, 4)
    scanner._include_special_devices = Mock(
        side_effect=AssertionError("no invented routed gateway")
    )
    scanner._discover_echo = Mock()
    records = scanner.scan(
        link_local=False,
        discovery="hybrid",
        include_unknown=False,
        include_arp_cache=True,
        extra_methods=("wsd",),
        resolve_names=False,
        echo_options=EchoOptions(broadcast=True),
    )
    assert len(records) == 1 and records[0].mac == ""
    assert scanner._discover_echo.call_args.args[2].broadcast is False
    scanner._include_special_devices.assert_not_called()


def test_connected_scope_keeps_existing_arp_path(monkeypatch):
    arp = Mock(return_value="02:00:00:00:00:01")
    monkeypatch.setattr(scanner_module.LanScanner, "_arp", arp)
    monkeypatch.setattr(scanner_module.LanScanner, "_read_arp_table", lambda self: {})
    args = args_for("192.0.2.0/30")
    report, _ = service._run(
        args, [ipaddress.IPv4Network(args.network[0])], [], {"echoScan": False}
    )
    assert arp.call_count == 2
    assert report["scan_modes"][0]["link_local"]
    assert any("ARP" in row["evidence"] for row in report["devices"])


@pytest.mark.parametrize(
    "connected,expected",
    [
        (["192.0.2.0/25", "192.0.2.128/25"], True),
        (["192.0.2.0/25"], False),
        (["198.51.100.0/24"], False),
    ],
)
def test_entire_requested_network_must_be_connected_for_l2(connected, expected):
    assert (
        service._is_local_scope(
            ipaddress.IPv4Network("192.0.2.0/24"), [ipaddress.IPv4Network(net) for net in connected]
        )
        is expected
    )


def test_interface_failure_for_explicit_scope_falls_back_to_no_l2(monkeypatch):
    monkeypatch.setattr(
        "lanctl.core.network_interfaces.ipv4_interfaces",
        Mock(side_effect=OSError("synthetic inventory error")),
    )
    args = args_for("198.51.100.0/30")
    report, _ = service._run(
        args, [ipaddress.IPv4Network(args.network[0])], [], {"echoScan": False}
    )
    assert report["issues"][0]["code"] == "DEEP_SCAN.INTERFACES"
    assert not report["scan_modes"][0]["link_local"]
    assert "synthetic inventory error" not in str(report)


def test_implicit_scope_never_expands_after_interfaces_disappear(monkeypatch):
    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", list)
    scanner = Mock()
    monkeypatch.setattr(scanner_module, "LanScanner", scanner)
    with pytest.raises(LanctlError):
        service._run(args_for(), [ipaddress.IPv4Network("192.0.2.0/30")], [], {"echoScan": False})
    scanner.assert_not_called()


def test_global_limit_is_checked_before_scanner_or_interface_probe(monkeypatch):
    interfaces = Mock(side_effect=AssertionError("scope must fail first"))
    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", interfaces)
    args = args_for("192.0.2.0/30", "198.51.100.0/30")
    args.max_hosts = 3
    with pytest.raises(LanctlError):
        service.resolve_scope(args)
    interfaces.assert_not_called()


@pytest.mark.parametrize("address", ["198.51.100.0", "198.51.100.3"])
def test_switch_cannot_add_network_or_broadcast_outside_host_budget(address):
    args = args_for("198.51.100.0/30")
    args.switch = [address]
    args.max_hosts = 2
    with pytest.raises(LanctlError):
        service.resolve_scope(args)


def test_switch_collection_observes_cancellation_between_read_only_queries():
    from lanctl.apps.ip.infrastructure.services.deep_scan_switch import collect_switch

    state = {"cancelled": False}
    connection = Mock()

    def command(*args, **kwargs):
        state["cancelled"] = True
        return []

    connection.send_command.side_effect = command
    context = Mock()
    context.__enter__ = Mock(return_value=connection)
    context.__exit__ = Mock(return_value=False)
    connector = Mock(return_value=context)
    with pytest.raises(InterruptedError):
        collect_switch(
            "198.51.100.1",
            "cisco_ios",
            {"username": "fixture", "password": "synthetic"},
            1,
            connector,
            cancelled=lambda: state["cancelled"],
        )
    connection.send_command.assert_called_once()
    context.__exit__.assert_called_once()


def test_cancelled_scan_does_not_continue_to_next_network(monkeypatch):
    progress = SimpleNamespace(cancelled=lambda: False)
    scanner = Mock()
    scanner.return_value.scan.side_effect = InterruptedError("synthetic cancellation")
    monkeypatch.setattr(scanner_module, "LanScanner", scanner)
    args = args_for("192.0.2.0/30", "198.51.100.0/30")
    with pytest.raises(InterruptedError):
        service._run(
            args,
            [ipaddress.IPv4Network(net) for net in args.network],
            [],
            {"echoScan": False},
            progress=progress,
        )
    assert scanner.call_count == 1


def test_cancel_before_start_emits_no_probe(monkeypatch):
    scanner = Mock()
    monkeypatch.setattr(scanner_module, "LanScanner", scanner)
    args = args_for("198.51.100.0/30")
    with pytest.raises(InterruptedError):
        service._run(
            args,
            [ipaddress.IPv4Network(args.network[0])],
            [],
            {"echoScan": False},
            progress=SimpleNamespace(cancelled=lambda: True),
        )
    scanner.assert_not_called()


def test_interrupted_error_has_cancel_exit_code(monkeypatch, capsys):
    monkeypatch.setattr("lanctl.core.deep_scan.run", Mock(side_effect=InterruptedError))
    assert main([]) == 130
    assert "DEEP_SCAN" not in capsys.readouterr().out


@pytest.mark.parametrize("phase", ["scope", "configuration"])
def test_cancel_during_setup_is_not_mislabeled_as_configuration_failure(monkeypatch, phase):
    scanner = Mock()
    monkeypatch.setattr(scanner_module, "LanScanner", scanner)
    if phase == "scope":
        monkeypatch.setattr(
            "lanctl.core.network_interfaces.ipv4_interfaces", Mock(side_effect=InterruptedError)
        )
        arguments = []
    else:
        monkeypatch.setattr("lanctl.core.config.load_config", Mock(side_effect=InterruptedError))
        arguments = ["--network", "198.51.100.0/30"]
    assert main(arguments) == 130
    scanner.assert_not_called()
