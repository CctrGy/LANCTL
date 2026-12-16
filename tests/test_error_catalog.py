from __future__ import annotations

from collections import Counter
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "errorList.txt"


def test_ast_signatures_preserve_empty_fields_across_python_versions():
    import ast

    from tools.generate_error_catalog import stable_ast_dump

    node = ast.parse("raise ValueError('example')").body[0].exc
    assert stable_ast_dump(node) == "Call(Name('ValueError', Load()), [Constant('example')], [])"


def _rows():
    return [
        line.split(" | ")
        for line in CATALOG.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]


def test_catalog_ids_levels_sources_and_kinds_are_valid():
    rows = _rows()
    identifiers = [row[0] for row in rows]
    assert len(rows) >= 650
    assert len(identifiers) == len(set(identifiers))
    assert all(identifier.startswith("0e") and len(identifier) == 10 for identifier in identifiers)
    assert all(1 <= int(row[1]) <= 59 for row in rows)
    assert all((CATALOG.parent / row[2]).is_file() for row in rows)
    assert {row[5] for row in rows} <= {
        "raise",
        "diagnostic",
        "exit",
        "return-error",
        "print-error",
    }


def test_catalog_severity_is_not_concentrated_in_one_bucket():
    rows = _rows()
    distribution = Counter(int(row[1]) for row in rows)
    assert max(distribution.values()) / len(rows) < 0.30


def test_catalog_contains_low_level_and_non_raise_control_points():
    rows = _rows()
    assert any(int(row[1]) < 20 for row in rows)
    kinds = {row[5] for row in rows}
    assert {"diagnostic", "return-error", "print-error", "exit"} <= kinds


def test_literal_runtime_error_ids_are_cataloged():
    from lanctl.core.error_catalog import find_error
    from lanctl.core.errors import make_error_id

    identifier = make_error_id("LANCTL.Monitor.Restart.Stop", "MONITOR.RESTART.STOP_TIMEOUT")
    entry = find_error(identifier, CATALOG)
    assert entry is not None
    assert entry.source == "src/lanctl/apps/monitor/commands.py"


def test_shared_protocol_validation_keeps_model_level_and_real_origin():
    import ast

    from tools.generate_error_catalog import Collector, classify, make_error_id

    path = "src/lanctl/shared/protocol_names.py"
    tree = ast.parse((CATALOG.parent / path).read_text(encoding="utf-8"))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.Raise))
    assert classify("raise", node, path) == 33
    assert classify("raise", node, "src/lanctl/shared/unrelated.py") == 36
    assert classify("raise", node, "src/lanctl/shared/protocol_names_extra.py") == 36
    collector = Collector(path)
    collector.visit(tree)
    points = [p for p in collector.points if p.kind == "raise"]
    assert len(points) == 1
    point = points[0]
    assert point.path == path
    assert point.origin == "src.lanctl.shared.protocol_names.normalize_protocol"
    assert point.level == 33
    identifier = make_error_id(f"{point.origin}.{point.kind}", point.signature)
    assert identifier == "0e60158565"
    rows = {r[0]: r for r in _rows()}
    assert "0e2660BE4D" not in rows
    assert rows[identifier] == [identifier, "33", path, str(node.lineno), point.origin, "raise"]
