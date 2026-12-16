"""Connected-route observations only; never authorize or expand probe scope."""

import ipaddress
import re

PROFILES = frozenset({"cisco_ios", "cisco_nxos", "arista_eos"})
VRF_NAME = re.compile(r"[A-Za-z0-9_.:-]{1,64}")
INTERFACE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}")
PREFIX = re.compile(r"(?:0|[1-9][0-9]?)")


def _source(value):
    if not isinstance(value, str):
        return None
    try:
        return str(ipaddress.IPv4Address(value))
    except ValueError:
        return None


def _vrf(value):
    if value is None or value == "":
        return None, None
    if not isinstance(value, str) or not VRF_NAME.fullmatch(value):
        return None, "invalid_vrf"
    return value, None


def _interfaces(driver, row, vrf):
    next_vrf = row.get("nexthop_vrf")
    if next_vrf not in (None, "") and next_vrf != vrf:
        return None, "cross_vrf_next_hop"
    protocol = row.get("protocol")
    if driver in {"cisco_ios", "cisco_nxos"}:
        expected = "C" if driver == "cisco_ios" else "direct"
        if protocol != expected:
            return None, "not_connected"
        if row.get("type", "") != "":
            return None, "invalid_connected_shape"
        next_ip = row.get("nexthop_ip", "")
        if driver == "cisco_ios" and next_ip != "":
            return None, "invalid_connected_shape"
        if driver == "cisco_nxos" and next_ip != "" and _source(next_ip) is None:
            return None, "invalid_connected_shape"
        values = [row.get("nexthop_if")]
    else:
        if protocol != "C":
            return None, "not_connected"
        hops, values = row.get("next_hop"), row.get("interface")
        if (
            row.get("direct") != "directly"
            or not isinstance(hops, list)
            or not hops
            or any(hop != "connected" for hop in hops)
            or not isinstance(values, list)
            or len(values) != len(hops)
        ):
            return None, "invalid_connected_shape"
    if not values or any(
        not isinstance(value, str) or not INTERFACE_NAME.fullmatch(value) for value in values
    ):
        return None, "invalid_interface"
    return list(dict.fromkeys(values)), None


def _network(row):
    network, prefix = row.get("network"), row.get("prefix_length")
    if not isinstance(network, str) or not isinstance(prefix, str) or not PREFIX.fullmatch(prefix):
        return None, "invalid_prefix"
    try:
        value = ipaddress.IPv4Network(f"{network}/{prefix}", strict=True)
    except ValueError:
        return None, "invalid_prefix"
    if value.prefixlen == 0:
        return None, "default_route"
    return str(value), None


def connected_route_observations(snapshots):
    """Normalize finite vendor shapes; unknown VRF stays unknown, not default."""
    result = {"expands_scope": False, "observations": [], "excluded": []}
    seen = {}
    snapshot_index = None

    def exclude(source, driver, index, reason):
        result["excluded"].append(
            {
                "source": source,
                "driver": driver,
                "snapshot_index": snapshot_index,
                "row_index": index,
                "reason": reason,
            }
        )

    if not isinstance(snapshots, list):
        exclude(None, None, None, "invalid_snapshot")
        return result
    for snapshot_index, snapshot in enumerate(snapshots):
        if not isinstance(snapshot, dict):
            exclude(None, None, None, "invalid_snapshot")
            continue
        source = _source(snapshot.get("address"))
        raw_driver = snapshot.get("driver")
        driver = raw_driver if isinstance(raw_driver, str) and raw_driver in PROFILES else None
        if source is None or driver is None:
            exclude(
                source, driver, None, "invalid_source" if source is None else "unsupported_driver"
            )
            continue
        tables = snapshot.get("tables")
        if not isinstance(tables, dict) or "routes" not in tables:
            exclude(source, driver, None, "routes_unavailable")
            continue
        rows = tables["routes"]
        if not isinstance(rows, list):
            exclude(source, driver, None, "invalid_routes_table")
            continue
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                exclude(source, driver, index, "invalid_row")
                continue
            vrf, reason = _vrf(row.get("vrf"))
            interfaces = network = None
            if reason is None:
                interfaces, reason = _interfaces(driver, row, vrf)
            if reason is None:
                network, reason = _network(row)
            if reason is not None:
                exclude(source, driver, index, reason)
                continue
            key = (source, driver, network, vrf, tuple(interfaces))
            if key in seen:
                seen[key]["evidence_rows"].append(index)
                seen[key]["evidence"].append({"snapshot_index": snapshot_index, "row_index": index})
                continue
            observation = {
                "source": source,
                "driver": driver,
                "network": network,
                "vrf": vrf,
                "interfaces": interfaces,
                "route_protocol": row["protocol"],
                "evidence_rows": [index],
                "evidence": [{"snapshot_index": snapshot_index, "row_index": index}],
            }
            seen[key] = observation
            result["observations"].append(observation)
    return result
