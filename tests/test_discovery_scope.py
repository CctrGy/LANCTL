"""Opt-in scope authority and budgeting before any scanner; synthetic fixtures only."""

import copy
import ipaddress
import json
import os
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.domain.discovery_scope import host_count, parse_allowlist, plan_scope
from lanctl.apps.ip.domain.routed_networks import connected_route_observations
from lanctl.apps.ip.infrastructure.services import deep_scan as service
from lanctl.core import deep_scan as cli
from lanctl.core import deep_scan_errors as diagnostics
from lanctl.core.errors import ErrorManager, LanctlError
from lanctl.shared import i18n

SECRET = "synthetic-discovery-password-never-visible"
BASE = [ipaddress.IPv4Network("192.0.2.1/32")]


def snapshot(network="198.51.100.0/30", vrf="default", source="192.0.2.1", issues=None):
    net = ipaddress.IPv4Network(network)
    row = {
        "vrf": vrf,
        "network": str(net.network_address),
        "prefix_length": str(net.prefixlen),
        "protocol": "direct",
        "type": "",
        "nexthop_vrf": "",
        "nexthop_if": "Vlan10",
        "nexthop_ip": str(net.network_address + (net.num_addresses > 1)),
    }
    return {
        "address": source,
        "driver": "cisco_nxos",
        "tables": {"routes": [row]},
        "issues": issues or [],
    }


def evidence(network="198.51.100.0/30", vrf="default"):
    return connected_route_observations([snapshot(network, vrf)])


@pytest.fixture(autouse=True)
def isolated_errors(monkeypatch):
    manager = ErrorManager(logger=lambda event: None)
    # Isolate the pre-existing diagnostic log-threshold read from service config spies.
    monkeypatch.setattr(manager, "_log_enabled", lambda level: False)
    monkeypatch.setattr(diagnostics, "errors", manager)


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


@pytest.mark.parametrize(
    "values",
    [
        None,
        [],
        "198.51.100.0/24",
        [True],
        [""],
        ["198.51.100.1/24"],
        ["198.51.100.0/255.255.255.0"],
        ["198.51.100.0"],
        ["0.0.0.0/0"],
        ["2001:db8::/32"],
        ["0.0.0.0/1", "128.0.0.0/1"],
        ["198.51.100.0/024"],
        ["198.51.100.0/24 "],
    ],
)
def test_allowlist_is_explicit_canonical_finite_ipv4(values):
    with pytest.raises(ValueError, match=r"^invalid_discovery_allowlist$"):
        parse_allowlist(values)


def test_allowlist_union_is_not_itself_a_target_and_no_input_mutation():
    allowed = parse_allowlist(["198.51.100.0/25", "198.51.100.128/25"])
    assert allowed == [ipaddress.IPv4Network("198.51.100.0/24")]
    empty = connected_route_observations([])
    targets, plan = plan_scope(BASE, empty, allowed, 1)
    assert targets == BASE and plan["host_count"] == 1 and not plan["expanded"]
    before = copy.deepcopy((BASE, allowed, empty))
    assert (BASE, allowed, empty) == before


@pytest.mark.parametrize(
    "vrf,selected,partial",
    [
        ("default", True, False),
        (None, False, True),
        ("", False, True),
        ("TENANT_A", False, True),
        ("Default", False, True),
    ],
)
def test_vrf_evidence_never_changes_client_namespace(vrf, selected, partial):
    data = evidence(vrf=vrf)
    original = copy.deepcopy(data)
    targets, plan = plan_scope(BASE, data, parse_allowlist(["198.51.100.0/24"]), 3)
    assert len(targets) == (2 if selected else 1)
    assert plan["expanded"] == selected and (plan["status"] == "partial") == partial
    assert plan["eligible_vrf"] == "default" and plan["client_routing_context"] == "host_default"
    assert data == original


def test_partial_authorization_does_not_clip_observed_network():
    targets, plan = plan_scope(
        BASE, evidence("198.51.100.0/24"), parse_allowlist(["198.51.100.0/25"]), 1
    )
    assert targets == BASE and not plan["accepted"]
    assert plan["excluded"][0]["reason"] == "outside_allowlist" and plan["status"] == "completed"
    targets, plan = plan_scope(
        BASE,
        evidence("198.51.100.0/24"),
        parse_allowlist(["198.51.100.0/25", "198.51.100.128/25"]),
        255,
    )
    assert plan["host_count"] == 255 and len(targets) == 2


