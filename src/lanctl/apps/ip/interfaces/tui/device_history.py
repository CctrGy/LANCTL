"""Read-only presentation of device/LAN history; no query or navigation."""

from __future__ import annotations

from lanctl.core.terminal.text import fit_text
from lanctl.shared.i18n import t


def history_lines(events, selected_index: int, width: int, height: int) -> list[str]:
    if height <= 0:
        return []
    selected_index = max(0, min(selected_index, len(events) - 1))
    start = max(0, selected_index - height + 1)
    rows = []
    for index, event in enumerate(events[start : start + height], start=start):
        marker = "▶" if index == selected_index else " "
        label = event.device.label if event.device else "LAN"
        rows.append(f"{marker} {event.timestamp[:19]} | {label} | {event.type} | {event.summary}")
    return [fit_text(line, width) for line in rows] or [
        fit_text(t("LANCTL.UI.SCREEN.NO_EVENTS"), width)
    ]


def history_detail_lines(event) -> list[str]:
    device = event.device
    lines = [
        t("LANCTL.UI.DETAIL.TYPE_VALUE", value0=f"{event.type}"),
        t("LANCTL.UI.DETAIL.DATE_VALUE", value0=f"{event.timestamp}"),
        t("LANCTL.UI.DETAIL.ELEMENT_VALUE", value0=f"{(device.label if device else '-')}"),
        t("LANCTL.UI.DETAIL.SOURCE_VALUE", value0=f"{event.source}"),
        t("LANCTL.UI.DETAIL.RESULT_VALUE", value0=f"{event.result}"),
        f"CorrelationId: {event.correlationId or '-'}",
        f"RunId: {event.runId or '-'}",
        f"TaskId: {event.taskId or '-'}",
        f"OperationId: {event.operationId or '-'}",
        t("LANCTL.UI.DETAIL.SUMMARY_VALUE", value0=f"{event.summary}"),
        t("LANCTL.TUI.HISTORY.CHANGES"),
        *[f"  {x.get('field')}: {x.get('before')} => {x.get('after')}" for x in event.changes],
    ]
    if event.error:
        lines.extend(
            (
                t("LANCTL.UI.DETAIL.ERROR_VALUE", value0=f"{event.error.get('code', '-')}"),
                t("LANCTL.UI.DETAIL.ORIGIN_VALUE", value0=f"{event.error.get('origin', '-')}"),
                t(
                    "LANCTL.UI.DETAIL.MESSAGE_VALUE",
                    value0=f"{event.error.get('message', '-')}",
                ),
            )
        )
    return lines
