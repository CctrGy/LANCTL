"""Inventory panel presentation and viewport."""

from __future__ import annotations


def inventory_lines(self, width: int, height: int, get_binding) -> list[str]:
    first_dhcp, last_dhcp = get_binding("_dhcp_boundary_indexes")(self.devices, self.dhcp_range)
    # Reserva espacio para delimitar el bloque DHCP sin desplazar el panel.
    reserved = (2 if first_dhcp is not None else 0) + (1 if self.scan_total else 0)
    rows = max(1, height - reserved)
    if self.index < self.scroll:
        self.scroll = self.index
    elif self.index >= self.scroll + rows:
        self.scroll = self.index - rows + 1
    self.scroll = max(0, min(self.scroll, max(0, len(self.devices) - rows)))

    fields = ["IP", "responseMs", "cnf", "ALIAS", "MAC", "NAME", "GROUP", "description"]
    if width >= 170:
        fields.append("manufacturer")
    if width >= 205:
        fields.append("users")
    gap = 1 if width < 100 else 2
    for optional in (
        "users",
        "manufacturer",
        "description",
        "GROUP",
        "NAME",
        "ALIAS",
        "responseMs",
        "cnf",
    ):
        if get_binding("minimum_terminal_width")(fields, gap) <= width:
            break
        if optional in fields:
            fields.remove(optional)
    fields = tuple(fields)
    labels = {
        "IP": "IP",
        "responseMs": "ms",
        "cnf": "cnf",
        "ALIAS": "ALIAS",
        "MAC": "MAC",
        "NAME": "NAME",
        "GROUP": "GROUP",
        "description": "DESCRIPTION",
        "manufacturer": "MANUFACTURER",
        "users": "USERS",
    }
    widths = get_binding("allocate_column_widths")(
        fields,
        max(20, width - 2),
        gap,
        getattr(self, "column_widths", get_binding("DEFAULT_COLUMN_SPECS")),
    )

    def header_cell(field: str) -> str:
        value = get_binding("fit_text")(labels[field], widths[field])
        if field == "responseMs":  # noqa: SIM108 - preserve evaluation sequence
            value = value.rjust(widths[field])
        else:
            value = value.ljust(widths[field])
        return (
            f"{get_binding('Style').BRIGHT}{get_binding('Fore').CYAN}{value}{get_binding('RESET')}"
        )

    joiner = " " * gap
    header = "  " + joiner.join(header_cell(field) for field in fields)
    separator = "  " + joiner.join("─" * widths[field] for field in fields)
    output = [
        header,
        f"{get_binding('Style').DIM}{get_binding('Fore').CYAN}{separator}{get_binding('RESET')}",
    ]
    dhcp_separator = "  " + "-" * max(5, width - 2)
    visible = self.devices[self.scroll : self.scroll + rows]
    for offset, device in enumerate(visible):
        absolute = self.scroll + offset
        if absolute == first_dhcp:
            output.append(
                f"{get_binding('Style').DIM}{get_binding('Fore').YELLOW}{dhcp_separator}{get_binding('RESET')}"
            )
        active = get_binding("_device_key")(device.mac, device.ip) in self.active_devices
        selected = absolute == self.index and not self.output_focus
        ms = self.response_ms.get(device.mac or device.ip)
        values = {
            "IP": device.ip or "-",
            "responseMs": "-" if ms is None else f"{ms:.1f}",
            "cnf": "@" if device.ip == self.local_ip else device.cnf,
            "ALIAS": device.alias or "-",
            "MAC": device.mac or "-",
            "NAME": device.name or "-",
            "GROUP": ",".join(str(group).upper() for group in device.groups) or "-",
            "description": device.description or "-",
            "discoveryMethods": "+".join(device.discovery_methods) or device.last_discovery or "-",
            "lastSeen": get_binding("_compact_timestamp")(device.last_seen),
            "manufacturer": device.manufacturer or "-",
            "users": get_binding("_device_user_labels")(
                device,
                getattr(self, "credential_users", {}),
            ),
        }

        marker = f"{get_binding('Style').BRIGHT}{get_binding('Fore').WHITE}{'▶' if selected else ' '}{get_binding('RESET')} "
        output.append(
            marker
            + joiner.join(
                get_binding("_inventory_cell")(
                    field,
                    values,
                    widths,
                    active=active,
                    selected=selected,
                )
                for field in fields
            )
        )
        if absolute == last_dhcp:
            output.append(
                f"{get_binding('Style').DIM}{get_binding('Fore').YELLOW}{dhcp_separator}{get_binding('RESET')}"
            )
    # ``height`` representa las filas de datos; cabecera y subrayado
    # completan el tamaño real del panel ListElement. Si hay un escaneo,
    # su progreso ocupa siempre la última fila interna, no la primera fila
    # libre situada justo después del último dispositivo encontrado.
    panel_height = height + 2
    progress = self._progress_line(width) if self.scan_total else None
    content_height = panel_height - (1 if progress else 0)
    if len(output) > content_height:
        output = output[:content_height]
    while len(output) < content_height:
        output.append("")
    if progress:
        output.append(progress)
    return output