@pytest.mark.parametrize(
    "prefix",
    ["0.0.0.0/8", "127.0.0.0/8", "169.254.0.0/16", "224.0.0.0/4", "240.0.0.0/4", "0.0.0.0/1"],
)
def test_automatic_special_ranges_are_not_probe_targets(prefix):
    targets, plan = plan_scope(BASE, evidence(prefix), parse_allowlist([prefix]), 1)
    assert targets == BASE and plan["excluded"][0]["reason"] == "special_range"


@pytest.mark.parametrize(
    "base,extra,expected,count",
    [
        ("192.0.2.0/30", "192.0.2.4/30", "192.0.2.0/29", 6),
        ("192.0.2.0/31", "192.0.2.2/31", "192.0.2.0/30", 2),
        ("192.0.2.0/32", "192.0.2.1/32", "192.0.2.0/31", 2),
        ("192.0.2.0/29", "192.0.2.0/30", "192.0.2.0/29", 6),
    ],
)
def test_budget_uses_existing_cidr_collapse_and_31_32_semantics(base, extra, expected, count):
    original = [ipaddress.IPv4Network(base)]
    targets, plan = plan_scope(original, evidence(extra), parse_allowlist(["192.0.2.0/24"]), count)
    assert (
        targets == [ipaddress.IPv4Network(expected)]
        and host_count(targets) == plan["host_count"] == count
    )
    assert plan["expanded"] == (original != targets)
    with pytest.raises(ValueError, match="discovered_host_limit"):
        plan_scope(original, evidence(extra), parse_allowlist(["192.0.2.0/24"]), count - 1)


def test_large_scope_budget_is_checked_without_enumerating_hosts(monkeypatch):
    data = evidence("10.0.0.0/8")
    monkeypatch.setattr(
        ipaddress.IPv4Network, "hosts", Mock(side_effect=AssertionError("no host expansion"))
    )
    monkeypatch.setattr(
        ipaddress.IPv4Network, "__iter__", Mock(side_effect=AssertionError("no IP expansion"))
    )
    with pytest.raises(ValueError, match="discovered_host_limit"):
        plan_scope(BASE, data, parse_allowlist(["10.0.0.0/8"]), 1024)


def test_duplicates_keep_provenance_without_duplicate_targets():
    data = connected_route_observations([snapshot(), snapshot(source="192.0.2.2")])
    targets, plan = plan_scope(BASE, data, parse_allowlist(["198.51.100.0/24"]), 3)
    assert len(targets) == 2 and len(plan["accepted"]) == 2 and plan["host_count"] == 3
    assert [r["source"] for r in plan["accepted"]] == ["192.0.2.1", "192.0.2.2"]
    contained, plan = plan_scope(
        [ipaddress.IPv4Network("198.51.100.0/24")], data, parse_allowlist(["198.51.100.0/24"]), 254
    )
    assert contained == [ipaddress.IPv4Network("198.51.100.0/24")] and not plan["expanded"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("source", None),
        ("driver", []),
        ("vrf", {}),
        ("interfaces", [True]),
        ("network", "198.51.100.1/30"),
        ("evidence_rows", [False]),
        ("evidence", [{"snapshot_index": 0, "row_index": False}]),
    ],
)
def test_invalid_evidence_cannot_be_authorized(field, value):
    data = evidence()
    data["observations"][0][field] = value
    with pytest.raises(ValueError, match="invalid_discovery_evidence"):
        plan_scope(BASE, data, parse_allowlist(["198.51.100.0/24"]), 3)


