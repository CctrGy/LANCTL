"""Legacy import adapter; scan comparison belongs to the LANIP domain.

Keep Device available for class type hints and the historical pickle namespace.
New consumers should import lanctl.apps.ip.domain.scan_differences.
"""

from lanctl.apps.ip.domain.models import Device as Device
from lanctl.apps.ip.domain.scan_differences import PROTECTED_FIELDS as PROTECTED_FIELDS
from lanctl.apps.ip.domain.scan_differences import SCANNED_FIELDS as SCANNED_FIELDS
from lanctl.apps.ip.domain.scan_differences import ScanDifferences as ScanDifferences
from lanctl.apps.ip.domain.scan_differences import compare_scan as compare_scan
