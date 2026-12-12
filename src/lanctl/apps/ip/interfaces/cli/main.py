from __future__ import annotations

import argparse
import io
import os
import sys
import time
from contextlib import redirect_stdout, suppress
from contextvars import ContextVar
from importlib import import_module

from lanctl import __version__
from lanctl.core.errors import LanctlError
from lanctl.core.log_cleanup import run_automatic_log_cleanup
from lanctl.core.logger import write_log
from lanctl.core.session import coordinated_launcher
from lanctl.shared.i18n import t

# El registro usa nombres importables para que `lanctl --version` no cargue
# drivers de red, GUI, SSH y plugins antes de saber qué modo se ha solicitado.
_COMMAND_REGISTRARS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("lanctl.apps.ip.interfaces.cli.commands.ephemeral", ("register_ephemeral_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.list", ("register_list_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.recurrent", ("register_recurrent_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.ping", ("register_ping_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.open", ("register_open_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.settings", ("register_settings_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.call", ("register_call_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.search", ("register_search_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.scan", ("register_scan_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.cnf", ("register_cnf_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.credential", ("register_credential_command",)),
    (
        "lanctl.apps.ip.interfaces.cli.commands.download_settings",
        ("register_gateway_command", "register_download_settings_command"),
    ),
    ("lanctl.apps.ip.interfaces.cli.commands.protocol", ("register_protocol_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.ssh", ("register_ssh_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.radmin", ("register_radmin_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.wol", ("register_wol_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.history", ("register_history_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.monitor", ("register_monitor_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.access", ("register_access_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.smb", ("register_smb_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.terminal", ("register_terminal_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.switch", ("register_switch_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.group", ("register_group_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.element", ("register_element_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.project", ("register_project_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.plugin", ("register_plugin_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.language", ("register_language_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.error", ("register_error_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.database", ("register_database_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.demo", ("register_demo_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.lanwire", ("register_lanwire_command",)),
    ("lanctl.apps.ip.interfaces.cli.commands.lab", ("register_lab_command",)),
)
_MAIN_DEPTH: ContextVar[int] = ContextVar("lanctl_main_depth", default=0)
_LEGACY_GUI_ENV = "LANCTL_ENABLE_LEGACY_GUI"


def legacy_gui_enabled() -> bool:
    """Permite ejecutar la GUI congelada solo desde una instalación de desarrollo."""

    return os.environ.get(_LEGACY_GUI_ENV, "").strip().casefold() in {"1", "true", "yes", "on"}


def configure_utf8_stdio() -> None:
    """Normaliza la salida textual, incluida la que se redirige a otro proceso."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            # Consolas embebidas y algunos lanzadores no permiten
            # reconfigurar el flujo; en ellos se conserva el contrato dado.
            with suppress(AttributeError, OSError, ValueError):
                reconfigure(encoding="utf-8", errors="replace")


def register_commands(
    commands: argparse._SubParsersAction, include_plugin_commands: bool = False
) -> None:
    for module_name, registrar_names in _COMMAND_REGISTRARS:
        module = import_module(module_name)
        for registrar_name in registrar_names:
            getattr(module, registrar_name)(commands)
    if include_plugin_commands:
        from lanctl.core.plugins.declarative_commands import register_declarative_commands

        register_declarative_commands(commands)


def run_global_cli() -> int:
    """Carga la consola persistente únicamente cuando se solicita ``--cli``."""

    from lanctl.apps.ip.interfaces.cli.commands.modes import run_global_cli as run

    return run()


def print_error(message: str) -> None:
    """Evita cargar Colorama durante rutas rápidas como ``--version``."""

    from lanctl.core.console import error

    error(message)


def build_parser(
    include_plugin_commands: bool = False, *, program_name: str = "LANCTL"
) -> argparse.ArgumentParser:
    from lanctl.core.parser import LANCTLArgumentParser

    parser = LANCTLArgumentParser(
        prog=program_name,
        description=t("LANCTL.CORE.APP.DESCRIPTION"),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help=t("LANCTL.UI.TEXT.SHOW_THE_VERSION_AND_EXIT"),
    )
    detail = parser.add_mutually_exclusive_group()
    detail.add_argument(
        "--quiet",
        action="store_true",
        help=t("LANCTL.UI.TEXT.SUPPRESS_SUCCESSFUL_OUTPUT_PRESERVE_ERRORS"),
    )
    detail.add_argument(
        "--verbose",
        action="store_true",
        help=t("LANCTL.UI.TEXT.ADD_EXECUTION_DIAGNOSTICS_TO_STDERR"),
    )

    parser.add_argument(
        "--gui",
        action="store_true",
        help=t("LANCTL.UI.TEXT.OPEN_THE_LANIP_GRAPHICAL_INTERFACE"),
    )
    parser.add_argument(
        "--first-scan",
        action="store_true",
        help=t(
            "LANCTL.UI.TEXT.REQUEST_FIRST_SCAN_CONFIRMATION_WHEN_OPENING_THE_GUI_DO_NOT_SCAN_AUTOMATICALLY"
        ),
    )
    parser.add_argument(
        "--cli",
        "-cli",
        action="store_true",
        help=t("LANCTL.CORE.APP.CLI_HELP"),
    )
    parser.add_argument(
        "-tui",
        "--tui",
        nargs="?",
        const="inventory",
        default=None,
        type=str.casefold,
        choices=("inventory", "plugins", "projects", "settings"),
        metavar="VENTANA",
        help=(
            t(
                "LANCTL.UI.MESSAGE.VALUE_CAN_OPEN_PLUGINS_PROJECTS_OR_SETTINGS_DIRECTLY",
                value0=f"{t('LANCTL.CORE.APP.TUI_HELP')}",
            )
        ),
    )
    parser.add_argument(
        "-project",
        "--project",
        dest="startup_project",
        metavar="ARCHIVO.vlf",
        help=(t("LANCTL.UI.TEXT.SELECT_A_VLF_PROJECT_BEFORE_OPENING_THE_TUI_OR_RUNNING_A_COMMAND")),
    )
    commands = parser.add_subparsers(dest="command", metavar="COMANDO")
    register_commands(commands, include_plugin_commands)
    return parser


def _should_close_active_project(interactive_launch: bool, settings: dict) -> bool:
    """Evita preguntas de cierre en comandos no interactivos salvo petición expresa."""

    from lanctl.core.projects.save_policy import SaveMode, normalize_save_mode

    mode = normalize_save_mode(str(settings.get("projectSaveMode", SaveMode.MANUAL.value)))
    prompt_allowed = bool(settings.get("cliPromptSaveOnCommandExit", False))
    return not (
        not interactive_launch
        and mode == SaveMode.MANUAL_CLOSE_CONSULT.value
        and not prompt_allowed
    )


@coordinated_launcher("lanip")
def main(argv: list[str] | None = None, *, program_name: str = "LANCTL") -> int:
    configure_utf8_stdio()
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == "-scan":
        arguments[0] = "list"
    interactive_launch = not arguments or any(
        argument in ("--cli", "-cli", "--gui", "--tui", "-tui") for argument in arguments
    )
    if arguments and arguments[0] == "-e":
        arguments[0] = "ephemeral"
    ephemeral_requested = "ephemeral" in arguments
    from lanctl.core.parser import has_help_argument, normalize_help_arguments

    help_requested = has_help_argument(arguments)
    arguments = normalize_help_arguments(arguments)
    if arguments == ["--version"]:
        print(f"LANCTL {__version__}")
        raise SystemExit(0)
    if help_requested:
        return build_parser(include_plugin_commands=False, program_name=program_name).parse_args(
            arguments
        )
    depth = _MAIN_DEPTH.get()
    depth_token = _MAIN_DEPTH.set(depth + 1)
    autosave_scheduler = None
    gui_owns_close = False
    project_independent = ephemeral_requested
    try:
        from lanctl.core.data_migration import ensure_data_layout

        if not project_independent:
            ensure_data_layout()
            run_automatic_log_cleanup()
        from lanctl.shared.i18n import initialize_language, t

        initialize_language()
        from lanctl.shared.assets.icons import initialize_icons

        initialize_icons()
        from lanctl.core.plugins import get_plugin_manager

        manager = get_plugin_manager()
        plugins_active = not load_plugin_safe_mode() and manager.activate_enabled()
        write_log(f"COMMAND LANCTL {' '.join(arguments)}".rstrip())
        parser = build_parser(include_plugin_commands=True, program_name=program_name)
        args = parser.parse_args(arguments)
        if args.first_scan and (not args.gui or args.command or args.cli or args.tui):
            parser.error("--first-scan requiere --gui sin otros modos ni comandos")
        project_independent = bool(getattr(args, "project_independent", False))
        if plugins_active and (args.tui or (not args.command and not args.cli and not args.gui)):
            from lanctl.core.terminal_integration import route_tui

            if route_tui(manager, arguments):
                # The child owns project activation and session persistence.
                project_independent = True
                return 0
        if plugins_active:
            mode = (
                "tui"
                if args.tui
                else "cli"
                if args.cli
                else "gui"
                if args.gui
                else "tui"
                if not args.command
                else "command"
            )
            manager.events.emit(
                "LANCTL.Core.Lifecycle.Startup",
                {"version": __version__, "mode": mode},
            )
        if args.startup_project and project_independent:
            raise ValueError("ephemeral no admite --project ni utiliza el proyecto activo")
        if args.startup_project:
            from lanctl.core.projects import activate_project_workspace

            workspace = activate_project_workspace(args.startup_project)
            manager.events.emit(
                "LANCTL.Project.File.Open",
                {
                    "path": str(workspace.project),
                    "project_id": workspace.project_id,
                },
            )
            write_log(f"PROJECT USE id={workspace.project_id} path={workspace.project}")
        if depth == 0 and not project_independent:
            from lanctl.core.projects.save_policy import start_autosave_scheduler

            autosave_scheduler = start_autosave_scheduler()
        if args.gui:
            if args.first_scan:
                from lanctl.core.first_scan import request_first_scan

                request_first_scan()
            from lanctl.apps.ip.interfaces.gui.desktop import run_gui

            gui_owns_close = True
            return run_gui()
        if args.tui or (not args.command and not args.cli):
            from lanctl.apps.ip.interfaces.tui.main import run_tui

            return run_tui(None if args.tui in (None, "inventory") else args.tui)
        if args.cli:
            return run_global_cli()
        from lanctl.core.project_context import project_operation

        with project_operation():
            result = _run_handler(args)
            if not project_independent:
                from lanctl.core.projects.save_policy import SaveTrigger, save_active_project

                save_active_project(SaveTrigger.CHANGE)
        return result
    except KeyboardInterrupt:
        print_error(t("LANCTL.CORE.APP.CANCELLED"))
        return 130
    except LanctlError as error:
        if error.print_output:
            print_error(error.event.terminal_message())
        return error.exit_code
    except (OSError, RuntimeError, ValueError) as error:
        from lanctl.core.errors import errors

        event = errors.from_exception(
            error,
            origin="LANCTL.Core.CLI.Command",
            code=f"CLI.{type(error).__name__.upper()}",
            level=46
            if isinstance(error, OSError)
            else 43
            if isinstance(error, RuntimeError)
            else 34,
            print_output=False,
        )
        print_error(event.terminal_message())
        return 2
    finally:
        _MAIN_DEPTH.reset(depth_token)
        if depth == 0 and not project_independent:
            try:
                if autosave_scheduler is not None:
                    autosave_scheduler.stop()
                from lanctl.core.config import load_config
                from lanctl.core.projects.save_policy import close_active_project

                settings = load_config()
                if not gui_owns_close and _should_close_active_project(
                    interactive_launch, settings
                ):
                    close_active_project()
            except Exception as error:  # noqa: BLE001 - el cierre no debe ocultar el resultado
                write_log(f"PROJECT AUTOSAVE CLOSE ERROR detail={error}")


def load_plugin_safe_mode() -> bool:
    from lanctl.core.config import load_config

    return bool(load_config().get("pluginSafeMode", False))


def _run_handler(args: argparse.Namespace) -> int:
    """Aplica quiet/verbose sin obligar a cada comando a duplicar la política."""

    quiet = bool(getattr(args, "quiet", False))
    verbose = bool(getattr(args, "verbose", False))
    started = time.perf_counter()
    command = str(getattr(args, "command", "") or "-")
    if verbose:
        print(f"LANCTL diagnostic: command={command} phase=start", file=sys.stderr)
    if quiet:
        with redirect_stdout(io.StringIO()):
            result = args.handler(args)
    else:
        result = args.handler(args)
    code = int(result or 0)
    if verbose:
        elapsed = time.perf_counter() - started
        print(
            f"LANCTL diagnostic: command={command} phase=end code={code} elapsed={elapsed:.3f}s",
            file=sys.stderr,
        )
    return code
