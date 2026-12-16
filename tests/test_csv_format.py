"""CSV facade retains schema lookup and explicit output behavior."""

import csv
import inspect
import io
import os
import pickle
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from lanctl.core import output


def test_default_schema_is_resolved_on_each_call(monkeypatch):
    monkeypatch.setattr(output, "FIELDS", ("A",))
    assert output._render_csv([{"A": "first"}], None) == "A\nfirst\n"
    monkeypatch.setattr(output, "FIELDS", ("B",))
    assert output._render_csv([{"B": "second"}], []) == "B\nsecond\n"
    assert output._render_csv([{"A": "explicit"}], ["A"]) == "A\nexplicit\n"


def test_csv_dependency_lookup_and_default_evaluation_order(monkeypatch):
    events = []

    class Fields:
        def __bool__(self):
            events.append("fields truth")
            monkeypatch.setattr(output, "FIELDS", ("late",))
            return False

    class CsvProxy:
        @property
        def DictWriter(self):
            events.append("writer lookup")
            return csv.DictWriter

    def create_buffer(*args, **kwargs):
        events.append("buffer")
        return io.StringIO(*args, **kwargs)

    monkeypatch.setattr(output, "io", SimpleNamespace(StringIO=create_buffer))
    monkeypatch.setattr(output, "csv", CsvProxy())
    assert output._render_csv([{"late": "value"}], Fields()) == "late\nvalue\n"
    assert events == ["buffer", "writer lookup", "fields truth"]


def test_rebinding_csv_during_buffer_creation_is_observed(monkeypatch):
    class Replacement:
        @staticmethod
        def DictWriter(*args, **kwargs):
            raise RuntimeError("replacement observed")

    def create_buffer(*args, **kwargs):
        monkeypatch.setattr(output, "csv", Replacement)
        return io.StringIO(*args, **kwargs)

    monkeypatch.setattr(output, "io", SimpleNamespace(StringIO=create_buffer))
    with pytest.raises(RuntimeError, match="replacement observed"):
        output._render_csv([], ["A"])


def test_dispatch_remains_replaceable_and_facade_metadata(monkeypatch):
    fn = output._render_csv
    assert str(inspect.signature(fn)) == "(rows, fields)"
    assert fn.__module__ == "lanctl.core.output" and fn.__qualname__ == "_render_csv"
    assert pickle.loads(pickle.dumps(fn)) is fn
    monkeypatch.setattr(output, "_render_csv", lambda rows, fields: (rows, fields))
    assert output.render_records([{"IP": "192.0.2.1"}], "csv", columns=["IP"]) == (
        [{"IP": "192.0.2.1"}],
        ["IP"],
    )


def test_csv_stdout_file_and_escaping(tmp_path, capsys):
    rows = [{"IP": "192.0.2.1", "NAME": 'ñ,"line\nnext"'}]
    expected = output.render_records(rows, "csv", columns=["IP", "name"])
    target = tmp_path / "fixture.csv"
    output.write_records(rows, "csv", str(target), columns=["IP", "name"])
    assert target.read_text(encoding="utf-8") == expected
    output.write_records(rows, "csv", columns=["IP", "name"])
    assert capsys.readouterr().out == expected


def test_canonical_import_does_not_load_output_or_device(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; import lanctl.core.exports.csv_format; "
        "assert 'lanctl.core.output' not in sys.modules; "
        "assert 'lanctl.apps.ip.domain.models.device' not in sys.modules"
    )
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr
