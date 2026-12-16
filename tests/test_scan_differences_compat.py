"""The LANIP implementation preserves the historical core import contract."""

import base64
import pickle
import subprocess
import sys
from dataclasses import FrozenInstanceError
from typing import get_type_hints

import pytest

from lanctl.apps.ip.domain import scan_differences as canonical
from lanctl.apps.ip.domain.models import Device
from lanctl.core import differences as legacy

# Synthetic empty result serialized with the f33157b implementation, protocol 4.
LEGACY_PICKLE = (
    "gASVugAAAAAAAACMF2xhbmN0bC5jb3JlLmRpZmZlcmVuY2VzlIwPU2NhbkRpZmZlcmVuY2VzlJOUKYGUfZQo"
    "jARyb3dzlF2UjAZjb2xvcnOUXZSMC25ld19kZXZpY2VzlEsCjAppcF9jaGFuZ2VzlEsAjA1tYWNfY29uZmxp"
    "Y3RzlEsAjBNkaXNhcHBlYXJlZF9kZXZpY2VzlEsAjA9kaXNhcHBlYXJlZF9pZHOUKYwOcGVuZGluZ192YWx1"
    "ZXOUSwB1Yi4="
)


def test_alias_identity_annotations_and_historical_pickle():
    for name in ("SCANNED_FIELDS", "PROTECTED_FIELDS", "ScanDifferences", "compare_scan"):
        assert getattr(legacy, name) is getattr(canonical, name)
    assert get_type_hints(legacy.ScanDifferences)["rows"] == list[Device]
    assert get_type_hints(canonical.ScanDifferences) == get_type_hints(legacy.ScanDifferences)
    assert get_type_hints(canonical.compare_scan) == get_type_hints(legacy.compare_scan)
    result = pickle.loads(base64.b64decode(LEGACY_PICKLE))
    assert type(result) is canonical.ScanDifferences
    assert result.new_devices == 2 and result.rows == [] and result.colors == []
    assert pickle.loads(pickle.dumps(result)) == result
    assert legacy.compare_scan.__module__ == legacy.ScanDifferences.__module__ == legacy.__name__
    with pytest.raises(FrozenInstanceError):
        result.new_devices = 0


@pytest.mark.parametrize(
    "first", ["lanctl.core.differences", "lanctl.apps.ip.domain.scan_differences"]
)
def test_clean_imports_in_both_orders(first):
    script = """
import importlib, pickle, sys, typing
importlib.import_module(sys.argv[1])
old = importlib.import_module('lanctl.core.differences')
new = importlib.import_module('lanctl.apps.ip.domain.scan_differences')
assert old.ScanDifferences is new.ScanDifferences
assert old.compare_scan is new.compare_scan
assert typing.get_type_hints(old.ScanDifferences)['rows'] == list[old.Device]
assert typing.get_type_hints(new.compare_scan)['return'] is old.ScanDifferences
result = new.ScanDifferences([], [])
assert type(pickle.loads(pickle.dumps(result))) is old.ScanDifferences
"""
    subprocess.run(
        [sys.executable, "-c", script, first], check=True, capture_output=True, timeout=10
    )


def test_canonical_only_type_hints_before_legacy_import_or_pickle():
    script = """
import typing
from lanctl.apps.ip.domain.scan_differences import ScanDifferences, compare_scan
class_hints = typing.get_type_hints(ScanDifferences)
function_hints = typing.get_type_hints(compare_scan)
assert class_hints['rows'].__args__[0].__name__ == 'Device'
assert function_hints['return'] is ScanDifferences
assert ScanDifferences.__annotations__['rows'] == 'list[Device]'
assert ScanDifferences.__module__ == 'lanctl.core.differences'
"""
    subprocess.run([sys.executable, "-c", script], check=True, capture_output=True, timeout=10)


def test_empty_and_populated_comparisons_preserve_input_objects():
    empty = canonical.compare_scan([], [], [])
    assert empty == canonical.ScanDifferences([], [])
    saved = Device(ip="192.0.2.1", mac="02:00:00:00:00:01", alias="saved")
    preview = saved.copy()
    preview.ip = "192.0.2.2"
    records = [{"IP": preview.ip, "MAC": preview.mac}]
    before_saved, before_preview = saved.to_dict(), preview.to_dict()
    result = canonical.compare_scan(records, [saved], [preview])
    assert result.rows[0] is preview
    assert result.ip_changes == 1 and result.new_devices == 0
    assert saved.to_dict() == before_saved and preview.to_dict() == before_preview
    assert records == [{"IP": preview.ip, "MAC": preview.mac}]
