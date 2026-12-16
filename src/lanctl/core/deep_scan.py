"""Compatibility entry point and CLI adapter for deep discovery."""

import json
import sys

from lanctl.apps.ip.domain.topology import infer_topology, normalize_mac  # noqa: F401
from lanctl.apps.ip.infrastructure.services.deep_scan import run as execute
from lanctl.apps.ip.infrastructure.services.deep_scan_switch import (  # noqa: F401
    COMMANDS,
    DRIVERS,
    collect_switch,
)
from lanctl.core import deep_scan_errors as diagnostics
from lanctl.core.errors import LanctlError
from lanctl.core.parser import LANCTLArgumentParser
from lanctl.shared.i18n import t


def run(args):
    report, exit_code = execute(args)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if exit_code == 2:
        for issue in report["issues"]:
            if issue["code"] == "DEEP_SCAN.OUTPUT":
                print(
                    f"{issue['severity']}: {issue['message']} ({issue['errorId']})", file=sys.stderr
                )
    return exit_code


class DeepScanParser(LANCTLArgumentParser):
    def error(self, message):
        # argparse text can contain arbitrary input: keep it out of persisted diagnostics.
        raise LanctlError(diagnostics.arguments(reason="parser"), print_output=False)


def build_parser():
    parser = DeepScanParser(
        prog="lanctl --deep-scan",
        description=t("LANCTL.DEEP_SCAN.DESCRIPTION"),
    )
    parser.add_argument(
        "--network",
        action="append",
        default=[],
        metavar="CIDR",
        help=t("LANCTL.DEEP_SCAN.NETWORK"),
    )
    parser.add_argument(
        "--switch",
        action="append",
        default=[],
        metavar="IP=DRIVER",
        help=t("LANCTL.DEEP_SCAN.SWITCH", drivers=", ".join(DRIVERS)),
    )
    parser.add_argument("--timeout", type=float, default=10, help=t("LANCTL.DEEP_SCAN.TIMEOUT"))
    parser.add_argument("--workers", type=int, default=16, help=t("LANCTL.DEEP_SCAN.WORKERS"))
    parser.add_argument("--max-hosts", type=int, default=1024, help=t("LANCTL.DEEP_SCAN.MAX_HOSTS"))
    parser.add_argument(
        "--discover-networks", action="store_true", help=t("LANCTL.DEEP_SCAN.DISCOVER_NETWORKS")
    )
    parser.add_argument(
        "--allow-discovered-network",
        action="append",
        default=[],
        metavar="CIDR",
        help=t("LANCTL.DEEP_SCAN.ALLOW_DISCOVERED_NETWORK"),
    )
    parser.add_argument("--output", help=t("LANCTL.DEEP_SCAN.OUTPUT"))
    # Compatibility CLI adapter: the application service owns discovery behavior.
    from lanctl.shared.echo_options import add_echo_options

    add_echo_options(parser)
    return parser


def main(argv=None):
    try:
        return run(build_parser().parse_args(argv))
    except LanctlError as exc:
        print(exc.event.terminal_message(), file=sys.stderr)
        return exc.exit_code
    except (KeyboardInterrupt, InterruptedError):
        print(diagnostics.cancelled().terminal_message(), file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001 - CLI last-resort boundary, never expose raw secrets
        print(
            diagnostics.unexpected(exceptionType=type(exc).__name__).terminal_message(),
            file=sys.stderr,
        )
        return 2
