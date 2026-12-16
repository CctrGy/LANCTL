"""Keyboard controller for creating and editing project forms."""


def handle_project_form_key(self, modal, key, *, get_t):
    if key == "ESC":
        if any(
            field.value != field.original for field in modal.items
        ) and not modal.tab_selections.get(-2):
            modal.tab_selections[-2] = 1
            modal.footer = get_t()(
                "LANCTL.UI.SCREEN.UNSAVED_CHANGES_ESC_AGAIN_TO_DISCARD_ANY_OTHER_KEY_TO_CONTINUE"
            )
            return
        self.show_project_manager()
        return
    modal.tab_selections.pop(-2, None)
    if key in ("UP", "DOWN", "TAB", "SHIFT_TAB"):
        backwards = key in ("UP", "SHIFT_TAB")
        modal.selected = (modal.selected + (-1 if backwards else 1)) % len(modal.items)
        modal.editor_fresh = True
        return
    field = modal.items[modal.selected]
    if key == "ENTER":
        if modal.selected < len(modal.items) - 1:
            modal.selected += 1
            modal.editor_fresh = True
        else:
            self._submit_project_form(modal)
        return
    if key == "BACKSPACE":
        field.value = field.value[:-1]
        modal.editor_fresh = False
    elif key == "DELETE":
        field.value = ""
        modal.editor_fresh = False
    elif len(key) == 1 and key.isprintable():
        field.value = key if modal.editor_fresh else field.value + key
        modal.editor_fresh = False
