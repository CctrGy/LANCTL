"""Identity presentation and editable fields use synthetic devices."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.info_identity import info_identity_fields


def shown(value):
    return "-" if value in (None, "", [], {}) else str(value)


def translate(key, **values):
    return f"{key}:{values.get('value0', '')}"


class Fixture:
    def __init__(self):
        self.device_id = "fixture-id"
        self.ip = "192.0.2.1"
        self.mac = "02:00:00:00:00:01"
        self.cnf = "O"
        self.alias = "fixture"
        self.name = "name"
        self.description = "description"
        self.reads = 0

    @property
    def idf(self):
        self.reads += 1
        return f"IDF-{self.reads}"


def test_fields_and_two_idf_reads_are_preserved():
    device = Fixture()
    bindings = {"t": translate, "SettingField": main.SettingField}
    identity, fields = info_identity_fields(device, {}, True, shown, bindings.__getitem__)
    assert identity[-1].endswith(":Si")
    assert [field.key for field in fields] == [
        "cnf",
        "alias",
        "name",
        "description",
        "idf",
        "group",
        "ip",
        "protocol",
    ]
    assert fields[0].choices == ("O", "X", "-", "S", "F")
    assert (fields[4].value, fields[4].original, device.reads) == ("IDF-1", "IDF-2", 2)


@pytest.mark.parametrize(
    ("match", "expected"), [(True, "Si"), (False, "NO"), (None, "-"), (1, "-")]
)
def test_match_uses_identity_not_truthiness(match, expected):
    bindings = {"t": translate, "SettingField": main.SettingField}
    identity, _ = info_identity_fields(Fixture(), {}, match, shown, bindings.__getitem__)
    assert identity[-1].endswith(":" + expected)


def test_translation_callable_is_resolved_before_observation_argument():
    events = []
    bindings = {"SettingField": main.SettingField}

    def first(key, **values):
        events.append("first")
        return translate(key, **values)

    def later(key, **values):
        events.append("later")
        return translate(key, **values)

    class Observation(dict):
        def get(self, key, default=None):
            if key == "reachable":
                bindings["t"] = later
            return super().get(key, default)

    bindings["t"] = first
    info_identity_fields(Fixture(), Observation(), None, shown, bindings.__getitem__)
    assert events[0] == "first" and all(event == "later" for event in events[1:])


def test_field_callable_is_resolved_before_translation_argument():
    calls = []
    bindings = {}

    def first(*args):
        calls.append("first")
        return main.SettingField(*args)

    def later(*args):
        calls.append("later")
        return main.SettingField(*args)

    def translating(key, **values):
        if key == "LANCTL.UI.TEXT.IDENTITY":
            bindings["SettingField"] = later
        return translate(key, **values)

    bindings.update(t=translating, SettingField=first)
    info_identity_fields(Fixture(), {}, None, shown, bindings.__getitem__)
    assert calls == ["first"] + ["later"] * 7


def test_second_idf_failure_does_not_open_modal_or_rescan():
    class Failing(Fixture):
        @property
        def idf(self):
            self.reads += 1
            if self.reads == 2:
                raise ValueError("synthetic idf")
            return "fixture"

    tui = object.__new__(main.LanctlTui)
    tui.devices = [Failing()]
    tui.index = 0
    tui.render = Mock()
    tui._capture = Mock(return_value=(0, "{}"))
    tui._open_modal = Mock()
    with pytest.raises(ValueError, match="synthetic idf"):
        tui.show_info()
    tui._capture.assert_called_once()
    tui._open_modal.assert_not_called()


def test_show_info_facade_type_hints_and_pickle():
    fn = main.LanctlTui.show_info
    assert typing.get_type_hints(fn)["return"] is type(None)
    assert pickle.loads(pickle.dumps(fn)) is fn


def test_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.info_identity; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
