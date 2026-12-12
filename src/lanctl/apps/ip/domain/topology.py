"""Pure evidence-based topology inference; no network or persistence access."""

import re


def normalize_mac(value):
    value = re.sub(r"[.:-]", "", str(value)).lower()
    return (
        ":".join(value[i : i + 2] for i in range(0, 12, 2))
        if re.fullmatch(r"[0-9a-f]{12}", value)
        else ""
    )


def infer_topology(snapshots):
    """Keep forwarding observations separate from advertised physical adjacency."""
    links, forwarding, unresolved = [], [], []
    seen = set()
    for snapshot in snapshots:
        source = snapshot["address"]
        tables = snapshot["tables"]
        for protocol in ("lldp", "cdp"):
            for row in tables.get(protocol, []):
                local = row.get("local_interface") or row.get("local_port")
                remote = (
                    row.get("management_ip")
                    or row.get("neighbor")
                    or row.get("neighbor_name")
                    or row.get("destination_host")
                )
                port = (
                    row.get("neighbor_interface")
                    or row.get("neighbor_port_id")
                    or row.get("remote_port")
                    or row.get("port_id")
                )
                if not all(isinstance(v, str) and v for v in (local, remote, port)):
                    unresolved.append(
                        {
                            "switch": source,
                            "protocol": protocol,
                            "reason": "neighbor_identity_or_port_missing",
                        }
                    )
                    continue
                key = (source, local, remote, port)
                if key not in seen:
                    links.append(
                        {
                            "source": source,
                            "source_port": local,
                            "target": remote,
                            "target_port": port,
                            "confidence": "advertised",
                            "evidence": [protocol],
                            "cable_verified": False,
                        }
                    )
                    seen.add(key)
                else:
                    next(
                        link
                        for link in links
                        if (
                            link["source"],
                            link["source_port"],
                            link["target"],
                            link["target_port"],
                        )
                        == key
                    )["evidence"].append(protocol)
        arp = {}
        for row in tables.get("arp", []):
            mac = normalize_mac(row.get("mac_address", ""))
            if mac:
                arp.setdefault(mac, set()).add(str(row.get("ip_address", "")))
        for row in tables.get("mac", []):
            mac = normalize_mac(row.get("destination_address") or row.get("mac_address", ""))
            ports = (
                row.get("destination_port") or row.get("interfaces") or row.get("interface") or []
            )
            if isinstance(ports, str):
                ports = [ports]
            if mac:
                forwarding.append(
                    {
                        "switch": source,
                        "mac": mac,
                        "ports": ports,
                        "vlan": row.get("vlan_id") or row.get("vlan"),
                        "ip_candidates": sorted(arp.get(mac, set()) - {""}),
                        "confidence": "reachable_via_port",
                        "direct_attachment": False,
                    }
                )
    return {"links": links, "forwarding": forwarding, "unresolved": unresolved}
