"""Central LANCTL diagnostics for deep discovery; never log raw vendor errors or secrets."""

from lanctl.core.errors import errors
from lanctl.shared.i18n import t


def arguments(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Arguments",
        code="DEEP_SCAN.ARGUMENTS",
        level=33,
        message=t("LANCTL.DEEP_SCAN.ERROR.ARGUMENTS"),
        details=details,
        print_output=False,
    )


def scope(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Scope",
        code="DEEP_SCAN.SCOPE",
        level=33,
        message=t("LANCTL.DEEP_SCAN.ERROR.SCOPE"),
        details=details,
        print_output=False,
    )


def interfaces(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Interfaces",
        code="DEEP_SCAN.INTERFACES",
        level=43,
        message=t("LANCTL.DEEP_SCAN.ERROR.INTERFACES"),
        details=details,
        print_output=False,
    )


def configuration(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Configuration",
        code="DEEP_SCAN.CONFIGURATION",
        level=43,
        message=t("LANCTL.DEEP_SCAN.ERROR.CONFIGURATION"),
        details=details,
        print_output=False,
    )


def network(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Network",
        code="DEEP_SCAN.NETWORK",
        level=46,
        message=t("LANCTL.DEEP_SCAN.ERROR.NETWORK"),
        details=details,
        print_output=False,
    )


def credential(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Credential",
        code="DEEP_SCAN.CREDENTIAL",
        level=44,
        message=t("LANCTL.DEEP_SCAN.ERROR.CREDENTIAL"),
        details=details,
        print_output=False,
    )


def dependency(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Dependency",
        code="DEEP_SCAN.DEPENDENCY",
        level=42,
        message=t("LANCTL.DEEP_SCAN.ERROR.DEPENDENCY"),
        details=details,
        print_output=False,
    )


def connection(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Connection",
        code="DEEP_SCAN.CONNECTION",
        level=46,
        message=t("LANCTL.DEEP_SCAN.ERROR.CONNECTION"),
        details=details,
        print_output=False,
    )


def table(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Table",
        code="DEEP_SCAN.TABLE",
        level=37,
        message=t("LANCTL.DEEP_SCAN.ERROR.TABLE"),
        details=details,
        print_output=False,
    )


def neighbor(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Neighbor",
        code="DEEP_SCAN.NEIGHBOR",
        level=35,
        message=t("LANCTL.DEEP_SCAN.ERROR.NEIGHBOR"),
        details=details,
        print_output=False,
    )


def coverage(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Coverage",
        code="DEEP_SCAN.COVERAGE",
        level=32,
        message=t("LANCTL.DEEP_SCAN.ERROR.COVERAGE"),
        details=details,
        print_output=False,
    )


def output(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Output",
        code="DEEP_SCAN.OUTPUT",
        level=43,
        message=t("LANCTL.DEEP_SCAN.ERROR.OUTPUT"),
        details=details,
        print_output=False,
    )


def unexpected(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Unexpected",
        code="DEEP_SCAN.UNEXPECTED",
        level=49,
        message=t("LANCTL.DEEP_SCAN.ERROR.UNEXPECTED"),
        details=details,
        print_output=False,
    )


def cancelled(**details):
    return errors.emit(
        origin="LANCTL.DeepScan.Cancelled",
        code="DEEP_SCAN.CANCELLED",
        level=21,
        message=t("LANCTL.DEEP_SCAN.ERROR.CANCELLED"),
        details=details,
        print_output=False,
    )
