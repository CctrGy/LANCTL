"""Keyboard editing for the information modal."""


def handle_info_edit(self, modal, key, *, get_editor, get_t):
    effective_key = "ESC" if key == "F2" and modal.editing else key
    field = modal.items[modal.selected]
    was_editing = modal.editing
    previous_value = field.value
    get_editor().handle_key(
        modal,
        effective_key,
        close=lambda: setattr(self, "modal", None),
        open_remote_users=lambda: None,
    )
    if not (was_editing and effective_key in ("TAB", "SHIFT_TAB") and not modal.editing):
        return
    if field.value == field.original:
        return

    device = self.selected
    selector = device.device_id or device.mac or device.ip
    try:
        if field.key == "group":
            from lanctl.core.config import load_config
            from lanctl.core.group_database import GroupDatabase

            _, updated = GroupDatabase(load_config()["groups"], self.database).add(
                field.value, selector
            )
        elif field.key == "protocol":
            parts = field.value.split()
            if not parts:
                raise ValueError("indica un protocolo")
            remove = len(parts) == 2 and parts[0].casefold() in {"del", "delete", "remove"}
            if len(parts) > 2 or (len(parts) == 2 and not remove):
                raise ValueError("usa NOMBRE o del NOMBRE")
            updated = self.database.set_protocol(selector, parts[-1], not remove)
        else:
            updated = self.database.edit_device(selector, field.key, field.value)
    except (KeyError, OSError, ValueError) as error:
        field.value = previous_value
        modal.footer = get_t()(
            "LANCTL.UI.MESSAGE.COULD_NOT_SAVE_VALUE_TAB_EDIT_F2_ESC_CLOSE", value0=f"{error}"
        )
        return
    if field.key == "group":
        modal.pages[1] = [
            get_t()(
                "LANCTL.UI.DETAIL.GROUPS_VALUE_B8E12681",
                value0=f"{', '.join(updated.groups) or '-'}",
            )
            if line.startswith("  Grupos:")
            else line
            for line in modal.pages[1]
        ]
    elif field.key == "protocol":
        modal.pages[3] = [
            get_t()(
                "LANCTL.UI.DETAIL.PROTOCOLS_VALUE",
                value0=f"{', '.join(updated.protocols) or '-'}",
            )
            if line.startswith("  Protocolos:")
            else line
            for line in modal.pages[3]
        ]
    if field.key in {"group", "protocol"}:
        field.value = field.original = ""
        device.groups = updated.groups
        device.protocols = updated.protocols
    else:
        field.original = field.value
        setattr(device, field.key, getattr(updated, field.key))
    modal.footer = get_t()(
        "LANCTL.UI.MESSAGE.VALUE_SAVED_SECTION_FIELD_TAB_EDIT_F2_ESC_CLOSE",
        value0=f"{field.label}",
    )
