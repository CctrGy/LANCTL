"""Shared LanEcho argument definitions without importing an application interface."""

from lanctl.shared.i18n import t


def add_echo_options(parser, *, standalone=False):
    if not standalone:
        enabled = parser.add_mutually_exclusive_group()
        enabled.add_argument(
            "--echo-scan",
            dest="echo_enabled",
            action="store_true",
            help=t("LANCTL.ECHO.HELP.ENABLED"),
        )
        enabled.add_argument(
            "--no-echo-scan",
            dest="echo_enabled",
            action="store_false",
            help=t("LANCTL.ECHO.HELP.DISABLED"),
        )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "-broadcast",
        "--broadcast",
        "--echo-broadcast",
        dest="echo_broadcast",
        action="store_true",
        help=t("LANCTL.ECHO.HELP.BROADCAST"),
    )
    mode.add_argument(
        "--echo-unicast",
        dest="echo_broadcast",
        action="store_false",
        help=t("LANCTL.ECHO.HELP.UNICAST"),
    )
    parser.add_argument("--echo-port", type=int, help=t("LANCTL.ECHO.HELP.PORT"))
    parser.add_argument("--echo-timeout", type=float, help=t("LANCTL.ECHO.HELP.TIMEOUT"))
    parser.add_argument("--echo-attempts", type=int, help=t("LANCTL.ECHO.HELP.ATTEMPTS"))
    parser.set_defaults(echo_enabled=True if standalone else None, echo_broadcast=None)
