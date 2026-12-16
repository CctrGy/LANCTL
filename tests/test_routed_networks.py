"""Offline route evidence cannot add a probe target or merge VRF namespaces."""

import copy
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from lanctl.apps.ip.domain.routed_networks import connected_route_observations
from lanctl.apps.ip.infrastructure.services import deep_scan as service
from lanctl.core.deep_scan import build_parser

SECRET = "synthetic-password-never-in-route-evidence"


def route(driver="cisco_ios", **changes):
    value = {
        "vrf": "",
        "network": "198.51.100.0",
        "prefix_length": "30",
        "protocol": "C",
        "type": "",
        "nexthop_ip": "",
        "nexthop_vrf": "",
        "nexthop_if": "Vlan10",
    }
    if driver == "cisco_nxos":
        value.update(vrf="default", protocol="direct", nexthop_ip="198.51.100.1")
    elif driver == "arista_eos":
        value = {
            "vrf": "default",
            "network": "198.51.100.0",
            "prefix_length": "30",
            "protocol": "C",
            "direct": "directly",
            "next_hop": ["connected"],
            "interface": ["Vlan10"],
        }
    return {**value, **changes}


def snapshot(rows, driver="cisco_ios", **changes):
    return {
        "address": "192.0.2.1",
        "driver": driver,
        "tables": {"routes": rows},
        "issues": [],
        **changes,
    }


@pytest.mark.parametrize("driver", ["cisco_ios", "cisco_nxos", "arista_eos"])
@pytest.mark.parametrize("vrf", ["default", "TENANT_A"])
def test_real_installed_template_offline_fixture(driver, vrf):
    from ntc_templates.parse import parse_output

    templates = Path(importlib.util.find_spec("ntc_templates").origin).parent / "templates"
    if driver == "cisco_ios":
        text = (
            ("" if vrf == "default" else f"Routing Table: {vrf}\n")
            + "Gateway of last resort is not set\n\nC    198.51.100.0/30 is directly connected, Vlan10\n"
        )
    elif driver == "cisco_nxos":
        text = f'IP Route Table for VRF "{vrf}"\n198.51.100.0/30, ubest/mbest: 1/0, attached\n    *via 198.51.100.1, Vlan10, [0/0], 00:01:00, direct\n'
    else:
        text = f"VRF: {vrf}\nCodes: C - connected\n\n C    198.51.100.0/30 is directly connected, Vlan10\n\n"
    rows = parse_output(
        platform=driver, command="show ip route", data=text, template_dir=str(templates)
    )
    original = copy.deepcopy(rows)
    result = connected_route_observations([snapshot(rows, driver)])
    assert not result["expands_scope"] and not result["excluded"]
    assert len(result["observations"]) == 1
    observed = result["observations"][0]
    assert observed["network"] == "198.51.100.0/30" and observed["interfaces"] == ["Vlan10"]
    assert observed["vrf"] == (None if driver == "cisco_ios" and vrf == "default" else vrf)
    assert observed["evidence_rows"] == [0] and observed["evidence"] == [
        {"snapshot_index": 0, "row_index": 0}
    ]
    assert rows == original


@pytest.mark.parametrize(
    "changes,reason",
    [
        ({"protocol": "O"}, "not_connected"),
        ({"protocol": "L"}, "not_connected"),
        ({"type": "E2"}, "invalid_connected_shape"),
        ({"nexthop_ip": "198.51.100.1"}, "invalid_connected_shape"),
        ({"nexthop_vrf": "TENANT_A"}, "cross_vrf_next_hop"),
        ({"network": "0.0.0.0", "prefix_length": "0"}, "default_route"),
        ({"network": "198.51.100.1"}, "invalid_prefix"),
        ({"network": "2001:db8::"}, "invalid_prefix"),
        ({"network": "bad"}, "invalid_prefix"),
        ({"prefix_length": ""}, "invalid_prefix"),
        ({"prefix_length": "33"}, "invalid_prefix"),
        ({"prefix_length": "030"}, "invalid_prefix"),
        ({"prefix_length": True}, "invalid_prefix"),
        ({"prefix_length": 30}, "invalid_prefix"),
        ({"vrf": "bad vrf"}, "invalid_vrf"),
        ({"vrf": "x" * 65}, "invalid_vrf"),
        ({"vrf": []}, "invalid_vrf"),
        ({"nexthop_if": "Gi1; write erase"}, "invalid_interface"),
        ({"nexthop_if": "x" * 129}, "invalid_interface"),
        ({"nexthop_if": []}, "invalid_interface"),
    ],
)
def test_rejections_are_finite_safe_and_nonmutating(changes, reason):
    value = snapshot([route(**changes), {"password": SECRET}])
    original = copy.deepcopy(value)
    result = connected_route_observations([value])
    assert result["observations"] == [] and result["excluded"][0]["reason"] == reason
    assert result["excluded"][0]["snapshot_index"] == result["excluded"][0]["row_index"] == 0
    assert SECRET not in json.dumps(result) and value == original


