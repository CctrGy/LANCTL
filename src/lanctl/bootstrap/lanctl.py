"""Orquestador principal de las aplicaciones de la suite."""

from __future__ import annotations

import argparse
import copy
import sys
from contextlib import suppress

from lanctl import __version__
from lanctl.core.parser import (
    LANCTLArgumentParser,
    LANCTLHelpFormatter,
    has_help_argument,
    normalize_help_arguments,
)
from lanctl.core.session import coordinated_launcher
from lanctl.shared.i18n import initialize_language, t

_LAUNCHERS = {
    "lanip": ("ip", "LANCTL.UI.TEXT.LOGICAL_INVENTORY_DISCOVERY_IP_MAC_AND_SERVICES"),
    "lanwire": ("wire", "LANCTL.UI.TEXT.WIRING_PORTS_PANELS_AND_PHYSICAL_TOPOLOGY"),
    "lanrack": ("rack", "LANCTL.UI.TEXT.TECHNICAL_ROOMS_RACKS_RACK_UNITS_AND_EQUIPMENT"),
    "lanaccess": ("access", "LANCTL.UI.TEXT.USERS_CREDENTIALS_AND_REMOTE_ACCESS"),
    "lanmon": ("monitor", "LANCTL.UI.TEXT.MONITORING_EVENTS_INCIDENTS_AND_HISTORY"),
}


class _SuiteHelpFormatter(LANCTLHelpFormatter):
    """Group the root command list without changing parsing or accepted aliases."""

    def __init__(self, prog):
        super().__init__(prog)
        # Account for the extra category indentation when aligning descriptions.
        self._action_max_length = 26

    def _format_action_invocation(self, action):
        if any(
            option in action.option_strings
            for option in ("--cli", "--tui", "--web", "--github", "--reference")
        ):
            action = copy.copy(action)
            action.option_strings = [
                option for option in action.option_strings if option.startswith("--")
            ]
        return super()._format_action_invocation(action)

    def _format_action(self, action):
        if not isinstance(action, argparse._SubParsersAction):
            return super()._format_action(action)
        sections = (
            (t("LANCTL.SUITE.HELP.APPLICATIONS"), set(_LAUNCHERS) | {"plugin"}),
            (t("LANCTL.SUITE.HELP.OTHER_COMMANDS"), None),
        )
        children = list(action._get_subactions())
        content = []
        for title, names in sections:
            selected = [
                child for child in children if (child.dest in sections[0][1]) == (names is not None)
            ]
            self._indent()
            content.append(" " * self._current_indent + title + ":\n")
            self._indent()
            for child in selected:
                content.append(super()._format_action(child))
            self._dedent()
            self._dedent()
        return "".join(content)


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            with suppress(AttributeError, OSError, ValueError):
                reconfigure(encoding="utf-8", errors="replace")


