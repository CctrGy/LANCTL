"""CLI adapters for the shared LanEcho discovery client."""

import ipaddress
import json
import uuid
from datetime import datetime, timezone

from lanctl.apps.ip.domain.models import Device, normalize_mac
from lanctl.apps.ip.infrastructure.services.echo import EchoOptions, discover_echo
from lanctl.core.config import load_config
from lanctl.core.database import DeviceDatabase
from lanctl.shared.i18n import t


def add_echo_options(parser, *, standalone=False):
    if not standalone:
        enabled = parser.add_mutually_exclusive_group()
        enabled.add_argument(
            "--echo-scan",
            dest="echo_enabled",
            action="store_true",
            help=t("LANCTL.ECHO.HELP.ENABLED"),
        )
        enabled.add_argument(
            "--no-echo-scan",
            dest="echo_enabled",
            action="store_false",
            help=t("LANCTL.ECHO.HELP.DISABLED"),
        )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "-broadcast",
        "--broadcast",
        "--echo-broadcast",
        dest="echo_broadcast",
        action="store_true",
        help=t("LANCTL.ECHO.HELP.BROADCAST"),
    )
    mode.add_argument(
        "--echo-unicast",
        dest="echo_broadcast",
        action="store_false",
        help=t("LANCTL.ECHO.HELP.UNICAST"),
    )
    parser.add_argument("--echo-port", type=int, help=t("LANCTL.ECHO.HELP.PORT"))
    parser.add_argument("--echo-timeout", type=float, help=t("LANCTL.ECHO.HELP.TIMEOUT"))
    parser.add_argument("--echo-attempts", type=int, help=t("LANCTL.ECHO.HELP.ATTEMPTS"))
    parser.set_defaults(echo_enabled=True if standalone else None, echo_broadcast=None)


def run_echo_scan(args):
    from lanctl.apps.ip.domain.discovery import require_real_target
    from lanctl.apps.ip.infrastructure.services.lan_scanner import resolve_network
    from lanctl.core.projects.save_policy import SaveTrigger, save_active_project

    config = load_config()
    options = EchoOptions.configured(config, args)
    if args.echo_max_hosts < 1:
        raise ValueError(t("LANCTL.ECHO.ERROR.SCOPE"))
    if args.all_ports or args.ports != "common" or args.banners:
        raise ValueError(t("LANCTL.ECHO.ERROR.TCP"))
    from lanctl.apps.ip.lab import LabRepository

    if LabRepository().active():
        raise ValueError(t("LANCTL.ECHO.ERROR.LAB"))
    selector = args.echo_target if args.echo_target is not None else args.selector
    if args.echo_target is not None and args.selector is not None:
        raise ValueError(t("LANCTL.ECHO.ERROR.SELECTOR"))
    if selector is not None and (
        not selector.strip() or len(selector) > 128 or not selector.isprintable()
    ):
        raise ValueError(t("LANCTL.ECHO.ERROR.TARGET"))
    database = DeviceDatabase(args.database)
    devices = database.load()
    target = "*"
    if selector:
        try:
            address = str(ipaddress.IPv4Address(selector))
        except ValueError:
            try:
                matches = database.search(selector)
            except ValueError:
                if not options.broadcast:
                    raise ValueError(t("LANCTL.ECHO.ERROR.UNKNOWN")) from None
                try:
                    normalize_mac(selector)
                except ValueError:
                    pass  # A remote name/alias can be filtered by the agent protocol.
                else:
                    raise ValueError(t("LANCTL.ECHO.ERROR.UNKNOWN")) from None
                target = selector
                address = None
            else:
                if len(matches) != 1:
                    raise ValueError(t("LANCTL.ECHO.ERROR.SELECTOR"))
                device = matches[0]
                require_real_target(device)
                address = device.ip
        else:
            for device in devices:
                if device.ip == address:
                    require_real_target(device)
        network = (
            resolve_network(args.echo_network or config.get("range"))
            if options.broadcast or args.echo_network
            else ipaddress.IPv4Network(f"{address}/32")
        )
        addresses = [address] if address else []
    else:
        network = resolve_network(args.echo_network or config.get("range"))
        count = network.num_addresses - 2 if network.prefixlen < 31 else network.num_addresses
        if count > args.echo_max_hosts:
            raise ValueError(t("LANCTL.ECHO.ERROR.SCOPE"))
        addresses = [str(ip) for ip in network.hosts()]
    source = None
    if args.echo_interface:
        from lanctl.core.network_interfaces import select_interface

        source = select_interface(args.echo_interface, str(network))["address"]
    from lanctl.core.plugins import get_plugin_manager

    manager = get_plugin_manager()
    scan_id = str(uuid.uuid4())
    event = {
        "scan_id": scan_id,
        "target_range": str(network),
        "running": True,
        "active": True,
        "devices": 0,
    }
    _, decision = manager.events.emit(
        "LANCTL.Network.Scan.BeforeStart", event, correlation_id=scan_id
    )
    if not decision.allowed:
        raise ValueError(decision.reason or t("LANCTL.CORE.APP.CANCELLED"))
    manager.events.emit("LANCTL.Network.Scan.Begin", event, correlation_id=scan_id)
    replies = {}
    try:
        replies = discover_echo(
            network,
            addresses,
            options,
            source_address=source,
            target=target,
            max_hosts=args.echo_max_hosts,
        )
        if selector and address:
            replies = {ip: reply for ip, reply in replies.items() if ip == address}
    finally:
        manager.events.emit(
            "LANCTL.Network.Scan.End",
            {**event, "running": False, "active": bool(replies), "devices": len(replies)},
            correlation_id=scan_id,
        )
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    records = [
        Device(ip=ip, discovery_methods=["ECHO"], last_discovery="ECHO", last_seen=now)
        for ip in replies
    ]
    if records:
        database.upsert(records)
        save_active_project(SaveTrigger.SCAN)
    payload = [{"ip": ip, **reply} for ip, reply in replies.items()]
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for row in payload:
            print(
                f"{row['ip']}  {row['name']}  {row['alias']}  {row['version']}  {row['os']}"
                f"  {row.get('description', '')}".rstrip()
            )
        print(t("LANCTL.ECHO.SUMMARY.RESPONSES", count=len(payload)))
    return 0
