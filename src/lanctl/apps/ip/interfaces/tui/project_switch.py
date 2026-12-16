"""Presentation and input handling for project-switch decisions."""


def project_switch_modal(*, get_modal_type, get_t):
    return get_modal_type()(
        kind="project_switch",
        title=get_t()("LANCTL.UI.STATUS.UNSAVED_CHANGES"),
        tabs=[get_t()("LANCTL.UI.VIEW.CHANGE_PROJECT")],
        pages=[
            [
                get_t()("LANCTL.UI.SCREEN.SAVE_CHANGES_AND_OPEN_THE_SELECTED_PROJECT"),
                get_t()("LANCTL.UI.SCREEN.DISCARD_CHANGES_AND_OPEN_THE_SELECTED_PROJECT"),
                get_t()("LANCTL.UI.SCREEN.CANCEL_AND_KEEP_THE_CURRENT_PROJECT"),
            ]
        ],
        items=["save", "discard", "cancel"],
        footer=get_t()("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_CANCEL"),
        max_width=90,
        max_height=14,
    )


def handle_project_switch(tui, modal, key, *, get_save, get_database_error, get_t):
    if key == "ESC":
        tui.pending_project_path = None
        tui.show_project_manager()
        return
    if key in ("UP", "LEFT"):
        modal.selected = (modal.selected - 1) % len(modal.items)
        return
    if key in ("DOWN", "RIGHT"):
        modal.selected = (modal.selected + 1) % len(modal.items)
        return
    if key != "ENTER":
        return
    action = str(modal.items[modal.selected])
    target, tui.pending_project_path = tui.pending_project_path, None
    if action == "cancel" or not target:
        tui.show_project_manager()
        return
    if action == "save":
        trigger, save_active_project = get_save()
        try:
            save_active_project(trigger.CHANGE, force=True)
        except (OSError, RuntimeError, ValueError, get_database_error()) as error:
            modal.footer = get_t()(
                "LANCTL.UI.MESSAGE.ERROR_SAVING_VALUE_ESC_CANCEL", value0=f"{error}"
            )
            tui.pending_project_path = target
            return
    tui._activate_project_path(target, discard_changes=action == "discard")
