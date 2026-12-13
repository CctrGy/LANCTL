from __future__ import annotations

import argparse
import ipaddress
import sys
from datetime import datetime

from lanctl.apps.ip.infrastructure.services.discovery_provider import RealDiscoveryProvider
from lanctl.apps.ip.infrastructure.services.lan_scanner import (
    DISCOVERY_MODES,
    SCAN_ORDERS,
    LanScanner,
    local_ipv4,
    resolve_network,
)
from lanctl.apps.ip.infrastructure.services.scan_profiles import SCAN_PROFILES, apply_profile
from lanctl.apps.ip.interfaces.cli.commands.recurrent import run_recurrent
from lanctl.core.config import load_config
from lanctl.core.console import ok
from lanctl.core.database import DeviceDatabase
from lanctl.core.device_retention import apply_retention, with_session_devices
from lanctl.core.group_database import GroupDatabase
from lanctl.core.output import write_records
from lanctl.core.progress import ScanProgress
from lanctl.core.query import matches_query
from lanctl.shared.i18n import t


class _ExplicitNetwork(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, values)
        namespace.network_explicit = True


def register_list_command(commands: argparse._SubParsersAction) -> None:
    config = load_config()
    command = commands.add_parser(
        "list",
        help=t("LANCTL.UI.HELP.SCAN_THE_LAN_AND_SHOW_ACTIVE_AND_HISTORICAL_DEVICES"),
        description=(
            t(
                "LANCTL.UI.HELP.PERFORM_A_BASIC_IP_MAC_SCAN_UPDATE_THE_DATABASE_BY_MAC_AND_ALSO_SHOW_UNDETECTED_DEVICES"
            )
        ),
    )
    from lanctl.apps.ip.interfaces.cli.commands.echo import add_echo_options

    add_echo_options(command)
    command.add_argument(
        "-echo",
        "--echo",
        "--echo-only",
        dest="echo_only",
        action="store_true",
        help=t("LANCTL.ECHO.HELP.FILTER"),
    )
    command.add_argument(
        "--network",
        action=_ExplicitNetwork,
        default=config["range"],
        help=t("LANCTL.UI.HELP.CIDR_NETWORK_DETECTS_THE_LAN_AS_24_BY_DEFAULT"),
    )
    command.add_argument(
        "--interface",
        default=None,
        help=t(
            "LANCTL.UI.HELP.LOCAL_IPV4_SOURCE_OR_INTERFACE_ID_USES_ITS_ACTUAL_MASK_ICMP_ARP_ONLY_WITHOUT_DNS_OR_EXTERNAL_DI"
        ),
    )
    command.set_defaults(network_explicit=False)
    command.set_defaults(configured_gateway=config.get("gateway"))
    command.add_argument(
        "--database", default=config["database"], help=t("LANCTL.UI.HELP.ELEMENT_JSON_FILE")
    )
    command.add_argument(
        "--groups", default=config["groups"], help=t("LANCTL.UI.HELP.GROUP_JSON_FILE")
    )
    command.add_argument(
        "-f",
        "--format",
        choices=("table", "json", "csv", "html", "xml", "yaml"),
        default="table",
        help=t("LANCTL.UI.HELP.OUTPUT_FORMAT_DEFAULT_TABLE"),
    )
    command.add_argument("-o", "--output", help=t("LANCTL.UI.HELP.SAVE_OUTPUT_TO_A_FILE"))
    command.add_argument(
        "-recurrent",
        "--recurrent",
        action="store_true",
        help=t("LANCTL.UI.HELP.LIST_RECURRING_ELEMENTS_WITHOUT_SCANNING_THE_LAN_OR_SHOWING_IP"),
    )
    command.add_argument(
        "--where",
        help=t(
            "LANCTL.UI.HELP.COMPOSABLE_QUERY_FOR_EXAMPLE_ACTIVE_AND_GROUP_IOT_AND_VENDOR_AMAZON"
        ),
    )
    command.add_argument(
        "-w",
        "--workers",
        type=int,
        default=config["workers"],
        help=t("LANCTL.UI.HELP.CONCURRENT_CHECKS"),
    )
    command.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=config["timeout"],
        help=t(
            "LANCTL.UI.HELP.BASE_TIMEOUT_IN_SECONDS_PER_OPERATION_AND_HOST_THE_PROFILE_MAY_ADJUST_IT"
        ),
    )
    command.add_argument(
        "--scan-order",
        choices=SCAN_ORDERS,
        default=config.get("scanOrder", "ascending"),
        help=t("LANCTL.UI.HELP.IP_PROBE_ORDER_ASCENDING_DESCENDING_OR_RANDOM"),
    )
    command.add_argument(
        "--include-unknown",
        action="store_true",
        help=t("LANCTL.UI.HELP.INCLUDE_ACTIVE_HOSTS_EVEN_IF_THEIR_MAC_IS_NOT_YET_KNOWN"),
    )
    command.add_argument(
        "--resolve-names",
        action="store_true",
        help=t("LANCTL.UI.HELP.RESOLVE_AND_SAVE_DNS_NAMES_OF_DETECTED_ELEMENTS"),
    )
    command.add_argument(
        "--max-hosts",
        type=int,
        default=config["maxHosts"],
        help=t("LANCTL.UI.HELP.MAXIMUM_HOSTS_ALLOWED_IN_A_SCAN"),
    )
    command.add_argument(
        "--discovery",
        choices=DISCOVERY_MODES,
        default=None,
        help=(t("LANCTL.UI.HELP.METHOD_ICMP_ACTIVE_ARP_OR_HYBRID_DEFAULT_FROM_SETTINGS")),
    )
    profiles = command.add_mutually_exclusive_group()
    profiles.add_argument(
        "--profile",
        choices=tuple(SCAN_PROFILES),
        default=None,
        help=t("LANCTL.UI.HELP.COMPLETE_SCAN_PROFILE_FAST_NORMAL_OR_ACCURATE"),
    )
    profiles.add_argument(
        "--fast",
        dest="profile",
        action="store_const",
        const="fast",
        help=t("LANCTL.UI.HELP.FAST_ARP_SCAN"),
    )
    profiles.add_argument(
        "--normal",
        dest="profile",
        action="store_const",
        const="normal",
        help=t("LANCTL.UI.HELP.BALANCED_HYBRID_SCAN"),
    )
    profiles.add_argument(
        "--accurate",
        dest="profile",
        action="store_const",
        const="accurate",
        help=t("LANCTL.UI.HELP.DEEP_SCAN_USING_MULTIPLE_METHODS"),
    )
    progress_options = command.add_mutually_exclusive_group()
    progress_options.add_argument(
        "--progress",
        dest="progress",
        action="store_true",
        help=t("LANCTL.UI.HELP.SHOW_INTERACTIVE_PROGRESS"),
    )
    progress_options.add_argument(
        "--no-progress",
        dest="progress",
        action="store_false",
        help=t("LANCTL.UI.HELP.HIDE_PROGRESS"),
    )
    command.add_argument(
        "--show-discovery",
        action="store_true",
        help=t("LANCTL.UI.HELP.ADD_A_COLUMN_WITH_ICMP_ARP_LOCAL_BASIC_OR_CACHE"),
    )
    command.add_argument(
        "--include-arp-cache",
        action="store_true",
        help=(
            t(
                "LANCTL.UI.HELP.IMPORT_CACHED_ARP_NEIGHBORS_AS_UNVERIFIED_CACHE_THEY_DO_NOT_COUNT_AS_ACTIVE"
            )
        ),
    )
    command.add_argument(
        "--show-detection",
        action="store_true",
        help=t("LANCTL.UI.HELP.ADD_HISTORICAL_METHODS_AND_LAST_SEEN_DATE"),
    )
    connection = command.add_mutually_exclusive_group()
    connection.add_argument(
        "--active",
        "-active",
        "-connected",
        "--connected",
        "-conected",
        dest="connected",
        action="store_true",
        help=t("LANCTL.UI.HELP.SHOW_ONLY_DEVICES_ACTIVE_IN_THE_CURRENT_SCAN"),
    )
    connection.add_argument(
        "-disconnected",
        "--disconnected",
        "-offline",
        action="store_true",
        help=t("LANCTL.UI.HELP.SHOW_ONLY_DEVICES_NOT_CURRENTLY_DETECTED"),
    )
    command.add_argument(
        "-basic",
        "--basic",
        action="store_true",
        help=t("LANCTL.UI.HELP.COMPACT_VIEW_IP_ALIAS_AND_DESCRIPTION"),
    )
    command.add_argument(
        "-cnf",
        "--cnf-state",
        choices=("O", "X", "-", "S", "F"),
        type=str.upper,
        help=t("LANCTL.UI.HELP.FILTER_BY_CNF_STATE_O_X_S_OR_F"),
    )
    command.add_argument(
        "-group",
        "--group",
        metavar="GRUPO",
        help=t("LANCTL.UI.HELP.SHOW_ONLY_ELEMENTS_IN_A_GROUP"),
    )
    command.add_argument(
        "-dhcp",
        "--dhcp-only",
        action="store_true",
        help=t("LANCTL.UI.HELP.SHOW_ONLY_IPS_WITHIN_THE_CONFIGURED_DHCP_RANGE"),
    )
    command.set_defaults(
        handler=run_list,
        display_columns=config["listColumns"],
        dhcp_range=config["dhcpRange"],
        progress=bool(config.get("progress", True)),
        configured_profile=config.get("scanProfile", "normal"),
        configured_discovery=config.get("discovery", "hybrid"),
        disconnected_retention=config.get("disconnectedRetention", "permanent"),
        disconnected_retention_target=config.get("disconnectedRetentionTarget", "unconfirmed"),
        disconnected_retention_scope=config.get("disconnectedRetentionScope", "all"),
    )


