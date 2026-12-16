"""F1 command catalog and modal presentation; navigation remains in main."""

from __future__ import annotations

import argparse
import re
import textwrap

from lanctl.apps.ip.interfaces.tui.modal import HelpCommand, ModalState
from lanctl.shared.i18n import t

ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def _command_tree_lines() -> list[str]:
    """Genera el árbol desde argparse para que F1 no quede desactualizado."""
    from lanctl.apps.ip.interfaces.cli.main import build_parser

    root = build_parser(include_plugin_commands=True)
    command_action = next(
        (action for action in root._actions if isinstance(action, argparse._SubParsersAction)),
        None,
    )
    if not command_action:
        return ["LANCTL", f"└── {t('LANCTL.UI.SCREEN.NO_COMMANDS_RECORDED')}"]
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
    lines = [t("LANCTL.UI.HELP.COMMAND_TITLE", name=entry.name), ""]
    lines.extend(textwrap.wrap(entry.description, width=92) or [t("LANCTL.UI.TEXT.NO_DESCRIPTION")])
    lines.extend(("", t("LANCTL.UI.TEXT.USAGE"), f"  {entry.usage}"))
    if entry.aliases:
        lines.extend(("", t("LANCTL.UI.HELP.ALIASES"), f"  {', '.join(entry.aliases)}"))
    if entry.subcommands:
        lines.extend(("", t("LANCTL.UI.HELP.SUBCOMMANDS"), f"  {', '.join(entry.subcommands)}"))
    if entry.options:
        lines.extend(
            ("", t("LANCTL.UI.HELP.OPTIONS"), *(f"  {option}" for option in entry.options))
        )
    lines.extend(("", t("LANCTL.UI.SCREEN.TAB_PREPARES_THIS_COMMAND_AT_THE_TUI_PROMPT")))
    return lines


def help_modal(entries) -> ModalState:
    return ModalState(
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
                t("LANCTL.UI.HELP.NAVIGATION"),
                t("LANCTL.UI.SCREEN.SWITCH_BETWEEN_COMMANDS_DETAILS_AND_KEYS"),
                t("LANCTL.UI.SCREEN.SELECT_A_COMMAND_OR_SCROLL_CONTENT"),
                t("LANCTL.UI.SCREEN.PGUP_PGDN_JUMP_TEN_COMMANDS_OR_LINES"),
                t("LANCTL.UI.SCREEN.HOME_END_GO_TO_THE_FIRST_OR_LAST_COMMAND"),
                t("LANCTL.UI.SCREEN.ENTER_OPEN_DETAILS_FOR_THE_SELECTED_COMMAND"),
                t("LANCTL.UI.SCREEN.TAB_PREPARE_THE_SELECTED_COMMAND_AT_THE_PROMPT"),
                t("LANCTL.UI.SCREEN.F1_ESC_CLOSE_THIS_WINDOW"),
                "",
                t("LANCTL.UI.HELP.SHORTCUTS"),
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


def help_command_lines(modal) -> list[str]:
    lines = []
    for index, entry in enumerate(modal.items):
        marker = "▶" if index == modal.selected else " "
        aliases = f" ({', '.join(entry.aliases)})" if entry.aliases else ""
        lines.append(f"{marker} {entry.name:<22}{aliases:<24} {entry.description}")
    return lines


_command_tree_lines.__module__ = "lanctl.apps.ip.interfaces.tui.main"
_help_command_entries.__module__ = "lanctl.apps.ip.interfaces.tui.main"
_help_action_label.__module__ = "lanctl.apps.ip.interfaces.tui.main"
_help_command_detail.__module__ = "lanctl.apps.ip.interfaces.tui.main"
