"""Keyboard routing for the settings modal."""


def handle_settings_key(self, modal, key, *, get_editor, get_t):
    if modal.tabs and modal.tabs[modal.tab_index] == "EXIT":
        self._handle_settings_exit_key(modal, key)
        return
    previous_tab = modal.tab_index
    get_editor().handle_key(
        modal,
        key,
        close=lambda: self._open_settings_exit(modal),
        open_remote_users=self.show_remote_users,
    )
    if modal.tabs and modal.tabs[modal.tab_index] == "EXIT":
        modal.tab_selections[-1] = previous_tab
        modal.selected = 0
        modal.footer = get_t()("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_BACK")
