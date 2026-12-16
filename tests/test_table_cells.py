"""Table cell formatting, public facades and late binding."""

import math
import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.core import output
from lanctl.core.exports import table_cells


@pytest.mark.parametrize(
    "row,key,expected",
    [
        ({}, "alias", ""),
        ({"cnf": True}, "cnf", "O"),
        ({"cnf": False}, "cnf", "X"),
        ({"cnf": None}, "cnf", "X"),
        ({"cnf": "marked"}, "cnf", "MARKED"),
        ({"GROUP": ["foo", "bar"]}, "GROUP", "FOO,BAR"),
        ({"protocols": [1, "ssh"]}, "protocols", "1,ssh"),
        ({"discoveryMethods": []}, "discoveryMethods", "-"),
        ({"responseMs": None}, "responseMs", "-"),
        ({"responseMs": "12.34"}, "responseMs", "12.3"),
        ({"responseMs": float("inf")}, "responseMs", "inf"),
        ({"responseMs": float("nan")}, "responseMs", "nan"),
    ],
)
def test_display_values_match_facade_and_canonical(row, key, expected):
    assert output._display_value(row, key) == expected
    assert table_cells.display_value(row, key) == expected
    if key == "responseMs" and isinstance(row[key], float):
        assert math.isinf(row[key]) or math.isnan(row[key])


def test_invalid_float_exception_is_preserved():
    with pytest.raises(ValueError):
        output._display_value({"responseMs": "invalid"}, "responseMs")


@pytest.mark.parametrize(
    "field,width,expected", [("cnf", 5, "  O  "), ("responseMs", 6, "   1.2"), ("IP", 5, "x    ")]
)
def test_padding_preserves_alignment(field, width, expected):
    row = {field: True if field == "cnf" else "1.2" if field == "responseMs" else "x"}
    assert output._padded_value(row, field, {field: width}) == expected


def test_fit_lookup_precedes_display_and_width_and_captures_rebinding(monkeypatch):
    events = []
    late_fit = Mock(return_value="late")

    def fit(value, width):
        events.append(("fit", value, width))
        return value

    def display(row, field):
        events.append(("display", field))
        monkeypatch.setattr(output, "fit_text", late_fit)
        return "X"

    class Widths(dict):
        def __getitem__(self, key):
            events.append(("width", key))
            return super().__getitem__(key)

    monkeypatch.setattr(output, "fit_text", fit)
    monkeypatch.setattr(output, "_display_value", display)
    assert output._padded_value({}, "cnf", Widths(cnf=5)) == "  X  "
    assert events == [("display", "cnf"), ("width", "cnf"), ("fit", "X", 5), ("width", "cnf")]
    late_fit.assert_not_called()
    assert output._padded_value({}, "other", Widths(other=5)) == "late "
    late_fit.assert_called_once()


def test_facade_hints_metadata_and_pickle():
    assert typing.get_type_hints(output._display_value)["return"] is str
    assert typing.get_type_hints(table_cells.display_value)["return"] is str
    assert output._display_value.__module__ == "lanctl.core.output"
    assert pickle.loads(pickle.dumps(output._display_value)) is output._display_value
    assert pickle.loads(pickle.dumps(output._padded_value)) is output._padded_value


def test_canonical_import_does_not_load_output(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys, typing; import lanctl.core.exports.table_cells as m; "
        "assert 'lanctl.core.output' not in sys.modules; "
        "assert typing.get_type_hints(m.display_value)['return'] is str"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
