"""Presentation rows for the settings exit menu."""


def settings_exit_lines(modal, *, t):
    changed = sum(
        field.value != field.original or field.visible != field.original_visible
        for field in modal.items
    )
    options = (
        t("LANCTL.UI.SCREEN.EXIT_AND_SAVE"),
        t("LANCTL.UI.SCREEN.EXIT_WITHOUT_SAVING"),
        t("LANCTL.UI.SCREEN.RETURN_TO_SETTINGS"),
    )
    return [
        "",
        t("LANCTL.UI.MESSAGE.PENDING_CHANGES_VALUE", value0=f"{changed}"),
        "",
        *(
            f"  {'▶' if index == modal.selected else ' '} {label}"
            for index, label in enumerate(options)
        ),
        "",
        t("LANCTL.UI.SCREEN.SELECT_HOW_TO_CLOSE_THE_SETTINGS_WINDOW"),
    ]
