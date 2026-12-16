"""Pure opt-in scope planning; no scanner, credentials or routing changes."""

import ipaddress

from lanctl.apps.ip.domain.routed_networks import INTERFACE_NAME, PROFILES, VRF_NAME

SPECIAL = tuple(
    ipaddress.IPv4Network(value)
    for value in (
        "0.0.0.0/8",
        "127.0.0.0/8",
        "169.254.0.0/16",
        "224.0.0.0/4",
        "240.0.0.0/4",
    )
)
EVIDENCE_REASONS = frozenset(
    {
        "invalid_snapshot",
        "invalid_source",
        "unsupported_driver",
        "routes_unavailable",
        "invalid_routes_table",
        "invalid_row",
        "invalid_vrf",
        "invalid_connected_shape",
        "cross_vrf_next_hop",
        "not_connected",
        "invalid_interface",
        "invalid_prefix",
        "default_route",
    }
)
ERROR_REASONS = frozenset(
    {
        "invalid_discovery_allowlist",
        "invalid_discovery_evidence",
        "invalid_discovery_base",
        "invalid_discovery_host_limit",
        "discovered_host_limit",
    }
)


def parse_allowlist(values):
    if not isinstance(values, list) or not values:
        raise ValueError("invalid_discovery_allowlist")
    networks = []
    for value in values:
        if not isinstance(value, str):
            raise ValueError("invalid_discovery_allowlist")
        try:
            network = ipaddress.IPv4Network(value, strict=True)
        except ValueError:
            raise ValueError("invalid_discovery_allowlist") from None
        if network.prefixlen == 0 or str(network) != value:
            raise ValueError("invalid_discovery_allowlist")
        networks.append(network)
    networks = list(ipaddress.collapse_addresses(networks))
    if any(n.prefixlen == 0 for n in networks):
        raise ValueError("invalid_discovery_allowlist")
    return networks


def host_count(networks):
    return sum(
        max(1, net.num_addresses - 2) if net.prefixlen < 31 else net.num_addresses
        for net in networks
    )


def _index(value):
    return type(value) is int and value >= 0


def _entry(row):
    if not isinstance(row, dict) or not isinstance(row.get("network"), str):
        raise ValueError("invalid_discovery_evidence")
    try:
        network = ipaddress.IPv4Network(row["network"], strict=True)
        source = (
            str(ipaddress.IPv4Address(row["source"]))
            if isinstance(row.get("source"), str)
            else None
        )
    except (ValueError, KeyError):
        raise ValueError("invalid_discovery_evidence") from None
    driver, vrf, interfaces = row.get("driver"), row.get("vrf"), row.get("interfaces")
    pairs, indices = row.get("evidence"), row.get("evidence_rows")
    if (
        network.prefixlen == 0
        or str(network) != row["network"]
        or source is None
        or source != row.get("source")
        or not isinstance(driver, str)
        or driver not in PROFILES
        or (vrf is not None and (not isinstance(vrf, str) or not VRF_NAME.fullmatch(vrf)))
        or not isinstance(interfaces, list)
        or not interfaces
        or any(
            not isinstance(value, str) or not INTERFACE_NAME.fullmatch(value)
            for value in interfaces
        )
        or not isinstance(indices, list)
        or not indices
        or not all(_index(i) for i in indices)
        or not isinstance(pairs, list)
        or len(pairs) != len(indices)
        or any(
            not isinstance(pair, dict)
            or not _index(pair.get("snapshot_index"))
            or not _index(pair.get("row_index"))
            or pair.get("row_index") != index
            for pair, index in zip(pairs, indices)
        )
        or row.get("route_protocol") != ("direct" if driver == "cisco_nxos" else "C")
    ):
        raise ValueError("invalid_discovery_evidence")
    return network, {
        "source": source,
        "driver": driver,
        "network": str(network),
        "vrf": vrf,
        "interfaces": list(interfaces),
        "evidence_rows": list(indices),
        "evidence": [
            {"snapshot_index": p["snapshot_index"], "row_index": p["row_index"]} for p in pairs
        ],
    }


def plan_scope(base_networks, evidence, allowlist, max_hosts):
    if (
        not isinstance(base_networks, list)
        or not base_networks
        or any(not isinstance(n, ipaddress.IPv4Network) for n in base_networks)
    ):
        raise ValueError("invalid_discovery_base")
    if type(max_hosts) is not int or max_hosts < 1:
        raise ValueError("invalid_discovery_host_limit")
    if (
        not isinstance(allowlist, list)
        or not allowlist
        or any(not isinstance(n, ipaddress.IPv4Network) or n.prefixlen == 0 for n in allowlist)
    ):
        raise ValueError("invalid_discovery_allowlist")
    if (
        not isinstance(evidence, dict)
        or evidence.get("expands_scope") is not False
        or not isinstance(evidence.get("observations"), list)
        or not isinstance(evidence.get("excluded"), list)
    ):
        raise ValueError("invalid_discovery_evidence")
    allowed = list(ipaddress.collapse_addresses(allowlist))
    if any(n.prefixlen == 0 for n in allowed):
        raise ValueError("invalid_discovery_allowlist")
    base = list(ipaddress.collapse_addresses(base_networks))
    targets, accepted, excluded = list(base), [], []
    partial = False
    for item in evidence["excluded"]:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("reason"), str)
            or item["reason"] not in EVIDENCE_REASONS
        ):
            raise ValueError("invalid_discovery_evidence")
        source, driver = item.get("source"), item.get("driver")
        try:
            valid_source = source is None or (
                isinstance(source, str) and str(ipaddress.IPv4Address(source)) == source
            )
        except ValueError:
            valid_source = False
        if (
            not valid_source
            or (driver is not None and (not isinstance(driver, str) or driver not in PROFILES))
            or any(
                item.get(k) is not None and not _index(item[k])
                for k in ("snapshot_index", "row_index")
            )
        ):
            raise ValueError("invalid_discovery_evidence")
        excluded.append(
            {
                "stage": "evidence",
                **{
                    k: item.get(k)
                    for k in ("source", "driver", "snapshot_index", "row_index", "reason")
                },
            }
        )
        partial = partial or item["reason"] not in {"not_connected", "default_route"}
    for row in evidence["observations"]:
        network, entry = _entry(row)
        if not any(network.subnet_of(candidate) for candidate in allowed):
            reason = "outside_allowlist"
        elif any(network.overlaps(special) for special in SPECIAL):
            reason = "special_range"
        elif entry["vrf"] != "default":
            reason = "unsupported_vrf"
            partial = True
        else:
            targets.append(network)
            accepted.append(entry)
            continue
        excluded.append({"stage": "policy", **entry, "reason": reason})
    targets = list(ipaddress.collapse_addresses(targets))
    count = host_count(targets)
    if count > max_hosts:
        raise ValueError("discovered_host_limit")
    return targets, {
        "enabled": True,
        "eligible_vrf": "default",
        "client_routing_context": "host_default",
        "allowlist": [str(n) for n in allowed],
        "accepted": accepted,
        "excluded": excluded,
        "scope": [str(n) for n in targets],
        "host_count": count,
        "expanded": targets != base,
        "status": "partial" if partial else "completed",
    }
