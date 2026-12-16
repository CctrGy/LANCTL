"""Keyboard control of the settings exit flow."""


def open_settings_exit(self, modal, *, get_t):
    if modal.editing:
        return
    modal.tab_selections[-1] = modal.tab_index
    modal.tab_index = modal.tabs.index("EXIT")
    modal.selected = 0
    modal.scroll = 0
    modal.footer = get_t()("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_BACK")


def leave_settings_exit(self, modal, *, get_t):
    previous = modal.tab_selections.get(-1, max(0, modal.tab_index - 1))
    modal.tab_index = min(previous, max(0, len(modal.tabs) - 2))
    indices = self._settings_field_indices(modal)
    remembered = modal.tab_selections.get(modal.tab_index)
    modal.selected = remembered if remembered in indices else (indices[0] if indices else 0)
    modal.scroll = 0
    modal.footer = get_t()("LANCTL.UI.SCREEN.MENU_SETTING_TAB_EDIT_ESC_EXIT")


def handle_settings_exit_key(self, modal, key):
    if key in ("UP", "DOWN"):
        modal.selected = (modal.selected + (-1 if key == "UP" else 1)) % 3
    elif key in ("LEFT", "RIGHT", "ESC"):
        self._leave_settings_exit(modal)
    elif key == "ENTER":
        if modal.selected == 0:
            self._save_settings(modal)
        elif modal.selected == 1:
            self.modal = None
            self.messages = ["SETTINGS: cambios descartados."]
        else:
            self._leave_settings_exit(modal)
