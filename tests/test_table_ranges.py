"""Visual range separator boundaries; no network activity."""

import ipaddress
import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path

import pytest

from lanctl.core import output


@pytest.mark.parametrize(
    "rows,section,expected",
    [
        ([{"IP": "192.0.2.1"}], "", (None, None)),
        ([{"IP": "192.0.2.1"}], "invalid", (None, None)),
        ([{"IP": "192.0.2.1"}], "192.0.2.9-192.0.2.1", (None, None)),
        ([{"IP": "192.0.2.1"}, {"IP": "bad"}, {"IP": "192.0.2.3"}], "192.0.2.1-192.0.2.3", (0, 2)),
        ([{"IP": "0.0.0.0"}, {"IP": "255.255.255.255"}], " 0.0.0.0 - 255.255.255.255 ", (0, 1)),
        ([{"IP": "192.0.2.1"}, {"IP": "192.0.2.1"}], "192.0.2.1-192.0.2.1", (0, 1)),
    ],
)
def test_boundaries_and_errors(rows, section, expected):
    assert output._range_boundaries(rows, section) == expected


def test_false_range_does_not_iterate_rows():
    class Poison:
        def __iter__(self):
            raise AssertionError("rows must not be evaluated")

    assert output._range_boundaries(Poison(), None) == (None, None)


def test_invalid_types_and_single_pass_generator():
    with pytest.raises(AttributeError):
        output._range_boundaries([], object())
    with pytest.raises(AttributeError):
        output._range_boundaries([None], "192.0.2.0-192.0.2.255")
    rows = ({"IP": ip} for ip in ("192.0.2.1", "192.0.2.2"))
    assert output._range_boundaries(rows, "192.0.2.2-192.0.2.2") == (1, 1)
    assert list(rows) == []


def test_module_lookup_before_argument_and_rebinding(monkeypatch):
    events = []

    class Module:
        def __init__(self, name):
            self.name = name

        def __getattribute__(self, name):
            if name == "IPv4Address":
                label = object.__getattribute__(self, "name")
                events.append(("lookup", label))

                def parse(value):
                    events.append(("parse", label, value))
                    return ipaddress.IPv4Address(value)

                return parse
            return object.__getattribute__(self, name)

    one, two = Module("one"), Module("two")

    class Start:
        def strip(self):
            events.append(("strip", "start"))
            monkeypatch.setattr(output, "ipaddress", two)
            return "192.0.2.1"

    class End:
        def strip(self):
            events.append(("strip", "end"))
            return "192.0.2.9"

    class Section:
        def split(self, separator, limit):
            events.append(("split", separator, limit))
            monkeypatch.setattr(output, "ipaddress", one)
            return Start(), End()

    assert output._range_boundaries([], Section()) == (None, None)
    assert events == [
        ("split", "-", 1),
        ("lookup", "one"),
        ("strip", "start"),
        ("parse", "one", "192.0.2.1"),
        ("lookup", "two"),
        ("strip", "end"),
        ("parse", "two", "192.0.2.9"),
    ]


def test_exception_type_lookup_uses_rebound_module(monkeypatch):
    class RowAddressError(Exception):
        pass

    class NewModule:
        AddressValueError = RowAddressError

    class OriginalModule:
        @staticmethod
        def IPv4Address(value):
            if value == "bad":
                monkeypatch.setattr(output, "ipaddress", NewModule)
                raise RowAddressError("fixture")
            return ipaddress.IPv4Address(value)

    monkeypatch.setattr(output, "ipaddress", OriginalModule)
    assert output._range_boundaries([{"IP": "bad"}], "192.0.2.1-192.0.2.2") == (None, None)


def test_facade_metadata_and_pickle():
    from lanctl.core.exports import table_ranges

    assert typing.get_type_hints(output._range_boundaries) == {}
    assert typing.get_type_hints(table_ranges.range_boundaries) == {}
    assert output._range_boundaries.__module__ == "lanctl.core.output"
    assert pickle.loads(pickle.dumps(output._range_boundaries)) is output._range_boundaries


def test_canonical_import_does_not_load_output(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.core.exports.table_ranges; assert 'lanctl.core.output' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
