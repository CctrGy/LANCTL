"""Inventory panel state and late-bound integration points."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from types import SimpleNamespace

import pytest
from rich.text import Text

from lanctl.apps.ip.interfaces.tui import main


def make_tui(count=4):
    tui = object.__new__(main.LanctlTui)
    tui.devices = [
        SimpleNamespace(
            ip=f"192.0.2.{i + 1}",
            mac=f"02:00:00:00:00:{i + 1:02X}",
            cnf="O",
            alias=f"device-{i}",
            name="name",
            groups=["test"],
            description="fixture",
            discovery_methods=[],
            last_discovery="",
            last_seen="",
            manufacturer="vendor",
            protocols=[],
        )
        for i in range(count)
    ]
    tui.dhcp_range = None
    tui.scan_total = 0
    tui.index = 0
    tui.scroll = 0
    tui.output_focus = False
    tui.active_devices = set()
    tui.response_ms = {}
    tui.local_ip = ""
    tui.credential_users = {}
    tui._progress_line = lambda width: f"progress-{width}"
    return tui


def test_scroll_keeps_selected_device_visible_and_progress_last():
    tui = make_tui(8)
    tui.index = 6
    tui.scan_total = 10
    lines = tui._inventory_lines(100, 4)
    assert tui.scroll == 4
    assert len(lines) == 6 and lines[-1] == "progress-100"
    assert "192.0.2.7" in "\n".join(Text.from_ansi(line).plain for line in lines)


def test_no_devices_and_false_progress_have_full_height():
    tui = make_tui(0)
    tui.scan_total = 10
    tui._progress_line = lambda width: ""
    lines = tui._inventory_lines(80, 4)
    assert len(lines) == 6 and lines[-1] == ""


def test_dhcp_failure_precedes_scroll_change(monkeypatch):
    tui = make_tui()
    tui.index, tui.scroll = 3, 0

    def fail(*args):
        raise ValueError("synthetic dhcp")

    monkeypatch.setattr(main, "_dhcp_boundary_indexes", fail)
    with pytest.raises(ValueError, match="synthetic dhcp"):
        tui._inventory_lines(80, 2)
    assert tui.scroll == 0


def test_hidden_user_field_still_evaluated_after_scroll(monkeypatch):
    tui = make_tui()
    tui.index, tui.scroll = 3, 0

    def fail(*args):
        raise ValueError("synthetic users")

    monkeypatch.setattr(main, "_device_user_labels", fail)
    with pytest.raises(ValueError, match="synthetic users"):
        tui._inventory_lines(40, 2)
    assert tui.scroll == 2


def test_cell_rebinding_during_render_is_observed(monkeypatch):
    tui = make_tui(1)
    calls = []
    original = main._inventory_cell

    def later(*args, **kwargs):
        calls.append("later")
        return original(*args, **kwargs)

    def first(*args, **kwargs):
        calls.append("first")
        monkeypatch.setattr(main, "_inventory_cell", later)
        return original(*args, **kwargs)

    monkeypatch.setattr(main, "_inventory_cell", first)
    tui._inventory_lines(100, 4)
    assert calls[0] == "first" and "later" in calls[1:]


def test_default_column_specs_resolved_after_width_callback(monkeypatch):
    tui = make_tui(0)
    sentinel = {"synthetic": "default"}
    original_min = main.minimum_terminal_width
    original_alloc = main.allocate_column_widths
    observed = []

    def minimum(*args):
        monkeypatch.setattr(main, "DEFAULT_COLUMN_SPECS", sentinel)
        return original_min(*args)

    def allocate(fields, width, gap, specs):
        observed.append(specs)
        return original_alloc(fields, width, gap, {})

    monkeypatch.setattr(main, "minimum_terminal_width", minimum)
    monkeypatch.setattr(main, "allocate_column_widths", allocate)
    tui._inventory_lines(80, 4)
    assert observed == [sentinel]


def test_progress_resolved_from_self_after_render(monkeypatch):
    tui = make_tui(1)
    tui.scan_total = 1
    original = main._inventory_cell

    def cell(*args, **kwargs):
        tui._progress_line = lambda width: "replacement"
        return original(*args, **kwargs)

    monkeypatch.setattr(main, "_inventory_cell", cell)
    assert tui._inventory_lines(80, 4)[-1] == "replacement"


def test_facade_type_hints_and_pickle():
    fn = main.LanctlTui._inventory_lines
    assert typing.get_type_hints(fn)["return"] == list[str]
    assert pickle.loads(pickle.dumps(fn)) is fn


def test_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.inventory_panel; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
