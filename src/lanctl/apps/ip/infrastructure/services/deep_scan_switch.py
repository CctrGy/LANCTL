"""Read-only managed-switch collection with vendor-specific command profiles."""

from lanctl.core import deep_scan_errors as diagnostics

COMMANDS = {
    "lldp": "show lldp neighbors detail",
    "cdp": "show cdp neighbors detail",
    "interfaces": "show interfaces status",
    "vlans": "show vlan brief",
    "mac": "show mac address-table",
    "arp": "show ip arp",
    "routes": "show ip route",
    "lag": "show etherchannel summary",
    "stp": "show spanning-tree",
}
DRIVERS = ("cisco_ios", "cisco_nxos", "arista_eos")


def collect_switch(address, driver, credential, timeout, connector=None, *, cancelled=None):
    if cancelled and cancelled():
        raise InterruptedError("scan_cancelled")
    tables, issues = {}, []
    result = {"address": address, "driver": driver, "tables": tables, "issues": issues}
    if connector is None:
        try:
            from netmiko import ConnectHandler

            connector = ConnectHandler
        except ImportError as exc:
            issues.append(
                diagnostics.dependency(switch=address, exceptionType=type(exc).__name__).to_dict()
            )
            return result
    commands = dict(COMMANDS)
    if driver in ("cisco_nxos", "arista_eos"):
        commands["lag"] = "show port-channel summary"
    # One identity, one attempt, no fallback passwords or automatic privilege escalation.
    try:
        with connector(
            device_type=driver,
            host=address,
            username=credential["username"],
            password=credential["password"],
            ssh_strict=True,
            system_host_keys=True,
            conn_timeout=timeout,
            auth_timeout=timeout,
            banner_timeout=timeout,
        ) as session:
            for name, command in commands.items():
                if cancelled and cancelled():
                    raise InterruptedError("scan_cancelled")
                try:
                    rows = session.send_command(command, use_textfsm=True, read_timeout=timeout)
                    if isinstance(rows, list) and all(isinstance(row, dict) for row in rows):
                        tables[name] = rows
                    else:
                        issues.append(
                            {
                                **diagnostics.table(
                                    switch=address,
                                    table=name,
                                    reason="unsupported_command_or_parser",
                                ).to_dict(),
                                "table": name,
                                "reason": "unsupported_command_or_parser",
                            }
                        )
                except InterruptedError:
                    raise
                except Exception as exc:  # noqa: BLE001 - vendor adapter boundary
                    issues.append(
                        {
                            **diagnostics.table(
                                switch=address, table=name, exceptionType=type(exc).__name__
                            ).to_dict(),
                            "table": name,
                            "reason": type(exc).__name__,
                        }
                    )
    except InterruptedError:
        raise
    except Exception as exc:  # noqa: BLE001 - connection lifecycle; retain tables already collected
        issues.append(
            diagnostics.connection(switch=address, exceptionType=type(exc).__name__).to_dict()
        )
    return result
