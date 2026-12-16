"""Pure exports retain historical aliases and public output dispatch/IO."""

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from lanctl.core import output
from lanctl.core.exports import document_formats as formats

NAMES = [
    "_export_value",
    "_render_json",
    "_yaml_scalar",
    "_render_yaml",
    "_render_html",
    "_render_xml",
]


@pytest.mark.parametrize("order", ["canonical-only", "legacy-first", "canonical-first"])
def test_clean_imports_hints_before_pickle_and_identity(tmp_path, order):
    source = Path(__file__).resolve().parents[1] / "src"
    code = r"""
import importlib,inspect,json,pickle,sys,typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).resolve()==Path(sys.argv[1]).resolve()/'lanctl/__init__.py'
canonical='lanctl.core.exports.document_formats';legacy='lanctl.core.output'
assert canonical not in sys.modules and legacy not in sys.modules
if sys.argv[2]=='legacy-first':importlib.import_module(legacy)
new=importlib.import_module(canonical)
if sys.argv[2]=='canonical-only':
    assert legacy not in sys.modules
    assert 'lanctl.apps.ip.domain.models.device' not in sys.modules
names=['_export_value','_render_json','_yaml_scalar','_render_yaml','_render_html','_render_xml']
for name in names:
    fn=getattr(new,name)
    typing.get_type_hints(fn)
    assert fn.__module__==legacy and fn.__qualname__==name
assert new._export_value.__annotations__=={'row':'Mapping[str, object]','key':'str','return':'str'}
assert str(inspect.signature(new._export_value))=="(row: 'Mapping[str, object]', key: 'str') -> 'str'"
for name in names:
    fn=getattr(new,name)
    assert pickle.loads(pickle.dumps(fn)) is fn
old=importlib.import_module(legacy)
assert all(getattr(old,n) is getattr(new,n) for n in names)
print(json.dumps({'order':sys.argv[2],'identity':True}))
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(source), env.get("PYTHONPATH", "")])
    result = subprocess.run(
        [sys.executable, "-c", code, str(source), order],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout) == {"order": order, "identity": True}


def test_root_dispatch_still_uses_replaceable_global_helper(monkeypatch):
    monkeypatch.setattr(output, "_render_json", lambda rows, fields: (rows, fields))
    assert output.render_records([{"IP": "192.0.2.1"}], "json", columns=["IP"]) == (
        [{"IP": "192.0.2.1"}],
        ["IP"],
    )


@pytest.mark.parametrize("format_name", ["json", "yaml", "html", "xml", "csv", "table"])
def test_public_dispatch_and_temp_file_io_preserve_records(tmp_path, capsys, format_name):
    records = [{"IP": "192.0.2.1", "NAME": 'Fixture <&> "ñ"', "GROUP": ["A", "B"]}]
    original = copy.deepcopy(records)
    expected = output.render_records(records, format_name, columns=["IP", "name", "group"])
    target = tmp_path / ("fixture." + format_name)
    output.write_records(records, format_name, str(target), columns=["IP", "name", "group"])
    assert target.read_text(encoding="utf-8") == expected
    assert records == original
    output.write_records(records, format_name, columns=["IP", "name", "group"])
    assert capsys.readouterr().out == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        (None, "null"),
        (True, "true"),
        (False, "false"),
        (3, "3"),
        (1.5, "1.5"),
        ("ñ\n<&", '"ñ\\n<&"'),
    ],
)
def test_yaml_scalar_compatibility(value, expected):
    assert formats._yaml_scalar(value) == expected


def test_json_and_markup_content_contracts():
    rows = [{"name": '<&>"ñ', "groups": ["A", "B"], "optional": None}]
    assert json.loads(formats._render_json(rows, ["groups", "name", "missing"])) == [
        {"groups": ["A", "B"], "name": '<&>"ñ', "missing": ""}
    ]
    assert "&lt;&amp;&gt;&quot;ñ" in formats._render_html(rows, ["name"])
    assert '&lt;&amp;&gt;"ñ' in formats._render_xml(rows, ["name"])
    assert formats._export_value(rows[0], "groups") == "A,B"
    assert formats._export_value(rows[0], "optional") == "None"
