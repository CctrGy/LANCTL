"""Information summaries with synthetic devices and observations."""

import json
import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.domain.models import Device
from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.info_summary import info_summary_pages


def shown(value):
    return "-" if value in (None, "", [], {}) else str(value)


def translate(key, **values):
    return f"{key}:{values.get('value0', '')}"


def make_device():
    return Device(
        ip="192.0.2.1",
        alias="fixture",
        groups=["LAB"],
        protocols=["ssh"],
        credentials={"ssh": "fixture-ref"},
        protocol_options={"ssh": {"port": 22}},
    )


def test_summary_preserves_observations_and_synthetic_references():
    bindings = {"t": translate, "json": json}
    classification, network, access = info_summary_pages(
        make_device(),
        {"manufacturer": "fabricante"},
        {"latency_ms": 1.5, "ttl": 64},
        {"evidence": ["fixture"]},
        shown,
        bindings.__getitem__,
    )
    assert any("fabricante" in line for line in classification)
    assert any("1.5" in line for line in network)
    assert any("ssh=fixture-ref" in line for line in access)
    assert any('"port": 22' in line for line in access)


def test_translation_lookup_precedes_arguments_and_rebinding():
    events = []
    bindings = {"json": json}

    def later(key, **values):
        events.append("later")
        return translate(key, **values)

    def first(key, **values):
        events.append("first")
        return translate(key, **values)

    def convert(value):
        bindings["t"] = later
        return shown(value)

    bindings["t"] = first
    info_summary_pages(make_device(), {}, {}, {}, convert, bindings.__getitem__)
    assert events[0] == "first" and all(event == "later" for event in events[1:])


def test_json_dumps_resolved_before_protocol_options_attribute():
    calls = []
    first_json = SimpleNamespace(dumps=lambda *a, **k: calls.append("first") or "first-json")
    later_json = SimpleNamespace(dumps=lambda *a, **k: calls.append("later") or "later-json")
    bindings = {"t": translate, "json": first_json}

    class Fixture:
        def __init__(self):
            self.__dict__.update(
                vars(make_device())
                if hasattr(make_device(), "__dict__")
                else {
                    "alias": "",
                    "default_alias": "",
                    "name": "",
                    "default_name": "",
                    "description": "",
                    "manufacturer": "",
                    "groups": [],
                    "discovery_methods": [],
                    "last_discovery": "",
                    "last_seen": "",
                    "protocols": [],
                    "credentials": {},
                }
            )

        @property
        def protocol_options(self):
            bindings["json"] = later_json
            return {}

    _, _, access = info_summary_pages(Fixture(), {}, {}, {}, shown, bindings.__getitem__)
    assert calls == ["first"] and any("first-json" in line for line in access)


def test_unserializable_options_fail_before_opening_modal_or_rescan():
    tui = object.__new__(main.LanctlTui)
    device = make_device()
    device.protocol_options = {"ssh": object()}
    tui.devices = [device]
    tui.index = 0
    tui.render = Mock()
    tui._capture = Mock(return_value=(0, "{}"))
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
    code = "import sys; import lanctl.apps.ip.interfaces.tui.info_summary; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
