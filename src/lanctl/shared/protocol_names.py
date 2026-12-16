"""Shared lexical contract for protocol names; historical model alias retained."""

from __future__ import annotations

import re


def normalize_protocol(value: str) -> str:
    normalized = value.strip().casefold().replace("_", "-")
    if not re.fullmatch(r"[a-z][a-z0-9+.-]{0,31}", normalized):
        raise ValueError(f"protocolo no válido: {value}")
    return normalized


normalize_protocol.__module__ = "lanctl.apps.ip.domain.models.device"