def active_flags(devices, records, scanner=None) -> list[bool]:
    if scanner is not None:
        return [scanner.is_confirmed(device) for device in devices]
    active_macs = {record.mac for record in records if record.mac}
    active_ips_without_mac = {record.ip for record in records if not record.mac}
    return [
        device.mac in active_macs if device.mac else device.ip in active_ips_without_mac
        for device in devices
    ]


def ip_in_range(value: str, configured_range: str | None) -> bool:
    if not configured_range:
        return False
    try:
        raw_start, raw_end = configured_range.split("-", 1)
        address = ipaddress.IPv4Address(value)
        start = ipaddress.IPv4Address(raw_start.strip())
        end = ipaddress.IPv4Address(raw_end.strip())
    except ValueError:
        return False
    return start <= address <= end


def filter_rows(devices, activity, args):
    selected = []
    for device, active in zip(devices, activity):
        if getattr(args, "echo_only", False) and "ECHO" not in device.discovery_methods:
            continue
        if args.connected and not active:
            continue
        if args.disconnected and active:
            continue
        if args.cnf_state and device.cnf != args.cnf_state:
            continue
        if args.group and args.group.upper() not in device.groups:
            continue
        if args.dhcp_only and not ip_in_range(device.ip, args.dhcp_range):
            continue
        if not matches_query(device, active, getattr(args, "where", None)):
            continue
        selected.append((device, active))
    return selected


