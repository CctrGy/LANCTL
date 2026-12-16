"""Deep discovery orchestration, bounded scope and report persistence."""

import ipaddress
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from lanctl.apps.ip.domain.discovery_scope import ERROR_REASONS, parse_allowlist, plan_scope
from lanctl.apps.ip.domain.routed_networks import connected_route_observations
from lanctl.apps.ip.domain.topology import infer_topology
from lanctl.apps.ip.infrastructure.services.deep_scan_switch import DRIVERS, collect_switch
from lanctl.core import deep_scan_errors as diagnostics
from lanctl.core.errors import LanctlError
from lanctl.shared.i18n import t


def resolve_scope(args):
    """Validate the complete scope before initializing stores or sending probes."""
    _discovery_options(args)
    from lanctl.core.network_interfaces import ipv4_interfaces

    if (
        not math.isfinite(args.timeout)
        or args.timeout <= 0
        or not 1 <= args.workers <= 128
        or args.max_hosts < 1
    ):
        raise LanctlError(diagnostics.arguments(reason="limits"), print_output=False)
    try:
        networks = [ipaddress.ip_network(value, strict=False) for value in args.network]
    except ValueError as exc:
        raise LanctlError(diagnostics.scope(reason="invalid_cidr"), print_output=False) from exc
    if not args.network:
        try:
            # Use the normalized public inventory contract, not OS-specific raw fields.
            networks = [ipaddress.IPv4Network(row["network"]) for row in ipv4_interfaces()]
        except InterruptedError as scope_cancelled:
            raise scope_cancelled
        except Exception as exc:
            raise LanctlError(
                diagnostics.interfaces(exceptionType=type(exc).__name__), print_output=False
            ) from exc
    if not networks or any(net.version != 4 for net in networks):
        raise LanctlError(diagnostics.scope(reason="no_ipv4_networks"), print_output=False)
    networks = list(ipaddress.collapse_addresses(networks))
    if (
        sum(
            max(1, net.num_addresses - 2) if net.prefixlen < 31 else net.num_addresses
            for net in networks
        )
        > args.max_hosts
    ):
        raise LanctlError(
            diagnostics.scope(reason="host_limit", maxHosts=args.max_hosts), print_output=False
        )
    switches = []
    selected = {}
    for value in args.switch:
        address, separator, driver = value.partition("=")
        try:
            address = str(ipaddress.IPv4Address(address))
        except ValueError as exc:
            raise LanctlError(
                diagnostics.scope(reason="invalid_switch_address"), print_output=False
            ) from exc
        driver = driver if separator else "cisco_ios"
        candidate = ipaddress.IPv4Address(address)
        if driver not in DRIVERS or not any(
            candidate in net
            and (
                net.prefixlen >= 31 or candidate not in (net.network_address, net.broadcast_address)
            )
            for net in networks
        ):
            raise LanctlError(
                diagnostics.scope(reason="switch_scope_or_driver"), print_output=False
            )
        if address in selected and selected[address] != driver:
            raise LanctlError(
                diagnostics.scope(reason="conflicting_switch_drivers"), print_output=False
            )
        selected[address] = driver
        if (address, driver) not in switches:
            switches.append((address, driver))
    return networks, switches


def run(args, *, progress=None):
    from lanctl.core.config import load_config
    from lanctl.core.project_context import project_operation
    from lanctl.core.storage_paths import protected_stores, require_distinct_stores

    networks, switches = resolve_scope(args)
    try:
        config = load_config()
        if args.output:
            require_distinct_stores(
                {
                    **protected_stores(config),
                    "scanReport": Path(args.output).expanduser().resolve(),
                }
            )
    except InterruptedError as settings_cancelled:
        raise settings_cancelled
    except (OSError, ValueError) as exc:
        raise LanctlError(
            diagnostics.configuration(exceptionType=type(exc).__name__), print_output=False
        ) from exc
    with project_operation(config):
        return _run(args, networks, switches, config, progress=progress)


def _is_local_scope(network, connected):
    remaining = [network]
    for local in connected:
        pieces = []
        for candidate in remaining:
            if candidate.subnet_of(local):
                continue
            pieces.extend(
                candidate.address_exclude(local) if local.subnet_of(candidate) else [candidate]
            )
        remaining = pieces
    return not remaining


