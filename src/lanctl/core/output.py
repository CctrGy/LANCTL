from __future__ import annotations

import csv
import io
import ipaddress
import os
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path

from colorama import Fore, Style, just_fix_windows_console

from lanctl.apps.ip.domain.models import Device
from lanctl.core.exports.csv_format import render_csv
from lanctl.core.exports.document_formats import _export_value as _export_value
from lanctl.core.exports.document_formats import _render_html as _render_html
from lanctl.core.exports.document_formats import _render_json as _render_json
from lanctl.core.exports.document_formats import _render_xml as _render_xml
from lanctl.core.exports.document_formats import _render_yaml as _render_yaml
from lanctl.core.exports.document_formats import _yaml_scalar as _yaml_scalar
from lanctl.core.exports.table_cells import display_value, padded_value
from lanctl.core.exports.table_ranges import range_boundaries
from lanctl.core.layout import fit_text, shrink_widths, terminal_columns, wrapped_lines

FIELDS = (
    "IP",
    "cnf",
    "ALIAS",
    "MAC",
    "NAME",
    "GROUP",
    "description",
    "manufacturer",
    "defaultName",
    "discovery",
    "discoveryMethods",
    "lastDiscovery",
    "lastSeen",
    "responseMs",
    "openPorts",
    "idf",
)
TABLE_COLUMNS = (
    ("IP", "IP"),
    ("cnf", "cnf"),
    ("alias", "ALIAS"),
    ("mac", "MAC"),
    ("name", "NAME"),
    ("group", "GROUP"),
    ("description", "description"),
)
TABLE_MIN_WIDTHS = {
    "IP": 13,
    "cnf": 3,
    "ALIAS": 13,
    "MAC": 19,
    "NAME": 17,
    "GROUP": 12,
    "description": 42,
}
TABLE_HARD_MIN_WIDTHS = {
    "IP": 13,
    "cnf": 3,
    "ALIAS": 5,
    "MAC": 17,
    "NAME": 5,
    "GROUP": 5,
    "description": 8,
    "manufacturer": 8,
    "deviceId": 8,
    "idf": 7,
    "protocols": 7,
    "discovery": 8,
    "discoveryMethods": 8,
    "lastDiscovery": 8,
    "lastSeen": 12,
    "responseMs": 7,
    "openPorts": 11,
}
SHRINK_PRIORITY = (
    "description",
    "manufacturer",
    "NAME",
    "ALIAS",
    "GROUP",
    "lastSeen",
    "lastDiscovery",
    "discoveryMethods",
    "discovery",
    "protocols",
    "deviceId",
    "idf",
    "IP",
    "MAC",
    "responseMs",
    "openPorts",
)
MANUFACTURER_COLUMN = ("manufacturer", "manufacturer")
EXTRA_COLUMNS = (
    ("idf", "idf"),
    ("device-id", "deviceId"),
    ("protocols", "protocols"),
    ("discovery", "discovery"),
    ("detected-by", "discoveryMethods"),
    ("last-discovery", "lastDiscovery"),
    ("last-seen", "lastSeen"),
    ("ms", "responseMs"),
    ("ports", "openPorts"),
)
AVAILABLE_COLUMNS = {
    label.casefold(): key for label, key in (*TABLE_COLUMNS, MANUFACTURER_COLUMN, *EXTRA_COLUMNS)
}
FIELD_COLORS = {
    "IP": Fore.LIGHTBLUE_EX,
    "cnf": Fore.BLUE,
    "ALIAS": Fore.LIGHTYELLOW_EX,
    "MAC": Fore.LIGHTMAGENTA_EX,
    "NAME": Fore.LIGHTGREEN_EX,
    "GROUP": Fore.LIGHTYELLOW_EX,
    "description": Fore.LIGHTWHITE_EX,
    "manufacturer": Fore.LIGHTWHITE_EX,
    "deviceId": Fore.LIGHTWHITE_EX,
    "idf": Fore.LIGHTWHITE_EX,
    "protocols": Fore.LIGHTCYAN_EX,
    "users": Fore.LIGHTCYAN_EX,
    "discovery": Fore.LIGHTCYAN_EX,
    "discoveryMethods": Fore.LIGHTCYAN_EX,
    "lastDiscovery": Fore.LIGHTCYAN_EX,
    "lastSeen": Fore.LIGHTBLACK_EX,
    "responseMs": Fore.LIGHTCYAN_EX,
    "openPorts": Fore.LIGHTGREEN_EX,
}
DARK_FIELD_COLORS = {
    "IP": Fore.BLUE,
    "cnf": Fore.BLUE,
    "ALIAS": Fore.YELLOW,
    "MAC": Fore.MAGENTA,
    "NAME": Fore.GREEN,
    "GROUP": Fore.YELLOW,
    "description": Fore.LIGHTBLACK_EX,
    "manufacturer": Fore.LIGHTBLACK_EX,
    "deviceId": Fore.LIGHTBLACK_EX,
    "idf": Fore.LIGHTBLACK_EX,
    "protocols": Fore.CYAN,
    "users": Fore.CYAN,
    "discovery": Fore.CYAN,
    "discoveryMethods": Fore.CYAN,
    "lastDiscovery": Fore.CYAN,
    "lastSeen": Fore.LIGHTBLACK_EX,
    "responseMs": Fore.CYAN,
    "openPorts": Fore.GREEN,
}
# Constante conservada para extensiones externas que aún puedan importarla; las
# filas inactivas ya no utilizan el efecto de tachado.
STRIKETHROUGH = "\x1b[9m"
CNF_COLORS = {
    "O": Fore.LIGHTGREEN_EX,
    "X": Fore.LIGHTRED_EX,
    "-": Fore.LIGHTYELLOW_EX,
    "S": Fore.LIGHTCYAN_EX,
    "F": Fore.LIGHTMAGENTA_EX,
    "@": Fore.LIGHTMAGENTA_EX,
}
DARK_CNF_COLORS = {
    "O": Fore.GREEN,
    "X": Fore.RED,
    "-": Fore.YELLOW,
    "S": Fore.CYAN,
    "F": Fore.MAGENTA,
    "@": Fore.MAGENTA,
}