@pytest.mark.parametrize(
    "driver,changes,reason",
    [
        ("cisco_nxos", {"type": "external"}, "invalid_connected_shape"),
        ("cisco_nxos", {"protocol": "local"}, "not_connected"),
        ("cisco_nxos", {"nexthop_ip": "bad"}, "invalid_connected_shape"),
        ("arista_eos", {"direct": "indirect"}, "invalid_connected_shape"),
        ("arista_eos", {"next_hop": ["198.51.100.1"]}, "invalid_connected_shape"),
        ("arista_eos", {"next_hop": "connected"}, "invalid_connected_shape"),
        ("arista_eos", {"interface": "Vlan10"}, "invalid_connected_shape"),
        ("arista_eos", {"interface": ["Vlan10", "Vlan20"]}, "invalid_connected_shape"),
        ("arista_eos", {"interface": ["bad interface"]}, "invalid_interface"),
    ],
)
def test_profile_markers_must_be_consistent(driver, changes, reason):
    result = connected_route_observations([snapshot([route(driver, **changes)], driver)])
    assert result["observations"] == [] and result["excluded"][0]["reason"] == reason


@pytest.mark.parametrize(
    "value,reason",
    [
        (None, "invalid_snapshot"),
        ([None], "invalid_snapshot"),
        ([{}], "invalid_source"),
        ([snapshot([], address="not an IP")], "invalid_source"),
        ([snapshot([], driver="unrecognized")], "unsupported_driver"),
        ([snapshot([], tables={})], "routes_unavailable"),
        ([snapshot([], tables={"routes": "unparsed"})], "invalid_routes_table"),
        ([snapshot([None])], "invalid_row"),
    ],
)
def test_malformed_snapshot_exclusions(value, reason):
    result = connected_route_observations(value)
    assert not result["expands_scope"] and not result["observations"]
    assert result["excluded"][0]["reason"] == reason


def test_vrf_interfaces_and_snapshot_provenance_never_collapse():
    rows = [route(vrf=vrf) for vrf in [None, "", "default", "TENANT_A", "tenant_a"]]
    rows += [route(vrf="default", nexthop_if="Vlan20"), route(vrf="default")]
    values = [snapshot(rows), snapshot([route(vrf="default")])]
    original = copy.deepcopy(values)
    result = connected_route_observations(values)
    assert len(result["observations"]) == 5
    default = next(
        r for r in result["observations"] if r["vrf"] == "default" and r["interfaces"] == ["Vlan10"]
    )
    assert default["evidence_rows"] == [2, 6, 0]
    assert default["evidence"] == [
        {"snapshot_index": 0, "row_index": 2},
        {"snapshot_index": 0, "row_index": 6},
        {"snapshot_index": 1, "row_index": 0},
    ]
    assert values == original and result == connected_route_observations(values)


def test_eos_multiple_connected_interfaces_are_preserved():
    result = connected_route_observations(
        [
            snapshot(
                [
                    route(
                        "arista_eos",
                        next_hop=["connected", "connected"],
                        interface=["Vlan10", "Vlan20"],
                    )
                ],
                "arista_eos",
            )
        ]
    )
    assert result["observations"][0]["interfaces"] == ["Vlan10", "Vlan20"]


@pytest.mark.parametrize(
    "network,prefix", [("128.0.0.0", "1"), ("198.51.100.0", "31"), ("198.51.100.1", "32")]
)
def test_prefix_and_identifier_boundaries_are_evidence_only(network, prefix):
    result = connected_route_observations(
        [
            snapshot(
                [route(network=network, prefix_length=prefix, vrf="v" * 64, nexthop_if="I" * 128)]
            )
        ]
    )
    assert not result["excluded"] and not result["expands_scope"]
    assert result["observations"][0]["network"] == f"{network}/{prefix}"