def _run(args, networks, switches, config, *, progress=None):
    allowlist = _discovery_options(args)
    from lanctl.apps.ip.infrastructure.services.echo import EchoOptions
    from lanctl.apps.ip.infrastructure.services.lan_scanner import LanScanner
    from lanctl.core.credentials import CredentialStore
    from lanctl.core.database import DeviceDatabase
    from lanctl.core.network_interfaces import ipv4_interfaces

    try:
        echo_options = EchoOptions.configured(config, args)
    except InterruptedError as echo_cancelled:
        raise echo_cancelled
    except (OSError, ValueError) as exc:
        raise LanctlError(
            diagnostics.configuration(exceptionType=type(exc).__name__), print_output=False
        ) from exc
    interface_issue = None
    try:
        connected = [ipaddress.IPv4Network(row["network"]) for row in ipv4_interfaces()]
        if not args.network and not connected:
            raise ValueError("no_ipv4_interfaces")
    except InterruptedError:
        raise
    except Exception as exc:
        event = diagnostics.interfaces(exceptionType=type(exc).__name__)
        if not args.network:
            raise LanctlError(event, print_output=False) from exc
        connected, interface_issue = [], event.to_dict()
    modes = [(network, _is_local_scope(network, connected)) for network in networks]
    if not args.network and any(not local for _, local in modes):
        raise LanctlError(diagnostics.interfaces(reason="inventory_changed"), print_output=False)
    database = store = None
    if switches:
        try:
            database = DeviceDatabase(config["database"])
            store = CredentialStore(config["credentials"])
        except InterruptedError as stores_cancelled:
            raise stores_cancelled
        except Exception as exc:
            raise LanctlError(
                diagnostics.configuration(exceptionType=type(exc).__name__), print_output=False
            ) from exc
    report = {
        "schema_version": 1,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "scope": [str(net) for net in networks],
        "devices": [],
        "switches": [],
        "issues": [interface_issue] if interface_issue else [],
        "scan_modes": [
            {
                "network": str(network),
                "link_local": local,
                "echo_broadcast": bool(local and echo_options.enabled and echo_options.broadcast),
            }
            for network, local in modes
        ],
        "echo": {
            "enabled": echo_options.enabled,
            "broadcast": echo_options.broadcast,
            "port": echo_options.port,
            "timeout": echo_options.timeout,
            "attempts": echo_options.attempts,
        },
    }
    if allowlist is not None:
        _collect_into_report(args, switches, database, store, report, progress=progress)
        report["route_observations"] = connected_route_observations(report["switches"])
        _check_cancelled(progress)
        try:
            planned_networks, plan = plan_scope(
                networks, report["route_observations"], allowlist, args.max_hosts
            )
        except ValueError as exc:
            reason = str(exc) if str(exc) in ERROR_REASONS else "invalid_discovery_evidence"
            raise LanctlError(
                diagnostics.scope(reason=reason, maxHosts=args.max_hosts), print_output=False
            ) from None
        _check_cancelled(progress)
        report["seed_scope"] = report["scope"]
        report["discovery_plan"] = plan
        networks = planned_networks
        try:
            refreshed = [ipaddress.IPv4Network(row["network"]) for row in ipv4_interfaces()]
        except InterruptedError as refresh_cancelled:
            raise refresh_cancelled
        except Exception as exc:  # noqa: BLE001 - explicit scope falls back to L3
            connected = []
            report["issues"].append(
                diagnostics.interfaces(exceptionType=type(exc).__name__).to_dict()
            )
        else:
            if list(ipaddress.collapse_addresses(connected)) != list(
                ipaddress.collapse_addresses(refreshed)
            ):
                connected = []
                report["issues"].append(
                    diagnostics.interfaces(reason="inventory_changed").to_dict()
                )
            else:
                connected = refreshed
        _check_cancelled(progress)
        modes = [(network, _is_local_scope(network, connected)) for network in networks]
        report["scope"] = [str(n) for n in networks]
        report["scan_modes"] = [
            {
                "network": str(network),
                "link_local": local,
                "echo_broadcast": bool(local and echo_options.enabled and echo_options.broadcast),
            }
            for network, local in modes
        ]
    for network, local in modes:
        if progress and getattr(progress, "cancelled", lambda: False)():
            raise InterruptedError("scan_cancelled")
        try:
            scanner = LanScanner(network, args.workers, min(args.timeout, 1.0), args.max_hosts)
            devices = scanner.scan(
                discovery="hybrid" if local else "icmp",
                include_unknown=True,
                include_arp_cache=False,
                resolve_names=False,
                link_local=local,
                **({"progress": progress} if progress is not None else {}),
                **({"echo_options": echo_options} if echo_options.enabled else {}),
            )
            report["devices"].extend(
                {
                    "ip": device.ip,
                    "mac": device.mac,
                    "evidence": scanner.discovery_for(device),
                    "echo": scanner.echo_responses.get(device.ip),
                }
                for device in devices
            )
            report["issues"].extend(scanner.echo_issues)
        except InterruptedError:
            raise
        except Exception as exc:  # noqa: BLE001 - preserve partial coverage across networks
            report["issues"].append(
                diagnostics.network(
                    network=str(network), exceptionType=type(exc).__name__
                ).to_dict()
            )
    if not switches:
        report["issues"].append(diagnostics.coverage().to_dict())
    if allowlist is None:
        _collect_into_report(args, switches, database, store, report, progress=progress)
        report["route_observations"] = connected_route_observations(report["switches"])
    report["topology"] = infer_topology(report["switches"])
    for unresolved in report["topology"]["unresolved"]:
        report["issues"].append(diagnostics.neighbor(**unresolved).to_dict())
    report["limitations"] = [
        t("LANCTL.DEEP_SCAN.LIMIT_ADJACENCY"),
        t("LANCTL.DEEP_SCAN.LIMIT_MAC"),
        t("LANCTL.DEEP_SCAN.LIMIT_ROUTES"),
    ]
    report["status"] = (
        "partial"
        if report["issues"]
        or report["topology"]["unresolved"]
        or not switches
        or any(s["issues"] for s in report["switches"])
        or (allowlist is not None and report["discovery_plan"]["status"] == "partial")
        else "completed"
    )
    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        from lanctl.core.file_transaction import atomic_write_bytes

        try:
            atomic_write_bytes(Path(args.output), text.encode("utf-8"))
        except InterruptedError as output_cancelled:
            raise output_cancelled
        except (OSError, ValueError) as exc:
            # Preserve the collected report on stdout even if its file cannot be saved.
            report["issues"].append(diagnostics.output(exceptionType=type(exc).__name__).to_dict())
            report["status"] = "partial"
            return report, 2
    return report, 1 if report["status"] == "partial" else 0