just_fix_windows_console()


def _render_csv(rows, fields):
    return render_csv(
        rows, fields, get_io=lambda: io, get_csv=lambda: csv, get_fields=lambda: FIELDS
    )


def _display_value(row: Mapping[str, object], key: str) -> str:
    return display_value(row, key)


def _table_columns(selected_columns, include_manufacturer):
    if selected_columns is not None:
        return tuple((column, AVAILABLE_COLUMNS[column]) for column in selected_columns)
    return (*TABLE_COLUMNS, MANUFACTURER_COLUMN) if include_manufacturer else TABLE_COLUMNS


def _table_widths(rows, fields, labels, max_width):
    widths = {
        field: max(
            TABLE_MIN_WIDTHS.get(field, 0),
            len(labels[field]),
            *(len(_display_value(row, field)) for row in rows),
        )
        for field in fields
    }
    return shrink_widths(widths, TABLE_HARD_MIN_WIDTHS, fields, max_width, SHRINK_PRIORITY)


def _range_boundaries(rows, section_ip_range):
    return range_boundaries(rows, section_ip_range, get_ipaddress=lambda: ipaddress)


def _padded_value(row, field, widths):
    return padded_value(
        row, field, widths, get_fit=lambda: fit_text, get_display=lambda: _display_value
    )


def _row_color(field, row, index, inactive, color_rows):
    color_code = DARK_FIELD_COLORS[field] if inactive else FIELD_COLORS[field]
    named_colors = {"blue": Fore.BLUE, "white": Fore.WHITE, "red": Fore.RED}
    if not inactive and index < len(color_rows) and field in color_rows[index]:
        return named_colors[color_rows[index][field]]
    if field == "cnf":
        state = _display_value(row, field)
        return (DARK_CNF_COLORS if inactive else CNF_COLORS).get(
            state, Fore.RED if inactive else Fore.LIGHTRED_EX
        )
    return color_code