@pytest.mark.parametrize(
    "issues,expected_status", [([], 0), ([{"reason": "fixture unsupported"}], 1)]
)
def test_integration_keeps_probe_networks_args_order_counts_and_status(
    monkeypatch, issues, expected_status
):
    from lanctl.apps.ip.infrastructure.services import lan_scanner
    from lanctl.core.credentials import CredentialStore
    from lanctl.core.database import DeviceDatabase

    monkeypatch.setattr(
        "lanctl.core.network_interfaces.ipv4_interfaces", lambda: [{"network": "192.0.2.0/30"}]
    )
    monkeypatch.setattr(
        DeviceDatabase,
        "resolve",
        lambda self, address: SimpleNamespace(
            credentials={"ssh": "fixture-ref"}, device_id="fixture-device"
        ),
    )
    monkeypatch.setattr(
        CredentialStore,
        "get",
        lambda self, ref: {
            "deviceId": "fixture-device",
            "protocol": "ssh",
            "username": "fixture-user",
            "password": SECRET,
        },
    )
    events = []

    def scanner(network, workers, timeout, max_hosts):
        events.append(("construct", str(network), workers, timeout, max_hosts))
        result = SimpleNamespace(echo_issues=[], echo_responses={})

        def scan(**kwargs):
            events.append(("probe", str(network), kwargs))
            return []

        result.scan = scan
        return result

    def collect(address, driver, credential, timeout, **kwargs):
        assert credential["password"] == SECRET and timeout == 2
        events.append(("query", address, driver))
        return snapshot(
            [route(network="10.0.0.0", prefix_length="8"), {"bad": "route"}],
            driver,
            address=address,
            issues=issues,
        )

    monkeypatch.setattr(lan_scanner, "LanScanner", scanner)
    monkeypatch.setattr(service, "collect_switch", collect)
    args = build_parser().parse_args(
        [
            "--network",
            "192.0.2.0/30",
            "--network",
            "203.0.113.0/30",
            "--switch",
            "192.0.2.1",
            "--switch",
            "203.0.113.1",
            "--workers",
            "2",
            "--timeout",
            "2",
            "--max-hosts",
            "4",
        ]
    )
    networks, switches = service.resolve_scope(args)
    report, status = service._run(
        args,
        networks,
        switches,
        {"echoScan": False, "database": "data/fixture.db", "credentials": "data/fixture.cred"},
    )
    assert status == expected_status and report["status"] == (
        "completed" if status == 0 else "partial"
    )
    assert report["scope"] == ["192.0.2.0/30", "203.0.113.0/30"] and args.max_hosts == 4
    assert [e[0] for e in events] == ["construct", "probe", "construct", "probe", "query", "query"]
    assert [e for e in events if e[0] == "construct"] == [
        ("construct", "192.0.2.0/30", 2, 1.0, 4),
        ("construct", "203.0.113.0/30", 2, 1.0, 4),
    ]
    probes = [e for e in events if e[0] == "probe"]
    assert probes[0][2] == {
        "discovery": "hybrid",
        "include_unknown": True,
        "include_arp_cache": False,
        "resolve_names": False,
        "link_local": True,
    }
    assert probes[1][2] == {**probes[0][2], "discovery": "icmp", "link_local": False}
    assert [r["network"] for r in report["route_observations"]["observations"]] == [
        "10.0.0.0/8",
        "10.0.0.0/8",
    ]
    assert (
        not report["route_observations"]["expands_scope"]
        and report["route_observations"]["excluded"]
    )
    assert [m["network"] for m in report["scan_modes"]] == report["scope"]
    assert SECRET not in json.dumps(report)


def test_pure_module_import_and_use_never_loads_ssh_or_storage(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = r"""
import sys
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).resolve()==Path(sys.argv[1]).resolve()/'lanctl/__init__.py'
from lanctl.apps.ip.domain.routed_networks import connected_route_observations
assert connected_route_observations([])=={'expands_scope':False,'observations':[],'excluded':[]}
assert not any(name in sys.modules for name in ['netmiko','paramiko','lanctl.core.credentials','lanctl.core.config','lanctl.apps.ip.infrastructure.services.deep_scan'])
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(source), env.get("PYTHONPATH", "")])
    result = subprocess.run(
        [sys.executable, "-c", code, str(source)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == 0, result.stdout + result.stderr
