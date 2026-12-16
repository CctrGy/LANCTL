"""F1 presentation preserves navigation and explicit command preparation."""

import argparse
import copy
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.tui import help_panel, main
from lanctl.apps.ip.interfaces.tui.modal import HelpCommand
from lanctl.apps.ip.interfaces.tui.render import RichTuiRenderer
from lanctl.shared import i18n


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def entries():
    return [
        HelpCommand(
            f"fixture{i}",
            f"Description {i}",
            f"LANCTL fixture{i}",
            (f"alias{i}",),
            ("nested",),
            ("--flag",),
        )
        for i in range(32)
    ]


@pytest.mark.parametrize("language", ["en", "es"])
def test_modal_navigation_prepares_without_execution_or_save(languages, language, monkeypatch):
    rows = entries()
    original = copy.deepcopy(rows)
    monkeypatch.setattr(main, "_help_command_entries", lambda: rows)
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui._last_screen_lines = ["fixture background"]
    tui.command, tui.cursor, tui.messages = "old prompt", 10, []
    tui.config = {"project": "fixture-project"}
    tui.devices, tui.index = [object()], 0
    tui.execute, tui._manual_save, tui.refresh = Mock(), Mock(), Mock()
    context = tui.config, tui.devices, tui.index
    with i18n.language_context(language):
        tui.show_help_modal()
        assert tui.modal.background == ["fixture background"]
        assert tui.modal.background is not tui._last_screen_lines
        assert tui.modal.title == ("HELP" if language == "en" else "AYUDA")
        for key in ["DOWN", "PGDN", "HOME", "END"]:
            tui._handle_modal_key(key)
        assert tui.modal.selected == 31
        tui._handle_modal_key("ENTER")
        assert tui.modal.tab_index == 1 and tui.modal.scroll == 0
        for key in ["DOWN", "PGDN", "PGUP", "HOME", "RIGHT", "LEFT"]:
            tui._handle_modal_key(key)
        assert tui.modal.tab_index == 1
        tui._handle_modal_key("CTRL_S")  # The existing help dispatcher ignores it.
        tui._handle_modal_key("TAB")
        assert tui.modal is None
        assert tui.command == "fixture31 " and tui.cursor == len(tui.command)
        assert ("Command prepared" if language == "en" else "Comando preparado") in tui.messages[0]
    assert (tui.config, tui.devices, tui.index) == context
    assert rows == original
    tui.execute.assert_not_called()
    tui._manual_save.assert_not_called()
    tui.refresh.assert_not_called()


@pytest.mark.parametrize("key", ["F1", "ESC"])
def test_close_and_empty_catalog_keep_existing_rules(key, monkeypatch):
    monkeypatch.setattr(main, "_help_command_entries", list)
    tui = main.LanctlTui.__new__(main.LanctlTui)
    tui._last_screen_lines = []
    tui.show_help_modal()
    for action in ["DOWN", "END", "ENTER", "TAB"]:
        tui._handle_modal_key(action)
    assert tui.modal.items == [] and tui.modal.selected == 0
    assert help_panel.help_command_lines(tui.modal) == []
    tui._handle_modal_key(key)
    assert tui.modal is None


def test_parser_catalog_retains_aliases_subcommands_and_option_labels(monkeypatch):
    from lanctl.apps.ip.interfaces.cli import main as cli

    def build_parser(**kwargs):
        assert kwargs == {"include_plugin_commands": True}
        root = argparse.ArgumentParser(prog="fixture")
        commands = root.add_subparsers()
        parser = commands.add_parser("fixture", aliases=["f"], help="Synthetic command")
        parser.add_argument("--value", metavar="VALUE")
        parser.add_argument("--flag", action="store_true")
        parser.add_argument("target", metavar="TARGET")
        parser.add_subparsers().add_parser("nested", aliases=["n"])
        return root

    monkeypatch.setattr(cli, "build_parser", build_parser)
    rows = help_panel._help_command_entries()
    assert len(rows) == 1
    assert rows[0].name == "fixture" and rows[0].aliases == ("f",)
    assert rows[0].subcommands == ("nested",)
    assert any("--value VALUE" in line for line in rows[0].options)
    assert any("--flag" in line for line in rows[0].options)
    assert any("TARGET" in line for line in rows[0].options)
    assert help_panel._command_tree_lines() == ["LANCTL", "└── fixture", "    └── nested"]


