"""Pure LANIP inventory retention policy; session state stays in core."""

from __future__ import annotations

import ipaddress

from lanctl.apps.ip.domain.models import Device
from lanctl.apps.ip.domain.models.device import reserved_device_role


def _matches(device: Device, target: str, scope: str, dhcp_range: str | None) -> bool:
    if reserved_device_role(device.alias, device.default_alias):
        return False
    if target == "unconfirmed" and device.cnf != "X":
        return False
    return scope != "dhcp" or _ip_in_range(device.ip, dhcp_range)


def _ip_in_range(value: str, configured_range: str | None) -> bool:
    if not configured_range:
        return False
    try:
        raw_start, raw_end = configured_range.split("-", 1)
        address = ipaddress.IPv4Address(value)
        start = ipaddress.IPv4Address(raw_start.strip())
        end = ipaddress.IPv4Address(raw_end.strip())
    except (ValueError, ipaddress.AddressValueError):
        return False
    return start <= address <= end


def _identity(device: Device) -> str:
    return (
        str(getattr(device, "device_id", ""))
        or str(getattr(device, "mac", "")).upper()
        or str(getattr(device, "ip", ""))
    )


def _copy_device(device: Device) -> Device:
    copier = getattr(device, "copy", None)
    return copier() if callable(copier) else device


def _sorted(devices: list[Device]) -> list[Device]:
    def key(device: Device) -> tuple[int, int, str]:
        try:
            return 0, int(ipaddress.IPv4Address(device.ip)), ""
        except ipaddress.AddressValueError:
            return 1, 0, _identity(device)

    return sorted(devices, key=key)


# Keep historical callable metadata and pickle paths without importing legacy.
for _function in (_matches, _ip_in_range, _identity, _copy_device, _sorted):
    _function.__module__ = "lanctl.core.device_retention"
del _function