def _render_stacked(rows, fields, labels, activity, color, max_width):
    label_width = min(max(len(labels[field]) for field in fields), max(3, (max_width or 40) // 3))
    value_width = max(1, (max_width or 40) - label_width - 3)
    separator = "-" * (max_width or 40)
    output = []
    for index, row in enumerate(rows):
        if index:
            output.append(separator)
        inactive = index < len(activity) and not activity[index]
        style = Style.DIM if inactive else Style.BRIGHT
        for field in fields:
            parts = wrapped_lines(_display_value(row, field), value_width)
            label = fit_text(labels[field], label_width).ljust(label_width)
            color_code = DARK_FIELD_COLORS[field] if inactive else FIELD_COLORS[field]
            if field == "cnf":
                color_code = (DARK_CNF_COLORS if inactive else CNF_COLORS).get(
                    _display_value(row, field), color_code
                )
            for part_index, part in enumerate(parts):
                prefix = f"{label} : " if part_index == 0 else " " * (label_width + 3)
                output.append(
                    f"{Style.BRIGHT}{Fore.CYAN}{prefix}{Style.RESET_ALL}"
                    f"{style}{color_code}{part}{Style.RESET_ALL}"
                    if color
                    else prefix + part
                )
    return "\n".join(output) + ("\n" if output else "")


def _render_color_table(
    rows, fields, labels, widths, activity, color_rows, first_range_index, last_range_index
):
    header = "  ".join(
        f"{Style.BRIGHT}{Fore.CYAN}"
        f"{fit_text(labels[field], widths[field]).ljust(widths[field])}"
        f"{Style.RESET_ALL}"
        for field in fields
    )
    separator = Style.DIM + "  ".join("-" * widths[field] for field in fields) + Style.RESET_ALL
    body = []
    for index, row in enumerate(rows):
        if index == first_range_index:
            body.append(separator)
        inactive = index < len(activity) and not activity[index]
        style = Style.DIM if inactive else Style.BRIGHT
        cells = [
            f"{style}{_row_color(field, row, index, inactive, color_rows)}"
            f"{_padded_value(row, field, widths)}{Style.RESET_ALL}"
            for field in fields
        ]
        body.append("  ".join(cells))
        if index == last_range_index:
            body.append(separator)
    return header, separator, body


def _render_plain_table(rows, fields, labels, widths, first_range_index, last_range_index):
    header = "  ".join(
        fit_text(labels[field], widths[field]).ljust(widths[field]) for field in fields
    )
    separator = "  ".join("-" * widths[field] for field in fields)
    body = []
    for index, row in enumerate(rows):
        if index == first_range_index:
            body.append(separator)
        body.append("  ".join(_padded_value(row, field, widths) for field in fields))
        if index == last_range_index:
            body.append(separator)
    return header, separator, body


def render_records(
    records: Iterable[Mapping[str, str]],
    output_format: str,
    color: bool = False,
    cell_colors: Iterable[Mapping[str, str]] | None = None,
    include_manufacturer: bool = False,
    columns: Iterable[str] | None = None,
    active_rows: Iterable[bool] | None = None,
    section_ip_range: str | None = None,
    max_width: int | None = None,
) -> str:
    rows = [record.to_dict() if isinstance(record, Device) else dict(record) for record in records]
    color_rows = list(cell_colors) if cell_colors is not None else []
    activity = list(active_rows) if active_rows is not None else []
    selected_columns = normalize_columns(columns) if columns is not None else None
    selected_fields = (
        [AVAILABLE_COLUMNS[column] for column in selected_columns]
        if selected_columns is not None
        else None
    )

    if output_format == "json":
        return _render_json(rows, selected_fields)

    if output_format == "csv":
        return _render_csv(rows, selected_fields)

    if output_format in ("yaml", "yml"):
        return _render_yaml(rows, selected_fields)

    if output_format in ("html", "xml"):
        export_fields = selected_fields or list(FIELDS)
        return (
            _render_html(rows, export_fields)
            if output_format == "html"
            else _render_xml(rows, export_fields)
        )

    visible_columns = _table_columns(selected_columns, include_manufacturer)
    fields = [key for _, key in visible_columns]
    labels = {key: label for label, key in visible_columns}
    widths, stacked = _table_widths(rows, fields, labels, max_width)
    first_range_index, last_range_index = _range_boundaries(rows, section_ip_range)

    if stacked:
        return _render_stacked(rows, fields, labels, activity, color, max_width)

    if color:
        header, separator, body = _render_color_table(
            rows,
            fields,
            labels,
            widths,
            activity,
            color_rows,
            first_range_index,
            last_range_index,
        )
    else:
        header, separator, body = _render_plain_table(
            rows, fields, labels, widths, first_range_index, last_range_index
        )
    return "\n".join((header, separator, *body)) + "\n"


def write_records(
    records: Iterable[Mapping[str, str]],
    output_format: str,
    destination: str | None = None,
    include_manufacturer: bool = False,
    columns: Iterable[str] | None = None,
    active_rows: Iterable[bool] | None = None,
    section_ip_range: str | None = None,
) -> None:
    use_color = (
        output_format == "table"
        and destination is None
        and sys.stdout.isatty()
        and "NO_COLOR" not in os.environ
    )
    content = render_records(
        records,
        output_format,
        color=use_color,
        include_manufacturer=include_manufacturer,
        columns=columns,
        active_rows=active_rows,
        section_ip_range=section_ip_range,
        max_width=terminal_columns(sys.stdout)
        if output_format == "table" and destination is None
        else None,
    )
    if destination:
        from lanctl.core.file_transaction import atomic_write_text, locked_file

        target = Path(destination).expanduser()
        with locked_file(target):
            atomic_write_text(target, content)
    else:
        print(content, end="", flush=True)


def normalize_columns(columns: Iterable[str]) -> list[str]:
    normalized: list[str] = []
    for raw in columns:
        for value in str(raw).split(","):
            name = value.strip().casefold()
            if not name:
                continue
            if name not in AVAILABLE_COLUMNS:
                allowed = ", ".join(AVAILABLE_COLUMNS)
                raise ValueError(f"columna no válida: {value}. Disponibles: {allowed}")
            if name not in normalized:
                normalized.append(name)
    if not normalized:
        raise ValueError("debe configurarse al menos una columna")
    return normalized
