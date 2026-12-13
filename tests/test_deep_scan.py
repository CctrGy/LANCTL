from unittest.mock import MagicMock, patch

import pytest

from lanctl.core.deep_scan import COMMANDS, collect_switch, infer_topology, main, normalize_mac


def test_forwarding_never_claims_direct_cable():
    result = infer_topology(
        [
            {
                "address": "10.0.0.1",
                "tables": {
                    "mac": [
                        {
                            "destination_address": "aabb.ccdd.eeff",
                            "destination_port": ["Gi1"],
                            "vlan_id": "10",
                        }
                    ],
                    "arp": [{"mac_address": "aa:bb:cc:dd:ee:ff", "ip_address": "10.0.0.2"}],
                },
            }
        ]
    )
    assert result["links"] == []
    assert result["forwarding"][0]["direct_attachment"] is False
    assert result["forwarding"][0]["ip_candidates"] == ["10.0.0.2"]


def test_neighbor_requires_both_ports():
    result = infer_topology(
        [
            {
                "address": "10.0.0.1",
                "tables": {
                    "lldp": [
                        {"local_interface": "Gi1", "neighbor": "sw2", "neighbor_interface": "Gi2"},
                        {"neighbor": "sw3"},
                    ]
                },
            }
        ]
    )
    assert len(result["links"]) == 1
    assert result["links"][0]["cable_verified"] is False
    assert len(result["unresolved"]) == 1


def test_collector_read_only_and_parser_failure_visible():
    connector = MagicMock()
    session = connector.return_value.__enter__.return_value
    session.send_command.return_value = "unparsed output"
    result = collect_switch(
        "10.0.0.1", "cisco_ios", {"username": "u", "password": "secret"}, 2, connector
    )
    assert len(result["issues"]) == len(COMMANDS)
    assert connector.call_args.kwargs["ssh_strict"] is True
    assert all(call.args[0].startswith("show ") for call in session.send_command.call_args_list)
    session.enable.assert_not_called()
    assert "secret" not in str(result)


def test_help_does_not_scan():
    with patch("lanctl.core.deep_scan.run") as run, pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    run.assert_not_called()


def test_mac_formats():
    assert normalize_mac("AABB.CCDD.EEFF") == "aa:bb:cc:dd:ee:ff"
    assert normalize_mac("not-a-mac") == ""


def test_root_routes_deep_scan():
    from lanctl.bootstrap.lanctl import main as root_main

    with patch("lanctl.core.deep_scan.main", return_value=1) as scan:
        assert root_main(["--deep-scan", "--network", "10.0.0.0/24"]) == 1
    scan.assert_called_once_with(["--network", "10.0.0.0/24"])


@pytest.mark.parametrize(
    "arguments",
    [
        ["--network", "10.0.0.0/8"],
        ["--network", "10.0.0.0/24", "--switch", "192.168.0.1"],
        ["--timeout", "nan"],
        ["--workers", "0"],
    ],
)
def test_invalid_scope_rejected_before_probe(arguments):
    with patch("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner") as scanner:
        assert main(arguments) == 2
    scanner.assert_not_called()
