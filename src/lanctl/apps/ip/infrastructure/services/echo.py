"""Bounded LanEcho v1 client. No dependency on the separate agent repository."""

from __future__ import annotations

import ipaddress
import json
import math
import socket
import time
import uuid
from dataclasses import dataclass
from itertools import islice

from lanctl.shared.i18n import t


@dataclass(frozen=True)
class EchoOptions:
    enabled: bool = True
    broadcast: bool = False
    port: int = 47831
    timeout: float = 0.5
    attempts: int = 2

    def __post_init__(self):
        if (
            type(self.enabled) is not bool
            or type(self.broadcast) is not bool
            or type(self.port) is not int
            or not 1 <= self.port <= 65535
            or type(self.timeout) not in (int, float)
            or not math.isfinite(self.timeout)
            or not 0.1 <= self.timeout <= 10
            or type(self.attempts) is not int
            or not 1 <= self.attempts <= 5
        ):
            raise ValueError(t("LANCTL.ECHO.ERROR.LIMITS"))

    @classmethod
    def configured(cls, config, args=None):
        values = {}
        for field, key in (
            ("enabled", "echoScan"),
            ("broadcast", "echoBroadcast"),
            ("port", "echoPort"),
            ("timeout", "echoTimeout"),
            ("attempts", "echoAttempts"),
        ):
            override = getattr(args, f"echo_{field}", None)
            values[field] = config.get(key, getattr(cls(), field)) if override is None else override
        return cls(**values)


def _reply(data, request_id, target):
    try:
        value = json.loads(data)
    except (ValueError, UnicodeError, RecursionError):
        return None
    if not isinstance(value, dict):
        return None
    if (
        value.get("protocol") != "lanecho/1"
        or value.get("type") != "response"
        or value.get("request_id") != request_id
    ):
        return None
    limits = {"name": 128, "alias": 128, "version": 64, "os": 64}
    # Optional additive field: original 0.1.0 agents remain compatible.
    if "description" in value:
        limits["description"] = 512
    if any(
        not isinstance(value.get(key), str)
        or len(value[key]) > limit
        or any(not ch.isprintable() for ch in value[key])
        for key, limit in limits.items()
    ):
        return None
    if not value["name"] or (
        target != "*"
        and target.casefold() not in {value["name"].casefold(), value["alias"].casefold()}
    ):
        return None
    return {key: value[key] for key in limits}


def discover_echo(
    network, addresses, options, *, source_address=None, target="*", progress=None, max_hosts=4096
):
    """Query an authorized scope, in windows of 64 hosts; source IP is authoritative.

    Broadcast requires the exact local interface network and never falls back to
    limited broadcast or a different interface. Network errors propagate to the caller.
    """
    network = ipaddress.IPv4Network(network)
    if not isinstance(options, EchoOptions):
        raise ValueError(t("LANCTL.ECHO.ERROR.LIMITS"))
    if not isinstance(target, str) or not 1 <= len(target) <= 128 or not target.isprintable():
        raise ValueError(t("LANCTL.ECHO.ERROR.TARGET"))
    if type(max_hosts) is not int or max_hosts < 1:
        raise ValueError(t("LANCTL.ECHO.ERROR.LIMITS"))
    # Validate/deduplicate all destinations before opening a socket.
    addresses = list(
        dict.fromkeys(str(ipaddress.IPv4Address(ip)) for ip in islice(addresses, max_hosts + 1))
    )
    if len(addresses) > max_hosts or any(
        ipaddress.IPv4Address(ip) not in network for ip in addresses
    ):
        raise ValueError(t("LANCTL.ECHO.ERROR.SCOPE"))
    if not options.enabled:
        return {}
    if options.broadcast:
        count = network.num_addresses - 2 if network.prefixlen < 31 else network.num_addresses
        if count > max_hosts:
            raise ValueError(t("LANCTL.ECHO.ERROR.SCOPE"))
        from lanctl.core.network_interfaces import ipv4_interfaces

        interfaces = [
            row
            for row in ipv4_interfaces()
            if ipaddress.IPv4Network(row["network"]) == network
            and (source_address is None or row["address"] == source_address)
        ]
        if len(interfaces) != 1 or network.prefixlen >= 31:
            raise ValueError(t("LANCTL.ECHO.ERROR.BROADCAST"))
        source_address = interfaces[0]["address"]
    if source_address is not None:
        source_address = str(ipaddress.IPv4Address(source_address))
    request_id = uuid.uuid4().hex
    packet = json.dumps(
        {"protocol": "lanecho/1", "type": "discover", "request_id": request_id, "target": target},
        ensure_ascii=False,
    ).encode("utf-8")
    results = {}
    destinations = [str(network.broadcast_address)] if options.broadcast else addresses
    if not destinations:
        return results
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        # Discovery replies use an ephemeral port, closed with this operation.
        sock.bind((source_address or "0.0.0.0", 0))  # nosec B104
        if options.broadcast:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for offset in range(0, len(destinations), 64):
            batch = destinations[offset : offset + 64]
            for _ in range(options.attempts):
                if progress and getattr(progress, "cancelled", lambda: False)():
                    raise InterruptedError(t("LANCTL.CORE.APP.CANCELLED"))
                pending = set(batch) - results.keys() if not options.broadcast else set(batch)
                if not pending:
                    break
                for address in pending:
                    sock.sendto(packet, (address, options.port))
                deadline = time.monotonic() + options.timeout
                while time.monotonic() < deadline:
                    if progress and getattr(progress, "cancelled", lambda: False)():
                        raise InterruptedError(t("LANCTL.CORE.APP.CANCELLED"))
                    sock.settimeout(min(0.1, max(0.001, deadline - time.monotonic())))
                    try:
                        data, peer = sock.recvfrom(4097)
                    except (TimeoutError, ConnectionResetError):
                        continue
                    address = ipaddress.IPv4Address(peer[0])
                    if (
                        len(data) > 4096
                        or peer[1] != options.port
                        or address not in network
                        or (not options.broadcast and peer[0] not in pending)
                        or (
                            network.prefixlen < 31
                            and address in (network.network_address, network.broadcast_address)
                        )
                    ):
                        continue
                    reply = _reply(data, request_id, target)
                    if reply is not None and (peer[0] in results or len(results) < max_hosts):
                        results[peer[0]] = reply
                        if not options.broadcast and pending <= results.keys():
                            break
    return results