@pytest.mark.parametrize("order", ["canonical-only", "legacy-first", "canonical-first"])
def test_clean_imports_hints_before_pickle_and_historical_aliases(tmp_path, order):
    source = Path(__file__).resolve().parents[1] / "src"
    code = r"""
import importlib,json,pickle,sys,typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).resolve()==Path(sys.argv[1]).resolve()/'lanctl/__init__.py'
canonical='lanctl.apps.ip.interfaces.tui.help_panel'
legacy='lanctl.apps.ip.interfaces.tui.main'
assert canonical not in sys.modules and legacy not in sys.modules
if sys.argv[2]=='legacy-first': importlib.import_module(legacy)
module=importlib.import_module(canonical)
if sys.argv[2]=='canonical-only':
    assert legacy not in sys.modules
    assert 'lanctl.apps.ip.interfaces.cli.main' not in sys.modules
    assert 'lanctl.core.plugins.manager' not in sys.modules
names=['_command_tree_lines','_help_command_entries','_help_action_label','_help_command_detail']
for name in names:
    fn=getattr(module,name)
    assert typing.get_type_hints(fn)
    assert fn.__module__==legacy and fn.__qualname__==name
for name in names:
    fn=getattr(module,name)
    assert pickle.loads(pickle.dumps(fn)) is fn
old=importlib.import_module(legacy)
assert old.HelpCommand is module.HelpCommand
assert all(getattr(old,n) is getattr(module,n) for n in names)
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


def field_text(prefix):
    return (
        f"{prefix}START "
        + " ".join(f"{prefix}{i:02}" for i in range(12))
        + f" {prefix}MID "
        + " ".join(f"{prefix}{i:02}" for i in range(12, 24))
        + f" {prefix}END"
    )


def frame(tui, width, height, *, complete=True):
    stream = io.StringIO()
    renderer = RichTuiRenderer(stream)
    original = renderer.render_modal
    body = []

    def render(*args, **kwargs):
        body.extend(kwargs["body"])
        return original(*args, **kwargs)

    renderer.render_modal = render
    tui.renderer = renderer
    tui._render_modal(width, height)
    plain = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", stream.getvalue())
    # Verify rows actually reached visible Rich output, not merely a helper result.
    if complete:
        assert all(not line.strip() or line.strip() in plain for line in body)
    return plain, body


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("width,height", [(40, 12), (40, 24), (80, 12), (80, 24)])
@pytest.mark.parametrize("shape", ["words", "unbroken"])
def test_original_fields_fully_readable_through_dispatcher_and_renderer(
    languages, language, width, height, shape
):
    fields = [field_text(prefix) for prefix in ["NM", "DS", "US", "AL", "SU", "OP"]]
    if shape == "unbroken":
        fields = [value.replace(" ", "") for value in fields]
    entry = HelpCommand(fields[0], fields[1], fields[2], (fields[3],), (fields[4],), (fields[5],))
    tui = main.LanctlTui.__new__(main.LanctlTui)
    with i18n.language_context(language):
        tui.modal = help_panel.help_modal([entry])
        tui._handle_modal_key("ENTER")
        visited = {}
        # Bound independent of helper output; long enough for every original field.
        for key in ["DOWN", "PGDN"]:
            tui._handle_modal_key("HOME")
            for _ in range(250):
                _, body = frame(tui, width, height)
                for index, value in enumerate(body, tui.modal.scroll):
                    visited[index] = value
                before = tui.modal.scroll
                tui._handle_modal_key(key)
                frame(tui, width, height)
                if tui.modal.scroll == before:
                    break
            else:
                pytest.fail("scroll failed to reach bounded end")
        rendered = "".join(re.sub(r"\s", "", visited[i]) for i in sorted(visited))
        position = 0
        # Independent oracle is the six ORIGINAL fields, never the new helper's rows.
        for value in fields:
            expected = re.sub(r"\s", "", value)
            found = rendered.find(expected, position)
            assert found >= position, value
            position = found + len(expected)
        for prefix in ["NM", "DS", "US", "AL", "SU", "OP"]:
            assert all(f"{prefix}{part}" in rendered for part in ["START", "MID", "END"])


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("width,height", [(40, 12), (40, 24), (80, 12), (80, 24)])
@pytest.mark.parametrize("count", [0, 1, 32])
def test_list_selection_visible_after_navigation_and_invalid_scroll(
    languages, language, width, height, count
):
    tui = main.LanctlTui.__new__(main.LanctlTui)
    with i18n.language_context(language):
        tui.modal = help_panel.help_modal(entries()[:count])
        tui.modal.background = ["fixture background"]
        for scroll in [-999, 999]:
            tui.modal.scroll = scroll
            for key in ["HOME", "END", "UP", "DOWN", "PGDN", "PGUP"]:
                tui._handle_modal_key(key)
                plain, _ = frame(tui, width, height, complete=False)
                assert tui.modal.scroll >= 0
                if count:
                    assert f"▶ fixture{tui.modal.selected} " in plain
                else:
                    assert tui.modal.selected == tui.modal.scroll == 0


@pytest.mark.parametrize("language", ["en", "es"])
def test_headers_and_empty_tree_use_real_language(languages, language, monkeypatch):
    from lanctl.apps.ip.interfaces.cli import main as cli

    monkeypatch.setattr(cli, "build_parser", lambda **kwargs: argparse.ArgumentParser())
    with i18n.language_context(language):
        modal = help_panel.help_modal(entries()[:1])
        detail = "\n".join(modal.pages[1])
        keys = "\n".join(modal.pages[2])
        tree = "\n".join(help_panel._command_tree_lines())
    if language == "en":
        assert all(label in detail for label in ["COMMAND", "ALIASES", "SUBCOMMANDS", "OPTIONS"])
        assert "NAVIGATION" in keys and "TUI SHORTCUTS" in keys
        assert "No commands recorded." in tree
        assert not any(
            label in detail + keys + tree
            for label in ["COMANDO ", "SUBCOMANDOS", "OPCIONES", "NAVEGACIÓN", "sin comandos"]
        )
    else:
        assert all(label in detail for label in ["COMANDO", "ALIAS", "SUBCOMANDOS", "OPCIONES"])
        assert "NAVEGACIÓN" in keys and "ACCESOS RÁPIDOS DEL TUI" in keys
        assert "No hay comandos registrados." in tree


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("width,height", [(40, 12), (40, 24), (80, 12), (80, 24)])
def test_keys_page_original_instructions_visible_via_real_scroll(
    languages, language, width, height
):
    keys = [
        "LANCTL.UI.SCREEN.SWITCH_BETWEEN_COMMANDS_DETAILS_AND_KEYS",
        "LANCTL.UI.SCREEN.HOME_END_GO_TO_THE_FIRST_OR_LAST_COMMAND",
        "LANCTL.UI.SCREEN.TAB_PREPARE_THE_SELECTED_COMMAND_AT_THE_PROMPT",
        "LANCTL.UI.SCREEN.F2_COMPLETE_ELEMENT_INFORMATION",
        "LANCTL.UI.SCREEN.CTRL_H_COMMAND_HISTORY",
        "LANCTL.UI.SCREEN.CTRL_O_OPEN_SSH_HTTP_TELNET_ACCESS",
        "LANCTL.UI.SCREEN.CTRL_S_MANUALLY_SAVE_THE_PROJECT",
        "LANCTL.UI.SCREEN.CTRL_Q_BEGIN_SAFE_CLOSE",
    ]
    tui = main.LanctlTui.__new__(main.LanctlTui)
    with i18n.language_context(language):
        expected = [i18n.t(key) for key in keys]
        tui.modal = help_panel.help_modal(entries()[:1])
        tui._handle_modal_key("RIGHT")
        tui._handle_modal_key("RIGHT")
        assert tui.modal.tab_index == 2
        visited = {}
        for _ in range(250):
            _, body = frame(tui, width, height)
            for index, value in enumerate(body, tui.modal.scroll):
                visited[index] = value
            before = tui.modal.scroll
            tui._handle_modal_key("DOWN")
            frame(tui, width, height)
            if before == tui.modal.scroll:
                break
        else:
            pytest.fail("keys scroll did not reach bounded end")
        rendered = "".join(re.sub(r"\s", "", visited[i]) for i in sorted(visited))
        assert all(re.sub(r"\s", "", value) in rendered for value in expected)