def run_list(args: argparse.Namespace) -> int:
    if args.recurrent:
        return run_recurrent(args)
    if args.workers < 1:
        raise ValueError("--workers debe ser mayor que cero")
    if args.timeout <= 0:
        raise ValueError("--timeout debe ser mayor que cero")
    if args.max_hosts < 1:
        raise ValueError("--max-hosts debe ser mayor que cero")
    from lanctl.apps.ip.infrastructure.services.echo import EchoOptions

    echo_options = EchoOptions.configured(load_config(), args)

    from lanctl.apps.ip.lab import LabDiscoveryProvider, LabRepository

    lab_repository = LabRepository()
    lab_active = lab_repository.active()
    source = getattr(args, "interface", None)
    selected = None
    if source is not None:
        from lanctl.core.network_interfaces import select_interface

        if lab_active:
            raise ValueError("Una interfaz real no se puede usar con un laboratorio activo")
        requested = args.network if getattr(args, "network_explicit", bool(args.network)) else None
        selected = select_interface(source, requested)
        network = ipaddress.IPv4Network(requested or selected["network"], strict=False)
        current_host_ip = selected["address"]
    else:
        network = resolve_network(lab_active["cidr"] if lab_active else args.network)
        current_host_ip = "" if lab_active else str(local_ipv4(network))
    if args.network and not lab_active and not selected:
        local_ip = local_ipv4(network)
        if local_ip not in network:
            suggested = resolve_network(None)
            raise ValueError(
                f"la IP local {local_ip} no pertenece a {network}. "
                f"Usa --network {suggested} o no indiques --network."
            )

    profile_name = args.profile or args.configured_profile
    profile, effective_timeout, effective_workers = apply_profile(
        profile_name, args.timeout, args.workers
    )
    discovery = args.discovery or (profile.discovery if args.profile else args.configured_discovery)
    database = DeviceDatabase(
        str(lab_repository.root / "inventory" / "devices.json") if lab_active else args.database
    )
    groups_path = (
        str(lab_repository.root / "inventory" / "groups.json") if lab_active else args.groups
    )
    registered_devices = with_session_devices(database.path, database.load())
    registered_total = len(registered_devices)
    registered_identities = {}
    for index, device in enumerate(registered_devices):
        identity = str(index)
        if device.ip:
            registered_identities[device.ip] = identity
        if device.mac:
            registered_identities[device.mac] = identity
    scanner = (
        LabDiscoveryProvider(lab_repository)
        if lab_active
        else LanScanner(
            network=network,
            workers=effective_workers,
            timeout=effective_timeout,
            max_hosts=args.max_hosts,
            scan_order=args.scan_order,
            gateway=args.configured_gateway,
            **({"source_address": selected["id"]} if selected else {}),
        )
    )
    progress = getattr(args, "progress_instance", None) or ScanProgress(args.progress)
    try:
        scan_options = dict(
            include_unknown=args.include_unknown,
            resolve_names=args.resolve_names or profile.resolve_names,
            discovery=discovery,
            include_arp_cache=args.include_arp_cache,
            attempts=profile.attempts,
            extra_methods=profile.extra_methods,
            progress=progress,
            registered_total=registered_total,
            registered_identities=registered_identities,
        )
        if echo_options.enabled:
            scan_options["echo_options"] = echo_options
        provider = scanner if lab_active else RealDiscoveryProvider(scanner)
        discovery_result = provider.discover(**({} if lab_active else scan_options))
        records = list(discovery_result.devices)
        for issue in getattr(scanner, "echo_issues", []):
            print(f"{issue['message']} ({issue['errorId']})", file=sys.stderr)
    finally:
        progress.clear()
    seen_at = datetime.now().astimezone().isoformat(timespec="seconds")
    for record in records:
        methods = scanner.discovery_for(record).split("+")
        # CACHE es información histórica, no una confirmación de presencia.
        confirmed_methods = [method for method in methods if method not in ("-", "CACHE", "BASIC")]
        if scanner.is_confirmed(record) and confirmed_methods:
            record.discovery_methods = confirmed_methods
            record.last_discovery = "+".join(confirmed_methods)
            record.last_seen = seen_at

    devices = database.preview(records, _devices=registered_devices)
    activity = active_flags(devices, records, scanner)
    retention = apply_retention(
        database.path,
        devices,
        activity,
        mode=args.disconnected_retention,
        target=args.disconnected_retention_target,
        scope=args.disconnected_retention_scope,
        dhcp_range=args.dhcp_range,
    )
    database.save_devices(retention.persistent)
    GroupDatabase(groups_path, database).ensure_basic(retention.persistent)
    # El ajuste de grupos básicos puede reescribir la base; se vuelve a cargar
    # el resultado antes de filtrar y presentar el inventario.
    devices = with_session_devices(database.path, database.load())
    from lanctl.core.projects.save_policy import SaveTrigger, save_active_project

    save_active_project(SaveTrigger.SCAN)
    activity = active_flags(devices, records, scanner)
    selected = filter_rows(devices, activity, args)
    visible_devices = [device for device, _ in selected]
    visible_activity = [active for _, active in selected]
    columns = list(("ip", "alias", "description") if args.basic else args.display_columns)
    if args.format == "table" and not args.basic and "ms" not in columns:
        ip_index = columns.index("ip") + 1 if "ip" in columns else 0
        columns.insert(ip_index, "ms")
    if (args.show_discovery or getattr(args, "echo_only", False)) and "discovery" not in columns:
        columns.append("discovery")
    if getattr(args, "echo_only", False) and "detected-by" not in columns:
        columns.append("detected-by")
    if args.show_detection:
        for column in ("detected-by", "last-seen"):
            if column not in columns:
                columns.append(column)
    display_rows = []
    for device in visible_devices:
        row = device.to_dict()
        # El CNF «@» solo identifica el equipo local en la fila de salida; no
        # modifica el estado almacenado en la base de datos.
        if device.ip == current_host_ip:
            row["cnf"] = "@"
        row["discovery"] = scanner.discovery_for(device)
        # La latencia también es efímera: no se copia al modelo `Device` ni se
        # persiste en la base de datos.
        row["responseMs"] = scanner.response_time_for(device)
        display_rows.append(row)

    result_callback = getattr(args, "result_callback", None)
    if result_callback is not None:
        result_callback(display_rows, visible_activity)

    write_records(
        display_rows,
        output_format=args.format,
        destination=args.output,
        columns=columns,
        active_rows=visible_activity,
        section_ip_range=args.dhcp_range,
    )
    active_count = sum(visible_activity)
    icmp_count = sum("ICMP" in scanner.discovery_for(record).split("+") for record in records)
    arp_count = sum("ARP" in scanner.discovery_for(record).split("+") for record in records)
    cache_count = sum("CACHE" in scanner.discovery_for(record).split("+") for record in records)
    scan_summary_callback = getattr(args, "scan_summary_callback", None)
    if scan_summary_callback is not None:
        scan_summary_callback(
            {
                "profile": profile.name,
                "discovery": discovery,
                "shown": len(visible_devices),
                "total": len(devices),
                "active": active_count,
                "icmp": icmp_count,
                "arp": arp_count,
                "cache": cache_count,
                "echo": len(getattr(scanner, "echo_responses", {})),
                "echoIssues": getattr(scanner, "echo_issues", []),
            }
        )
    ok(
        t("LANCTL.UI.STATUS.LISTED"),
        t(
            "LANCTL.UI.MESSAGE.SHOWN_VALUE_ACTIVE_VALUE_UNDETECTED_VALUE_TOTAL_RECORDED_VALUE_PROFILE_VALUE_DISCOVERY_VALUE_OR",
            value0=f"{len(visible_devices)}",
            value1=f"{active_count}",
            value2=f"{len(visible_devices) - active_count}",
            value3=f"{len(devices)}",
            value4=f"{profile.name}",
            value5=f"{discovery}",
            value6=f"{args.scan_order}",
            value7=f"{effective_timeout:g}",
            value8=f"{icmp_count}",
            value9=f"{arp_count}",
            value10=f"{cache_count}",
        ),
    )
    if echo_options.enabled and not lab_active:
        ok("LanEcho", t("LANCTL.ECHO.SUMMARY.RESPONSES", count=len(scanner.echo_responses)))
    return 1 if getattr(scanner, "echo_issues", []) else 0
