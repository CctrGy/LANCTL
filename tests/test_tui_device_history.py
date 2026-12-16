"""History presentation keeps queries, navigation and explicit save policy."""

import copy
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui.main import LanctlTui
from lanctl.core.history import DeviceSnapshot, HistoryEvent
from lanctl.shared import i18n


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def event(device=True):
    return HistoryEvent(
        type="device.updated",
        source="fixture",
        actor="fixture",
        result="success",
        summary="Synthetic change",
        timestamp="2026-12-13T10:00:00+00:00",
        device=DeviceSnapshot(id="fixture-id", ip="10.0.0.1", label="Fixture") if device else None,
        changes=({"field": "name", "before": "before", "after": "after"},),
    )


def tui_fixture(monkeypatch, events, selected=None):
    tui = LanctlTui.__new__(LanctlTui)
    tui.devices = [selected] if selected else []
    tui.index = 0
    tui.history_events = []
    tui.history_index = 0
    tui.view_state = "inventory"
    tui.detail_lines = []
    tui.detail_scroll = 0
    tui.modal = None
    tui.command = "unsent command"
    tui._project_config = {"fixture": "project-context"}
    tui._action_for_key = lambda key: "save" if key == "CTRL_S" else None
    tui._manual_save = Mock(side_effect=AssertionError("unexpected save"))
    tui.execute = Mock(side_effect=AssertionError("unexpected command"))
    service = Mock()
    service.query.return_value = events
    monkeypatch.setattr("lanctl.core.history.HistoryService", lambda: service)
    return tui, service


@pytest.mark.parametrize("language", ["en", "es"])
def test_history_navigation_detail_and_explicit_save(languages, monkeypatch, language):
    events = [event() for _ in range(16)]
    before = copy.deepcopy(events)
    selected = SimpleNamespace(device_id="selected-id", mac="02:00:00:00:00:01", ip="10.0.0.1")
    tui, service = tui_fixture(monkeypatch, events, selected)
    with i18n.language_context(language):
        tui.show_history()
        service.query.assert_called_once_with("selected-id", limit=1000, reverse=True)
        assert tui.view_state == "history"
        assert ("Historial" if language == "es" else "History") in tui.messages[0]
        for key in ["PGDN", "DOWN", "PGDN"]:
            tui._handle_key(key)
        assert tui.history_index == 15
        tui._handle_key("PGUP")
        tui._handle_key("UP")
        assert tui.history_index == 4
        tui._handle_key("ENTER")
        assert any("Synthetic change" in line for line in tui.detail_lines)
        for key in ["DOWN", "PGDN", "UP", "PGUP"]:
            tui._handle_key(key)
        assert tui.detail_scroll == 0
        tui._handle_key("F2")
        assert not tui.detail_lines and tui.view_state == "history"
        tui._handle_key("ENTER")
        tui._handle_key("ESC")
        assert not tui.detail_lines and tui.detail_scroll == 0 and tui.view_state == "history"
        tui._handle_key("F5")
        assert service.query.call_args.kwargs == dict(limit=1000, reverse=True)
        assert service.query.call_args.args == ("selected-id",)
        tui._handle_key("ESC")
        assert tui.view_state == "inventory"
    assert events == before
    assert tui.command == "unsent command" and tui._project_config == {"fixture": "project-context"}
    tui._manual_save.assert_not_called()
    tui.execute.assert_not_called()
    tui._manual_save.side_effect = None
    tui._handle_key("CTRL_S")
    tui._manual_save.assert_called_once()


@pytest.mark.parametrize(
    "selected,expected",
    [
        (
            SimpleNamespace(device_id="", mac="02:00:00:00:00:01", ip="10.0.0.1"),
            "02:00:00:00:00:01",
        ),
        (SimpleNamespace(device_id="", mac="", ip="10.0.0.1"), "10.0.0.1"),
        (None, None),
    ],
)
def test_query_fallback_empty_and_error(monkeypatch, selected, expected):
    tui, service = tui_fixture(monkeypatch, [], selected)
    tui.show_history("all")
    service.query.assert_called_with(None, limit=1000, reverse=True)
    tui._handle_key("F5")
    service.query.assert_called_with(expected, limit=1000, reverse=True)
    tui.detail_lines = ["previous detail"]
    tui.show_history_detail()
    assert tui.detail_lines == ["previous detail"]
    tui.detail_lines = []
    service.query.side_effect = ValueError("fixture failure")
    tui._handle_key("F5")
    assert tui.view_state == "history" and tui.messages == ["fixture failure"]


def test_f5_with_lan_event_queries_all(monkeypatch):
    tui, service = tui_fixture(monkeypatch, [event(device=False)])
    tui.show_history("original-target")
    tui._handle_key("F5")
    service.query.assert_called_with(None, limit=1000, reverse=True)


def test_presentation_import_does_not_load_main_or_history_service(tmp_path):
    code = "import sys,lanctl; from pathlib import Path; assert Path(lanctl.__file__).name=='__init__.py'; import lanctl.apps.ip.interfaces.tui.device_history; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules; assert 'lanctl.core.history' not in sys.modules"
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(Path(__file__).resolve().parents[1] / "src"), env.get("PYTHONPATH", "")]
    )
    subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        timeout=15,
    )


@pytest.mark.parametrize("language", ["en", "es"])
def test_history_viewport_keeps_every_selected_event_visible(languages, language):
    from lanctl.apps.ip.interfaces.tui.device_history import history_detail_lines, history_lines

    events = [replace(event(), device=DeviceSnapshot(label=f"Item{i:03d}")) for i in range(1000)]
    before = copy.deepcopy(events)
    with i18n.language_context(language):
        for width in (40, 80):
            for height in (1, 2, 5, 20):
                for selected in range(len(events)):
                    rows = history_lines(events, selected, width, height)
                    assert len(rows) <= height
                    marked = [row for row in rows if row.startswith("▶")]
                    assert len(marked) == 1 and f"Item{selected:03d}" in marked[0]
        expected = "Cambios:" if language == "es" else "Changes:"
        assert expected in history_detail_lines(events[0])
        assert history_lines(events, 0, 40, 0) == []
        assert history_lines([], 0, 40, 0) == []
        assert len(history_lines([], 0, 4, 1)[0]) <= 4
        assert any(row.startswith("▶") for row in history_lines(events, 9999, 40, 2))
    assert events == before


def test_paging_selection_reaches_viewport_without_mutating_context(monkeypatch):
    events = [replace(event(), device=DeviceSnapshot(label=f"Item{i:03d}")) for i in range(30)]
    tui, service = tui_fixture(monkeypatch, events)
    tui.show_history("all")
    for key, selected in [("PGDN", 10), ("PGDN", 20), ("DOWN", 21), ("PGUP", 11), ("UP", 10)]:
        tui._handle_key(key)
        assert tui.history_index == selected
        assert any(
            row.startswith("▶") and f"Item{selected:03d}" in row
            for row in tui._history_lines(40, 3)
        )
    service.query.assert_called_once_with(None, limit=1000, reverse=True)
    assert tui.command == "unsent command" and tui._project_config == {"fixture": "project-context"}
    tui._manual_save.assert_not_called()
    tui.execute.assert_not_called()