def build_parser() -> LANCTLArgumentParser:
    parser = LANCTLArgumentParser(
        prog="LANCTL",
        formatter_class=_SuiteHelpFormatter,
        description=t("LANCTL.UI.TEXT.ROOT_ORCHESTRATOR_FOR_THE_LANCTL_SUITE_APPLICATIONS"),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help=t("LANCTL.UI.TEXT.SHOW_THE_COMMON_SUITE_VERSION_AND_EXIT"),
    )
    execution = parser.add_argument_group(t("LANCTL.SUITE.HELP.EXECUTION"))
    mode = execution.add_mutually_exclusive_group()
    mode.add_argument(
        "--deep-scan",
        action="store_true",
        help=t("LANCTL.DEEP_SCAN.HELP"),
    )
    mode.add_argument(
        "--cli", "-cli", action="store_true", help=t("LANCTL.UI.TEXT.OPEN_THE_MAIN_CONSOLE")
    )
    mode.add_argument(
        "--tui", "-tui", action="store_true", help=t("LANCTL.UI.TEXT.OPEN_THE_MAIN_TUI")
    )
    management = parser.add_argument_group(t("LANCTL.SUITE.HELP.MANAGEMENT"))
    management.add_argument("--git", action="store_true", help=t("LANCTL.SUITE.GIT.HELP"))
    for key, label in (
        ("web", t("LANCTL.SUITE.LINK.WEBSITE")),
        ("github", "GitHub"),
        ("reference", t("LANCTL.SUITE.LINK.REFERENCE")),
    ):
        management.add_argument(
            f"--{key}",
            f"-{key}",
            action="store_true",
            help=t("LANCTL.SUITE.LINK.HELP", label=label),
        )
    parser.add_argument(
        "--admin",
        action="store_true",
        help=t("LANCTL.UI.TEXT.EXPLICITLY_REQUEST_UAC_FOR_AN_INSTALLED_LAUNCHER_ON_WINDOWS"),
    )
    launchers = parser.add_subparsers(dest="launcher", metavar="LAUNCHER")
    for name, (alias, description) in _LAUNCHERS.items():
        child = launchers.add_parser(name, aliases=[alias], help=t(description), add_help=False)
        child.add_argument("arguments", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    for name in ("plugin", "settings", "language", "backend"):
        child = launchers.add_parser(
            name,
            aliases=["plugins"] if name == "plugin" else [],
            help=t("LANCTL.UI.TEXT.SHARED_SUITE_ADMINISTRATION"),
            add_help=False,
        )
        child.add_argument("arguments", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    from lanctl.apps.suite.shortcuts_cli import register_shortcut_command

    register_shortcut_command(launchers)
    setup = launchers.add_parser(
        "setup-defaults",
        help=t(
            "LANCTL.UI.TEXT.INITIALIZE_INSTALLATION_PREFERENCES_WITHOUT_OVERWRITING_EXISTING_ONES"
        ),
    )
    setup.add_argument(
        "--plugins",
        default="all",
        help=t("LANCTL.UI.TEXT.ALL_NONE_OR_COMMA_SEPARATED_OPTIONAL_PLUGIN_IDS"),
    )
    setup.add_argument(
        "--language", help=t("LANCTL.UI.TEXT.LANGUAGE_CODE_INCLUDED_IN_THIS_DISTRIBUTION")
    )
    setup.add_argument(
        "--change-language",
        action="store_true",
        help=t("LANCTL.UI.TEXT.EXPLICITLY_CHANGE_THE_LANGUAGE_OF_AN_EXISTING_INSTALLATION"),
    )
    completions = launchers.add_parser(
        "completions",
        help=t("LANCTL.UI.TEXT.REGISTER_OR_REMOVE_CLINK_COMPLETION_FOR_THE_CURRENT_USER"),
    )
    completions.add_argument("action", choices=("install", "uninstall"))
    # Presentation only: argparse still owns the same actions and aliases.
    parser._action_groups = [parser._positionals, execution, parser._optionals, management]
    return parser


def _run_launcher(name: str, arguments: list[str]) -> int:
    canonical = (
        "lanmon"
        if name == "monitor"
        else f"lan{name}"
        if name in {"ip", "wire", "rack", "access"}
        else name
    )
    if canonical == "lanip":
        from lanctl.bootstrap.lanip import main as application
    elif canonical == "lanwire":
        from lanctl.apps.wire.cli.main import main as application
    elif canonical == "lanrack":
        from lanctl.apps.rack.cli import main as application
    elif canonical == "lanaccess":
        from lanctl.apps.access.manager_cli import main as application
    else:
        from lanctl.bootstrap.lanmon import main as application
    return application(arguments)


def _run_management(arguments: list[str]) -> tuple[list[str], int | None]:
    flags = {"--git": "git"}
    for key in ("web", "github", "reference"):
        flags.update({f"-{key}": key, f"--{key}": key})
    # Only consume root options: child commands own their argument values.
    boundary = next(
        (i for i, word in enumerate(arguments) if not word.startswith("-")), len(arguments)
    )
    requested = list(dict.fromkeys(flags[word] for word in arguments[:boundary] if word in flags))
    if not requested or has_help_argument(arguments):
        return arguments, None
    remaining = [word for i, word in enumerate(arguments) if i >= boundary or word not in flags]
    if remaining and remaining[0] not in {"--deep-scan", "--admin"}:
        parser = build_parser()
        parsed, unknown = parser.parse_known_args(remaining)
        if unknown and not parsed.launcher:
            parser.error("unrecognized arguments: " + " ".join(unknown))
    import webbrowser

    from lanctl.core.official_links import get_official_links, open_official_link

    for key in requested:
        if key == "git":
            from lanctl.core.git_info import print_git_info

            print_git_info()
            continue
        print(get_official_links()[key])
        try:
            open_official_link(key)
        except (OSError, webbrowser.Error) as exc:
            from lanctl.core.errors import errors

            errors.from_exception(
                exc, origin="LANCTL.Suite.Links.Open", code="SUITE.LINK.OPEN.FAILED", level=24
            )
            return remaining, 2
    return remaining, None if remaining else 0


@coordinated_launcher("lanctl")
def main(argv: list[str] | None = None) -> int:
    initialize_language()
    configure_utf8_stdio()
    arguments = normalize_help_arguments(list(sys.argv[1:] if argv is None else argv))
    arguments, management_result = _run_management(arguments)
    if management_result is not None:
        return management_result
    if arguments and arguments[0] in {"-plugin", "--plugin", "-plugins", "--plugins", "plugins"}:
        arguments[0] = "plugin"
    if arguments == ["plugin"]:
        arguments.append("--help")
    if arguments and arguments[0] == "--deep-scan":
        from lanctl.core.deep_scan import main as deep_scan_main

        return deep_scan_main(arguments[1:])
    if arguments and arguments[0] == "shortcut":
        from lanctl.apps.suite.shortcuts_cli import run_shortcut

        return run_shortcut(build_parser().parse_args(arguments))
    if arguments and arguments[0] == "backend":
        from lanctl.core.coordination_cli import run

        return run(arguments[1:])
    if arguments and arguments[0] == "--admin" and not has_help_argument(arguments):
        from lanctl.core.errors import errors
        from lanctl.core.local_permissions import launch_elevated

        try:
            return launch_elevated(arguments[1:])
        except OSError as exc:
            errors.from_exception(
                exc, origin="LANCTL.Suite.Access.Elevate", code="SUITE.ELEVATION.DENIED", level=46
            )
            return 2
    if arguments and arguments[0] in {"plugin", "settings", "language"}:
        # Compatibility adapter; shared services remain the single source of state.
        from lanctl.bootstrap.lanip import main as ip_main

        return ip_main(arguments)
    if arguments and arguments[0] in {"setup-defaults", "completions"}:
        import json

        args = build_parser().parse_args(arguments)
        try:
            if args.launcher == "setup-defaults":
                from lanctl.core.installation import initialize_defaults

                result = initialize_defaults(
                    plugins=args.plugins,
                    language=args.language,
                    change_language=args.change_language,
                )
            elif args.launcher == "completions":
                from lanctl.core.clink_integration import configure_clink

                result = configure_clink(args.action)
            print(json.dumps(result, ensure_ascii=False))
            return 0
        except (OSError, ValueError) as exc:
            from lanctl.core.errors import errors

            errors.from_exception(
                exc,
                origin="LANCTL.Suite.Install.Configure",
                code="INSTALL.CONFIGURE.FAILED",
                level=43,
            )
            return 2
    launcher_names = {*_LAUNCHERS, "ip", "wire", "rack", "access", "monitor"}
    if has_help_argument(arguments):
        if arguments and arguments[0].casefold() in launcher_names:
            return _run_launcher(arguments[0].casefold(), arguments[1:])
        return build_parser().parse_args(arguments)
    if arguments and arguments[0].casefold() in launcher_names:
        return _run_launcher(arguments[0].casefold(), arguments[1:])
    if not arguments or arguments[0] in {"--cli", "-cli", "--tui", "-tui"}:
        from lanctl.apps.suite.interfaces import run_console

        args = build_parser().parse_args(arguments)
        if args.launcher:
            build_parser().error("usa lanctl LAUNCHER --cli o --tui")
        from lanctl.apps.access.settings_lifecycle import _recover_on_startup

        _recover_on_startup()
        return run_console(tui=args.tui)
    parser = build_parser()
    parser.parse_args(arguments)
    parser.error("indica un launcher o utiliza --cli / --tui")
