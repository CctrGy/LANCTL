"""Value conversion and alignment for table cells."""

from __future__ import annotations

from collections.abc import Mapping


def display_value(row: Mapping[str, object], key: str) -> str:
    value = row.get(key, "")
    if key == "responseMs":
        return "-" if value in (None, "") else f"{float(value):.1f}"
    if key in ("GROUP", "protocols", "discoveryMethods") and isinstance(value, list):
        items = (str(item).upper() for item in value) if key == "GROUP" else map(str, value)
        return ",".join(items) or "-"
    if key == "cnf":
        if isinstance(value, bool):
            return "O" if value else "X"
        return str(value or "X").upper()
    return str(value)


def padded_value(row, field, widths, *, get_fit, get_display):
    value = get_fit()(get_display()(row, field), widths[field])
    if field == "cnf":
        return value.center(widths[field])
    if field == "responseMs":
        # Todos los valores tienen un decimal; el punto queda alineado.
        return value.rjust(widths[field])
    return value.ljust(widths[field])
