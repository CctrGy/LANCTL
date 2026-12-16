"""Project creation field construction, without persistence."""

import os
import pickle
import subprocess
import sys
import typing
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import main
from lanctl.apps.ip.interfaces.tui.project_form import project_create_fields
from lanctl.core.projects import metadata, paths, save_policy


def test_create_fields_keep_order_values_and_filtered_metadata(monkeypatch):
    monkeypatch.setattr(
        metadata,
        "FIELDS",
        (("name", "Name"), ("contact", "Contact"), ("description", "Description")),
    )
    fields = project_create_fields(
        Path("fixture"),
        lambda name: {"SettingField": main.SettingField, "t": lambda key: key}[name],
    )
    assert [field.key for field in fields] == ["name", "path", "description", "contact"]
    assert fields[1].value == fields[1].original == "fixture"
    assert fields[-1].hint == "LANCTL.UI.SCREEN.OPTIONAL_DESCRIPTIVE_DATA"


def test_path_is_converted_twice_in_field_argument_order(monkeypatch):
    monkeypatch.setattr(metadata, "FIELDS", ())

    class Root:
        calls = 0

        def __str__(self):
            self.calls += 1
            return f"fixture-{self.calls}"

    root = Root()
    fields = project_create_fields(
        root, lambda name: {"SettingField": main.SettingField, "t": lambda key: key}[name]
    )
    assert root.calls == 2
    assert (fields[1].value, fields[1].original) == ("fixture-1", "fixture-2")


def test_field_callable_resolved_before_translation_and_rebound_after(monkeypatch):
    monkeypatch.setattr(metadata, "FIELDS", ())
    calls = []

    def first(*args):
        calls.append("first")
        return args

    def later(*args):
        calls.append("later")
        return args

    bindings = {"SettingField": first}

    def translate(key):
        bindings["SettingField"] = later
        return key

    bindings["t"] = translate
    project_create_fields("fixture", bindings.__getitem__)
    assert calls == ["first", "later", "later"]


def test_translation_rebinding_is_observed_during_field_construction(monkeypatch):
    monkeypatch.setattr(metadata, "FIELDS", ())
    calls = []
    bindings = {"SettingField": lambda *args: args}

    def later(key):
        calls.append("later")
        return key

    def first(key):
        calls.append("first")
        bindings["t"] = later
        return key

    bindings["t"] = first
    project_create_fields("fixture", bindings.__getitem__)
    assert calls[0] == "first" and all(call == "later" for call in calls[1:])


def test_metadata_fields_are_resolved_after_first_three(monkeypatch):
    monkeypatch.setattr(metadata, "FIELDS", (("old", "Old"),))
    calls = []

    def field(*args):
        calls.append(args[0])
        if len(calls) == 3:
            monkeypatch.setattr(metadata, "FIELDS", (("new", "New"),))
        return args

    project_create_fields("fixture", {"SettingField": field, "t": lambda key: key}.__getitem__)
    assert calls == ["name", "path", "description", "new"]


def test_builder_failure_does_not_open_modal(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui.scanning = False
    tui.modal = None
    tui._open_modal = Mock()
    monkeypatch.setattr(save_policy, "workspace_is_dirty", lambda config: False)
    monkeypatch.setattr(paths, "default_project_directory", lambda: Path("fixture"))
    monkeypatch.setattr(main, "load_config", dict)

    def fail(*args):
        raise ValueError("synthetic field")

    monkeypatch.setattr(main, "SettingField", fail)
    with pytest.raises(ValueError, match="synthetic field"):
        tui._create_project_from_manager()
    tui._open_modal.assert_not_called()


def test_scanning_guard_does_not_load_config(monkeypatch):
    tui = object.__new__(main.LanctlTui)
    tui.scanning = True
    tui.modal = None
    tui._open_modal = Mock()
    load = Mock(side_effect=AssertionError("config accessed"))
    monkeypatch.setattr(main, "load_config", load)
    tui._create_project_from_manager()
    load.assert_not_called()
    tui._open_modal.assert_not_called()


def test_facade_type_hints_and_pickle():
    fn = main.LanctlTui._create_project_from_manager
    assert typing.get_type_hints(fn)["return"] is type(None)
    assert pickle.loads(pickle.dumps(fn)) is fn


def test_project_form_import_does_not_load_main(tmp_path):
    source = Path(__file__).resolve().parents[1] / "src"
    code = "import sys; import lanctl.apps.ip.interfaces.tui.project_form; assert 'lanctl.apps.ip.interfaces.tui.main' not in sys.modules"
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(source), os.environ.get("PYTHONPATH", "")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
