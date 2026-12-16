"""Presentation rows for the shared project creation and editing form."""


def project_form_lines(modal, width, *, fit_text, translate_label):
    compact = width < 54
    rows = ["  CAMPO / VALOR" if compact else "  CAMPO                      VALOR", "─" * width]
    for index, field in enumerate(modal.items):
        marker = "◆" if index == modal.selected else " "
        changed = "*" if field.value != field.original else " "
        placeholder = {
            "name": "(escribe un nombre)",
            "path": "(indica una ruta)",
        }.get(field.key, "(opcional)")
        if compact:
            rows.extend((f"{marker}{changed} {field.label}", f"   {field.value or placeholder}"))
        else:
            rows.append(f"{marker}{changed} {field.label:<25} {field.value or placeholder}")
    selected = modal.items[modal.selected]
    rows.extend(("", "  DESCRIPCIÓN", f"  {translate_label(selected.description)}"))
    return [fit_text(row, width) for row in rows]


def project_create_fields(default_root, get_binding):
    fields = [
        get_binding("SettingField")(
            "name",
            get_binding("t")("LANCTL.INVENTORY.MANUAL.NAME"),
            "",
            "",
            "",
            get_binding("t")("LANCTL.UI.SCREEN.PROJECT_AND_VLF_FILE_NAME"),
            "PROJECT",
        ),
        get_binding("SettingField")(
            "path",
            get_binding("t")("LANCTL.UI.TEXT.PATH"),
            "",
            str(default_root),
            str(default_root),
            get_binding("t")("LANCTL.UI.SCREEN.DIRECTORY_WHERE_THE_PROJECT_WILL_BE_SAVED"),
            "PROJECT",
        ),
        get_binding("SettingField")(
            "description",
            get_binding("t")("LANCTL.INVENTORY.MANUAL.DESCRIPTION"),
            "",
            "",
            "",
            get_binding("t")("LANCTL.UI.SCREEN.OPTIONAL_PROJECT_DESCRIPTION"),
            "PROJECT",
        ),
    ]
    from lanctl.core.projects.metadata import FIELDS

    fields.extend(
        get_binding("SettingField")(
            key,
            label,
            "",
            "",
            "",
            get_binding("t")("LANCTL.UI.SCREEN.OPTIONAL_DESCRIPTIVE_DATA"),
            "PROJECT",
        )
        for key, label, *_ in FIELDS
        if key not in {"name", "description"}
    )
    return fields
