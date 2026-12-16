"""Command history presentation; navigation and execution remain in the TUI loop."""

from lanctl.apps.ip.interfaces.tui.modal import ModalState
from lanctl.core.terminal.text import fit_text
from lanctl.shared.i18n import t


def command_history_modal(history: list[str]) -> ModalState:
    entries = history or [t("LANCTL.UI.SCREEN.NO_COMMANDS_IN_THIS_SESSION")]
    return ModalState(
        kind="commands",
        title=t("LANCTL.UI.STATUS.COMMANDS"),
        tabs=[t("LANCTL.UI.TEXT.HISTORY")],
        pages=[list(entries)],
        selected=max(0, len(entries) - 1),
        footer=t("LANCTL.UI.SCREEN.SELECT_ENTER_RESTORE_ESC_CLOSE"),
    )


def command_history_lines(
    history: list[str], selected: int, scroll: int, width: int, height: int
) -> tuple[list[str], int]:
    if not history:
        return [t("LANCTL.UI.SCREEN.NO_COMMANDS_IN_THIS_SESSION_E75794C2")], scroll
    height = max(1, height)
    if selected < scroll:
        scroll = selected
    elif selected >= scroll + height:
        scroll = selected - height + 1
    maximum = max(0, len(history) - height)
    scroll = max(0, min(scroll, maximum))
    rows = []
    end = min(len(history), scroll + height)
    for index in range(scroll, end):
        marker = "▶" if index == selected else " "
        rows.append(f"{marker} {index + 1:>4} | {history[index]}")
    return [fit_text(row, width) for row in rows], scroll
