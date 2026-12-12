from __future__ import annotations

import argparse
import io
import ipaddress
import json
import os
import queue
import re
import shutil
import sqlite3
import sys
import tempfile
import textwrap
import threading
import time
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path

from colorama import Back, Fore, Style, just_fix_windows_console

from lanctl import __version__
from lanctl.apps.ip.infrastructure.services.lan_scanner import local_ipv4
from lanctl.apps.ip.interfaces.tui.controllers import ManagerController, SettingsEditor
from lanctl.apps.ip.interfaces.tui.keyboard import (
    CONFIGURABLE_TUI_KEYS,
    DEFAULT_TUI_KEY_BINDINGS,
    FOOTER_ACTIONS,
    normalize_footer_actions,
    normalize_key_bindings,
    posix_key_available,
    posix_terminal_mode,
    read_posix_key,
)
from lanctl.apps.ip.interfaces.tui.keyboard import read_windows_key as _read_windows_key
from lanctl.apps.ip.interfaces.tui.layout import (
    DEFAULT_COLUMN_SPECS,
    adaptive_layout,
    allocate_column_widths,
    minimum_terminal_width,
    normalize_cli_percent,
    normalize_column_specs,
    normalize_panel_layout,
    panel_rows,
)
from lanctl.apps.ip.interfaces.tui.managers import (
    plugin_detail as _plugin_detail,
)
from lanctl.apps.ip.interfaces.tui.managers import (
    plugin_manager_modal,
    project_manager_modal,
)
from lanctl.apps.ip.interfaces.tui.managers import (
    project_detail as _project_detail,
)
from lanctl.apps.ip.interfaces.tui.modal import HelpCommand, ModalState, SettingField
from lanctl.apps.ip.interfaces.tui.render import RichTuiRenderer
from lanctl.core.config import load_config
from lanctl.core.database import DeviceDatabase
from lanctl.core.layout import fit_text, terminal_columns, terminal_rows
from lanctl.core.output import (
    CNF_COLORS,
    DARK_CNF_COLORS,
    DARK_FIELD_COLORS,
    FIELD_COLORS,
)
from lanctl.core.projects import active_project_info
from lanctl.shared.i18n import t, translate_label

RESET = Style.RESET_ALL
ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
CONTROL_CHARACTER = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
TUI_ENTER_SCREEN = "\x1b[?1049h\x1b[?7l\x1b[2J\x1b[H"
TUI_LEAVE_SCREEN = "\x1b[?25h\x1b[?7h\x1b[?1049l"
LIST_ELEMENT_PANEL = "ListElement"
CLI_PANEL = "CLI"

TUI_ELEMENT_HELP = (
    "ELEMENT · gestión simplificada dentro del TUI",
    "  element                         Muestra el elemento seleccionado",
    "  element OBJETIVO                Selecciona por IP, MAC o alias",
    "  element -add MAC [-ip IP] [...] Añade un elemento no detectado",
    "  element -ip DIRECCION           Corrige o asigna la IPv4",
    "  element -name TEXTO             Cambia el nombre",
    "  element -alias TEXTO            Cambia el alias",
    "  element -description TEXTO      Cambia la descripción",
    "  element -idf ABC-012            Asigna el identificador físico IDF",
    "  element -group GRUPO            Añade al grupo",
    "  element -cnf O|X|-|S|F          F fija la selección en el TUI",
    "  element -delete                 Elimina tras confirmación",
    "Puedes escribir OBJETIVO antes de cualquier opción para no usar la fila resaltada.",
    "Usa ↑/↓ para elegir una opción y completa sus argumentos en el prompt.",
)

# La cadena insertada evita copiar los marcadores descriptivos (OBJETIVO,
# TEXTO, etc.) como si fueran argumentos reales.
TUI_ELEMENT_SUGGESTIONS = (
    (1, "element "),
    (2, "element "),
    (3, "element -add "),
    (4, "element -ip "),
    (5, "element -name "),
    (6, "element -alias "),
    (7, "element -description "),
    (8, "element -idf "),
    (9, "element -group "),
    (10, "element -cnf "),
    (11, "element -delete"),
)


def _inventory_cell(
    field: str,
    values: dict[str, str],
    widths: dict[str, int],
    *,
    active: bool,
    selected: bool,
) -> str:
    """Formatea una celda sin crear una función por cada fila renderizada."""

    value = fit_text(values[field], widths[field])
    value = (
        value.rjust(widths[field])
        if field == "responseMs"
        else value.center(widths[field])
        if field == "cnf"
        else value.ljust(widths[field])
    )
    palette = FIELD_COLORS if active else DARK_FIELD_COLORS
    color = palette[field]
    if field == "cnf":
        color = (CNF_COLORS if active else DARK_CNF_COLORS).get(values[field], color)
    intensity = Style.BRIGHT if active else Style.DIM
    background = Back.LIGHTBLACK_EX if selected else ""
    return f"{background}{intensity}{color}{value}{RESET}"