@pytest.mark.parametrize(
    "arguments",
    [
        ["--discover-networks"],
        ["--allow-discovered-network", "198.51.100.0/24"],
        ["--discover-networks", "--network", "192.0.2.1/32"],
        ["--discover-networks", "--network", "192.0.2.1/32", "--switch", "192.0.2.1"],
        [
            "--discover-networks",
            "--network",
            "192.0.2.1/32",
            "--switch",
            "192.0.2.1",
            "--allow-discovered-network",
            "0.0.0.0/0",
        ],
    ],
)
def test_invalid_auto_options_stop_before_config_nic_queries_or_probes(monkeypatch, arguments):
    config = Mock(side_effect=AssertionError("no config"))
    interfaces = Mock(side_effect=AssertionError("no NIC inventory"))
    collect = Mock(side_effect=AssertionError("no queries"))
    scanner = Mock(side_effect=AssertionError("no probes"))
    monkeypatch.setattr("lanctl.core.config.load_config", config)
    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", interfaces)
    monkeypatch.setattr(service, "collect_switch", collect)
    monkeypatch.setattr("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner", scanner)
    assert cli.main(arguments) == 2
    for action in (config, interfaces, collect, scanner):
        action.assert_not_called()


@pytest.mark.parametrize("value", [None, 0, 1, "false", "true", []])
def test_ambiguous_flag_types_do_not_enable_discovery(value):
    args = cli.build_parser().parse_args(["--network", "192.0.2.1/32"])
    args.discover_networks = value
    with pytest.raises(LanctlError):
        service.resolve_scope(args)


@pytest.mark.parametrize("value", [True, 1.5, float("inf")])
def test_invalid_auto_host_limit_stops_before_operational_io(monkeypatch, value):
    actions = [Mock(side_effect=AssertionError("no operational IO")) for _ in range(4)]
    monkeypatch.setattr("lanctl.core.config.load_config", actions[0])
    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", actions[1])
    monkeypatch.setattr(service, "collect_switch", actions[2])
    monkeypatch.setattr("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner", actions[3])
    args = cli.build_parser().parse_args(auto_arguments())
    args.max_hosts = value
    with pytest.raises(LanctlError):
        service.run(args)
    for action in actions:
        action.assert_not_called()


def auto_arguments(max_hosts=3, allow="198.51.100.0/24"):
    return [
        "--network",
        "192.0.2.1/32",
        "--switch",
        "192.0.2.1=cisco_nxos",
        "--workers",
        "2",
        "--timeout",
        "2",
        "--max-hosts",
        str(max_hosts),
        "--discover-networks",
        "--allow-discovered-network",
        allow,
    ]


@pytest.fixture
def environment(monkeypatch):
    events = []
    state = SimpleNamespace(
        interfaces=[["192.0.2.0/24"], ["192.0.2.0/24"]],
        calls=0,
        snap=snapshot(),
        cancel=False,
        cancel_at=None,
    )

    def interfaces():
        events.append(("nic",))
        index = min(state.calls, len(state.interfaces) - 1)
        state.calls += 1
        value = state.interfaces[index]
        if isinstance(value, Exception):
            raise value
        return [{"network": n} for n in value]

    def scanner(network, workers, timeout, max_hosts):
        events.append(("construct", str(network), workers, timeout, max_hosts))

        def scan(**kwargs):
            events.append(("probe", str(network), kwargs))
            if state.cancel_at == "probe":
                state.cancel = True
            return []

        return SimpleNamespace(scan=scan, echo_issues=[], echo_responses={})

    def collect(address, driver, credential, timeout, **kwargs):
        assert credential["password"] == SECRET and timeout == 2
        events.append(("query", address, driver))
        if state.cancel_at == "query":
            state.cancel = True
        if state.cancel_at == "query_throw":
            raise InterruptedError(SECRET)
        return copy.deepcopy(state.snap)

    monkeypatch.setattr("lanctl.core.network_interfaces.ipv4_interfaces", interfaces)
    monkeypatch.setattr("lanctl.apps.ip.infrastructure.services.lan_scanner.LanScanner", scanner)
    monkeypatch.setattr(service, "collect_switch", collect)
    database = SimpleNamespace(
        resolve=lambda address: SimpleNamespace(
            credentials={"ssh": "ref"}, device_id="fixture-device"
        )
    )
    store = SimpleNamespace(
        get=lambda ref: {
            "deviceId": "fixture-device",
            "protocol": "ssh",
            "username": "fixture-user",
            "password": SECRET,
        }
    )
    monkeypatch.setattr("lanctl.core.database.DeviceDatabase", lambda path: database)
    monkeypatch.setattr("lanctl.core.credentials.CredentialStore", lambda path: store)
    config = {"echoScan": False, "database": "fixture.db", "credentials": "fixture.cred"}
    monkeypatch.setattr("lanctl.core.config.load_config", lambda: config)
    monkeypatch.setattr(
        "lanctl.core.project_context.project_operation", lambda settings: nullcontext()
    )
    return state, events, config


