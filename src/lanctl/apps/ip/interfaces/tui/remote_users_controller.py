"""Keyboard controller for the remote-users modal."""


def handle_remote_users_key(self, modal, key, *, get_t):
    if key == "ESC":
        self.show_settings()
        settings = self.modal
        if settings:
            settings.tab_index = settings.tabs.index("REMOTE ACCESS")
            indices = self._settings_field_indices(settings)
            settings.selected = indices[-1]
        return
    if key in ("UP", "DOWN") and modal.items:
        delta = -1 if key == "UP" else 1
        modal.selected = (modal.selected + delta) % len(modal.items)
        modal.scroll = max(0, modal.selected - 4)
        return
    if key.casefold() == "n":
        username = self._read_text(get_t()("LANCTL.UI.SCREEN.NEW_USER"))
        if not username:
            return
        role = self._read_text("Nivel [viewer/operator/manager/administrator]:") or "operator"
        result, output = self._remote_access_capture(
            ["user", "add", username, "--role", role, "--password-auth", "on"]
        )
        self._finish_remote_user_action(result, output)
        return
    if not modal.items:
        return
    username = modal.items[modal.selected]["username"]
    if key.casefold() == "p" or key == "ENTER":
        result, output = self._remote_access_capture(["user", "rotate-password", username])
    elif key.casefold() == "r":
        role = self._read_text(
            get_t()("LANCTL.UI.SCREEN.NEW_LEVEL_VIEWER_OPERATOR_MANAGER_ADMINISTRATOR")
        )
        if not role:
            return
        result, output = self._remote_access_capture(["user", "set-role", username, "--role", role])
    elif key.casefold() == "e":
        action = "disable" if modal.items[modal.selected].get("enabled") else "enable"
        result, output = self._remote_access_capture(["user", action, username])
    elif key == "DELETE":
        confirmation = self._read_text(
            get_t()("LANCTL.UI.DETAIL.TYPE_ELIMINAR_TO_DELETE_VALUE", value0=f"{username}")
        )
        if confirmation != "ELIMINAR":
            return
        result, output = self._remote_access_capture(["user", "delete", username])
    else:
        return
    self._finish_remote_user_action(result, output)
