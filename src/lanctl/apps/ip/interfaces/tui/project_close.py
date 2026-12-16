"""Presentation and input handling for explicit project-close decisions."""


def project_close_modal(*, get_modal_type, get_t):
    return get_modal_type()(
        kind="project_close",
        title=get_t()("LANCTL.UI.STATUS.UNSAVED_CHANGES"),
        tabs=[get_t()("LANCTL.UI.SCREEN.CLOSE_PROJECT")],
        pages=[
            [
                get_t()("LANCTL.UI.SCREEN.SAVE_MODIFICATIONS_AND_CLOSE"),
                get_t()("LANCTL.UI.SCREEN.DISCARD_MODIFICATIONS_AND_CLOSE"),
            ]
        ],
        items=["save", "discard"],
        footer=get_t()("LANCTL.UI.SCREEN.OR_SELECT_ENTER_CONFIRM_ESC_CANCEL"),
    )


def handle_project_close(tui, modal, key, *, get_t, get_remember):
    if key == "ESC":
        tui.modal = None
        tui.messages = [get_t()("LANCTL.UI.SCREEN.CLOSE_CANCELLED_THE_PROJECT_REMAINS_OPEN")]
        return
    if key in ("LEFT", "UP", "RIGHT", "DOWN"):
        modal.selected = 1 - modal.selected
        return
    normalized = key.casefold()
    if normalized in {"s", "y"}:
        modal.selected = 0
    elif normalized == "n":
        modal.selected = 1
    elif key != "ENTER":
        return
    get_remember()(str(modal.items[modal.selected]))
    tui.modal = None
    tui.running = False