def run_auto(environment, **options):
    args = cli.build_parser().parse_args(auto_arguments(**options))
    networks, switches = service.resolve_scope(args)
    return service._run(args, networks, switches, environment[2])


def test_auto_queries_once_before_full_budget_and_scans(environment):
    state, events, _ = environment
    report, status = run_auto(environment)
    assert status == 0 and report["discovery_plan"]["host_count"] == 3
    assert report["seed_scope"] == ["192.0.2.1/32"]
    assert report["scope"] == ["192.0.2.1/32", "198.51.100.0/30"]
    assert [e[0] for e in events] == [
        "nic",
        "query",
        "nic",
        "construct",
        "probe",
        "construct",
        "probe",
    ]
    probes = [e for e in events if e[0] == "probe"]
    assert probes[0][2]["link_local"] and not probes[1][2]["link_local"]
    assert probes[1][2]["discovery"] == "icmp" and not probes[1][2]["include_arp_cache"]
    assert not report["route_observations"]["expands_scope"]
    assert SECRET not in json.dumps(report) and state.calls == 2


def test_final_budget_failure_has_queries_but_zero_scanners(environment):
    state, events, _ = environment
    state.snap = snapshot("198.51.100.0/29")
    with pytest.raises(LanctlError) as caught:
        run_auto(environment, max_hosts=4)
    assert caught.value.event.code == "DEEP_SCAN.SCOPE"
    assert [e[0] for e in events] == ["nic", "query"]
    assert SECRET not in str(caught.value)


@pytest.mark.parametrize("vrf", [None, "TENANT_A", "Default"])
def test_unknown_or_named_context_is_partial_without_extra_targets(environment, vrf):
    state, events, _ = environment
    state.snap = snapshot(vrf=vrf)
    report, status = run_auto(environment)
    assert status == 1 and report["scope"] == report["seed_scope"]
    assert (
        report["discovery_plan"]["status"] == "partial" and not report["discovery_plan"]["expanded"]
    )
    assert (
        len([e for e in events if e[0] == "query"])
        == len([e for e in events if e[0] == "probe"])
        == 1
    )


@pytest.mark.parametrize("after", [[], ["203.0.113.0/24"], OSError(SECRET)])
def test_nic_refresh_failure_or_changed_coverage_never_uses_stale_arp(environment, after):
    state, events, _ = environment
    state.interfaces[1] = after
    report, status = run_auto(environment)
    assert status == 1 and all(not row["link_local"] for row in report["scan_modes"])
    assert all(
        not e[2]["link_local"] and e[2]["discovery"] == "icmp" for e in events if e[0] == "probe"
    )
    assert SECRET not in json.dumps(report)


@pytest.mark.parametrize("phase", ["before", "query", "query_throw", "plan", "probe"])
def test_auto_cancellation_keeps_cli130_without_later_queries_or_probes(
    environment, monkeypatch, phase
):
    state, events, config = environment
    state.cancel = phase == "before"
    state.cancel_at = phase
    progress = SimpleNamespace(cancelled=lambda: state.cancel)
    if phase == "plan":
        original = service.plan_scope

        def plan(*args):
            result = original(*args)
            state.cancel = True
            return result

        monkeypatch.setattr(service, "plan_scope", plan)

    def execute(args):
        networks, switches = service.resolve_scope(args)
        return service._run(args, networks, switches, config, progress=progress)

    monkeypatch.setattr(cli, "execute", execute)
    assert cli.main(auto_arguments()) == 130
    assert len([e for e in events if e[0] == "query"]) == (0 if phase == "before" else 1)
    assert len([e for e in events if e[0] == "probe"]) == (1 if phase == "probe" else 0)


