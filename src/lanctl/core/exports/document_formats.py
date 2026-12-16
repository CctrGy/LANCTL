"""Pure document serialization; dispatch, schema and file IO remain in output."""

from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from collections.abc import Mapping


def _export_value(row: Mapping[str, object], key: str) -> str:
    value = row.get(key, "")
    if isinstance(value, list):
        return ",".join(str(item) for item in value)
    return str(value)


def _render_json(rows, fields):
    output_rows = (
        [{field: row.get(field, "") for field in fields} for row in rows]
        if fields is not None
        else rows
    )
    return json.dumps(output_rows, indent=2, ensure_ascii=False) + "\n"


def _yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def _render_yaml(rows, fields):
    output_rows = (
        [{field: row.get(field, "") for field in fields} for row in rows]
        if fields is not None
        else rows
    )
    lines: list[str] = []
    for row in output_rows:
        if not row:
            lines.append("- {}")
            continue
        for index, (key, value) in enumerate(row.items()):
            prefix = "- " if index == 0 else "  "
            if isinstance(value, list):
                rendered = "[" + ", ".join(_yaml_scalar(item) for item in value) + "]"
            elif isinstance(value, dict):
                rendered = json.dumps(value, ensure_ascii=False, separators=(", ", ": "))
            else:
                rendered = _yaml_scalar(value)
            lines.append(f"{prefix}{key}: {rendered}")
    return "\n".join(lines) + ("\n" if lines else "[]\n")


def _render_html(rows, fields):
    header_cells = "".join(f"<th>{html.escape(field)}</th>" for field in fields)
    body_rows = "".join(
        "<tr>"
        + "".join(f"<td>{html.escape(_export_value(row, field))}</td>" for field in fields)
        + "</tr>"
        for row in rows
    )
    return (
        '<!doctype html>\n<html><head><meta charset="utf-8">'
        "<title>LANCTL</title></head><body><table><thead><tr>"
        f"{header_cells}</tr></thead><tbody>{body_rows}</tbody></table></body></html>\n"
    )


def _render_xml(rows, fields):
    root = ET.Element("lanctl")
    for row in rows:
        item = ET.SubElement(root, "element")
        for field in fields:
            ET.SubElement(item, field).text = _export_value(row, field)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


_export_value.__module__ = "lanctl.core.output"
_render_json.__module__ = "lanctl.core.output"
_yaml_scalar.__module__ = "lanctl.core.output"
_render_yaml.__module__ = "lanctl.core.output"
_render_html.__module__ = "lanctl.core.output"
_render_xml.__module__ = "lanctl.core.output"
