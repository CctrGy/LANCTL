"""Theme selection persists through shared settings and live TUI reload."""

import argparse
import io
import json
from pathlib import Path

import pytest
from workspace_fixtures import workspace as workspace

from lanctl.apps.ip.interfaces.cli.commands.settings import register_settings_command
from lanctl.apps.ip.interfaces.tui.main import LanctlTui
from lanctl.apps.ip.interfaces.tui.theme import DEFAULT_THEME, THEMES, configured_theme
from lanctl.core import config
from lanctl.shared import i18n


@pytest.fixture
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


def cli_theme(value):
    parser = argparse.ArgumentParser()
    register_settings_command(parser.add_subparsers())
    args = parser.parse_args(["settings", "--set", "tui.theme", value])
    return args.handler(args)


@pytest.mark.parametrize("language", ["en", "es"])
def test_cli_tui_save_reload_and_render_feedback(workspace, languages, monkeypatch, language):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setattr("lanctl.apps.ip.interfaces.tui.main.local_ipv4", lambda: "127.0.0.1")
    monkeypatch.setattr("lanctl.apps.ip.interfaces.tui.main._credential_user_map", lambda _: {})
    with i18n.language_context(language):
        assert cli_theme('"green"') == 0
        assert json.loads(config.CONFIG_PATH.read_text())["tui"]["theme"] == "green"
        tui = LanctlTui()
        assert tui.renderer.theme is THEMES["green"]
        tui.show_settings()
        field = next(field for field in tui.modal.items if field.key == "tuiTheme")
        assert field.value == "green" and field.choices == tuple(THEMES)
        assert ("Paleta" if language == "es" else "palette") in field.label
        tui.modal.tab_index = tui.modal.tabs.index(field.section)
        tui.modal.selected = tui.modal.items.index(field)
        tui._handle_modal_key("TAB")
        tui._handle_modal_key("RIGHT")
        assert field.value == "magenta"
        tui._handle_modal_key("TAB")
        tui._save_settings(tui.modal)
        assert tui.modal is None
        assert tui.renderer.theme is THEMES["magenta"]
        assert config.load_config()["tuiTheme"] == "magenta"
        assert ("guardada" if language == "es" else "saved") in " ".join(tui.messages).lower()
        tui.renderer.stream = io.StringIO()
        tui.show_settings()
        tui._render_modal(80, 24)
        assert "\x1b[95m" in tui.renderer.stream.getvalue()
        assert cli_theme('"cyan"') == 0
        tui.reload()
        assert tui.renderer.theme is DEFAULT_THEME
        assert LanctlTui().renderer.theme is DEFAULT_THEME


@pytest.mark.parametrize("value", ['"unknown"', "null", "true", "[]"])
def test_invalid_theme_does_not_write_configuration(workspace, value):
    before = config.CONFIG_PATH.read_bytes()
    with pytest.raises(ValueError):
        cli_theme(value)
    assert config.CONFIG_PATH.read_bytes() == before


def test_legacy_config_and_unknown_theme_keep_default(workspace):
    assert config.load_config()["tuiTheme"] == "cyan"
    assert configured_theme(None) is DEFAULT_THEME
    assert configured_theme("historical") is DEFAULT_THEME
