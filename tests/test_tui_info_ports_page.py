"""Information ports page preserves source observation behavior."""

import json
import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.domain.models import Device
from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.info_ports import info_ports_page


def shown(value):
    return "-" if value in (None, "", [], {}) else str(value)


def translate(key, **values):
    return f"{key}:{values.get('value0', '')}"


def test_empty_and_mixed_ports_preserve_fallbacks():
    empty = info_ports_page({}, shown, lambda: translate)
    assert empty[-1].startswith("LANCTL.UI.SCREEN.NO_OPEN_PORTS_DETECTED")
    rows = info_ports_page(
        {"open_ports": [{"port": 22, "service": "ssh", "product": "", "banner": "fixture"}, "443"]},
        shown,
        lambda: translate,
    )
    assert rows[0].endswith(":2")
    assert "22" in rows[-2] and "ssh" in rows[-2] and "fixture" in rows[-2]
    assert "443" in rows[-1]


def test_open_ports_none_retains_type_error():
    with pytest.raises(TypeError):
        info_ports_page({"open_ports": None}, shown, lambda: translate)


def test_open_ports_is_read_twice_independently():
    class Observation(dict):
        reads = 0

        def get(self, key, default=None):
            if key == "open_ports":
                self.reads += 1
                return [80] if self.reads == 1 else []
            return super().get(key, default)

    observation = Observation()
    rows = info_ports_page(observation, shown, lambda: translate)
    assert observation.reads == 2
    assert rows[0].endswith(":0") and "80" in rows[-1]


def test_translation_callable_is_resolved_before_arguments_and_rebound_after():
    events = []
    bindings = {"t": None}

    def later(key, **values):
        events.append("later")
        return translate(key, **values)

    def first(key, **values):
        events.append("first")
        return translate(key, **values)

    class Observation(dict):
        reads = 0

        def get(self, key, default=None):
            if key == "open_ports":
                self.reads += 1
                if self.reads == 2:
                    bindings["t"] = later
                return []
            return super().get(key, default)

    bindings["t"] = first
    info_ports_page(Observation(), shown, lambda: bindings["t"])
    assert events[0] == "first" and all(event == "later" for event in events[1:])


def test_show_info_failure_does_not_open_modal_or_scan_twice():
    tui = object.__new__(main.LanctlTui)
    tui.devices = [Device(ip="192.0.2.1")]
    tui.index = 0
    tui.render = Mock()
    tui._capture = Mock(return_value=(0, json.dumps({"observation": {"open_ports": None}})))
    tui._open_modal = Mock()
    with pytest.raises(TypeError):
        tui.show_info()
    tui._capture.assert_called_once()
    tui._open_modal.assert_not_called()


def test_show_info_facade_type_hints_and_pickle():
    fn = main.LanctlTui.show_info
    assert typing.get_type_hints(fn)["return"] is type(None)
    assert pickle.loads(pickle.dumps(fn)) is fn


def test_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.info_ports; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