@pytest.mark.parametrize("language", ["en", "es"])
def test_new_help_is_bilingual_without_run(languages, language, monkeypatch, capsys):
    run = Mock(side_effect=AssertionError("no run"))
    monkeypatch.setattr(cli, "run", run)
    with i18n.language_context(language), pytest.raises(SystemExit) as caught:
        cli.main(["--help"])
    assert caught.value.code == 0
    text = capsys.readouterr().out
    assert "--discover-networks" in text and "--allow-discovered-network" in text
    assert ("Opt in" if language == "en" else "Activa prefijos") in text
    run.assert_not_called()


@pytest.mark.parametrize(
    "mode,status,probes",
    [("empty", 0, 1), ("malformed", 1, 1), ("unsupported", 1, 1), ("partial", 1, 2)],
)
def test_empty_malformed_unsupported_and_partial_collection_remain_honest(
    environment, mode, status, probes
):
    state, events, _ = environment
    if mode == "empty":
        state.snap["tables"]["routes"] = []
    elif mode == "malformed":
        state.snap["tables"]["routes"][0]["prefix_length"] = "bad"
    elif mode == "unsupported":
        state.snap["tables"] = {}
        state.snap["issues"] = [{"reason": "unsupported_command_or_parser"}]
    else:
        state.snap["issues"] = [{"reason": "fixture partial collection"}]
    report, actual = run_auto(environment)
    assert actual == status and len([e for e in events if e[0] == "probe"]) == probes
    assert report["status"] == ("partial" if status else "completed")
    assert report["switches"][0]["issues"] == state.snap["issues"]
    assert (
        not report["discovery_plan"]["expanded"]
        if probes == 1
        else report["discovery_plan"]["expanded"]
    )


def test_legacy_namespace_stays_off_with_original_query_order(environment):
    _, events, config = environment
    args = cli.build_parser().parse_args(
        ["--network", "192.0.2.1/32", "--switch", "192.0.2.1=cisco_nxos", "--timeout", "2"]
    )
    del args.discover_networks
    del args.allow_discovered_network
    networks, switches = service.resolve_scope(args)
    report, status = service._run(args, networks, switches, config)
    assert status == 0 and report["scope"] == ["192.0.2.1/32"]
    assert "seed_scope" not in report and "discovery_plan" not in report
    assert [e[0] for e in events] == ["nic", "construct", "probe", "query"]


def test_equivalent_refreshed_coverage_does_not_invent_nic_change(environment):
    state, _, _ = environment
    state.interfaces[1] = ["192.0.2.128/25", "192.0.2.0/25"]
    report, status = run_auto(environment)
    assert status == 0 and report["scan_modes"][0]["link_local"] and not report["issues"]


def test_unexpected_plan_message_is_never_logged_as_scope_reason(environment, monkeypatch):
    _, events, _ = environment
    monkeypatch.setattr(service, "plan_scope", Mock(side_effect=ValueError(SECRET)))
    with pytest.raises(LanctlError) as caught:
        run_auto(environment)
    assert SECRET not in json.dumps(caught.value.event.to_dict()) + str(caught.value)
    assert not any(e[0] == "construct" for e in events)


def test_refresh_cancellation_returns130_before_any_probe(environment):
    state, events, _ = environment
    state.interfaces[1] = InterruptedError(SECRET)
    assert cli.main(auto_arguments()) == 130
    assert [e[0] for e in events] == ["nic", "query", "nic"]


def test_pure_planner_import_does_not_load_network_or_stores(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = r"""
import ipaddress,sys
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).resolve()==Path(sys.argv[1]).resolve()/'lanctl/__init__.py'
from lanctl.apps.ip.domain.discovery_scope import parse_allowlist,plan_scope
base=[ipaddress.IPv4Network('192.0.2.1/32')]
targets,plan=plan_scope(base,{'expands_scope':False,'observations':[],'excluded':[]},parse_allowlist(['198.51.100.0/24']),1)
assert targets==base and not plan['expanded']
assert not any(n in sys.modules for n in ['paramiko','netmiko','lanctl.core.config','lanctl.core.credentials','lanctl.apps.ip.infrastructure.services.deep_scan'])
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