class LanctlTui:
    """TUI de pantalla completa basada en el inventario persistente de LANCTL."""

    def __init__(self, startup_modal: str | None = None) -> None:
        config = load_config()
        self.screen = sys.stdout
        self.renderer = RichTuiRenderer(self.screen)
        self.database = DeviceDatabase(config["database"])
        self.project_info = active_project_info(config)
        self.dhcp_range = config.get("dhcpRange")
        self.local_ip = str(local_ipv4())
        self.all_devices = []
        self.devices = []
        self.list_filter = ("all", "")
        self.index = 0
        self.scroll = 0
        self.command = ""
        self.cursor = 0
        self.messages = [
            t("LANCTL.UI.SCREEN.F5_REFRESHES_THE_NETWORK_TYPE_A_COMMAND_AND_PRESS_ENTER")
        ]
        self.output_focus = False
        self.output_index = 0
        self.output_scroll = 0
        self.output_selectable: list[int] = []
        self.command_suggestions: list[tuple[int, str]] = []
        self.suggestion_index = -1
        self.pending_confirmation: list[str] | None = None
        self.pending_project_path: str | None = None
        self.active_devices: set[str] = set()
        self.response_ms: dict[str, float] = {}
        self.running = True
        self.scanning = False
        self.spinner_index = 0
        self.scan_current = 0
        self.scan_total = 0
        self.scan_visible_devices: set[str] = set()
        self.scan_summary: dict[str, object] = {}
        self.scan_error = ""
        self.scan_error_after_discovery = False
        self._scan_previous_state: tuple[set[str], dict[str, float], dict[str, object]] | None = (
            None
        )
        self.detail_lines: list[str] = []
        self.detail_scroll = 0
        self.view_state = "inventory"
        self.history_events = []
        self.history_index = 0
        self.command_history: list[str] = []
        self.command_history_index = 0
        self.command_history_scroll = 0
        self.secret_prompt = ""
        self.modal: ModalState | None = None
        self._last_screen_lines: list[str] = []
        self.startup_modal = startup_modal.casefold() if startup_modal else None
        self.key_bindings = normalize_key_bindings(config.get("tuiKeyBindings"))
        self.footer_buttons = normalize_footer_actions(config.get("tuiFooterButtons"))
        self.panel_layout = normalize_panel_layout(config.get("tuiPanelLayout", "cli.bottom"))
        self.cli_height_percent = normalize_cli_percent(config.get("tuiCliHeightPercent", 28))
        self.column_widths = normalize_column_specs(config.get("tuiColumnWidths"))
        self.credential_users = _credential_user_map(config)
        self.remote_actions = queue.Queue()
        self.scan_events = queue.Queue()
        self._scan_cancel = threading.Event()
        self._scan_thread: threading.Thread | None = None
        self._read_key = None
        self.reload()

    @property
    def selected(self):
        return self.devices[self.index] if self.devices else None

    def reload(self) -> None:
        identity = self.selected.mac if self.selected else ""
        # `project use` puede cambiar el JSON que respalda el inventario.
        # Reconstruir el acceso evita conservar en memoria el proyecto anterior.
        config = load_config()
        from lanctl.core.project_context import project_identity

        previous = getattr(self, "_project_config", None)
        if previous is not None and project_identity(previous) != project_identity(config):
            # UUIDs/MACs can legitimately occur in both projects. Old scan
            # activity and latency must not be attributed to the new inventory.
            self.response_ms = {}
            self.active_devices = set()
            self.scan_summary = {}
            identity = ""
            self.index = self.scroll = 0
        self._project_config = config
        self.database = DeviceDatabase(config["database"])
        self.project_info = active_project_info(config)
        self.dhcp_range = config.get("dhcpRange")
        self.key_bindings = normalize_key_bindings(config.get("tuiKeyBindings"))
        self.footer_buttons = normalize_footer_actions(config.get("tuiFooterButtons"))
        self.panel_layout = normalize_panel_layout(config.get("tuiPanelLayout", "cli.bottom"))
        self.cli_height_percent = normalize_cli_percent(config.get("tuiCliHeightPercent", 28))
        self.column_widths = normalize_column_specs(config.get("tuiColumnWidths"))
        self.credential_users = _credential_user_map(config)
        from lanctl.core.device_retention import with_session_devices

        self.all_devices = with_session_devices(self.database.path, self.database.load())
        self.devices = self._filtered_devices()
        if identity:
            self.index = next(
                (i for i, device in enumerate(self.devices) if device.mac == identity),
                min(self.index, max(0, len(self.devices) - 1)),
            )
        else:
            self.index = min(self.index, max(0, len(self.devices) - 1))
        self.scroll = min(self.scroll, max(0, len(self.devices) - 1))

    def _filtered_devices(self):
        mode, value = self.list_filter
        source = self.all_devices
        if getattr(self, "scanning", False):
            source = [
                device
                for device in source
                if _device_key(device.mac, device.ip) in self.scan_visible_devices
            ]
        if mode == "connected":
            return [
                device
                for device in source
                if _device_key(device.mac, device.ip) in self.active_devices
            ]
        if mode == "disconnected":
            return [
                device
                for device in source
                if _device_key(device.mac, device.ip) not in self.active_devices
            ]
        if mode == "group":
            return [device for device in source if device.in_group(value)]
        if mode == "echo":
            return [device for device in source if "ECHO" in device.discovery_methods]
        if mode in ("dhcp", "statics"):

            def in_dhcp(device):
                return _ip_in_range(device.ip, self.dhcp_range)

            return [device for device in source if in_dhcp(device) == (mode == "dhcp")]
        return list(source)

    def configure_list(self, parts: list[str]) -> bool:
        try:
            self.list_filter = _parse_list_filter(parts)
        except ValueError as error:
            self.messages = [str(error)]
            return False
        self.index = 0
        self.scroll = 0
        self.reload()
        mode, value = self.list_filter
        label = f"{mode}:{value}" if value else mode
        self.messages = [
            t(
                "LANCTL.UI.MESSAGE.LIST_FILTER_VALUE_VALUE_ELEMENTS",
                value0=f"{label}",
                value1=f"{len(self.devices)}",
            )
        ]
        return True

    def cycle_list_view(self) -> None:
        """Alterna las vistas rápidas disponibles para el inventario con Tab.

        Los grupos se generan a partir del inventario actual, por lo que no se
        necesita un selector adicional ni se persiste un filtro temporal.
        """

        groups = sorted(
            {
                str(group).strip().upper()
                for device in self.all_devices
                for group in device.groups
                if str(group).strip()
            }
        )
        views = [
            ("all", ""),
            ("connected", ""),
            ("disconnected", ""),
            *(("group", group) for group in groups),
        ]
        if self.dhcp_range:
            views.extend((("dhcp", ""), ("statics", "")))
        if any("ECHO" in getattr(device, "discovery_methods", []) for device in self.all_devices):
            views.append(("echo", ""))

        try:
            position = views.index(self.list_filter)
        except ValueError:
            position = -1
        mode, value = views[(position + 1) % len(views)]
        parts = ["--" + mode] if mode != "group" else ["--group", value]
        self.configure_list(parts)

    def move(self, delta: int) -> None:
        if self.selected and self.selected.cnf == "F":
            label = self.selected.alias or self.selected.name or self.selected.ip
            self.messages = [
                t(
                    "LANCTL.UI.MESSAGE.SELECTION_PINNED_TO_VALUE_USE_CNF_OR_CNF_STATE_TO_RELEASE_IT",
                    value0=f"{label}",
                )
            ]
            return
        if self.devices:
            self.index = max(0, min(len(self.devices) - 1, self.index + delta))

    def _dimensions(self) -> tuple[int, int]:
        size = shutil.get_terminal_size(fallback=(120, 30))
        return (
            terminal_columns(self.screen) or size.columns,
            max(12, terminal_rows(self.screen) or size.lines),
        )

    def _inventory_lines(self, width: int, height: int) -> list[str]:
        first_dhcp, last_dhcp = _dhcp_boundary_indexes(self.devices, self.dhcp_range)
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
            if minimum_terminal_width(fields, gap) <= width:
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
        widths = allocate_column_widths(
            fields,
            max(20, width - 2),
            gap,
            getattr(self, "column_widths", DEFAULT_COLUMN_SPECS),
        )

        def header_cell(field: str) -> str:
            value = fit_text(labels[field], widths[field])
            if field == "responseMs":
                value = value.rjust(widths[field])
            else:
                value = value.ljust(widths[field])
            return f"{Style.BRIGHT}{Fore.CYAN}{value}{RESET}"

        joiner = " " * gap
        header = "  " + joiner.join(header_cell(field) for field in fields)
        separator = "  " + joiner.join("─" * widths[field] for field in fields)
        output = [header, f"{Style.DIM}{Fore.CYAN}{separator}{RESET}"]
        dhcp_separator = "  " + "-" * max(5, width - 2)
        visible = self.devices[self.scroll : self.scroll + rows]
        for offset, device in enumerate(visible):
            absolute = self.scroll + offset
            if absolute == first_dhcp:
                output.append(f"{Style.DIM}{Fore.YELLOW}{dhcp_separator}{RESET}")
            active = _device_key(device.mac, device.ip) in self.active_devices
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
                "discoveryMethods": "+".join(device.discovery_methods)
                or device.last_discovery
                or "-",
                "lastSeen": _compact_timestamp(device.last_seen),
                "manufacturer": device.manufacturer or "-",
                "users": _device_user_labels(
                    device,
                    getattr(self, "credential_users", {}),
                ),
            }

            marker = f"{Style.BRIGHT}{Fore.WHITE}{'▶' if selected else ' '}{RESET} "
            output.append(
                marker
                + joiner.join(
                    _inventory_cell(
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
                output.append(f"{Style.DIM}{Fore.YELLOW}{dhcp_separator}{RESET}")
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

    def _progress_line(self, width: int) -> str:
        return RichTuiRenderer.progress_line(
            width=width,
            current=self.scan_current,
            total=self.scan_total,
            found=len(self.scan_visible_devices),
            scanning=self.scanning,
        )

    def _selection_label(self) -> str:
        device = self.selected
        if not device:
            return "-"
        if device.alias:
            return device.alias
        if _device_key(device.mac, device.ip) in self.active_devices and device.ip:
            return device.ip
        return device.mac or device.ip or "-"

    def _status_lines(self, width: int) -> list[str]:
        project_info = getattr(self, "project_info", None)
        project_name = project_info["name"] if project_info else t("LANCTL.UI.TEXT.NO_PROJECT")
        project_line = (
            f"{Style.BRIGHT}{Fore.CYAN} PROYECTO {RESET} {Fore.WHITE}{project_name}{RESET}"
        )
        if getattr(self, "scanning", False):
            return [
                project_line,
                (
                    t(
                        "LANCTL.UI.MESSAGE.VALUEVALUE_SCANNING_VALUE_VALUEELEMENTS_FOUND_VALUEVALUE",
                        value0=f"{Style.BRIGHT}",
                        value1=f"{Fore.YELLOW}",
                        value2=f"{RESET}",
                        value3=f"{Fore.WHITE}",
                        value4=f"{len(self.scan_visible_devices)}",
                        value5=f"{RESET}",
                    )
                ),
                t(
                    "LANCTL.UI.MESSAGE.VALUETHE_LIST_FILLS_IN_REAL_TIME_VALUE",
                    value0=f"{Fore.LIGHTBLACK_EX}",
                    value1=f"{RESET}",
                ),
            ]
        scan_error = getattr(self, "scan_error", "")
        if scan_error:
            phase = (
                "Procesamiento/guardado fallido"
                if getattr(self, "scan_error_after_discovery", False)
                else t("LANCTL.UI.SCREEN.DISCOVERY_FAILED")
            )
            return [
                project_line,
                f"{Style.BRIGHT}{Fore.RED} ERROR DE ESCANEO {RESET} {phase}",
                t(
                    "LANCTL.UI.MESSAGE.VALUETHE_LAST_VALID_STATE_IS_PRESERVED_DATA_IS_NOT_UP_TO_DATE_VALUE",
                    value0=f"{Fore.YELLOW}",
                    value1=f"{RESET}",
                ),
            ]
        summary = self.scan_summary
        if not summary:
            return [
                project_line,
                t(
                    "LANCTL.UI.MESSAGE.VALUEVALUE_NETWORK_VALUE_NO_SCAN_IN_THIS_SESSION",
                    value0=f"{Style.BRIGHT}",
                    value1=f"{Fore.CYAN}",
                    value2=f"{RESET}",
                ),
                t(
                    "LANCTL.UI.DETAIL.VALUEPRESS_F5_TO_REFRESH_VALUE",
                    value0=f"{Fore.LIGHTBLACK_EX}",
                    value1=f"{RESET}",
                ),
            ]
        return [
            project_line,
            (
                f"{Style.BRIGHT}{Fore.CYAN} PERFIL {RESET} "
                f"{Fore.WHITE}{summary['profile']}{RESET}  "
                f"{Style.BRIGHT}{Fore.CYAN} MÉTODO {RESET} "
                f"{Fore.WHITE}{summary['discovery']}{RESET}  "
                f"{Style.BRIGHT}{Fore.GREEN} ACTIVOS {RESET} "
                f"{summary['active']}/{summary['total']}"
            ),
            (
                f"{Style.BRIGHT}{Fore.LIGHTBLUE_EX} ICMP {RESET} "
                f"{summary['icmp']}  "
                f"{Style.BRIGHT}{Fore.LIGHTMAGENTA_EX} ARP {RESET} "
                f"{summary['arp']}  "
                f"{Style.BRIGHT}{Fore.YELLOW} CACHE {RESET} "
                f"{summary['cache']}  "
                f"{Style.BRIGHT}{Fore.CYAN} MOSTRADOS {RESET} "
                f"{summary['shown']}"
            ),
        ]

    def _message_lines(self, width: int, rows: int) -> list[str]:
        if rows <= 0:
            return []
        if self.output_focus and self.output_selectable:
            selected_line = self.output_selectable[self.output_index]
            if selected_line < self.output_scroll:
                self.output_scroll = selected_line
            elif selected_line >= self.output_scroll + rows:
                self.output_scroll = selected_line - rows + 1
            visible = self.messages[self.output_scroll : self.output_scroll + rows]
            rendered = []
            for offset, message in enumerate(visible):
                absolute = self.output_scroll + offset
                selected = absolute == selected_line
                marker = "▶ " if selected else "  "
                background = Back.LIGHTBLACK_EX if selected else ""
                intensity = Style.BRIGHT if selected else ""
                rendered.append(
                    f"{background}{intensity}{Fore.WHITE}{fit_text(marker + message, width)}{RESET}"
                )
            return rendered
        if self.command_suggestions:
            selected_line = (
                self.command_suggestions[self.suggestion_index][0]
                if self.suggestion_index >= 0
                else -1
            )
            start = max(0, selected_line - rows + 1) if selected_line >= rows else 0
            start = min(start, max(0, len(self.messages) - rows))
            rendered = []
            for absolute in range(start, min(len(self.messages), start + rows)):
                message = self.messages[absolute]
                selected = absolute == selected_line
                marker = "▶ " if selected else "  "
                background = Back.LIGHTBLACK_EX if selected else ""
                intensity = Style.BRIGHT if selected else ""
                rendered.append(
                    f"{background}{intensity}{Fore.WHITE}{fit_text(marker + message, width)}{RESET}"
                )
            return rendered[-rows:]
        wrapped: list[str] = []
        for message in self.messages[-max(12, rows) :]:
            wrapped.extend(textwrap.wrap(message, width=max(1, width - 2)) or [""])
        return [f" {fit_text(message, width - 1)}" for message in wrapped[-rows:]]

    def render(self) -> None:
        width, height = self._dimensions()
        width = max(20, width)
        if getattr(self, "modal", None):
            self._render_modal(width, height)
            return
        if self.detail_lines:
            self._render_detail(width, height)
            return
        list_rows, cli_rows = panel_rows(
            height,
            getattr(self, "cli_height_percent", 28),
        )
        panel_layout = normalize_panel_layout(getattr(self, "panel_layout", "cli.bottom"))
        title = f" LANCTL TUI {__version__} "
        mode, value = self.list_filter
        filter_name = f"{mode}:{value}" if value else mode
        if self.view_state == "history":
            counter = f" {LIST_ELEMENT_PANEL} [history] {self.history_index + 1 if self.history_events else 0}/{len(self.history_events)} "
        elif self.view_state == "command-history":
            counter = f" {LIST_ELEMENT_PANEL} [commands] {self.command_history_index + 1 if self.command_history else 0}/{len(self.command_history)} "
        else:
            counter = (
                f" {LIST_ELEMENT_PANEL} [{filter_name}] "
                f"{self.index + 1 if self.devices else 0}/{len(self.devices)} "
            )
        secret_prompt = getattr(self, "secret_prompt", "")
        prompt_label = (
            "SECRETO"
            if secret_prompt
            else _spinner_character(self.spinner_index)
            if self.scanning
            else "CONFIRM"
            if self.pending_confirmation
            else self._selection_label()
        )
        prompt_prefix = f"LANCTL[{prompt_label}]> "
        prompt_value = secret_prompt if secret_prompt else self.command
        prompt_text = fit_text(f"{prompt_prefix}{prompt_value}", width)
        prompt_line = f"{Fore.LIGHTGREEN_EX}{prompt_text}{RESET}"
        status_lines = [_fit_ansi(line, width) for line in self._status_lines(width)]
        # Título/separador y prompt consumen dos filas del bloque CLI. Incluso
        # en la altura mínima se reserva otra fila para el resultado de teclas
        # como Ctrl+S; las estadísticas ceden espacio antes que ocultarlo.
        status_lines = status_lines[: max(0, cli_rows - 3)]
        message_rows = max(1, cli_rows - len(status_lines) - 2)
        messages = self._message_lines(width, message_rows)
        message_padding = [""] * max(0, message_rows - len(messages))
        inventory_height = max(1, list_rows - 3)
        inventory = (
            self._history_lines(width, inventory_height + 2)
            if self.view_state == "history"
            else self._command_history_lines(width, inventory_height + 2)
            if self.view_state == "command-history"
            else self._inventory_lines(width, inventory_height)
        )
        inventory = list(inventory[: max(0, list_rows - 1)])
        inventory.extend([""] * max(0, list_rows - 1 - len(inventory)))

        if panel_layout == "cli.top":
            cli_title = (
                f"{title}{'─' * max(0, width - len(title) - len(CLI_PANEL) - 2)} {CLI_PANEL} "
            )
            list_separator = f" {counter.strip()} "
            list_separator += "─" * max(0, width - len(list_separator))
            lines = [
                f"{Style.BRIGHT}{Fore.CYAN}{fit_text(cli_title, width)}{RESET}",
                prompt_line,
                *messages,
                *message_padding,
                *status_lines,
                f"{Style.BRIGHT}{Fore.CYAN}{fit_text(list_separator, width)}{RESET}",
                *inventory,
            ]
            cursor_row = 2
        else:
            title_space = max(0, width - len(title) - len(counter))
            title_content = (
                f"{title}{'─' * title_space}{counter}"
                if len(title) + len(counter) <= width
                else fit_text(f"{title}{counter}", width)
            )
            lines = [
                f"{Style.BRIGHT}{Fore.CYAN}{title_content}{RESET}",
                *inventory,
                f"{Fore.CYAN} {CLI_PANEL} {'─' * max(0, width - len(CLI_PANEL) - 2)}{RESET}",
                *status_lines,
                *message_padding,
                *messages,
                prompt_line,
            ]
            cursor_row = height - 1
        keys = _function_bar(
            width,
            getattr(self, "footer_buttons", None),
            getattr(self, "key_bindings", None),
        )
        lines = lines[: height - 1]
        lines.extend([""] * max(0, height - 1 - len(lines)))
        lines.append(keys)
        cursor_offset = len(prompt_value) if self.secret_prompt else self.cursor
        cursor_column = min(width, len(prompt_prefix) + cursor_offset + 1)
        renderer = getattr(self, "renderer", None) or RichTuiRenderer(self.screen)
        self._last_screen_lines = list(lines[:height])
        renderer.render_screen(
            lines,
            width=width,
            height=height,
            cursor_row=cursor_row,
            cursor_column=cursor_column,
        )

    def _open_modal(self, modal: ModalState) -> None:
        modal.background = list(getattr(self, "_last_screen_lines", []))
        self.modal = modal

    def _render_modal(self, width: int, height: int) -> None:
        modal = self.modal
        if not modal:
            return
        settings_sized = modal.kind == "settings"
        maximum_width = modal.max_width or (130 if settings_sized else 100)
        maximum_height = modal.max_height or (36 if settings_sized else 30)
        geometry = adaptive_layout(width, height, settings=maximum_width > 100)
        body_rows = max(1, min(geometry.modal_height, maximum_height) - 7)
        content_width = max(24, min(geometry.modal_width, maximum_width) - 6)
        page = self._modal_page(modal, content_width=content_width)
        if modal.kind in {"project_create", "project_edit"}:
            selected_row = next((index for index, row in enumerate(page) if row.startswith("◆")), 0)
            if selected_row < modal.scroll or selected_row >= modal.scroll + max(1, body_rows - 1):
                modal.scroll = max(0, selected_row - max(0, body_rows - 2))
        maximum = max(0, len(page) - body_rows)
        modal.scroll = max(0, min(modal.scroll, maximum))
        visible = page[modal.scroll : modal.scroll + body_rows]
        self.renderer.render_modal(
            modal.background,
            title=(
                f"{modal.title} / MENU[{translate_label(modal.tabs[modal.tab_index])}]"
                f"{translate_label(' / EDITANDO') if modal.editing else ''}"
                if modal.kind in {"settings", "info"} and modal.tabs
                else modal.title
            ),
            tabs=[translate_label(label) for label in modal.tabs],
            selected_tab=modal.tab_index,
            body=visible,
            footer=modal.footer,
            width=width,
            height=height,
            max_width=maximum_width,
            max_height=maximum_height,
        )

    def _modal_page(self, modal: ModalState, content_width: int | None = None) -> list[str]:
        if modal.kind == "settings":
            if modal.tabs and modal.tabs[modal.tab_index] == "EXIT":
                return self._settings_exit_page(modal)
            available = content_width or 118
            return SettingsEditor.render_page(
                modal,
                description_width=max(24, available - 4),
                table_width=available,
            )
        if modal.kind in {"project_create", "project_edit"}:
            return self._project_create_page(modal, content_width or 100)
        if modal.kind == "info" and modal.tabs[modal.tab_index] != "Puertos":
            available = content_width or 88
            return [
                *SettingsEditor.render_page(
                    modal,
                    description_width=max(24, available - 4),
                    table_width=available,
                ),
                "",
                "  OBSERVACIONES Y DATOS REGISTRADOS",
                *modal.page,
            ]
        if modal.kind == "help" and modal.tab_index == 0:
            lines = []
            for index, entry in enumerate(modal.items):
                marker = "▶" if index == modal.selected else " "
                aliases = f" ({', '.join(entry.aliases)})" if entry.aliases else ""
                lines.append(f"{marker} {entry.name:<22}{aliases:<24} {entry.description}")
            return lines
        if (
            modal.kind in {"plugins", "projects", "commands", "remote_users", "project_close"}
            and modal.tab_index == 0
        ):
            lines = []
            for index, line in enumerate(modal.page):
                lines.append(("▶ " if index == modal.selected else "  ") + line)
            return lines
        return modal.page

    def show_history(self, selector: str | None = None) -> None:
        from lanctl.core.history import HistoryService

        target = selector or (
            (self.selected.device_id or self.selected.mac or self.selected.ip)
            if self.selected
            else None
        )
        try:
            self.history_events = HistoryService().query(
                None if target == "all" else target, limit=1000, reverse=True
            )
            self.history_index = 0
            self.view_state = "history"
            self.messages = [
                t(
                    "LANCTL.UI.MESSAGE.HISTORY_VALUE_EVENTS_ENTER_DETAILS_ESC_INVENTORY",
                    value0=f"{len(self.history_events)}",
                )
            ]
        except ValueError as error:
            self.messages = [str(error)]

    def show_command_history(self) -> None:
        entries = self.command_history or [t("LANCTL.UI.SCREEN.NO_COMMANDS_IN_THIS_SESSION")]
        self._open_modal(
            ModalState(
                kind="commands",
                title=t("LANCTL.UI.STATUS.COMMANDS"),
                tabs=[t("LANCTL.UI.TEXT.HISTORY")],
                pages=[list(entries)],
                selected=max(0, len(entries) - 1),
                footer=t("LANCTL.UI.SCREEN.SELECT_ENTER_RESTORE_ESC_CLOSE"),
            )
        )

    def show_help_modal(self) -> None:
        entries = _help_command_entries()
        self._open_modal(
            ModalState(
                kind="help",
                title=t("LANCTL.UI.PRESENTATION.HELP_TITLE"),
                tabs=[
                    t("LANCTL.UI.TEXT.COMMANDS"),
                    t("LANCTL.UI.TEXT.DETAILS_426234E7"),
                    t("LANCTL.UI.TEXT.KEYS"),
                ],
                pages=[
                    [],
                    _help_command_detail(entries[0])
                    if entries
                    else [t("LANCTL.UI.SCREEN.NO_COMMANDS_RECORDED")],
                    [
                        "NAVEGACIÓN",
                        t("LANCTL.UI.SCREEN.SWITCH_BETWEEN_COMMANDS_DETAILS_AND_KEYS"),
                        t("LANCTL.UI.SCREEN.SELECT_A_COMMAND_OR_SCROLL_CONTENT"),
                        t("LANCTL.UI.SCREEN.PGUP_PGDN_JUMP_TEN_COMMANDS_OR_LINES"),
                        t("LANCTL.UI.SCREEN.HOME_END_GO_TO_THE_FIRST_OR_LAST_COMMAND"),
                        t("LANCTL.UI.SCREEN.ENTER_OPEN_DETAILS_FOR_THE_SELECTED_COMMAND"),
                        t("LANCTL.UI.SCREEN.TAB_PREPARE_THE_SELECTED_COMMAND_AT_THE_PROMPT"),
                        t("LANCTL.UI.SCREEN.F1_ESC_CLOSE_THIS_WINDOW"),
                        "",
                        "ACCESOS RÁPIDOS DEL TUI",
                        t("LANCTL.UI.SCREEN.F2_COMPLETE_ELEMENT_INFORMATION"),
                        t("LANCTL.UI.SCREEN.F3_PING_THE_SELECTED_ELEMENT"),
                        t("LANCTL.UI.SCREEN.F5_REFRESH_AND_DISCOVER_THE_NETWORK"),
                        t("LANCTL.UI.SCREEN.F7_PLUGIN_MANAGER"),
                        t("LANCTL.UI.SCREEN.F9_PROJECT_MANAGER"),
                        t("LANCTL.UI.SCREEN.F12_SETTINGS_EDITOR"),
                        t("LANCTL.UI.SCREEN.CTRL_H_COMMAND_HISTORY"),
                        t("LANCTL.UI.SCREEN.CTRL_F_SEARCH_OR_FILTER_ELEMENTS"),
                        t("LANCTL.UI.SCREEN.CTRL_R_RELOAD_INVENTORY_WITHOUT_SCANNING"),
                        t("LANCTL.UI.SCREEN.CTRL_E_EDIT_THE_SELECTED_ELEMENT"),
                        t("LANCTL.UI.SCREEN.CTRL_G_MANAGE_GROUPS"),
                        t("LANCTL.UI.SCREEN.CTRL_P_OPEN_THE_PORTS_SECTION"),
                        t("LANCTL.UI.SCREEN.CTRL_O_OPEN_SSH_HTTP_TELNET_ACCESS"),
                        t("LANCTL.UI.SCREEN.CTRL_S_MANUALLY_SAVE_THE_PROJECT"),
                        t("LANCTL.UI.SCREEN.CTRL_D_QUERY_PENDING_CHANGES"),
                        t("LANCTL.UI.SCREEN.CTRL_X_J_COPY_LINE_OR_JSON"),
                        t("LANCTL.UI.SCREEN.CTRL_L_CLEAR_AND_FOCUS_THE_CONSOLE"),
                        t("LANCTL.UI.SCREEN.CTRL_Q_BEGIN_SAFE_CLOSE"),
                    ],
                ],
                items=entries,
                footer=t("LANCTL.UI.SCREEN.SELECT_ENTER_DETAILS_TAB_PREPARE_SECTION_F1_ESC_CLOSE"),
            )
        )

    def show_plugin_manager(self) -> None:
        try:
            from lanctl.core.plugins.manager import get_plugin_manager

            plugins = get_plugin_manager().list()
            self._open_modal(plugin_manager_modal(plugins))
        except (OSError, ValueError) as error:
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_LOAD_THE_PLUGIN_MANAGER_VALUE", value0=f"{error}")
            ]

    def show_project_manager(self) -> None:
        config = load_config()
        from lanctl.core.projects.catalog import ProjectCatalog
        from lanctl.core.projects.paths import default_project_directory

        configured = config.get("projectsDirectory")
        root = (
            Path(os.path.expandvars(str(configured))).expanduser()
            if configured
            else default_project_directory()
        )
        active = self.project_info.get("path", "") if self.project_info else ""
        try:
            projects = ProjectCatalog().refresh(root, active_path=active or None)
        except (OSError, sqlite3.DatabaseError) as error:
            from lanctl.core.errors import errors

            errors.from_exception(
                error,
                origin="LANCTL.Project.Catalog.Refresh",
                code="PROJECT.CATALOG.REFRESH_FAILED",
                level=24,
                print_output=False,
            )
            projects = []
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_UPDATE_PROJECTS_DB_VALUE", value0=f"{error}")
            ]
        self._open_modal(project_manager_modal(projects, active, root))

    def show_settings(self) -> None:
        config = load_config()
        key_bindings = normalize_key_bindings(config.get("tuiKeyBindings"))
        footer_buttons = normalize_footer_actions(config.get("tuiFooterButtons"))

        def text(key: str, fallback="") -> str:
            if key.startswith("tuiKey."):
                assigned = key_bindings[key.removeprefix("tuiKey.")]
                return assigned.replace("_", "+") if assigned else "None"
            if key == "tuiFooterButtons":
                return ",".join(footer_buttons)
            if key.startswith("tuiFooter."):
                return "on" if key.removeprefix("tuiFooter.") in footer_buttons else "off"
            if key.startswith("tuiColumn."):
                name = key.removeprefix("tuiColumn.")
                return str(config.get("tuiColumnWidths", DEFAULT_COLUMN_SPECS).get(name, ""))
            value = config.get(key, fallback)
            if isinstance(value, bool):
                return "on" if value else "off"
            if isinstance(value, list):
                return ",".join(str(item) for item in value)
            return "" if value is None else str(value)

        definitions = (
            (
                "GENERAL",
                "listColumns",
                t("LANCTL.UI.SCREEN.LIST_COLUMNS"),
                "--list-fields",
                "separadas por comas",
                t(
                    "LANCTL.UI.SCREEN.DEFINE_THE_COLUMNS_SHOWN_IN_THE_REGULAR_LIST_AND_TUI_INVENTORY_RESPECTING_THEIR_ORDER"
                ),
            ),
            (
                "GENERAL",
                "startupInterface",
                t("LANCTL.UI.SCREEN.LANCTL_STARTUP_INTERFACE"),
                "--startup-interface",
                "cli | tui | gui",
                t("LANCTL.UI.SCREEN.PREFERRED_INTERFACE_WHEN_STARTING_LANCTL_WITHOUT_ARGUMENTS"),
            ),
            (
                "GENERAL",
                "closeGuiOnLaunch",
                "Cerrar GUI al abrir launcher",
                "--close-gui-on-launch",
                "on | off",
                t("LANCTL.UI.SCREEN.CLOSE_LANCTL_AFTER_CONFIRMING_THAT_THE_OTHER_GUI_IS_AVAILABLE"),
            ),
            (
                "APARIENCIA",
                "tuiPanelLayout",
                t("LANCTL.UI.SCREEN.CLI_POSITION"),
                "--tui-layout",
                "cli.top | cli.bottom",
                t(
                    "LANCTL.UI.SCREEN.PLACE_THE_CLI_PROMPT_AND_OUTPUT_ABOVE_OR_BELOW_THE_LISTELEMENT_WINDOW"
                ),
            ),
            (
                "APARIENCIA",
                "tuiCliHeightPercent",
                t("LANCTL.UI.SCREEN.CLI_PROPORTION"),
                "--tui-cli-percent",
                "15-75 %",
                t(
                    "LANCTL.UI.SCREEN.VERTICAL_PERCENTAGE_RESERVED_FOR_CLI_LISTELEMENT_ALWAYS_RETAINS_AT_LEAST_25_OF_ROWS"
                ),
            ),
            *tuple(
                (
                    "COLUMNAS",
                    f"tuiColumn.{name}",
                    name,
                    "--tui-column",
                    "caracteres" if name in {"IP", "MAC"} else "peso %",
                    (
                        t(
                            "LANCTL.UI.MESSAGE.FIXED_WIDTH_OF_VALUE_THIS_COLUMN_RETAINS_ALL_ITS_CHARACTERS",
                            value0=f"{name}",
                        )
                        if name in {"IP", "MAC"}
                        else t(
                            "LANCTL.UI.MESSAGE.RELATIVE_WEIGHT_OF_VALUE_LANCTL_APPLIES_ITS_MINIMUM_AND_MAXIMUM_BOUNDS_AUTOMATICALLY",
                            value0=f"{name}",
                        )
                    ),
                )
                for name in DEFAULT_COLUMN_SPECS
            ),
            (
                "RED",
                "range",
                t("LANCTL.UI.TEXT.NETWORK_RANGE"),
                "-range",
                t("LANCTL.UI.SCREEN.CIDR_OR_EMPTY"),
                t(
                    "LANCTL.UI.SCREEN.IPV4_NETWORK_LANCTL_WILL_ANALYZE_BY_DEFAULT_LEAVE_EMPTY_TO_DETECT_THE_NETWORK_FROM_THE_LOCAL_IN"
                ),
            ),
            (
                "RED",
                "dhcpRange",
                t("LANCTL.UI.TEXT.DHCP_RANGE"),
                "--dhcp-range",
                "INICIO-FIN u off",
                t(
                    "LANCTL.UI.SCREEN.ADDRESS_BOUNDS_DYNAMICALLY_ASSIGNED_BY_THE_DHCP_SERVER_USED_TO_VISUALLY_SEPARATE_THE_INVENTORY"
                ),
            ),
            (
                "RED",
                "discovery",
                "Descubrimiento",
                "--discovery",
                "icmp | arp | hybrid",
                t(
                    "LANCTL.UI.SCREEN.BASE_DISCOVERY_METHOD_ICMP_CHECKS_RESPONSES_ARP_QUERIES_NEIGHBORS_AND_HYBRID_COMBINES_BOTH"
                ),
            ),
            (
                "ESCANEO",
                "scanProfile",
                t("LANCTL.UI.TEXT.SCAN_PROFILE"),
                "--scan-profile",
                "fast | normal | accurate",
                t(
                    "LANCTL.UI.SCREEN.BALANCE_SPEED_AND_DEPTH_ACCURATE_PERFORMS_MORE_CHECKS_AND_MAY_TAKE_CONSIDERABLY_LONGER"
                ),
            ),
            (
                "ESCANEO",
                "scanOrder",
                t("LANCTL.UI.TEXT.SCAN_ORDER"),
                "--scan-order",
                "ascending | descending | random",
                t("LANCTL.UI.SCREEN.ORDER_IN_WHICH_RANGE_ADDRESSES_ARE_PROBED_DURING_DISCOVERY"),
            ),
            (
                "ESCANEO",
                "workers",
                "Workers",
                "--workers",
                "entero positivo",
                t(
                    "LANCTL.UI.SCREEN.MAXIMUM_CONCURRENT_OPERATIONS_HIGHER_VALUES_SPEED_UP_SCANNING_BUT_CONSUME_MORE_RESOURCES"
                ),
            ),
            (
                "ESCANEO",
                "timeout",
                "Timeout",
                "--timeout",
                "segundos",
                t(
                    "LANCTL.UI.SCREEN.MAXIMUM_TIMEOUT_PER_NETWORK_OPERATION_BEFORE_CONSIDERING_IT_UNANSWERED"
                ),
            ),
            (
                "ESCANEO",
                "maxHosts",
                t("LANCTL.UI.SCREEN.MAXIMUM_HOSTS"),
                "--max-hosts",
                "entero positivo",
                t(
                    "LANCTL.UI.SCREEN.SAFETY_LIMIT_TO_PREVENT_ACCIDENTAL_SCANS_OF_EXCESSIVELY_LARGE_NETWORKS"
                ),
            ),
            (
                "ESCANEO",
                "progress",
                t("LANCTL.UI.SCREEN.SHOW_PROGRESS"),
                "--progress",
                "on | off",
                t("LANCTL.UI.SCREEN.SHOW_OR_HIDE_THE_PROGRESS_BAR_DURING_INTERACTIVE_SCANS"),
            ),
            (
                "ESCANEO",
                "serviceIdentification",
                t("LANCTL.UI.TEXT.IDENTIFY_SERVICES"),
                "--service-identification",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.TRY_TO_RECOGNIZE_SERVICES_AND_PROTOCOLS_EXPOSED_BY_DISCOVERED_DEVICES"
                ),
            ),
            (
                "ESCANEO",
                "disconnectedRetention",
                t("LANCTL.UI.SCREEN.DISCONNECTED_RETENTION"),
                "--disconnected-retention",
                "permanent | session | forget",
                t(
                    "LANCTL.UI.SCREEN.DECIDE_WHETHER_ABSENT_ELEMENTS_ARE_ALWAYS_RETAINED_RETAINED_ONLY_DURING_THE_SESSION_OR_FORGOTTE"
                ),
            ),
            (
                "ESCANEO",
                "disconnectedRetentionTarget",
                t("LANCTL.UI.SCREEN.RETENTION_TARGET"),
                "--disconnected-target",
                "unconfirmed | all",
                t(
                    "LANCTL.UI.SCREEN.LIMIT_THE_RULE_TO_UNRECOGNIZED_CNF_X_ELEMENTS_OR_APPLY_IT_TO_ANY_DISCONNECTED_ELEMENT"
                ),
            ),
            (
                "ESCANEO",
                "disconnectedRetentionScope",
                t("LANCTL.UI.SCREEN.RETENTION_RANGE"),
                "--disconnected-scope",
                "all | dhcp",
                t(
                    "LANCTL.UI.SCREEN.APPLY_THE_RULE_TO_THE_ENTIRE_NETWORK_OR_ONLY_ADDRESSES_WITHIN_THE_CONFIGURED_DHCP_RANGE"
                ),
            ),
            (
                "PROYECTOS",
                "projectsDirectory",
                t("LANCTL.UI.TEXT.PROJECT_DIRECTORY"),
                "--projects-directory",
                "ruta | auto",
                t(
                    "LANCTL.UI.SCREEN.DEFAULT_FOLDER_FOR_VLF_PROJECTS_AUTO_USES_THE_CURRENT_USER_S_DOCUMENTS_LANCTL"
                ),
            ),
            (
                "PROYECTOS",
                "projectSaveMode",
                t("LANCTL.UI.TEXT.SAVE_MODE"),
                "--save-mode",
                "SaveMode | list",
                t(
                    "LANCTL.UI.SCREEN.POLICY_DECIDING_WHEN_THE_ACTIVE_WORKSPACE_SYNCHRONIZES_WITH_ITS_VLF_PROJECT_FILE"
                ),
            ),
            (
                "PROYECTOS",
                "projectSaveIntervalMinutes",
                t("LANCTL.UI.SCREEN.SAVE_INTERVAL"),
                "--save-interval",
                "minutos",
                t("LANCTL.UI.SCREEN.MINUTES_BETWEEN_SAVES_WHEN_SAVEMODE_IS_AUTOMATIC_TIMETOSAVE"),
            ),
            (
                "AVANZADO",
                "cliPromptSaveOnCommandExit",
                t("LANCTL.UI.SCREEN.ASK_TO_SAVE_PER_COMMAND"),
                "--cli-exit-save-prompt",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.ASK_WHETHER_TO_SAVE_AFTER_EACH_CMD_COMMAND_DISABLING_AVOIDS_BLOCKING_SCRIPTS_AND_SEQUENTIAL_COM"
                ),
            ),
            (
                "AVANZADO",
                "cliCommandChaining",
                t("LANCTL.UI.SCREEN.CHAIN_CLI_COMMANDS"),
                "--cli-command-chaining",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.ALLOW_MULTIPLE_COMMANDS_ON_ONE_INTERACTIVE_CLI_LINE_SEPARATED_BY_SEMICOLONS"
                ),
            ),
            (
                "ALMACENAMIENTO",
                "database",
                t("LANCTL.UI.SCREEN.ELEMENT_DATABASE"),
                "--database",
                "ruta",
                "Archivo JSON que conserva el inventario de dispositivos, identidades, estados y datos descubiertos.",
            ),
            (
                "ALMACENAMIENTO",
                "physicalDatabase",
                t("LANCTL.UI.SCREEN.LANWIRE_PHYSICAL_DATABASE"),
                "--physical-database",
                "ruta SQLite",
                t(
                    "LANCTL.UI.SCREEN.PHYSICAL_PHYSICAL_IDF_DB_DATABASE_MANAGED_BY_LANWIRE_NEVER_MIXED_WITH_OR_OPENED_AS_A_JSON_INVEN"
                ),
            ),
            (
                "ALMACENAMIENTO",
                "groups",
                t("LANCTL.UI.SCREEN.GROUP_DATABASE"),
                "--groups",
                "ruta",
                t(
                    "LANCTL.UI.SCREEN.FILE_CONTAINING_GROUPS_AND_THEIR_RELATIONSHIPS_WITH_INVENTORY_ELEMENTS"
                ),
            ),
            (
                "LOGS",
                "log",
                t("LANCTL.UI.SCREEN.LOG_DIRECTORY"),
                "--log",
                "ruta",
                t(
                    "LANCTL.UI.SCREEN.DIRECTORY_WHERE_LANCTL_RECORDS_COMMANDS_SCANS_CHANGES_PLUGINS_RESULTS_AND_ERRORS"
                ),
            ),
            (
                "LOGS",
                "logCleanupEnabled",
                t("LANCTL.UI.SCREEN.LOG_CLEANUP"),
                "--log-cleanup",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.ENABLE_AUTOMATIC_DELETION_OF_LOGS_OLDER_THAN_THE_CONFIGURED_RETENTION_PERIOD"
                ),
            ),
            (
                "LOGS",
                "logRetentionDays",
                t("LANCTL.UI.SCREEN.LOG_RETENTION"),
                "--log-retention-days",
                t("LANCTL.UI.SCREEN.DAYS"),
                t(
                    "LANCTL.UI.SCREEN.NUMBER_OF_DAYS_LOG_FILES_ARE_RETAINED_BEFORE_THEY_MAY_BE_DELETED"
                ),
            ),
            (
                "LOGS",
                "errorLogLevel",
                t("LANCTL.UI.SCREEN.MINIMUM_ERROR_LEVEL"),
                "--error-log-level",
                "entero 1-59",
                t(
                    "LANCTL.UI.SCREEN.RECORD_EVENTS_AT_THIS_LEVEL_OR_ABOVE_USE_VALUES_BELOW_20_FOR_DETAILED_DIAGNOSTICS"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessEnabled",
                "Acceso SSH remoto",
                "--remote-access",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.ENABLE_LANCTL_S_RESTRICTED_SSH_BACKEND_DOES_NOT_GRANT_AN_OPERATING_SYSTEM_SHELL"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessBind",
                "IP de enlace",
                "--remote-bind",
                "IPv4 local",
                t("LANCTL.UI.SCREEN.LAN_INTERFACE_ADDRESS_WHERE_THE_REMOTE_SSH_SERVER_LISTENS"),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessCidr",
                t("LANCTL.UI.SCREEN.ALLOWED_NETWORK"),
                "--remote-cidr",
                "CIDR",
                "Única red de origen autorizada para establecer conexiones con el backend.",
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessPort",
                "Puerto SSH",
                "--remote-port",
                "1-65535",
                t(
                    "LANCTL.UI.SCREEN.RESTRICTED_SSH_SERVER_TCP_PORT_RECOMMENDED_VALUE_IS_2222_TO_AVOID_CONFLICTING_WITH_OPENSSH"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessPasswordAuthentication",
                t("LANCTL.UI.SCREEN.PASSWORD_AUTHENTICATION"),
                "--remote-password-auth",
                "on | off",
                t(
                    "LANCTL.UI.SCREEN.ALLOW_PASSWORDS_IN_ADDITION_TO_PUBLIC_KEYS_KEEPING_THIS_DISABLED_IS_RECOMMENDED_FOR_SECURITY"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessBackend",
                t("LANCTL.UI.SCREEN.PERSISTENT_BACKEND"),
                "--remote-backend",
                "service | user",
                t(
                    "LANCTL.UI.SCREEN.SERVICE_STAYS_ACTIVE_WITHOUT_OPENING_LANCTL_USER_ALLOWS_VISIBLE_WINDOWS_IN_THE_ADMINISTRATOR_S_"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessForcedView",
                t("LANCTL.UI.SCREEN.DEFAULT_FORCED_VIEW"),
                "--remote-forced-view",
                t("LANCTL.UI.SCREEN.OFF_GUI_TUI_MENU"),
                t(
                    "LANCTL.UI.SCREEN.VIEW_THE_REMOTE_ADMINISTRATOR_MAY_REQUEST_THROUGH_ROOT_FORCED_VIEW"
                ),
            ),
            (
                "REMOTE ACCESS",
                "remoteAccessUsers",
                t("LANCTL.UI.SCREEN.REMOTE_USERS"),
                "",
                t("LANCTL.UI.SCREEN.ENTER_MANAGE"),
                t(
                    "LANCTL.UI.SCREEN.OPEN_THE_SECURE_SSH_USER_LIST_CREATE_ACCOUNTS_CHANGE_PASSWORDS_ACCESS_LEVELS_ENABLE_OR_DELETE_U"
                ),
            ),
            *(
                (
                    "TECLADO",
                    f"tuiKey.{action}",
                    label,
                    "--tui-key",
                    "tecla disponible",
                    description,
                )
                for action, label, description in (
                    (
                        "help",
                        t("LANCTL.UI.TEXT.HELP"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_HIERARCHICAL_TUI_HELP"),
                    ),
                    (
                        "info",
                        t("LANCTL.COMMON.ACTION.INFO"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_SELECTED_ELEMENT_INFORMATION"),
                    ),
                    ("ping", "Ping", t("LANCTL.UI.SCREEN.SHORTCUT_PINGING_THE_SELECTED_ELEMENT")),
                    (
                        "refresh",
                        t("LANCTL.UI.TEXT.REFRESH"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_REDISCOVERING_NETWORK_ELEMENTS"),
                    ),
                    (
                        "plugins",
                        "Plugins",
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_PLUGIN_MANAGER"),
                    ),
                    (
                        "projects",
                        t("LANCTL.UI.TEXT.PROJECTS"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_PROJECT_MANAGER"),
                    ),
                    (
                        "settings",
                        t("LANCTL.UI.TEXT.SETTINGS_74A883A0"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THIS_SETTINGS_WINDOW"),
                    ),
                    (
                        "history",
                        t("LANCTL.UI.TEXT.HISTORY"),
                        t("LANCTL.UI.SCREEN.SHORTCUT_OPENING_COMMAND_HISTORY"),
                    ),
                    (
                        "search",
                        t("LANCTL.INVENTORY.MANUAL.SEARCH"),
                        t("LANCTL.UI.SCREEN.PREPARE_ELEMENT_SEARCH_OR_FILTERING"),
                    ),
                    (
                        "reload",
                        t("LANCTL.COMMON.ACTION.RELOAD"),
                        t(
                            "LANCTL.UI.SCREEN.RELOAD_THE_SAVED_INVENTORY_WITHOUT_SCANNING_THE_NETWORK"
                        ),
                    ),
                    (
                        "edit",
                        t("LANCTL.UI.TEXT.EDIT_ELEMENT"),
                        t("LANCTL.UI.SCREEN.PREPARE_EDITING_THE_SELECTED_ELEMENT"),
                    ),
                    (
                        "groups",
                        t("LANCTL.UI.TEXT.MANAGE_GROUPS"),
                        t("LANCTL.UI.SCREEN.PREPARE_INVENTORY_GROUP_MANAGEMENT"),
                    ),
                    (
                        "ports",
                        t("LANCTL.UI.TEXT.PORTS"),
                        t("LANCTL.UI.SCREEN.OPEN_SELECTED_ELEMENT_PORTS_DIRECTLY"),
                    ),
                    (
                        "open",
                        t("LANCTL.UI.TEXT.OPEN_ACCESS"),
                        t("LANCTL.UI.SCREEN.PREPARE_SSH_HTTP_OR_ANOTHER_PROTOCOL_CONNECTION"),
                    ),
                    (
                        "save",
                        t("LANCTL.UI.TEXT.SAVE_PROJECT"),
                        t("LANCTL.UI.SCREEN.MANUALLY_SAVE_THE_ACTIVE_PROJECT"),
                    ),
                    (
                        "differences",
                        t("LANCTL.UI.TEXT.PENDING_CHANGES"),
                        t(
                            "LANCTL.UI.SCREEN.INDICATE_WHETHER_THE_ACTIVE_PROJECT_HAS_UNSAVED_CHANGES"
                        ),
                    ),
                    (
                        "copyLine",
                        t("LANCTL.UI.TEXT.COPY_LINE"),
                        t("LANCTL.UI.SCREEN.COPY_THE_ENTIRE_SELECTED_ROW_AS_TAB_SEPARATED_TEXT"),
                    ),
                    (
                        "copyJson",
                        t("LANCTL.UI.TEXT.COPY_JSON"),
                        t("LANCTL.UI.SCREEN.COPY_THE_MAIN_SELECTION_FIELDS_AS_JSON"),
                    ),
                    (
                        "console",
                        t("LANCTL.UI.TEXT.CONSOLE"),
                        t("LANCTL.UI.SCREEN.CLEAR_OUTPUT_AND_RETURN_FOCUS_TO_THE_TUI_PROMPT"),
                    ),
                    (
                        "quit",
                        t("LANCTL.UI.TEXT.SAFE_CLOSE"),
                        t("LANCTL.UI.SCREEN.BEGIN_SAFE_LANIP_CLOSE"),
                    ),
                    (
                        "deviceHistory",
                        t("LANCTL.UI.TEXT.DEVICE_HISTORY"),
                        t("LANCTL.UI.SCREEN.OPEN_EVENTS_FOR_THE_SELECTED_ELEMENT"),
                    ),
                    (
                        "scanSelected",
                        t("LANCTL.UI.TEXT.SCAN_DEVICE"),
                        t(
                            "LANCTL.UI.SCREEN.PREPARE_AN_INDIVIDUAL_ANALYSIS_OF_THE_SELECTED_ELEMENT"
                        ),
                    ),
                    (
                        "filterActive",
                        t("LANCTL.UI.TEXT.FILTER_ACTIVE"),
                        t("LANCTL.UI.SCREEN.SHOW_ONLY_ACTIVE_ELEMENTS_FROM_THE_LAST_SCAN"),
                    ),
                    (
                        "filterDisconnected",
                        t("LANCTL.UI.TEXT.FILTER_DISCONNECTED"),
                        t("LANCTL.UI.SCREEN.SHOW_UNDETECTED_ELEMENTS_FROM_THE_LAST_SCAN"),
                    ),
                    (
                        "filterAll",
                        t("LANCTL.UI.TEXT.SHOW_ALL"),
                        t("LANCTL.UI.SCREEN.CLEAR_THE_CURRENT_INVENTORY_FILTER"),
                    ),
                    (
                        "ssh",
                        "SSH",
                        t("LANCTL.UI.SCREEN.PREPARE_AN_SSH_CONNECTION_TO_THE_SELECTED_ELEMENT"),
                    ),
                    (
                        "terminal",
                        t("LANCTL.UI.TEXT.DEVICE_TERMINAL"),
                        t(
                            "LANCTL.UI.SCREEN.PREPARE_THE_CONFIGURED_TERMINAL_FOR_THE_SELECTED_ELEMENT"
                        ),
                    ),
                    (
                        "credentials",
                        t("LANCTL.UI.TEXT.CREDENTIALS"),
                        t(
                            "LANCTL.UI.SCREEN.PREPARE_CREDENTIAL_MANAGEMENT_FOR_THE_SELECTED_ELEMENT"
                        ),
                    ),
                    (
                        "wakeOnLan",
                        "Wake-on-LAN",
                        t("LANCTL.UI.SCREEN.PREPARE_A_WAKE_ON_LAN_ACTION_FOR_THE_SELECTED_ELEMENT"),
                    ),
                    (
                        "copyIp",
                        t("LANCTL.UI.TEXT.COPY_IP"),
                        t("LANCTL.UI.SCREEN.COPY_ONLY_THE_SELECTED_IP_ADDRESS"),
                    ),
                    (
                        "copyMac",
                        t("LANCTL.UI.TEXT.COPY_MAC"),
                        t("LANCTL.UI.SCREEN.COPY_ONLY_THE_SELECTED_MAC_ADDRESS"),
                    ),
                    (
                        "projectStatus",
                        t("LANCTL.UI.TEXT.PROJECT_STATUS"),
                        t("LANCTL.UI.SCREEN.SHOW_ACTIVE_PROJECT_STATE_AND_POLICY"),
                    ),
                )
            ),
            *(
                (
                    "TECLADO",
                    f"tuiFooter.{action}",
                    t("LANCTL.UI.DETAIL.SHOW_VALUE", value0=f"{label}"),
                    "--tui-footer-button",
                    "on | off",
                    t(
                        "LANCTL.UI.SCREEN.SHOW_OR_HIDE_THIS_HELP_BUTTON_ON_THE_LAST_TUI_LINE_ITS_ACTION_REMAINS_AVAILABLE"
                    ),
                )
                for action, label in (
                    ("help", t("LANCTL.UI.TEXT.HELP")),
                    ("info", t("LANCTL.COMMON.ACTION.INFO")),
                    ("ping", "Ping"),
                    ("refresh", t("LANCTL.UI.TEXT.REFRESH")),
                    ("plugins", "Plugins"),
                    ("projects", t("LANCTL.UI.TEXT.PROJECTS")),
                    ("settings", t("LANCTL.UI.TEXT.SETTINGS_74A883A0")),
                    ("history", t("LANCTL.UI.TEXT.HISTORY")),
                    ("search", t("LANCTL.INVENTORY.MANUAL.SEARCH")),
                    ("reload", t("LANCTL.COMMON.ACTION.RELOAD")),
                    ("edit", t("LANCTL.UI.TEXT.EDIT")),
                    ("groups", t("LANCTL.UI.TEXT.GROUPS")),
                    ("ports", t("LANCTL.UI.TEXT.PORTS")),
                    ("open", t("LANCTL.UI.TEXT.OPEN_ACCESS")),
                    ("save", t("LANCTL.UI.TEXT.SAVE")),
                    ("differences", t("LANCTL.UI.TEXT.CHANGES")),
                    ("copyLine", t("LANCTL.UI.TEXT.COPY_LINE")),
                    ("copyJson", t("LANCTL.UI.TEXT.COPY_JSON")),
                    ("console", t("LANCTL.UI.TEXT.CONSOLE")),
                    ("quit", t("LANCTL.UI.TEXT.SAFE_CLOSE")),
                    ("deviceHistory", t("LANCTL.UI.SCREEN.ELEMENT_HISTORY")),
                    ("scanSelected", t("LANCTL.UI.TEXT.SCAN_DEVICE")),
                    ("filterActive", t("LANCTL.UI.SCREEN.ACTIVE_ONLY")),
                    ("filterDisconnected", "Desconectados"),
                    ("filterAll", t("LANCTL.UI.TEXT.SHOW_ALL")),
                    ("ssh", "SSH"),
                    ("terminal", "Terminal"),
                    ("credentials", t("LANCTL.UI.TEXT.CREDENTIALS")),
                    ("wakeOnLan", "Wake-on-LAN"),
                    ("copyIp", t("LANCTL.UI.TEXT.COPY_IP")),
                    ("copyMac", t("LANCTL.UI.TEXT.COPY_MAC")),
                    ("projectStatus", t("LANCTL.UI.SCREEN.PROJECT_STATE")),
                    ("select", t("LANCTL.UI.TEXT.SELECT")),
                    ("execute", t("LANCTL.UI.TEXT.EXECUTE")),
                    ("exit", t("LANCTL.UI.TEXT.QUIT")),
                )
                if action in FOOTER_ACTIONS
            ),
            *tuple(
                ("ESCANEO", key, t(label), option, hint, t(description))
                for key, label, option, hint, description in (
                    (
                        "echoScan",
                        "LANCTL.ECHO.SETTINGS.ENABLED",
                        "--echo-scan",
                        "on | off",
                        "LANCTL.ECHO.HELP.ENABLED",
                    ),
                    (
                        "echoBroadcast",
                        "LANCTL.ECHO.SETTINGS.BROADCAST",
                        "--echo-broadcast",
                        "on | off",
                        "LANCTL.ECHO.HELP.BROADCAST",
                    ),
                    (
                        "echoPort",
                        "LANCTL.ECHO.SETTINGS.PORT",
                        "--echo-port",
                        "1-65535",
                        "LANCTL.ECHO.HELP.PORT",
                    ),
                    (
                        "echoTimeout",
                        "LANCTL.ECHO.SETTINGS.TIMEOUT",
                        "--echo-timeout",
                        "0.1-10",
                        "LANCTL.ECHO.HELP.TIMEOUT",
                    ),
                    (
                        "echoAttempts",
                        "LANCTL.ECHO.SETTINGS.ATTEMPTS",
                        "--echo-attempts",
                        "1-5",
                        "LANCTL.ECHO.HELP.ATTEMPTS",
                    ),
                )
            ),
        )
        fields = []
        for section, key, label, option, hint, description in definitions:
            # En TECLADO la asignación y la visibilidad son dos columnas de una
            # misma acción, no dos variables visuales independientes.
            if key.startswith("tuiFooter."):
                action = key.removeprefix("tuiFooter.")
                fixed_keys = {"select": "↑/↓", "execute": "Enter", "exit": "Esc"}
                if action not in fixed_keys:
                    continue
                visible = "ON" if action in footer_buttons else "OFF"
                fields.append(
                    SettingField(
                        f"tuiFixed.{action}",
                        label.removeprefix("Mostrar "),
                        "--tui-footer-button",
                        fixed_keys[action],
                        fixed_keys[action],
                        "tecla fija",
                        section,
                        description,
                        visible=visible,
                        original_visible=visible,
                    )
                )
                continue
            value = t("LANCTL.UI.SCREEN.OPEN_LIST") if key == "remoteAccessUsers" else text(key)
            visible = None
            if key.startswith("tuiKey."):
                action = key.removeprefix("tuiKey.")
                visible = "ON" if action in footer_buttons else "OFF"
            fields.append(
                SettingField(
                    key,
                    label,
                    option,
                    value,
                    value,
                    hint,
                    section,
                    description,
                    visible=visible,
                    original_visible=visible,
                )
            )
        from lanctl.apps.suite.settings import form_preference_visible
        from lanctl.core.settings_policy import SettingsContext

        fields = [
            field
            for field in fields
            if field.key == "remoteAccessUsers"  # Dedicated authorized user manager.
            or form_preference_visible(SettingsContext("tui"), field.key)
        ]
        from lanctl.core.projects.save_policy import available_save_modes

        choices = {
            "startupInterface": ("cli", "tui", "gui"),
            "closeGuiOnLaunch": ("on", "off"),
            "discovery": ("icmp", "arp", "hybrid"),
            "scanProfile": ("fast", "normal", "accurate"),
            "scanOrder": ("ascending", "descending", "random"),
            "progress": ("on", "off"),
            "serviceIdentification": ("on", "off"),
            "disconnectedRetention": ("permanent", "session", "forget"),
            "disconnectedRetentionTarget": ("unconfirmed", "all"),
            "disconnectedRetentionScope": ("all", "dhcp"),
            "projectSaveMode": tuple(item.mode for item in available_save_modes()),
            "cliPromptSaveOnCommandExit": ("on", "off"),
            "cliCommandChaining": ("on", "off"),
            "logCleanupEnabled": ("on", "off"),
            "remoteAccessEnabled": ("on", "off"),
            "remoteAccessPasswordAuthentication": ("on", "off"),
            "remoteAccessBackend": ("service", "user"),
            "remoteAccessForcedView": ("off", "gui", "tui", "plugins", "projects", "settings"),
            "tuiPanelLayout": ("cli.bottom", "cli.top"),
        }
        for field in fields:
            field.choices = choices.get(field.key, ())
            if field.key.startswith("tuiKey."):
                field.choices = (
                    "None",
                    *(key.replace("_", "+") for key in CONFIGURABLE_TUI_KEYS),
                )
            elif field.key.startswith("tuiFooter."):
                field.choices = ("on", "off")
        tabs = [
            "GENERAL",
            "APARIENCIA",
            "COLUMNAS",
            "RED",
            "ESCANEO",
            "PROYECTOS",
            "ALMACENAMIENTO",
            "TECLADO",
            "LOGS",
            "REMOTE ACCESS",
            "EXIT",
        ]
        self._open_modal(
            ModalState(
                kind="settings",
                title=t("LANCTL.UI.PRESENTATION.SETTINGS_TITLE"),
                tabs=tabs,
                pages=[[] for _ in tabs],
                items=fields,
                footer=t("LANCTL.UI.SCREEN.MENU_SETTING_TAB_EDIT_ESC_EXIT"),
            )
        )

    @staticmethod
    def _settings_exit_page(modal: ModalState) -> list[str]:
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

    def _open_settings_exit(self, modal: ModalState) -> None:
        if modal.editing:
            return
        modal.tab_selections[-1] = modal.tab_index
        modal.tab_index = modal.tabs.index("EXIT")
        modal.selected = 0
        modal.scroll = 0
        modal.footer = t("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_BACK")

    def _leave_settings_exit(self, modal: ModalState) -> None:
        previous = modal.tab_selections.get(-1, max(0, modal.tab_index - 1))
        modal.tab_index = min(previous, max(0, len(modal.tabs) - 2))
        indices = self._settings_field_indices(modal)
        remembered = modal.tab_selections.get(modal.tab_index)
        modal.selected = remembered if remembered in indices else (indices[0] if indices else 0)
        modal.scroll = 0
        modal.footer = t("LANCTL.UI.SCREEN.MENU_SETTING_TAB_EDIT_ESC_EXIT")

    def _handle_settings_exit_key(self, modal: ModalState, key: str) -> None:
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

    def _remote_access_capture(self, arguments: list[str]) -> tuple[int, str]:
        """Ejecuta una acción de acceso sin dejar cambiado el ámbito del proceso TUI."""

        scope = str(load_config().get("remoteAccessBackend", "service")).casefold()
        previous = os.environ.get("LANCTL_DATA_SCOPE")
        try:
            return self._capture(["access", *arguments, "--scope", scope])
        finally:
            if previous is None:
                os.environ.pop("LANCTL_DATA_SCOPE", None)
            else:
                os.environ["LANCTL_DATA_SCOPE"] = previous

    def show_remote_users(self) -> None:
        result, output = self._remote_access_capture(["user", "list"])
        if result:
            self.messages = _clean_tui_output(output) or [
                t("LANCTL.UI.SCREEN.COULD_NOT_OPEN_THE_USER_STORE")
            ]
            return
        try:
            users = json.loads(output)
        except json.JSONDecodeError:
            users = []
        rows = [
            f"{user['username']:<24} {','.join(user.get('roles', [])):<18} "
            f"{'ACTIVO' if user.get('enabled') else 'DESACTIVADO':<12} "
            f"{'CONFIGURADA' if user.get('passwordConfigured') else 'CLAVE/OTRO'}"
            for user in users
        ]
        if not rows:
            rows = [t("LANCTL.UI.SCREEN.NO_REMOTE_USERS_PRESS_N_TO_CREATE_THE_FIRST_ONE")]
        self._open_modal(
            ModalState(
                kind="remote_users",
                title=t("LANCTL.UI.STATUS.REMOTE_ACCESS_USERS"),
                tabs=["Usuario / nivel de acceso"],
                pages=[rows],
                items=users,
                footer=t(
                    "LANCTL.UI.SCREEN.N_NEW_P_PASSWORD_R_ROLE_E_ENABLE_DISABLE_DELETE_REMOVE_ESC_BACK"
                ),
            )
        )

    def _read_text(self, prompt: str) -> str:
        """Lee texto visible reutilizando la fila de entrada reservada del TUI."""

        read_key = self._dialog_key_reader()

        characters: list[str] = []
        try:
            while True:
                self.secret_prompt = prompt.strip() + " " + "".join(characters)
                self.render()
                key = read_key()
                if key == "ENTER":
                    return "".join(characters).strip()
                if key == "ESC":
                    return ""
                if key == "BACKSPACE":
                    if characters:
                        characters.pop()
                    continue
                if key == "DELETE":
                    characters.clear()
                    continue
                if len(key) == 1 and key.isprintable():
                    characters.append(key)
        finally:
            self.secret_prompt = ""
            self.render()

    def _begin_close(self) -> None:
        """Cierra directamente o solicita una decisión dentro del TUI."""

        from lanctl.core.projects.save_policy import (
            SaveMode,
            normalize_save_mode,
            workspace_is_dirty,
        )

        settings = load_config()
        mode = normalize_save_mode(str(settings.get("projectSaveMode", SaveMode.MANUAL.value)))
        active = str(settings.get("activeProject") or "").strip()
        if (
            mode != SaveMode.MANUAL_CLOSE_CONSULT.value
            or not active
            or not workspace_is_dirty(settings)
        ):
            self.running = False
            return
        self._open_modal(
            ModalState(
                kind="project_close",
                title=t("LANCTL.UI.STATUS.UNSAVED_CHANGES"),
                tabs=[t("LANCTL.UI.SCREEN.CLOSE_PROJECT")],
                pages=[
                    [
                        t("LANCTL.UI.SCREEN.SAVE_MODIFICATIONS_AND_CLOSE"),
                        t("LANCTL.UI.SCREEN.DISCARD_MODIFICATIONS_AND_CLOSE"),
                    ]
                ],
                items=["save", "discard"],
                footer=t("LANCTL.UI.SCREEN.OR_SELECT_ENTER_CONFIRM_ESC_CANCEL"),
            )
        )

    def _command_history_lines(self, width: int, height: int) -> list[str]:
        if not self.command_history:
            return [t("LANCTL.UI.SCREEN.NO_COMMANDS_IN_THIS_SESSION_E75794C2")]
        height = max(1, height)
        if self.command_history_index < self.command_history_scroll:
            self.command_history_scroll = self.command_history_index
        elif self.command_history_index >= self.command_history_scroll + height:
            self.command_history_scroll = self.command_history_index - height + 1
        maximum = max(0, len(self.command_history) - height)
        self.command_history_scroll = max(0, min(self.command_history_scroll, maximum))
        rows = []
        end = min(len(self.command_history), self.command_history_scroll + height)
        for index in range(self.command_history_scroll, end):
            marker = "▶" if index == self.command_history_index else " "
            rows.append(f"{marker} {index + 1:>4} | {self.command_history[index]}")
        return [fit_text(row, width) for row in rows]

    def _history_lines(self, width: int, height: int) -> list[str]:
        rows = []
        for index, event in enumerate(self.history_events[:height]):
            marker = "▶" if index == self.history_index else " "
            label = event.device.label if event.device else "LAN"
            rows.append(
                f"{marker} {event.timestamp[:19]} | {label} | {event.type} | {event.summary}"
            )
        return [fit_text(line, width) for line in rows] or [t("LANCTL.UI.SCREEN.NO_EVENTS")]

    def show_history_detail(self) -> None:
        if not self.history_events:
            return
        event = self.history_events[self.history_index]
        device = event.device
        self.detail_lines = [
            t("LANCTL.UI.DETAIL.TYPE_VALUE", value0=f"{event.type}"),
            t("LANCTL.UI.DETAIL.DATE_VALUE", value0=f"{event.timestamp}"),
            t("LANCTL.UI.DETAIL.ELEMENT_VALUE", value0=f"{(device.label if device else '-')}"),
            t("LANCTL.UI.DETAIL.SOURCE_VALUE", value0=f"{event.source}"),
            t("LANCTL.UI.DETAIL.RESULT_VALUE", value0=f"{event.result}"),
            f"CorrelationId: {event.correlationId or '-'}",
            f"RunId: {event.runId or '-'}",
            f"TaskId: {event.taskId or '-'}",
            f"OperationId: {event.operationId or '-'}",
            t("LANCTL.UI.DETAIL.SUMMARY_VALUE", value0=f"{event.summary}"),
            "Cambios:",
            *[f"  {x.get('field')}: {x.get('before')} => {x.get('after')}" for x in event.changes],
        ]
        if event.error:
            self.detail_lines.extend(
                (
                    t("LANCTL.UI.DETAIL.ERROR_VALUE", value0=f"{event.error.get('code', '-')}"),
                    t("LANCTL.UI.DETAIL.ORIGIN_VALUE", value0=f"{event.error.get('origin', '-')}"),
                    t(
                        "LANCTL.UI.DETAIL.MESSAGE_VALUE",
                        value0=f"{event.error.get('message', '-')}",
                    ),
                )
            )

    def _render_detail(self, width: int, height: int) -> None:
        rows = max(1, height - 4)
        maximum = max(0, len(self.detail_lines) - rows)
        self.detail_scroll = max(0, min(self.detail_scroll, maximum))
        visible = self.detail_lines[self.detail_scroll : self.detail_scroll + rows]
        title = " INFORMACION COMPLETA DEL ELEMENTO "
        lines = [f"{Style.BRIGHT}{Fore.CYAN}{fit_text(title + '-' * width, width)}{RESET}"]
        lines.extend(f" {fit_text(line, width - 1)}" for line in visible)
        while len(lines) < height - 2:
            lines.append("")
        position = t(
            "LANCTL.UI.DETAIL.LINES_VALUE_VALUE_VALUE",
            value0=f"{self.detail_scroll + 1}",
            value1=f"{min(len(self.detail_lines), self.detail_scroll + rows)}",
            value2=f"{len(self.detail_lines)}",
        )
        lines.append(f"{Fore.CYAN}{fit_text(position, width)}{RESET}")
        footer = " Flechas/RePag/AvPag  Desplazar    F2/Esc  Volver "
        lines.append(
            f"{Style.BRIGHT}{Back.WHITE}{Fore.BLACK}{fit_text(footer, width):<{width}}{RESET}"
        )
        renderer = getattr(self, "renderer", None) or RichTuiRenderer(self.screen)
        renderer.render_screen(lines, width=width, height=height)

    def discovery_found(self, keys: tuple[str, ...]) -> None:
        normalized = {str(key).strip().casefold() for key in keys if key}
        for device in self.all_devices:
            if device.ip.casefold() in normalized or device.mac.casefold() in normalized:
                key = _device_key(device.mac, device.ip)
                self.scan_visible_devices.add(key)
                self.active_devices.add(key)
        self.devices = self._filtered_devices()
        self.index = min(self.index, max(0, len(self.devices) - 1))

    def _capture(self, argv: list[str]) -> tuple[int, str]:
        from lanctl.apps.ip.interfaces.cli.main import main
        from lanctl.core.secret_input import use_secret_reader

        output = io.StringIO()
        try:
            with (
                use_secret_reader(self._read_secret),
                redirect_stdout(output),
                redirect_stderr(output),
            ):
                result = main(argv)
        except SystemExit as error:
            result = int(error.code or 0)
        return result, output.getvalue().strip()

    def _read_secret(self, prompt: str) -> str:
        """Solicita un secreto dentro de la fila de entrada reservada por el TUI."""

        read_key = self._dialog_key_reader()

        self.secret_prompt = prompt.strip()
        self.render()
        characters: list[str] = []
        try:
            while True:
                key = read_key()
                if key == "ENTER":
                    return "".join(characters)
                if key == "ESC":
                    raise KeyboardInterrupt
                if key == "BACKSPACE":
                    if characters:
                        characters.pop()
                    continue
                if key == "DELETE":
                    characters.clear()
                    continue
                if len(key) == 1 and key.isprintable():
                    characters.append(key)
        finally:
            self.secret_prompt = ""
            self.render()

    def _dialog_key_reader(self):
        """Devuelve el lector semántico activo en Windows o POSIX."""

        if callable(getattr(self, "_read_key", None)):
            return self._read_key
        if os.name == "nt":
            from msvcrt import getwch

            return lambda: _read_windows_key(getwch)
        return lambda: read_posix_key(sys.stdin)

    def refresh(self) -> None:
        """Inicia el descubrimiento sin bloquear teclado ni acciones remotas."""

        if self.scanning:
            self.messages = [t("LANCTL.UI.SCREEN.A_SCAN_IS_ALREADY_RUNNING_PRESS_ESC_TO_CANCEL_IT")]
            return
        self.scanning = True
        self._scan_previous_state = (
            set(getattr(self, "active_devices", set())),
            dict(getattr(self, "response_ms", {})),
            dict(getattr(self, "scan_summary", {})),
        )
        self.spinner_index = 0
        self.scan_current = 0
        self.scan_total = 0
        self.scan_visible_devices = set()
        self.scan_summary = {}
        self.active_devices = set()
        self.scan_error = ""
        self.scan_error_after_discovery = False
        self.all_devices = self.database.load()
        self.devices = self._filtered_devices()
        self.messages = [t("LANCTL.UI.SCREEN.SEARCHING_FOR_DEVICES_ON_THE_LAN")]
        self._scan_cancel = threading.Event()
        self._scan_thread = threading.Thread(
            target=self._run_refresh,
            name="lanctl-tui-scan",
            daemon=True,
        )
        self._scan_thread.start()

    def cancel_refresh(self) -> None:
        if self.scanning:
            self._scan_cancel.set()
            self.messages = [t("LANCTL.UI.SCREEN.CANCELLING_NETWORK_SCAN")]

    def _run_refresh(self) -> None:
        from lanctl.core.project_context import project_operation

        with project_operation(self._project_config):
            self._run_refresh_bound()

    def _run_refresh_bound(self) -> None:
        """Ejecuta el comando list en segundo plano y publica un resultado atómico."""

        from lanctl.apps.ip.interfaces.cli.main import build_parser

        captured_rows: list[dict] = []
        captured_activity: list[bool] = []
        output_buffer = io.StringIO()
        progress = _TuiScanProgress(self.scan_events, self._scan_cancel)
        try:
            args = build_parser().parse_args(["list", "--no-progress"])

            def collect_result(rows, activity) -> None:
                captured_rows.extend(rows)
                captured_activity.extend(activity)

            args.result_callback = collect_result
            args.progress_instance = progress
            args.scan_summary_callback = lambda summary: self.scan_events.put(
                ("summary", dict(summary))
            )
            with redirect_stdout(output_buffer), redirect_stderr(output_buffer):
                result = args.handler(args)
        except InterruptedError:
            result = 130
            output_buffer.write(t("LANCTL.UI.SCREEN.SCAN_CANCELLED_BY_THE_USER"))
        except (OSError, RuntimeError, ValueError, sqlite3.DatabaseError, SystemExit) as error:
            result = int(error.code or 1) if isinstance(error, SystemExit) else 1
            if isinstance(error, SystemExit):
                output_buffer.write(str(error))
            else:
                from lanctl.core.errors import errors

                event = errors.from_exception(
                    error,
                    origin="LANCTL.TUI.Network.Scan",
                    code=(
                        "TUI.SCAN.POSTPROCESS_FAILED"
                        if progress.current >= progress.total
                        else "TUI.SCAN.DISCOVERY_FAILED"
                    ),
                    level=38,
                    details={
                        "discoveryCompleted": progress.current >= progress.total,
                        "found": len(self.scan_visible_devices),
                    },
                    print_output=False,
                )
                output_buffer.write(event.terminal_message())
        output = output_buffer.getvalue().strip()
        response_ms = {
            str(row.get("MAC") or row.get("IP")): float(row["responseMs"])
            for row in captured_rows
            if row.get("responseMs") is not None
        }
        active_devices = {
            _device_key(str(row.get("MAC", "")), str(row.get("IP", "")))
            for row, active in zip(captured_rows, captured_activity)
            if active
        }
        summary = _last_meaningful_line(output)
        self.scan_events.put(
            (
                "complete",
                result,
                summary,
                response_ms,
                active_devices,
                progress.current >= progress.total,
            )
        )

    def _drain_scan_events(self) -> bool:
        """Aplica eventos del worker exclusivamente desde el hilo de interfaz."""

        changed = False
        while True:
            try:
                event = self.scan_events.get_nowait()
            except queue.Empty:
                break
            changed = True
            kind, *payload = event
            if kind == "begin":
                self.scan_total = int(payload[0])
                self.scan_current = 0
            elif kind == "advance":
                self.scan_current = int(payload[0])
                self.spinner_index = (self.spinner_index + 1) % 4
            elif kind == "found":
                self.discovery_found(tuple(payload[0]))
            elif kind == "summary":
                self.scan_summary.update(payload[0])
            elif kind == "complete":
                result, summary, response_ms, active_devices, discovery_completed = payload
                self.scanning = False
                self.scan_current = 0
                self.scan_total = 0
                if result == 0:
                    self.response_ms = response_ms
                    self.active_devices = active_devices
                    self.scan_error = ""
                    self.scan_error_after_discovery = False
                else:
                    previous = getattr(self, "_scan_previous_state", None)
                    if previous is not None:
                        self.active_devices, self.response_ms, self.scan_summary = previous
                    self.scan_error = summary or t("LANCTL.UI.SCREEN.ERROR_REFRESHING_THE_LAN")
                    self.scan_error_after_discovery = bool(discovery_completed)
                self._scan_previous_state = None
                self.reload()
                self.messages = (
                    [t("LANCTL.UI.SCREEN.SCAN_COMPLETED_PRESS_F5_TO_REFRESH_AGAIN")]
                    if result == 0
                    else [
                        self.scan_error,
                        (
                            t(
                                "LANCTL.UI.SCREEN.DISCOVERY_FINISHED_BUT_PROCESSING_OR_SAVING_FAILED_THE_LAST_VALID_STATE_IS_PRESERVED"
                            )
                            if discovery_completed
                            else t(
                                "LANCTL.UI.SCREEN.DISCOVERY_DID_NOT_FINISH_THE_LAST_VALID_STATE_IS_PRESERVED"
                            )
                        ),
                    ]
                )
        return changed

    def show_info(self) -> None:
        device = self.selected
        if not device:
            self.messages = [t("LANCTL.UI.SCREEN.NO_ELEMENT_SELECTED")]
            return
        self.messages = [t("LANCTL.UI.SCREEN.OBTAINING_COMPLETE_ELEMENT_INFORMATION")]
        self.render()
        _result, output = self._capture(
            [
                "scan",
                device.mac or device.ip,
                "--identify",
                "--banners",
                "--json",
            ]
        )
        try:
            payload = json.loads(output)
        except (json.JSONDecodeError, TypeError):
            payload = {}
        if not isinstance(payload, dict):
            payload = {}
        element = payload.get("element")
        if not isinstance(element, dict):
            element = {}
        observation = payload.get("observation", {})
        if not isinstance(observation, dict):
            observation = {}
        identification = observation.get("identification", {}) or {}
        if not isinstance(identification, dict):
            identification = {}
        match = observation.get("identityMatch")

        def shown(value) -> str:
            return "-" if value in (None, "", [], {}) else str(value)

        identity = [
            t(
                "LANCTL.UI.DETAIL.STATE_VALUE_8CDCFAEE",
                value0=f"{('ACTIVO' if observation.get('reachable') else 'NO DETECTADO')}",
            ),
            f"  ID estable: {shown(device.device_id)}",
            t("LANCTL.UI.SUMMARY.REGISTERED_IP_VALUE", value0=f"{shown(device.ip)}"),
            t("LANCTL.UI.SUMMARY.REGISTERED_MAC_VALUE", value0=f"{shown(device.mac)}"),
            t(
                "LANCTL.UI.SUMMARY.OBSERVED_MAC_VALUE",
                value0=f"{shown(observation.get('observed_mac'))}",
            ),
            t(
                "LANCTL.UI.DETAIL.MATCH_VALUE",
                value0=f"{('Si' if match is True else 'NO' if match is False else '-')}",
            ),
        ]
        identity_fields = [
            SettingField(
                "cnf",
                "CNF",
                "-cnf",
                device.cnf,
                device.cnf,
                "O, X, -, S o F",
                t("LANCTL.UI.TEXT.IDENTITY"),
                t("LANCTL.UI.SCREEN.ELEMENT_RECOGNITION_STATE"),
                ("O", "X", "-", "S", "F"),
            ),
            SettingField(
                "alias",
                "ALIAS",
                "-alias",
                device.alias,
                device.alias,
                t("LANCTL.UI.SCREEN.UNIQUE_TEXT"),
                t("LANCTL.UI.TEXT.IDENTITY"),
                t("LANCTL.UI.SCREEN.SHORT_USER_ASSIGNED_ALIAS"),
            ),
            SettingField(
                "name",
                "NAME",
                "-name",
                device.name,
                device.name,
                "texto",
                t("LANCTL.UI.TEXT.IDENTITY"),
                t("LANCTL.UI.SCREEN.HUMAN_READABLE_ELEMENT_NAME"),
            ),
            SettingField(
                "description",
                "DESCRIPTION",
                "-description",
                device.description,
                device.description,
                t("LANCTL.UI.SCREEN.MAXIMUM_42"),
                t("LANCTL.UI.TEXT.IDENTITY"),
                t("LANCTL.UI.SCREEN.SHORT_ELEMENT_DESCRIPTION"),
            ),
            SettingField(
                "idf",
                "IDF",
                "-idf",
                getattr(device, "idf", ""),
                getattr(device, "idf", ""),
                "AB-12 a ABCDE-12345",
                t("LANCTL.UI.TEXT.IDENTITY"),
                t(
                    "LANCTL.UI.SCREEN.MANUAL_UNIQUE_PHYSICAL_IDENTIFIER_CONCEPTUALLY_SHARED_WITH_LANWIRE"
                ),
            ),
            SettingField(
                "group",
                "AÑADIR GRUPO",
                "-group",
                "",
                "",
                "nombre de grupo",
                t("LANCTL.UI.VIEW.CLASSIFICATION"),
                t("LANCTL.UI.SCREEN.ADD_THE_ELEMENT_TO_A_GROUP_EXISTING_GROUPS_ARE_SHOWN_BELOW"),
            ),
            SettingField(
                "ip",
                "IP",
                "-ip",
                device.ip,
                device.ip,
                t("LANCTL.UI.SCREEN.UNIQUE_IPV4"),
                t("LANCTL.UI.TEXT.NETWORK"),
                t("LANCTL.UI.SCREEN.IPV4_ADDRESS_REGISTERED_FOR_THIS_ELEMENT"),
            ),
            SettingField(
                "protocol",
                t("LANCTL.UI.STATUS.PROTOCOL"),
                "-protocol",
                "",
                "",
                "ssh o del ssh",
                "Accesos",
                t("LANCTL.UI.SCREEN.ENABLE_A_PROTOCOL_ENTER_DEL_NAME_TO_DISABLE_IT"),
            ),
        ]
        classification = [
            t("LANCTL.UI.DETAIL.ALIAS_VALUE", value0=f"{shown(device.alias)}"),
            t("LANCTL.UI.MESSAGE.DETECTED_ALIAS_VALUE", value0=f"{shown(device.default_alias)}"),
            t("LANCTL.UI.DETAIL.NAME_VALUE_7ED60808", value0=f"{shown(device.name)}"),
            t(
                "LANCTL.UI.MESSAGE.DETECTED_HOSTNAME_VALUE",
                value0=f"{shown(observation.get('hostname') or device.default_name)}",
            ),
            t("LANCTL.UI.DETAIL.DESCRIPTION_VALUE", value0=f"{shown(device.description)}"),
            t(
                "LANCTL.UI.DETAIL.MANUFACTURER_VALUE",
                value0=f"{shown(element.get('manufacturer') or device.manufacturer)}",
            ),
            t(
                "LANCTL.UI.MESSAGE.PROBABLE_TYPE_VALUE",
                value0=f"{shown(identification.get('device_type'))}",
            ),
            t(
                "LANCTL.UI.DETAIL.CONFIDENCE_VALUE",
                value0=f"{shown(identification.get('confidence'))}",
            ),
            t(
                "LANCTL.UI.DETAIL.EVIDENCE_VALUE",
                value0=f"{shown('; '.join(identification.get('evidence', [])))}",
            ),
            t(
                "LANCTL.UI.DETAIL.GROUPS_VALUE_B8E12681",
                value0=f"{shown(', '.join(device.groups))}",
            ),
        ]
        network = [
            t(
                "LANCTL.UI.DETAIL.LATENCY_VALUE_MS",
                value0=f"{shown(observation.get('latency_ms'))}",
            ),
            f"  TTL: {shown(observation.get('ttl'))}",
            t(
                "LANCTL.UI.MESSAGE.DETECTED_BY_VALUE",
                value0=f"{shown('+'.join(device.discovery_methods) or device.last_discovery)}",
            ),
            t("LANCTL.UI.MESSAGE.LAST_DETECTION_VALUE", value0=f"{shown(device.last_discovery)}"),
            t("LANCTL.UI.MESSAGE.LAST_SEEN_VALUE", value0=f"{shown(device.last_seen)}"),
        ]
        access = [
            t("LANCTL.UI.DETAIL.PROTOCOLS_VALUE", value0=f"{shown(', '.join(device.protocols))}"),
            t(
                "LANCTL.UI.MESSAGE.REFERENCED_CREDENTIALS_VALUE",
                value0=f"{shown(', '.join((f'{key}={value}' for key, value in device.credentials.items())))}",
            ),
            t(
                "LANCTL.UI.MESSAGE.PROTOCOL_OPTIONS_VALUE",
                value0=f"{shown(json.dumps(device.protocol_options, ensure_ascii=False, sort_keys=True))}",
            ),
        ]
        open_ports = observation.get("open_ports", []) or []
        ports = [
            t(
                "LANCTL.UI.MESSAGE.OPEN_PORTS_VALUE",
                value0=f"{len(observation.get('open_ports', []))}",
            ),
            t(
                "LANCTL.UI.MESSAGE.EXAMINED_PORTS_VALUE",
                value0=f"{shown(observation.get('scanned_ports'))}",
            ),
            t(
                "LANCTL.UI.MESSAGE.ANALYSIS_DURATION_VALUE_S",
                value0=f"{shown(observation.get('duration'))}",
            ),
        ]
        if open_ports:
            ports.extend(["", "  PUERTO  SERVICIO       PRODUCTO / BANNER"])
            for item in open_ports:
                if isinstance(item, dict):
                    port = shown(item.get("port"))
                    service = shown(item.get("service"))
                    product = shown(item.get("product") or item.get("banner"))
                else:
                    port, service, product = (
                        shown(item),
                        "-",
                        "-",
                    )
                ports.append(f"  {port:<7} {service:<14} {product}")
        else:
            ports.extend(["", t("LANCTL.UI.SCREEN.NO_OPEN_PORTS_DETECTED")])
        self._open_modal(
            ModalState(
                kind="info",
                title=f"INFO · {device.alias or device.name or device.ip or device.mac}",
                tabs=[
                    t("LANCTL.UI.TEXT.IDENTITY"),
                    t("LANCTL.UI.VIEW.CLASSIFICATION"),
                    t("LANCTL.UI.TEXT.NETWORK"),
                    "Accesos",
                    t("LANCTL.UI.TEXT.PORTS"),
                ],
                pages=[identity, classification, network, access, ports],
                items=identity_fields,
                footer=t("LANCTL.UI.SCREEN.SECTION_FIELD_TAB_EDIT_F2_ESC_CLOSE"),
                max_width=90,
                max_height=30,
            )
        )

    def ping_selected(self) -> None:
        device = self.selected
        if not device:
            self.messages = [t("LANCTL.UI.SCREEN.NO_ELEMENT_SELECTED_TO_CHECK")]
            return
        result, output = self._capture(["ping", device.mac or device.ip])
        if result == 0:
            self.active_devices.add(_device_key(device.mac, device.ip))
        self.reload()
        if output:
            self._set_command_output(output, result)
        else:
            self.messages = [
                t("LANCTL.UI.SCREEN.PING_COMPLETED")
                if result == 0
                else t("LANCTL.UI.SCREEN.THE_ELEMENT_DID_NOT_RESPOND")
            ]

    def _set_command_output(self, output: str, result: int) -> None:
        self.messages = (
            _clean_tui_output(output)[-2000:]
            if output
            else [t("LANCTL.UI.MESSAGE.EXIT_CODE_VALUE", value0=f"{result}")]
        )
        self.output_selectable = _selectable_output_indexes(self.messages)
        self.output_focus = bool(self.output_selectable)
        self.output_index = 0
        self.output_scroll = 0

    def _set_terminal_message(self, message: str) -> None:
        """Publica un aviso y restablece cualquier selección anterior del panel CLI."""
        self.messages = [message]
        self.output_focus = False
        self.output_selectable = []
        self.output_index = 0
        self.output_scroll = 0

    def _move_output(self, delta: int) -> None:
        if self.output_selectable:
            self.output_index = max(
                0, min(len(self.output_selectable) - 1, self.output_index + delta)
            )

    def _move_suggestion(self, delta: int) -> None:
        suggestions = getattr(self, "command_suggestions", [])
        if not suggestions:
            return
        current = getattr(self, "suggestion_index", -1)
        if current < 0:
            current = 0 if delta > 0 else len(suggestions) - 1
        else:
            current = (current + delta) % len(suggestions)
        self.suggestion_index = current
        self.command = suggestions[current][1]
        self.cursor = len(self.command)

    def _clear_suggestions(self) -> None:
        self.command_suggestions = []
        self.suggestion_index = -1

    def execute(self) -> None:
        raw = self.command.strip()
        self.command = ""
        self.cursor = 0
        if not raw:
            return
        if not hasattr(self, "command_history"):
            self.command_history = []
        if not self.command_history or self.command_history[-1] != raw:
            self.command_history.append(raw)
            del self.command_history[:-500]
        if getattr(self, "pending_confirmation", None) is not None:
            answer = raw.casefold()
            if answer in ("s", "si", "sí", "y", "yes"):
                contextual = self.pending_confirmation
                self.pending_confirmation = None
                result, output = self._capture(contextual)
                self.reload()
                self._set_command_output(output, result)
            elif answer in ("n", "no", "cancel", "cancelar"):
                self.pending_confirmation = None
                self.messages = [
                    t("LANCTL.UI.SCREEN.OPERATION_CANCELLED_THE_ELEMENT_WAS_NOT_DELETED")
                ]
            else:
                self.messages = [t("LANCTL.UI.SCREEN.CONFIRM_BY_TYPING_YES_OR_CANCEL_BY_TYPING_NO")]
            return
        self.output_focus = False
        self.output_selectable = []
        self.output_index = 0
        self.output_scroll = 0
        try:
            from lanctl.core.command_line import split_command_line

            parts = split_command_line(raw)
        except ValueError as error:
            self.messages = [str(error)]
            return
        command = parts[0].casefold()
        if command == "element" and any(
            part.casefold() in ("/?", "-h", "--help") for part in parts[1:]
        ):
            self.messages = [translate_label(line) for line in TUI_ELEMENT_HELP]
            self.command_suggestions = list(TUI_ELEMENT_SUGGESTIONS)
            self.suggestion_index = -1
            return
        self._clear_suggestions()
        if command in ("exit", "quit", "salir"):
            self._begin_close()
            return
        if command in ("clear", "cls"):
            self.messages = []
            return
        if command in ("help", "?", "commands"):
            if len(parts) > 1 and parts[1].casefold() != "list":
                help_result, output = self._capture([parts[1], "/?"])
                self._set_command_output(
                    output or t("LANCTL.UI.SCREEN.NO_HELP_AVAILABLE"), help_result
                )
            else:
                self.messages = [
                    "TUI: list --all | --connected | --disconnected | -group NOMBRE | -dhcp | -statics",
                    'Proyecto: project | project status | project use "RUTA.vlf" | help project.',
                    t(
                        "LANCTL.UI.SCREEN.CONTEXT_INFO_SELECT_ELEMENT_CLEAR_RELOAD_GROUP_NAME_ADD_REMOVE_USES_THE_SELECTION"
                    ),
                    t(
                        "LANCTL.UI.SCREEN.QUICK_EDIT_ELEMENT_NAME_ALIAS_DESCRIPTION_GROUP_CNF_DELETE_USE_ELEMENT_FOR_HELP"
                    ),
                ]
            return
        if command == "reload":
            self.reload()
            self.messages = [
                t(
                    "LANCTL.UI.MESSAGE.INVENTORY_RELOADED_VALUE_ELEMENTS_NO_NETWORK_SCAN",
                    value0=f"{len(self.devices)}",
                )
            ]
            return
        if command == "list":
            if any(part.casefold() in ("-recurrent", "--recurrent") for part in parts[1:]):
                result, output = self._capture(parts)
                self._set_command_output(output, result)
                return
            if self.configure_list(parts[1:]):
                self.refresh()
            return
        if command == "version":
            self.messages = [f"LANCTL {__version__}"]
            return
        if command in ("info", "selected"):
            self.show_info()
            return
        if command == "history":
            self.show_history(parts[1] if len(parts) > 1 else None)
            return
        if command == "select" and len(parts) == 2:
            try:
                wanted = self.database.resolve(parts[1])
                if not any(item.mac == wanted.mac for item in self.devices):
                    self.list_filter = ("all", "")
                    self.reload()
                self.index = next(
                    i for i, item in enumerate(self.devices) if item.mac == wanted.mac
                )
                self.messages = [
                    t("LANCTL.UI.DETAIL.SELECTED_VALUE", value0=f"{wanted.alias or wanted.ip}")
                ]
            except (ValueError, StopIteration) as error:
                self.messages = [str(error)]
            return
        contextual = list(parts)
        if command == "element":
            try:
                contextual = _translate_tui_element(
                    contextual,
                    (self.selected.mac or self.selected.ip) if self.selected else "",
                )
            except ValueError as error:
                self.messages = [str(error), t("LANCTL.UI.SCREEN.TYPE_ELEMENT_TO_SEE_EXAMPLES")]
                return
            if (
                len(contextual) >= 3
                and contextual[0].casefold() == "element"
                and contextual[2].casefold() in ("delete", "del", "remove")
                and "--yes" not in [part.casefold() for part in contextual]
            ):
                self.pending_confirmation = [*contextual, "--yes"]
                target = contextual[1]
                if self.selected and target in (
                    self.selected.mac,
                    self.selected.ip,
                    self.selected.alias,
                ):
                    target = self.selected.alias or self.selected.ip or self.selected.mac
                self.messages = [
                    t("LANCTL.UI.MESSAGE.COMPLETELY_DELETE_VALUE", value0=f"{target}"),
                    "Escribe YES para confirmar o NO para cancelar.",
                ]
                return
        if self.selected:
            contextual = _inject_selected_group_element(
                contextual, self.selected.mac or self.selected.ip
            )
        if (
            self.selected
            and command
            in {
                "call",
                "cnf",
                "credential",
                "open",
                "ping",
                "protocol",
                "scan",
                "search",
                "ssh",
                "switch",
                "terminal",
                "wol",
            }
            and (len(contextual) == 1 or contextual[1].startswith("-"))
        ):
            contextual.insert(1, self.selected.mac or self.selected.ip)
        result, output = self._capture(contextual)
        self.reload()
        self._set_command_output(output, result)

    def _action_for_key(self, key: str) -> str | None:
        bindings = getattr(self, "key_bindings", DEFAULT_TUI_KEY_BINDINGS)
        return next((action for action, assigned in bindings.items() if assigned == key), None)

    def _manual_save(self) -> None:
        from lanctl.core.projects.save_policy import (
            SaveTrigger,
            save_active_project,
            workspace_is_dirty,
        )

        settings = {}
        try:
            settings = load_config()
            had_changes = workspace_is_dirty(settings)
            result = save_active_project(SaveTrigger.CHANGE, force=True, config=settings)
        except (OSError, RuntimeError, ValueError, sqlite3.DatabaseError) as error:
            from lanctl.core.errors import errors

            errors.from_exception(
                error,
                origin="LANCTL.TUI.Project.Save",
                code="PROJECT.SAVE.MANUAL_FAILED",
                level=38,
                details={"project": str(settings.get("activeProject") or "")},
                print_output=False,
            )
            self._set_terminal_message(
                t("LANCTL.UI.MESSAGE.COULD_NOT_SAVE_THE_PROJECT_VALUE", value0=f"{error}")
            )
            return
        if result.saved:
            self.reload()
            state = "cambios aplicados" if had_changes else "sin cambios pendientes"
            self._set_terminal_message(
                t(
                    "LANCTL.UI.MESSAGE.PROJECT_SAVED_SUCCESSFULLY_VALUE_VALUE",
                    value0=f"{result.path}",
                    value1=f"{state}",
                )
            )
        elif result.reason == "no-active-project":
            self._set_terminal_message(t("LANCTL.UI.SCREEN.NO_ACTIVE_PROJECT_TO_SAVE"))
        else:
            self._set_terminal_message(
                t(
                    "LANCTL.UI.MESSAGE.THE_PROJECT_DID_NOT_NEED_SAVING_VALUE",
                    value0=f"{result.reason}",
                )
            )

    def _selected_clipboard_payload(self) -> dict[str, str]:
        device = self.selected
        if not device:
            return {}
        return {
            "idf": getattr(device, "idf", ""),
            "mac": device.mac,
            "ip": device.ip,
            "cnf": device.cnf,
            "alias": device.alias,
            "name": device.name,
            "group": ",".join(device.groups),
            "description": device.description,
        }

    def _copy_selected(self, *, as_json: bool) -> None:
        payload = self._selected_clipboard_payload()
        if not payload:
            self.messages = [t("LANCTL.UI.SCREEN.NO_ELEMENT_SELECTED_TO_COPY")]
            return
        value = (
            json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            if as_json
            else "\t".join(
                payload[key] or "-"
                for key in ("ip", "cnf", "alias", "mac", "name", "group", "description")
            )
        )
        try:
            from lanctl.apps.ip.interfaces.tui.clipboard import copy_text

            copy_text(value)
        except (MemoryError, OSError) as error:
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_COPY_TO_CLIPBOARD_VALUE", value0=f"{error}")
            ]
            return
        label = self.selected.alias or self.selected.ip or self.selected.mac
        self.messages = [f"{'JSON' if as_json else 'Línea'} copiado: {label}"]

    def _prepare_shortcut_command(self, command: str, message: str) -> None:
        self.output_focus = False
        self.output_selectable = []
        self.command_suggestions = []
        self.suggestion_index = -1
        self.command = command
        self.cursor = len(command)
        self.messages = [message]

    def _copy_selected_field(self, field: str) -> None:
        payload = self._selected_clipboard_payload()
        value = payload.get(field, "")
        if not value:
            self.messages = [
                t(
                    "LANCTL.UI.MESSAGE.THE_SELECTED_ELEMENT_DOES_NOT_HAVE_VALUE_AVAILABLE",
                    value0=f"{field.upper()}",
                )
            ]
            return
        try:
            from lanctl.apps.ip.interfaces.tui.clipboard import copy_text

            copy_text(value)
        except (MemoryError, OSError) as error:
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_COPY_TO_CLIPBOARD_VALUE", value0=f"{error}")
            ]
            return
        self.messages = [f"{field.upper()} copiada: {value}"]

    def _show_ports(self) -> None:
        self.show_info()
        if self.modal and self.modal.kind == "info" and "Puertos" in self.modal.tabs:
            self.modal.tab_index = self.modal.tabs.index("Puertos")
            self.modal.scroll = 0

    def _show_pending_changes(self) -> None:
        from lanctl.core.projects.save_policy import workspace_is_dirty

        settings = load_config()
        active = str(settings.get("activeProject") or "").strip()
        if not active:
            self.messages = [t("LANCTL.UI.SCREEN.NO_ACTIVE_PROJECT")]
        elif workspace_is_dirty(settings):
            self.messages = [t("LANCTL.UI.SCREEN.THE_ACTIVE_PROJECT_HAS_UNSAVED_CHANGES")]
        else:
            self.messages = [
                t("LANCTL.UI.SCREEN.THE_ACTIVE_PROJECT_IS_SYNCHRONIZED_NO_PENDING_CHANGES")
            ]

    def _focus_console(self) -> None:
        self.output_focus = False
        self.output_selectable = []
        self.output_index = 0
        self.output_scroll = 0
        self.command_suggestions = []
        self.command = ""
        self.cursor = 0
        self.messages = [t("LANCTL.UI.SCREEN.CONSOLE_READY")]

    def handle_key(self, key: str) -> None:
        from lanctl.core.project_context import project_identity, project_operation

        previous = getattr(self, "_project_config", None)
        if previous is None:
            return self._handle_key(key)
        with project_operation():
            if project_identity(previous) != project_identity(load_config()):
                if getattr(self, "scanning", False):
                    if key == "ESC":
                        self.cancel_refresh()
                    return
                if self.modal and key != "ESC":
                    self.modal.footer = t(
                        "LANCTL.UI.SCREEN.THE_PROJECT_CHANGED_ESC_CLOSES_THIS_VIEW_WITHOUT_APPLYING_CHANGES"
                    )
                    return
                self.modal = None
                self.reload()
                self.messages = [
                    t("LANCTL.UI.SCREEN.PROJECT_UPDATED_FROM_ANOTHER_WINDOW_REVIEW_THE_SELECTION")
                ]
                return
            return self._handle_key(key)

    def _handle_key(self, key: str) -> None:
        save_requested = self._action_for_key(key) == "save"
        if getattr(self, "scanning", False) and key == "ESC" and not self.modal:
            self.cancel_refresh()
            return
        if getattr(self, "modal", None):
            if self.modal.kind == "settings" and key == "CTRL_S":
                self._save_settings(self.modal)
                return
            if self.modal.kind in {"project_create", "project_edit"} and key == "CTRL_S":
                self._submit_project_form(self.modal)
                return
            # Settings conserva su guardado específico. En los demás overlays,
            # Ctrl+S sigue siendo el guardado manual global del proyecto.
            if save_requested and self.modal.kind not in {
                "settings",
                "remote_users",
                "project_close",
                "project_create",
                "project_edit",
            }:
                if self.modal.kind == "info" and self.modal.editing:
                    self.modal.footer = t(
                        "LANCTL.UI.SCREEN.TAB_APPLIES_THE_FIELD_BEFORE_SAVING_THE_PROJECT"
                    )
                    return
                active_modal = self.modal
                self._manual_save()
                if self.modal is active_modal:
                    if active_modal.kind == "projects":
                        self._update_manager_detail(active_modal)
                    confirmation = (
                        self.messages[-1] if self.messages else t("LANCTL.UI.SCREEN.SAVE_COMPLETED")
                    )
                    active_modal.footer = t(
                        "LANCTL.UI.MESSAGE.VALUE_ESC_CLOSE", value0=f"{confirmation}"
                    )
                return
            self._handle_modal_key(key)
            return
        if save_requested:
            self._manual_save()
            return
        if self.detail_lines:
            if key == "UP":
                self.detail_scroll -= 1
            elif key == "DOWN":
                self.detail_scroll += 1
            elif key == "PGUP":
                self.detail_scroll -= 10
            elif key == "PGDN":
                self.detail_scroll += 10
            elif key in ("F2", "ESC"):
                self.detail_lines = []
                self.detail_scroll = 0
            return
        if getattr(self, "view_state", "inventory") == "history":
            if key in ("UP", "PGUP"):
                self.history_index = max(0, self.history_index - (10 if key == "PGUP" else 1))
            elif key in ("DOWN", "PGDN"):
                self.history_index = min(
                    max(0, len(self.history_events) - 1),
                    self.history_index + (10 if key == "PGDN" else 1),
                )
            elif key == "ENTER":
                self.show_history_detail()
            elif key == "F5":
                self.show_history(
                    "all" if self.history_events and not self.history_events[0].device else None
                )
            elif key == "ESC":
                self.view_state = "inventory"
                self.messages = [t("LANCTL.UI.SCREEN.INVENTORY_RESTORED")]
            return
        if getattr(self, "view_state", "inventory") == "command-history":
            if key in ("UP", "PGUP"):
                step = 10 if key == "PGUP" else 1
                self.command_history_index = max(0, self.command_history_index - step)
            elif key in ("DOWN", "PGDN"):
                step = 10 if key == "PGDN" else 1
                self.command_history_index = min(
                    max(0, len(self.command_history) - 1),
                    self.command_history_index + step,
                )
            elif key == "ENTER" and self.command_history:
                self.command = self.command_history[self.command_history_index]
                self.cursor = len(self.command)
                self.view_state = "inventory"
                self.messages = [t("LANCTL.UI.SCREEN.COMMAND_RESTORED_PRESS_ENTER_TO_EXECUTE_IT")]
            elif key == "ESC":
                self.view_state = "inventory"
                self.messages = [t("LANCTL.UI.SCREEN.INVENTORY_RESTORED")]
            return
        if self.output_focus:
            if key == "UP":
                self._move_output(-1)
                return
            if key == "DOWN":
                self._move_output(1)
                return
            if key == "PGUP":
                self._move_output(-8)
                return
            if key == "PGDN":
                self._move_output(8)
                return
            if key == "ENTER" and not self.command:
                return
            if key == "ESC":
                self.output_focus = False
                self.output_selectable = []
                self.output_index = 0
                self.output_scroll = 0
                return
            self.output_focus = False
        # La ayuda interactiva toma el foco vertical completo: mientras sus
        # sugerencias estén visibles, la selección superior no debe moverse.
        if key in ("UP", "DOWN") and getattr(self, "command_suggestions", []):
            self._move_suggestion(-1 if key == "UP" else 1)
            return
        if key == "TAB":
            self.cycle_list_view()
            return
        action = self._action_for_key(key)
        if key == "UP":
            self.move(-1)
        elif key == "DOWN":
            self.move(1)
        elif key == "PGUP":
            self.move(-10)
        elif key == "PGDN":
            self.move(10)
        elif action == "help":
            self.show_help_modal()
        elif action == "info":
            self.show_info()
        elif action == "ping":
            self.ping_selected()
        elif action == "refresh":
            self.refresh()
        elif action == "plugins":
            self.show_plugin_manager()
        elif action == "projects":
            self.show_project_manager()
        elif action == "settings":
            self.show_settings()
        elif action == "history":
            self.show_command_history()
        elif action == "search":
            self._prepare_shortcut_command("search ", "Buscar: escribe texto, IP, MAC o alias.")
        elif action == "reload":
            self.reload()
            self.messages = [t("LANCTL.UI.SCREEN.INVENTORY_RELOADED_WITHOUT_PERFORMING_A_SCAN")]
        elif action == "edit":
            self._prepare_shortcut_command(
                "element ",
                t("LANCTL.UI.SCREEN.EDIT_COMPLETE_AN_OPTION_IT_APPLIES_TO_THE_SELECTED_ELEMENT"),
            )
        elif action == "groups":
            self._prepare_shortcut_command(
                "group ",
                t("LANCTL.UI.SCREEN.GROUPS_SPECIFY_THE_GROUP_AND_ACTION_USES_THE_SELECTED_ELEMENT"),
            )
        elif action == "ports":
            self._show_ports()
        elif action == "open":
            self._prepare_shortcut_command(
                "open ",
                t("LANCTL.UI.SCREEN.OPEN_ACCESS_ENTER_SSH_HTTP_HTTPS_TELNET_OR_ANOTHER_PROTOCOL"),
            )
        elif action == "save":
            self._manual_save()
        elif action == "differences":
            self._show_pending_changes()
        elif action == "copyLine":
            self._copy_selected(as_json=False)
        elif action == "copyJson":
            self._copy_selected(as_json=True)
        elif action == "console":
            self._focus_console()
        elif action == "quit":
            self._begin_close()
        elif action == "deviceHistory":
            self.show_history()
        elif action == "scanSelected":
            self._prepare_shortcut_command(
                "scan ", t("LANCTL.UI.SCREEN.SCAN_ELEMENT_ADD_OPTIONS_OR_PRESS_ENTER_TO_START")
            )
        elif action == "filterActive":
            self.configure_list(["--active"])
        elif action == "filterDisconnected":
            self.configure_list(["--disconnected"])
        elif action == "filterAll":
            self.configure_list(["--all"])
        elif action == "ssh":
            self._prepare_shortcut_command(
                "ssh ", "SSH: indica probe, fingerprint, trust, open o show."
            )
        elif action == "terminal":
            self._prepare_shortcut_command(
                "terminal ", t("LANCTL.UI.SCREEN.TERMINAL_PRESS_ENTER_OR_ADD_THE_REQUIRED_OPTIONS")
            )
        elif action == "credentials":
            self._prepare_shortcut_command(
                "credential ", "Credenciales: indica set, list o configure."
            )
        elif action == "wakeOnLan":
            self._prepare_shortcut_command(
                "wol ",
                t("LANCTL.UI.SCREEN.WAKE_ON_LAN_SPECIFY_WAKEUP_STATUS_SCHEDULE_OR_ANOTHER_ACTION"),
            )
        elif action == "copyIp":
            self._copy_selected_field("ip")
        elif action == "copyMac":
            self._copy_selected_field("mac")
        elif action == "projectStatus":
            result, output = self._capture(["project", "status"])
            self._set_command_output(output, result)
        elif key == "ENTER":
            self.execute()
        elif key == "BACKSPACE":
            self._clear_suggestions()
            if self.cursor:
                self.command = self.command[: self.cursor - 1] + self.command[self.cursor :]
                self.cursor -= 1
        elif key == "DELETE":
            self._clear_suggestions()
            self.command = self.command[: self.cursor] + self.command[self.cursor + 1 :]
        elif key == "LEFT":
            self.cursor = max(0, self.cursor - 1)
        elif key == "RIGHT":
            self.cursor = min(len(self.command), self.cursor + 1)
        elif key == "HOME":
            self._clear_suggestions()
            self.cursor = 0
        elif key == "END":
            self._clear_suggestions()
            self.cursor = len(self.command)
        elif key == "ESC":
            self._begin_close()
        elif len(key) == 1 and key.isprintable():
            self._clear_suggestions()
            self.command = self.command[: self.cursor] + key + self.command[self.cursor :]
            self.cursor += 1

    def _handle_modal_key(self, key: str) -> None:
        modal = self.modal
        if not modal:
            return
        if modal.kind == "help":
            self._handle_help_key(modal, key)
            return
        if modal.kind == "settings":
            self._handle_settings_key(modal, key)
            return
        if modal.kind == "remote_users":
            self._handle_remote_users_key(modal, key)
            return
        if modal.kind == "project_close":
            self._handle_project_close_key(modal, key)
            return
        if modal.kind == "project_switch":
            self._handle_project_switch_key(modal, key)
            return
        if modal.kind in {"project_create", "project_edit"}:
            self._handle_project_create_key(modal, key)
            return
        if modal.kind == "info":
            self._handle_info_key(modal, key)
            return
        if key in ("ESC", "F1") and not (key == "F1" and modal.kind != "help"):
            self.modal = None
            return
        if key == "LEFT":
            modal.change_tab(-1)
        elif key == "RIGHT":
            modal.change_tab(1)
        elif (
            key in ("UP", "DOWN")
            and modal.kind in {"plugins", "projects", "commands"}
            and modal.tab_index == 0
        ):
            delta = -1 if key == "UP" else 1
            ManagerController.move(modal, delta, self._update_manager_detail)
        elif key == "UP":
            modal.scroll -= 1
        elif key == "DOWN":
            modal.scroll += 1
        elif key == "PGUP":
            modal.scroll -= 10
        elif key == "PGDN":
            modal.scroll += 10
        elif key == "ENTER" and modal.kind == "commands" and self.command_history:
            self.command = self.command_history[modal.selected]
            self.cursor = len(self.command)
            self.modal = None
            self.messages = [t("LANCTL.UI.SCREEN.COMMAND_RESTORED_PRESS_ENTER_TO_EXECUTE_IT")]
        elif key == "ENTER" and modal.kind == "projects" and modal.items:
            item = modal.items[modal.selected]
            path = item.path
            if not item.available:
                self.messages = [
                    t(
                        "LANCTL.UI.MESSAGE.THE_PROJECT_IS_NO_LONGER_AVAILABLE_VALUE",
                        value0=f"{path}",
                    )
                ]
                return
            self._request_project_activation(path)
        elif modal.kind == "projects" and key == "CTRL_N":
            self._create_project_from_manager()
        elif modal.kind == "projects" and key == "CTRL_E" and modal.items:
            self._edit_project_from_manager(modal.items[modal.selected].path)
        elif modal.kind == "projects" and key == "DELETE" and modal.items:
            self._delete_project_from_manager(modal.items[modal.selected])
        elif key == "CTRL_R":
            if modal.kind == "plugins":
                self.show_plugin_manager()
            elif modal.kind == "projects":
                self.show_project_manager()

    def _handle_info_key(self, modal: ModalState, key: str) -> None:
        """Edita la identidad visible sin confundir el IDF con el UUID interno."""

        if key == "F2" and not modal.editing:
            self.modal = None
            return
        if modal.tabs[modal.tab_index] == "Puertos":
            if key in ("ESC", "F2"):
                self.modal = None
            elif key == "LEFT":
                modal.change_tab(-1)
            elif key == "RIGHT":
                modal.change_tab(1)
            elif key == "UP":
                modal.scroll -= 1
            elif key == "DOWN":
                modal.scroll += 1
            elif key == "PGUP":
                modal.scroll -= 10
            elif key == "PGDN":
                modal.scroll += 10
            return

        # F2 durante una edición equivale a cancelar el valor en curso; evita
        # cerrar la ficha y perder de forma silenciosa lo que se estaba tecleando.
        effective_key = "ESC" if key == "F2" and modal.editing else key
        field = modal.items[modal.selected]
        was_editing = modal.editing
        previous_value = field.value
        SettingsEditor.handle_key(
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
            modal.footer = t(
                "LANCTL.UI.MESSAGE.COULD_NOT_SAVE_VALUE_TAB_EDIT_F2_ESC_CLOSE", value0=f"{error}"
            )
            return
        if field.key == "group":
            modal.pages[1] = [
                t(
                    "LANCTL.UI.DETAIL.GROUPS_VALUE_B8E12681",
                    value0=f"{', '.join(updated.groups) or '-'}",
                )
                if line.startswith("  Grupos:")
                else line
                for line in modal.pages[1]
            ]
        elif field.key == "protocol":
            modal.pages[3] = [
                t(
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
        modal.footer = t(
            "LANCTL.UI.MESSAGE.VALUE_SAVED_SECTION_FIELD_TAB_EDIT_F2_ESC_CLOSE",
            value0=f"{field.label}",
        )

    def _create_project_from_manager(self) -> None:
        from lanctl.core.projects.paths import default_project_directory
        from lanctl.core.projects.save_policy import workspace_is_dirty

        if getattr(self, "scanning", False):
            if self.modal:
                self.modal.footer = t(
                    "LANCTL.UI.SCREEN.CLOSE_THIS_WINDOW_AND_PRESS_ESC_TO_CANCEL_THE_SCAN_BEFORE_CREATING_A_PROJECT"
                )
            return
        if workspace_is_dirty(load_config()):
            if self.modal:
                self.modal.footer = t(
                    "LANCTL.UI.SCREEN.PENDING_CHANGES_CTRL_S_TO_SAVE_BEFORE_CREATING_ANOTHER_PROJECT"
                )
            return

        configured = load_config().get("projectsDirectory")
        default_root = (
            Path(os.path.expandvars(str(configured))).expanduser()
            if configured
            else default_project_directory()
        )
        fields = [
            SettingField(
                "name",
                t("LANCTL.INVENTORY.MANUAL.NAME"),
                "",
                "",
                "",
                t("LANCTL.UI.SCREEN.PROJECT_AND_VLF_FILE_NAME"),
                "PROJECT",
            ),
            SettingField(
                "path",
                t("LANCTL.UI.TEXT.PATH"),
                "",
                str(default_root),
                str(default_root),
                t("LANCTL.UI.SCREEN.DIRECTORY_WHERE_THE_PROJECT_WILL_BE_SAVED"),
                "PROJECT",
            ),
            SettingField(
                "description",
                t("LANCTL.INVENTORY.MANUAL.DESCRIPTION"),
                "",
                "",
                "",
                t("LANCTL.UI.SCREEN.OPTIONAL_PROJECT_DESCRIPTION"),
                "PROJECT",
            ),
        ]
        from lanctl.core.projects.metadata import FIELDS

        fields.extend(
            SettingField(
                key, label, "", "", "", t("LANCTL.UI.SCREEN.OPTIONAL_DESCRIPTIVE_DATA"), "PROJECT"
            )
            for key, label, *_ in FIELDS
            if key not in {"name", "description"}
        )
        self._open_modal(
            ModalState(
                kind="project_create",
                title=t("LANCTL.UI.STATUS.PROJECT_MANAGER_NEW_PROJECT"),
                tabs=["Datos"],
                pages=[[]],
                items=fields,
                editing=True,
                editor_fresh=True,
                footer=t(
                    "LANCTL.UI.SCREEN.TYPE_EDIT_CTRL_S_CREATE_ENTER_NEXT_CREATE_FIELD_ESC_CANCEL"
                ),
                max_width=120,
            )
        )

    @staticmethod
    def _project_create_page(modal: ModalState, width=100) -> list[str]:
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
                rows.extend(
                    (f"{marker}{changed} {field.label}", f"   {field.value or placeholder}")
                )
            else:
                rows.append(f"{marker}{changed} {field.label:<25} {field.value or placeholder}")
        selected = modal.items[modal.selected]
        rows.extend(("", "  DESCRIPCIÓN", f"  {translate_label(selected.description)}"))
        return [fit_text(row, width) for row in rows]

    def _handle_project_create_key(self, modal: ModalState, key: str) -> None:
        if key == "ESC":
            if any(
                field.value != field.original for field in modal.items
            ) and not modal.tab_selections.get(-2):
                modal.tab_selections[-2] = 1
                modal.footer = t(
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

    def _edit_project_from_manager(self, path) -> None:
        from lanctl.core.projects.metadata import FIELDS, read_metadata

        try:
            data = read_metadata(path)
            fields = [
                SettingField(
                    key,
                    label,
                    "",
                    data["values"][key],
                    data["values"][key],
                    t("LANCTL.UI.SCREEN.DESCRIPTIVE_PROJECT_DATA"),
                    "PROJECT",
                )
                for key, label, *_ in FIELDS
            ]
            self._open_modal(
                ModalState(
                    kind="project_edit",
                    title=t("LANCTL.UI.STATUS.PROJECT_MANAGER_EDIT_PROJECT"),
                    tabs=["Datos"],
                    pages=[[]],
                    items=fields,
                    editing=True,
                    editor_fresh=True,
                    edit_snapshot=json.dumps({"path": str(path), "revision": data["revision"]}),
                    footer=t(
                        "LANCTL.UI.SCREEN.TYPE_EDIT_CTRL_S_SAVE_ENTER_NEXT_SAVE_FIELD_ESC_CANCEL"
                    ),
                    max_width=120,
                )
            )
        except (OSError, ValueError, sqlite3.DatabaseError) as error:
            self._project_metadata_error(error)

    def _project_metadata_error(self, error) -> None:
        from lanctl.core.errors import errors

        errors.from_exception(
            error,
            origin="LANCTL.TUI.ProjectManager.Metadata",
            code="PROJECT.MANAGER.METADATA_FAILED",
            level=34,
            print_output=False,
        )
        self.messages = [t("LANCTL.UI.MESSAGE.COULD_NOT_EDIT_METADATA_VALUE", value0=f"{error}")]
        if self.modal:
            self.modal.footer = str(error)

    def _submit_project_form(self, modal: ModalState) -> None:
        if modal.kind == "project_create":
            self._submit_project_creation(modal)
            return
        from lanctl.core.projects.metadata import update_metadata

        try:
            snapshot = json.loads(modal.edit_snapshot)
            update_metadata(
                snapshot["path"],
                {field.key: field.value for field in modal.items},
                snapshot["revision"],
            )
            self.reload()
            self.show_project_manager()
            self.messages = [t("LANCTL.UI.SCREEN.PROJECT_METADATA_SAVED")]
        except (OSError, ValueError, sqlite3.DatabaseError) as error:
            self._project_metadata_error(error)

    def _submit_project_creation(self, modal: ModalState) -> None:
        from lanctl.core.projects.catalog import ProjectCatalog
        from lanctl.core.projects.vlf import create_project
        from lanctl.core.projects.workspace import activate_project_workspace

        values = {field.key: field.value.strip() for field in modal.items}
        name = values["name"]
        if not name:
            modal.selected = 0
            modal.footer = t("LANCTL.UI.SCREEN.ERROR_ENTER_A_NAME_ENTER_NEXT_ESC_CANCEL")
            return
        if any(character in name for character in '<>:"/\\|?*'):
            modal.selected = 0
            modal.footer = t(
                "LANCTL.UI.SCREEN.ERROR_THE_NAME_CONTAINS_INVALID_CHARACTERS_ESC_CANCEL"
            )
            return
        directory_text = values["path"]
        if not directory_text:
            modal.selected = 1
            modal.footer = t("LANCTL.UI.SCREEN.ERROR_SPECIFY_THE_PROJECT_PATH_ESC_CANCEL")
            return
        directory = Path(os.path.expandvars(directory_text)).expanduser()
        description = values["description"]
        destination = directory / (name if name.casefold().endswith(".vlf") else f"{name}.vlf")
        try:
            from lanctl.core.projects.metadata import FIELDS, validate_metadata

            validate_metadata({key: values.get(key, "") for key, *_ in FIELDS})
            destination.parent.mkdir(parents=True, exist_ok=True)
            # No heredar el inventario ni los grupos del proyecto activo.
            with tempfile.TemporaryDirectory(prefix="lanctl-project-create-") as temporary:
                empty_config = dict(load_config())
                empty_config["database"] = str(Path(temporary) / "devices.json")
                empty_config["groups"] = str(Path(temporary) / "groups.json")
                result = create_project(
                    destination,
                    name=Path(name).stem,
                    description=description,
                    author=values.get("author", ""),
                    lan_name=values.get("lan", ""),
                    location=values.get("location", ""),
                    company=values.get("company", ""),
                    responsible=values.get("responsible", ""),
                    config=empty_config,
                    initialize_reserved=False,
                )
            path = Path(result["path"])
            ProjectCatalog().register(path)
            activate_project_workspace(path)
            from lanctl.core.logger import write_log
            from lanctl.core.plugins import get_plugin_manager

            project_id = str(result.get("project", {}).get("id") or "")
            get_plugin_manager().events.emit(
                "LANCTL.Project.File.Open",
                {"path": str(path), "project_id": project_id or None},
            )
            write_log(f"PROJECT CREATE id={project_id or '-'} path={path} source=TUI")
            self.reload()
            self.messages = [
                t("LANCTL.UI.MESSAGE.PROJECT_CREATED_AND_ACTIVATED_VALUE", value0=f"{path}")
            ]
            self.show_project_manager()
        except (OSError, ValueError, sqlite3.DatabaseError) as error:
            from lanctl.core.errors import errors

            errors.from_exception(
                error,
                origin="LANCTL.TUI.ProjectManager.Create",
                code="PROJECT.MANAGER.CREATE_FAILED",
                level=34,
                details={"project": str(destination)},
                print_output=False,
            )
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_CREATE_THE_PROJECT_VALUE", value0=f"{error}")
            ]

    def _delete_project_from_manager(self, item) -> None:
        from lanctl.core.projects.catalog import ProjectCatalog

        path = item.path.resolve()
        active = str((self.project_info or {}).get("path") or "")
        if active and str(path).casefold() == str(Path(active).resolve()).casefold():
            self.messages = [
                t(
                    "LANCTL.UI.SCREEN.CANNOT_DELETE_THE_ACTIVE_PROJECT_ACTIVATE_ANOTHER_PROJECT_FIRST"
                )
            ]
            return
        confirmation = self._read_text(
            t("LANCTL.UI.DETAIL.TYPE_ELIMINAR_TO_DELETE_VALUE", value0=f"{item.name}")
        )
        if confirmation != "ELIMINAR":
            self.messages = [t("LANCTL.UI.SCREEN.DELETION_CANCELLED")]
            return
        try:
            ProjectCatalog().remove(path, delete_file=True)
            from lanctl.core.logger import write_log
            from lanctl.core.plugins import get_plugin_manager

            get_plugin_manager().events.emit(
                "LANCTL.Project.File.Close",
                {"path": str(path), "project_id": item.project_id or None},
            )
            write_log(f"PROJECT DELETE id={item.project_id or '-'} path={path} source=TUI")
            self.messages = [t("LANCTL.UI.MESSAGE.PROJECT_DELETED_VALUE", value0=f"{path}")]
            self.show_project_manager()
        except (OSError, sqlite3.DatabaseError) as error:
            from lanctl.core.errors import errors

            errors.from_exception(
                error,
                origin="LANCTL.TUI.ProjectManager.Delete",
                code="PROJECT.MANAGER.DELETE_FAILED",
                level=38,
                details={"project": str(path)},
                print_output=False,
            )
            self.messages = [
                t("LANCTL.UI.MESSAGE.COULD_NOT_DELETE_THE_PROJECT_VALUE", value0=f"{error}")
            ]

    def _handle_help_key(self, modal: ModalState, key: str) -> None:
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
            modal.pages[1] = _help_command_detail(modal.items[modal.selected])
            modal.scroll = max(0, modal.selected - 5)
        elif key == "ENTER":
            modal.pages[1] = _help_command_detail(modal.items[modal.selected])
            modal.tab_index = 1
            modal.scroll = 0
        elif key == "TAB":
            self._prepare_help_command(modal)

    def _prepare_help_command(self, modal: ModalState) -> None:
        entry = modal.items[modal.selected]
        self.command = f"{entry.name} "
        self.cursor = len(self.command)
        self.modal = None
        self.messages = [
            t(
                "LANCTL.UI.MESSAGE.COMMAND_PREPARED_VALUE_COMPLETE_ITS_ARGUMENTS_AND_PRESS_ENTER",
                value0=f"{entry.name}",
            )
        ]

    def _handle_settings_key(self, modal: ModalState, key: str) -> None:
        if modal.tabs and modal.tabs[modal.tab_index] == "EXIT":
            self._handle_settings_exit_key(modal, key)
            return
        previous_tab = modal.tab_index
        SettingsEditor.handle_key(
            modal,
            key,
            close=lambda: self._open_settings_exit(modal),
            open_remote_users=self.show_remote_users,
        )
        if modal.tabs and modal.tabs[modal.tab_index] == "EXIT":
            modal.tab_selections[-1] = previous_tab
            modal.selected = 0
            modal.footer = t("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_BACK")

    def _handle_remote_users_key(self, modal: ModalState, key: str) -> None:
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
            username = self._read_text(t("LANCTL.UI.SCREEN.NEW_USER"))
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
                t("LANCTL.UI.SCREEN.NEW_LEVEL_VIEWER_OPERATOR_MANAGER_ADMINISTRATOR")
            )
            if not role:
                return
            result, output = self._remote_access_capture(
                ["user", "set-role", username, "--role", role]
            )
        elif key.casefold() == "e":
            action = "disable" if modal.items[modal.selected].get("enabled") else "enable"
            result, output = self._remote_access_capture(["user", action, username])
        elif key == "DELETE":
            confirmation = self._read_text(
                t("LANCTL.UI.DETAIL.TYPE_ELIMINAR_TO_DELETE_VALUE", value0=f"{username}")
            )
            if confirmation != "ELIMINAR":
                return
            result, output = self._remote_access_capture(["user", "delete", username])
        else:
            return
        self._finish_remote_user_action(result, output)

    def _handle_project_close_key(self, modal: ModalState, key: str) -> None:
        if key == "ESC":
            self.modal = None
            self.messages = [t("LANCTL.UI.SCREEN.CLOSE_CANCELLED_THE_PROJECT_REMAINS_OPEN")]
            return
        if key in ("LEFT", "UP", "RIGHT", "DOWN"):
            modal.selected = 1 - modal.selected
            return
        normalized = key.casefold()
        if normalized in {"s", "y"}:
            modal.selected = 0
        elif normalized == "n":
            modal.selected = 1
        elif key != "ENTER":
            return
        from lanctl.core.projects.save_policy import remember_close_answer

        remember_close_answer(str(modal.items[modal.selected]))
        self.modal = None
        self.running = False

    def _request_project_activation(self, path: Path) -> None:
        from lanctl.core.projects.save_policy import workspace_is_dirty

        if getattr(self, "scanning", False):
            self.messages = [
                t(
                    "LANCTL.UI.SCREEN.CLOSE_THIS_WINDOW_AND_PRESS_ESC_TO_CANCEL_THE_SCAN_BEFORE_CHANGING_PROJECTS"
                )
            ]
            if self.modal:
                self.modal.footer = self.messages[0]
            return
        settings = load_config()
        current = str(settings.get("activeProject") or "").strip()
        target = str(path.resolve())
        if current and Path(current).resolve() != Path(target) and workspace_is_dirty(settings):
            self.pending_project_path = target
            self._open_modal(
                ModalState(
                    kind="project_switch",
                    title=t("LANCTL.UI.STATUS.UNSAVED_CHANGES"),
                    tabs=[t("LANCTL.UI.VIEW.CHANGE_PROJECT")],
                    pages=[
                        [
                            t("LANCTL.UI.SCREEN.SAVE_CHANGES_AND_OPEN_THE_SELECTED_PROJECT"),
                            t("LANCTL.UI.SCREEN.DISCARD_CHANGES_AND_OPEN_THE_SELECTED_PROJECT"),
                            t("LANCTL.UI.SCREEN.CANCEL_AND_KEEP_THE_CURRENT_PROJECT"),
                        ]
                    ],
                    items=["save", "discard", "cancel"],
                    footer=t("LANCTL.UI.SCREEN.SELECT_ENTER_CONFIRM_ESC_CANCEL"),
                    max_width=90,
                    max_height=14,
                )
            )
            return
        self._activate_project_path(target)

    def _activate_project_path(self, path: str, *, discard_changes: bool = False) -> None:
        from lanctl.core.projects.workspace import activate_project_workspace

        try:
            activate_project_workspace(path, discard_changes=discard_changes)
            self.modal = None
            self.reload()
            self._set_terminal_message(
                t("LANCTL.UI.MESSAGE.PROJECT_ACTIVATED_VALUE", value0=f"{path}")
            )
        except (OSError, RuntimeError, ValueError, sqlite3.DatabaseError) as error:
            self._set_terminal_message(
                t("LANCTL.UI.MESSAGE.COULD_NOT_CHANGE_PROJECTS_VALUE", value0=f"{error}")
            )
            self.show_project_manager()
            if self.modal:
                self.modal.footer = t("LANCTL.UI.MESSAGE.ERROR_VALUE_ESC_CLOSE", value0=f"{error}")

    def _handle_project_switch_key(self, modal: ModalState, key: str) -> None:
        if key == "ESC":
            self.pending_project_path = None
            self.show_project_manager()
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
        target, self.pending_project_path = self.pending_project_path, None
        if action == "cancel" or not target:
            self.show_project_manager()
            return
        if action == "save":
            from lanctl.core.projects.save_policy import SaveTrigger, save_active_project

            try:
                save_active_project(SaveTrigger.CHANGE, force=True)
            except (OSError, RuntimeError, ValueError, sqlite3.DatabaseError) as error:
                modal.footer = t(
                    "LANCTL.UI.MESSAGE.ERROR_SAVING_VALUE_ESC_CANCEL", value0=f"{error}"
                )
                self.pending_project_path = target
                return
        self._activate_project_path(target, discard_changes=action == "discard")

    def _finish_remote_user_action(self, result: int, output: str) -> None:
        cleaned = _clean_tui_output(output)
        self.messages = cleaned[-2:] if cleaned else [t("LANCTL.UI.SCREEN.REMOTE_USER_UPDATED")]
        if result == 0:
            self.show_remote_users()
        elif self.modal:
            self.modal.footer = t(
                "LANCTL.UI.MESSAGE.ERROR_VALUE_ESC_BACK",
                value0=f"{(cleaned[-1] if cleaned else 'operación rechazada')}",
            )

    @staticmethod
    def _settings_field_indices(modal: ModalState) -> list[int]:
        return SettingsEditor.field_indices(modal)

    def _save_settings(self, modal: ModalState) -> None:
        changed = [
            field
            for field in modal.items
            if field.value != field.original or field.visible != field.original_visible
        ]
        if not changed:
            self.modal = None
            self.messages = [t("LANCTL.UI.SCREEN.SETTINGS_THERE_WERE_NO_PENDING_CHANGES")]
            return
        from lanctl.apps.suite.settings import save_form_values
        from lanctl.core.project_context import project_identity, project_operation, require_project
        from lanctl.core.settings_policy import SettingsContext

        values, visibility = {}, {}
        for field in changed:
            value = field.value.strip()
            if field.key.startswith(("tuiKey.", "tuiFixed.")):
                action = field.key.split(".", 1)[1]
                if field.visible != field.original_visible:
                    visibility[action] = field.visible.casefold()
                if field.key.startswith("tuiKey.") and field.value != field.original:
                    values[field.key] = value
            elif field.key.startswith("tuiFooter."):
                visibility[field.key.split(".", 1)[1]] = value.casefold()
            else:
                values[field.key] = value
        try:
            with project_operation():
                previous = getattr(self, "_project_config", None)
                if previous is not None:
                    require_project(project_identity(previous))
                save_form_values(values, SettingsContext("tui"), visibility=visibility)
        except (ValueError, TypeError, OSError, RuntimeError) as error:
            from lanctl.core.errors import errors

            event = errors.from_exception(
                error,
                origin="LANCTL.TUI.Settings.Save",
                code="TUI.SETTINGS.SAVE",
                level=30,
                print_output=False,
            )
            modal.footer = t(
                "LANCTL.UI.MESSAGE.ERROR_VALUE_VALUE_ENTER_RETRY_ESC_BACK",
                value0=f"{error}",
                value1=f"{event.error_id}",
            )
            return
        self.modal = None
        self.reload()
        self._set_command_output(t("LANCTL.UI.TEXT.SETTINGS_SAVED_SUCCESSFULLY"), 0)

    def _update_manager_detail(self, modal: ModalState) -> None:
        if not modal.items:
            return
        item = modal.items[modal.selected]
        if modal.kind == "plugins":
            modal.pages[1] = _plugin_detail(item)
        elif modal.kind == "projects":
            active = self.project_info.get("path", "") if self.project_info else ""
            modal.pages[1] = _project_detail(item, active)

    def run(self) -> int:
        if not _is_interactive_terminal(sys.stdin) or not _is_interactive_terminal(self.screen):
            raise OSError(
                "LANCTL TUI necesita una terminal interactiva; usa --cli o un comando "
                "normal cuando la entrada o la salida estén redirigidas"
            )
        if os.name == "nt":
            just_fix_windows_console()
            from msvcrt import getwch, kbhit

            key_available = kbhit

            def read_key() -> str:
                return _read_windows_key(getwch)

            terminal_mode = nullcontext()
        else:

            def key_available() -> bool:
                return posix_key_available(sys.stdin)

            def read_key() -> str:
                return read_posix_key(sys.stdin)

            terminal_mode = posix_terminal_mode(sys.stdin)

        self._read_key = read_key

        from lanctl.apps.access.root_control import RootInterfaceAgent

        agent = RootInterfaceAgent("tui", self.remote_actions.put).start()

        try:
            # La pantalla alternativa impide que cada repintado pase al
            # historial de la consola. Desactivar el ajuste automático evita
            # filas fantasma cuando una línea ocupa exactamente todo el ancho.
            self.screen.write(TUI_ENTER_SCREEN)
            self.screen.flush()
            if self.startup_modal:
                # Construye primero el fondo congelado sin forzar un escaneo:
                # los gestores no necesitan esperar a la detección de red.
                self.render()
                self._open_startup_modal()
            else:
                self.refresh()
            self.render()
            with terminal_mode:
                while self.running:
                    if (
                        getattr(self, "_external_data_pending", False)
                        and not self.modal
                        and not getattr(self, "scanning", False)
                    ):
                        self._external_data_pending = False
                        self._apply_remote_action({"action": "data-changed"})
                        self.render()
                    scan_changed = self._drain_scan_events()
                    if not self.remote_actions.empty():
                        self._apply_remote_action(self.remote_actions.get_nowait())
                        self.render()
                    elif key_available():
                        self.handle_key(read_key())
                        self.render()
                    elif scan_changed:
                        self.render()
                    else:
                        time.sleep(0.08)
        finally:
            self.cancel_refresh()
            if self._scan_thread is not None and self._scan_thread.is_alive():
                self._scan_thread.join(timeout=1.0)
            agent.stop()
            self._read_key = None
            self.screen.write(TUI_LEAVE_SCREEN)
            self.screen.flush()
        return 0

    def _apply_remote_action(self, command: dict) -> None:
        action = command.get("action")
        if action in {"data-changed", "refresh"}:
            if self.modal or getattr(self, "scanning", False):
                self._external_data_pending = True
                return
            self.reload()
            self.messages = [
                t("LANCTL.UI.SCREEN.INVENTORY_SYNCHRONIZED_CHANGES_FROM_ANOTHER_SESSION")
            ]
            return
        if action != "view":
            return
        view = str(command.get("value", "tui")).casefold()
        if view == "tui":
            self.modal = None
        elif view == "plugins":
            self.show_plugin_manager()
        elif view == "projects":
            self.show_project_manager()
        elif view == "settings":
            self.show_settings()

    def _open_startup_modal(self) -> None:
        actions = {
            "plugins": self.show_plugin_manager,
            "projects": self.show_project_manager,
            "settings": self.show_settings,
        }
        try:
            actions[self.startup_modal]()
        except KeyError as error:
            raise ValueError(f"ventana TUI desconocida: {self.startup_modal}") from error


def _is_interactive_terminal(stream) -> bool:
    """Consulta isatty sin asumir que el stream capturado implementa una consola."""
    try:
        return bool(stream.isatty())
    except (AttributeError, OSError, ValueError):
        return False


def _credential_user_map(config: dict) -> dict[str, str]:
    """Carga únicamente usuarios seguros; nunca expone contraseñas al TUI."""

    from lanctl.core.credentials import CredentialStore

    try:
        metadata = CredentialStore(
            str(config.get("credentials", "data/lc/.credentials"))
        ).metadata()
    except (OSError, ValueError):
        return {}
    return {
        str(entry.get("credentialId", "")): str(entry.get("username", "")).strip()
        for entry in metadata
        if str(entry.get("credentialId", "")).strip()
    }


def _device_user_labels(device, usernames: dict[str, str]) -> str:
    credentials = getattr(device, "credentials", {}) or {}
    labels = [
        f"{usernames.get(reference) or '?'}@{protocol}"
        for protocol, reference in credentials.items()
    ]
    return ",".join(labels) or "-"


def _device_key(mac: str, ip: str) -> str:
    return f"mac:{mac.upper()}" if mac else f"ip:{ip}"


def _clean_tui_output(value: str) -> list[str]:
    """Normaliza retornos externos antes de colocarlos en el panel inferior."""
    normalized = value.replace("\r\n", "\n").replace("\r", "\n")
    normalized = ANSI_ESCAPE.sub("", normalized)
    normalized = CONTROL_CHARACTER.sub("", normalized).expandtabs(4)
    lines = [line.rstrip() for line in normalized.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return lines or [""]


def _fit_ansi(value: str, width: int) -> str:
    """Recorta texto coloreado contando solo caracteres visibles."""
    if width <= 0:
        return ""
    plain = ANSI_ESCAPE.sub("", value)
    if len(plain) <= width:
        return value
    target = max(0, width - 1)
    output: list[str] = []
    visible = 0
    position = 0
    for match in ANSI_ESCAPE.finditer(value):
        segment = value[position : match.start()]
        take = max(0, min(len(segment), target - visible))
        output.append(segment[:take])
        visible += take
        if visible >= target:
            break
        output.append(match.group(0))
        position = match.end()
    else:
        output.append(value[position : position + max(0, target - visible)])
    return "".join(output) + "…" + RESET


def _selectable_output_indexes(lines: list[str]) -> list[int]:
    """Localiza las filas de datos situadas tras separadores de tabla."""
    selectable: list[int] = []
    inside_table = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped and re.fullmatch(r"[-─═=\s]+", stripped):
            inside_table = True
            continue
        if inside_table and stripped.startswith("["):
            inside_table = False
            continue
        if inside_table and stripped:
            # Una nueva cabecera seguida de otro separador se descartará al
            # recalcular el bloque; las filas ordinarias quedan navegables.
            selectable.append(index)
        elif inside_table and not stripped:
            inside_table = False
    return selectable


def _compact_timestamp(value: str) -> str:
    if not value:
        return "-"
    try:
        return datetime.fromisoformat(value).strftime("%m/%d %H:%M")
    except ValueError:
        return value


def _inject_selected_group_element(parts: list[str], selector: str) -> list[str]:
    """Completa -add/-remove con el elemento resaltado dentro del TUI."""
    contextual = list(parts)
    if (
        selector
        and len(contextual) >= 3
        and contextual[0].casefold() == "group"
        and contextual[-1].casefold() in ("-add", "-remove")
    ):
        contextual.append(selector)
    return contextual


def _translate_tui_element(parts: list[str], selected: str) -> list[str]:
    """Traduce la sintaxis corta del TUI al comando element canónico."""
    if not parts or parts[0].casefold() != "element":
        return list(parts)
    if len(parts) == 1:
        if not selected:
            raise ValueError("selecciona un elemento o indica su IP, MAC o alias")
        return ["element", selected]

    add_aliases = ("-add", "--add")
    if parts[1].casefold() in add_aliases:
        if len(parts) < 3:
            raise ValueError("usa: element -add MAC [-name ...] [-alias ...]")
        return list(parts)

    option_map = {
        "-ip": "ip",
        "--ip": "ip",
        "ip": "ip",
        "-name": "name",
        "--name": "name",
        "name": "name",
        "-alias": "alias",
        "--alias": "alias",
        "alias": "alias",
        "-description": "description",
        "--description": "description",
        "description": "description",
        "-group": "group",
        "--group": "group",
        "group": "group",
        "-cnf": "cnf",
        "--cnf": "cnf",
        "cnf": "cnf",
        "-idf": "idf",
        "--idf": "idf",
        "idf": "idf",
        "-protocol": "protocol",
        "--protocol": "protocol",
        "protocol": "protocol",
        "-delete": "delete",
        "--delete": "delete",
        "-del": "delete",
        "-delate": "delete",
        "delete": "delete",
        "del": "delete",
        "remove": "delete",
    }
    first = parts[1].casefold()
    if first in option_map:
        if not selected:
            raise ValueError("no hay ningún elemento seleccionado")
        # Las opciones de edición son componibles. Inserta únicamente el
        # selector contextual y conserva todas las opciones para argparse.
        if first.startswith("-") and first not in (
            "-delete",
            "--delete",
            "-del",
            "-delate",
        ):
            return ["element", selected, *parts[1:]]
        target, option_index = selected, 1
    else:
        target, option_index = parts[1], 2
        if len(parts) == 2:
            return ["element", target]

    option = parts[option_index].casefold()
    if option not in option_map:
        # Conserva la sintaxis avanzada anterior: `element OBJETIVO edit ...`.
        return list(parts)
    action = option_map[option]
    if option.startswith("-") and action != "delete":
        return list(parts)
    values = parts[option_index + 1 :]
    if action == "delete":
        if values and values != ["--yes"]:
            raise ValueError("element -delete no acepta valores")
        return ["element", target, "delete", *values]
    if not values:
        raise ValueError(f"falta el valor para element {parts[option_index]}")
    return ["element", target, action, *values]


def _spinner_character(index: int) -> str:
    sequence = "\\|/-"
    return sequence[index % len(sequence)]


class _TuiScanProgress:
    """Publica progreso thread-safe y expone cancelación cooperativa."""

    def __init__(self, events: queue.Queue, cancel_event: threading.Event) -> None:
        self.events = events
        self.cancel_event = cancel_event
        self.total = 1
        self.current = 0

    def _check_cancelled(self) -> None:
        if self.cancel_event.is_set():
            raise InterruptedError("escaneo cancelado")

    def cancelled(self) -> bool:
        return self.cancel_event.is_set()

    def begin(
        self,
        total: int,
        phase: str = "Search",
        found_total: int = 0,
        known_identities: dict[str, str] | None = None,
    ) -> None:
        self._check_cancelled()
        self.total = max(1, total)
        self.current = 0
        self.events.put(("begin", self.total))

    def phase(self, phase: str) -> None:
        self._check_cancelled()

    def found(self, *keys: str) -> None:
        self._check_cancelled()
        self.events.put(("found", keys))

    def advance(self, amount: int = 1) -> None:
        self._check_cancelled()
        self.current = min(self.total, self.current + amount)
        self.events.put(("advance", self.current))

    def complete(self) -> None:
        self._check_cancelled()
        self.current = self.total
        self.events.put(("advance", self.current))

    def clear(self) -> None:
        return


def _dhcp_boundary_indexes(devices, configured_range: str | None):
    indexes = [
        index for index, device in enumerate(devices) if _ip_in_range(device.ip, configured_range)
    ]
    if not indexes:
        return None, None
    return indexes[0], indexes[-1]


def _ip_in_range(value: str, configured_range: str | None) -> bool:
    if not configured_range:
        return False
    try:
        start_text, end_text = configured_range.split("-", 1)
        address = ipaddress.IPv4Address(value)
        return (
            ipaddress.IPv4Address(start_text.strip())
            <= address
            <= ipaddress.IPv4Address(end_text.strip())
        )
    except (ValueError, ipaddress.AddressValueError):
        return False


def _parse_list_filter(parts: list[str]) -> tuple[str, str]:
    if not parts or [part.casefold() for part in parts] in (["--all"], ["-all"]):
        return "all", ""
    lowered = [part.casefold() for part in parts]
    if lowered in (["-echo"], ["--echo"], ["--echo-only"]):
        return "echo", ""
    if lowered in (["--connected"], ["-connected"], ["--active"]):
        return "connected", ""
    if lowered in (
        ["--disconnected"],
        ["--disconect"],
        ["-disconnected"],
        ["-disconect"],
        ["--offline"],
    ):
        return "disconnected", ""
    if lowered in (["-dhcp"], ["--dhcp"]):
        return "dhcp", ""
    if lowered in (["-statics"], ["--statics"], ["--static"]):
        return "statics", ""
    if len(parts) == 2 and lowered[0] in ("-group", "--group"):
        return "group", parts[1].upper()
    raise ValueError("usa: list --all|--connected|--disconnected|-group NOMBRE|-dhcp|-statics")


def _last_meaningful_line(value: str) -> str:
    return next((line.strip() for line in reversed(value.splitlines()) if line.strip()), "")


def _command_tree_lines() -> list[str]:
    """Genera el árbol desde argparse para que F1 no quede desactualizado."""
    from lanctl.apps.ip.interfaces.cli.main import build_parser

    root = build_parser(include_plugin_commands=True)
    command_action = next(
        (action for action in root._actions if isinstance(action, argparse._SubParsersAction)),
        None,
    )
    if not command_action:
        return ["LANCTL", "└── (sin comandos registrados)"]
    unique: list[tuple[str, argparse.ArgumentParser]] = []
    seen: set[int] = set()
    for name, parser in command_action.choices.items():
        if id(parser) not in seen:
            seen.add(id(parser))
            unique.append((name, parser))
    lines = ["LANCTL"]
    for index, (name, parser) in enumerate(unique):
        last = index == len(unique) - 1
        lines.append(f"{'└──' if last else '├──'} {name}")
        nested = next(
            (
                action
                for action in parser._actions
                if isinstance(action, argparse._SubParsersAction)
            ),
            None,
        )
        if nested:
            names, nested_seen = [], set()
            for child, child_parser in nested.choices.items():
                if id(child_parser) not in nested_seen:
                    nested_seen.add(id(child_parser))
                    names.append(child)
            branch = "    " if last else "│   "
            for child_index, child in enumerate(names):
                lines.append(f"{branch}{'└──' if child_index == len(names) - 1 else '├──'} {child}")
    return lines


def _help_command_entries() -> list[HelpCommand]:
    """Construye un catálogo navegable desde el parser real de LANCTL."""
    from lanctl.apps.ip.interfaces.cli.main import build_parser

    root = build_parser(include_plugin_commands=True)
    command_action = next(
        (action for action in root._actions if isinstance(action, argparse._SubParsersAction)),
        None,
    )
    if command_action is None:
        return []
    descriptions = {
        action.dest: str(action.help or t("LANCTL.UI.TEXT.NO_DESCRIPTION"))
        for action in command_action._choices_actions
    }
    names_by_parser: dict[int, list[str]] = {}
    parsers: dict[int, argparse.ArgumentParser] = {}
    for name, parser in command_action.choices.items():
        names_by_parser.setdefault(id(parser), []).append(name)
        parsers[id(parser)] = parser

    entries = []
    for parser_id, names in names_by_parser.items():
        parser = parsers[parser_id]
        canonical, *aliases = names
        nested = next(
            (
                action
                for action in parser._actions
                if isinstance(action, argparse._SubParsersAction)
            ),
            None,
        )
        subcommands: list[str] = []
        if nested:
            seen: set[int] = set()
            for name, child_parser in nested.choices.items():
                if id(child_parser) not in seen:
                    seen.add(id(child_parser))
                    subcommands.append(name)
        options = []
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                continue
            label = _help_action_label(action)
            if label:
                options.append(f"{label:<30} {action.help or '-'}")
        usage = ANSI_ESCAPE.sub("", parser.format_usage()).strip()
        entries.append(
            HelpCommand(
                name=canonical,
                description=descriptions.get(
                    canonical, parser.description or t("LANCTL.UI.TEXT.NO_DESCRIPTION")
                ),
                usage=usage,
                aliases=tuple(aliases),
                subcommands=tuple(subcommands),
                options=tuple(options),
            )
        )
    return entries


def _help_action_label(action: argparse.Action) -> str:
    if action.option_strings:
        label = ", ".join(action.option_strings)
    elif action.dest not in (argparse.SUPPRESS, "==SUPPRESS=="):
        label = str(action.metavar or action.dest).upper()
    else:
        return ""
    if action.nargs != 0 and action.option_strings:
        label += f" {action.metavar or action.dest.upper()}"
    return label


def _help_command_detail(entry: HelpCommand) -> list[str]:
    lines = [f"COMANDO  LANCTL {entry.name}", ""]
    lines.extend(textwrap.wrap(entry.description, width=92) or [t("LANCTL.UI.TEXT.NO_DESCRIPTION")])
    lines.extend(("", t("LANCTL.UI.TEXT.USAGE"), f"  {entry.usage}"))
    if entry.aliases:
        lines.extend(("", "ALIAS", f"  {', '.join(entry.aliases)}"))
    if entry.subcommands:
        lines.extend(("", "SUBCOMANDOS", f"  {', '.join(entry.subcommands)}"))
    if entry.options:
        lines.extend(("", "OPCIONES", *(f"  {option}" for option in entry.options)))
    lines.extend(("", t("LANCTL.UI.SCREEN.TAB_PREPARES_THIS_COMMAND_AT_THE_TUI_PROMPT")))
    return lines


def _function_bar(
    width: int,
    visible_actions: list[str] | None = None,
    key_bindings: dict[str, str | None] | None = None,
) -> str:
    bindings = normalize_key_bindings(key_bindings)
    visible = normalize_footer_actions(visible_actions)
    labels = {
        "help": t("LANCTL.UI.TEXT.HELP"),
        "info": t("LANCTL.UI.TEXT.INFO"),
        "ping": "Ping",
        "refresh": t("LANCTL.UI.TEXT.REFRESH"),
        "plugins": t("LANCTL.UI.TEXT.PLUGINS"),
        "projects": t("LANCTL.UI.TEXT.PROJECTS"),
        "settings": t("LANCTL.UI.TEXT.SETTINGS_74A883A0"),
        "history": t("LANCTL.UI.TEXT.COMMANDS"),
        "search": t("LANCTL.INVENTORY.MANUAL.SEARCH"),
        "reload": t("LANCTL.COMMON.ACTION.RELOAD"),
        "edit": t("LANCTL.UI.TEXT.EDIT"),
        "groups": t("LANCTL.UI.TEXT.GROUPS"),
        "ports": t("LANCTL.UI.TEXT.PORTS"),
        "open": t("LANCTL.UI.TEXT.OPEN"),
        "save": t("LANCTL.UI.TEXT.SAVE"),
        "differences": t("LANCTL.UI.TEXT.CHANGES"),
        "copyLine": t("LANCTL.UI.TEXT.COPY"),
        "copyJson": "JSON",
        "console": t("LANCTL.UI.TEXT.CONSOLE"),
        "quit": t("LANCTL.UI.TEXT.CLOSE"),
        "deviceHistory": t("LANCTL.UI.TEXT.HISTORY"),
        "scanSelected": "Escanear",
        "filterActive": t("LANCTL.UI.TEXT.ACTIVE_DEVICES"),
        "filterDisconnected": "Offline",
        "filterAll": t("LANCTL.UI.TEXT.ALL"),
        "ssh": "SSH",
        "terminal": "Terminal",
        "credentials": t("LANCTL.UI.TEXT.CREDENTIALS"),
        "wakeOnLan": "WOL",
        "copyIp": "IP",
        "copyMac": "MAC",
        "projectStatus": t("LANCTL.UI.TEXT.PROJECT"),
        "select": t("LANCTL.UI.TEXT.SELECT"),
        "execute": t("LANCTL.UI.TEXT.EXECUTE"),
        "exit": t("LANCTL.UI.TEXT.QUIT"),
    }
    fixed_keys = {"select": "↑↓", "execute": "Enter", "exit": "Esc"}

    def display_key(value: str) -> str:
        normalized = value.replace("_", "+")
        return "Ctrl+" + normalized[5:] if normalized.startswith("CTRL+") else normalized

    buttons = []
    for action in visible:
        assigned = fixed_keys.get(action) or bindings[action]
        if assigned:
            buttons.append((display_key(assigned), labels[action]))
    compact_labels = {
        "Actualizar": "Act.",
        "Proyectos": "Proy.",
        "Settings": "Config.",
        "Comandos": "Cmd.",
        "Recargar": "Rec.",
        "Puertos": "Ports",
        "Cambios": "Camb.",
        "Consola": "CLI",
        "Guardar": "Guard.",
        "Copiar": "Cop.",
        "Seleccionar": "Selec.",
        "Ejecutar": "Ej.",
    }

    def button_width(item: tuple[str, str]) -> int:
        key, label = item
        return len(key) + len(label) + 3

    # Primero se compactan las etiquetas; si aún no caben, se eliminan de
    # forma ordenada las acciones menos esenciales. Ayuda, selección, ejecutar
    # y salir permanecen disponibles incluso en terminales estrechas.
    if sum(map(button_width, buttons)) + len(buttons) - 1 > width:
        buttons = [(key, compact_labels.get(label, label)) for key, label in buttons]
    removable_actions = (
        "projectStatus",
        "copyMac",
        "copyIp",
        "wakeOnLan",
        "credentials",
        "terminal",
        "ssh",
        "filterAll",
        "filterDisconnected",
        "filterActive",
        "scanSelected",
        "deviceHistory",
        "console",
        "differences",
        "groups",
        "ports",
        "open",
        "edit",
        "reload",
        "search",
        "quit",
        "copyJson",
        "copyLine",
        "save",
        "plugins",
        "projects",
        "history",
        "ping",
        "info",
        "settings",
        "refresh",
    )
    removable = [display_key(bindings[action]) for action in removable_actions if bindings[action]]
    for key in removable:
        if sum(map(button_width, buttons)) + max(0, len(buttons) - 1) <= width:
            break
        buttons = [item for item in buttons if item[0] != key]
    while buttons and sum(map(button_width, buttons)) + max(0, len(buttons) - 1) > width:
        buttons.pop(-2 if len(buttons) > 1 else -1)

    content = sum(map(button_width, buttons))
    gaps = max(0, len(buttons) - 1)
    free = max(0, width - content)
    gap_width, extra = divmod(free, gaps) if gaps else (0, 0)
    output = ""
    visible = 0
    for index, (key, label) in enumerate(buttons):
        spacing = "" if index == 0 else " " * (gap_width + (1 if index <= extra else 0))
        output += (
            f"{Back.BLACK}{spacing}{RESET}"
            f"{Style.BRIGHT}{Back.WHITE}{Fore.BLACK} {key} {RESET}"
            f"{Back.BLACK}{Fore.WHITE} {label}{RESET}"
        )
        visible += len(spacing) + button_width((key, label))
    return output + f"{Back.BLACK}{' ' * max(0, width - visible)}{RESET}"


def run_tui(startup_modal: str | None = None) -> int:
    return LanctlTui(startup_modal=startup_modal).run()