def _discovery_options(args):
    enabled = getattr(args, "discover_networks", False)
    values = getattr(args, "allow_discovered_network", [])
    reason = None
    if type(enabled) is not bool:
        reason = "invalid_discovery_flag"
    elif not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        reason = "invalid_discovery_allowlist"
    elif not enabled and values:
        reason = "discovery_optin_required"
    elif enabled and (not getattr(args, "network", []) or not getattr(args, "switch", [])):
        reason = "discovery_seeds_required"
    elif enabled and (type(args.max_hosts) is not int or args.max_hosts < 1):
        reason = "invalid_discovery_host_limit"
    if reason:
        raise LanctlError(diagnostics.scope(reason=reason), print_output=False)
    if not enabled:
        return None
    try:
        return parse_allowlist(values)
    except ValueError:
        raise LanctlError(
            diagnostics.scope(reason="invalid_discovery_allowlist"), print_output=False
        ) from None


def _check_cancelled(progress):
    if progress and getattr(progress, "cancelled", lambda: False)():
        raise InterruptedError("scan_cancelled")


def _collect_into_report(args, switches, database, store, report, *, progress=None):
    for address, driver in switches:
        if progress and getattr(progress, "cancelled", lambda: False)():
            raise InterruptedError("scan_cancelled")
        try:
            device = database.resolve(address)
            reference = device.credentials.get("ssh")
            if not reference:
                raise ValueError("missing_ssh_credential")
            credential = store.get(reference)
            if credential["deviceId"] != device.device_id or credential["protocol"] != "ssh":
                raise ValueError("credential_binding_mismatch")
        except InterruptedError as credentials_cancelled:
            raise credentials_cancelled
        except Exception as exc:  # noqa: BLE001 - preserve the existing credential boundary
            report["issues"].append(
                diagnostics.credential(switch=address, exceptionType=type(exc).__name__).to_dict()
            )
            continue
        report["switches"].append(
            collect_switch(
                address,
                driver,
                credential,
                args.timeout,
                **{"cancelled": getattr(progress, "cancelled", lambda: False)} if progress else {},
            )
        )
