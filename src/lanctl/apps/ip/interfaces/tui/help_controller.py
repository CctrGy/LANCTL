"""Keyboard navigation for the help modal."""


def handle_help_key(self, modal, key, *, get_detail):
    if key in ("ESC", "F1"):
        self.modal = None
        return
    if key in ("LEFT", "RIGHT"):
        modal.change_tab(-1 if key == "LEFT" else 1)
        return
    if modal.tab_index != 0:
        if key == "UP":
            modal.scroll -= 1
        elif key == "DOWN":
            modal.scroll += 1
        elif key == "PGUP":
            modal.scroll -= 10
        elif key == "PGDN":
            modal.scroll += 10
        elif key == "HOME":
            modal.scroll = 0
        elif key == "TAB" and modal.items:
            self._prepare_help_command(modal)
        return
    if not modal.items:
        return
    if key in ("UP", "DOWN", "PGUP", "PGDN", "HOME", "END"):
        if key == "HOME":
            modal.selected = 0
        elif key == "END":
            modal.selected = len(modal.items) - 1
        else:
            step = 10 if key in ("PGUP", "PGDN") else 1
            delta = -step if key in ("UP", "PGUP") else step
            modal.selected = max(0, min(len(modal.items) - 1, modal.selected + delta))
        modal.pages[1] = get_detail()(modal.items[modal.selected])
        modal.scroll = max(0, modal.selected - 5)
    elif key == "ENTER":
        modal.pages[1] = get_detail()(modal.items[modal.selected])
        modal.tab_index = 1
        modal.scroll = 0
    elif key == "TAB":
        self._prepare_help_command(modal)


def prepare_help_command(self, modal, *, get_t):
    entry = modal.items[modal.selected]
    self.command = f"{entry.name} "
    self.cursor = len(self.command)
    self.modal = None
    self.messages = [
        get_t()(
            "LANCTL.UI.MESSAGE.COMMAND_PREPARED_VALUE_COMPLETE_ITS_ARGUMENTS_AND_PRESS_ENTER",
            value0=f"{entry.name}",
        )
    ]
