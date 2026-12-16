"""Signature, grants and code confirmation remain distinct in CLI/TUI."""

import argparse
import io
from pathlib import Path
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.interfaces.cli.commands import plugin as command
from lanctl.apps.ip.interfaces.tui.managers import plugin_detail
from lanctl.core.plugins.manager import InstalledPlugin
from lanctl.core.plugins.models import PluginManifest
from lanctl.shared import i18n
from lanctl.shared.i18n import language_context, t


@pytest.fixture(autouse=True)
def languages(tmp_path, monkeypatch):
    manager = i18n.LanguageManager(tmp_path / "languages")
    manager.initialize("en")
    manager.install(Path(__file__).resolve().parents[1] / "bundled/languages/spanish.lang")
    monkeypatch.setattr(i18n, "_MANAGER", manager)


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("runtime", ["trusted", "isolated"])
@pytest.mark.parametrize("signature", ["UNSIGNED", "VALID_ED25519:" + "a" * 64])
def test_install_and_detail_show_separate_requirements(
    monkeypatch, capsys, language, runtime, signature
):
    manifest = PluginManifest.from_dict(
        {
            "schemaVersion": 1,
            "id": "test.presentation",
            "name": "Fixture",
            "version": "1.0.0",
            "runtime": runtime,
            "permissions": ["analysis.register"],
        }
    )
    plugin = InstalledPlugin(manifest, Path("fixture"), signature=signature)
    manager = Mock()
    manager.install.return_value = plugin
    monkeypatch.setattr(command, "get_plugin_manager", lambda: manager)
    monkeypatch.setattr(
        command, "verify_package", lambda _: {"manifest": manifest, "signature": signature}
    )
    with language_context(language):
        assert command._install(argparse.Namespace(file="fixture.lcp")) == 0
        output = capsys.readouterr().out
        detail = plugin_detail(plugin)
        assert signature in output
        assert t("LANCTL.UI.DETAIL.SIGNATURE_VALUE", value0=signature) in detail
        requirements = t("LANCTL.PLUGIN.TRUSTED.REQUIREMENTS")
        assert (
            "requiere un LCP firmado" if language == "es" else "requires a signed LCP"
        ) in requirements
        assert ("Firma:" if language == "es" else "Signature:") in "\n".join(detail)
        if runtime == "trusted":
            assert requirements in output and requirements in detail
            assert t("LANCTL.PLUGIN.TRUSTED.CONFIRMATION", value=t("LANCTL.UI.TEXT.NO")) in detail
            plugin.trusted = True
            assert t(
                "LANCTL.PLUGIN.TRUSTED.CONFIRMATION", value=t("LANCTL.UI.TEXT.YES")
            ) in plugin_detail(plugin)
            assert "plugin publisher trust" in output and "--trust" in output
        else:
            assert requirements not in output and requirements not in detail
            assert t("LANCTL.UI.PROMPT.ENABLE_IT_WITH_LANCTL_PLUGIN_ENABLE_ID_GRANT_ALL") in output
    manager.enable.assert_not_called()
    manager.publishers.trust_package.assert_not_called()
    assert not plugin.granted


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("size", [(80, 24), (40, 12)])
def test_trusted_requirements_are_accessible_in_real_frames(language, size):
    from rich.text import Text

    from lanctl.apps.ip.interfaces.tui.main import LanctlTui
    from lanctl.apps.ip.interfaces.tui.managers import plugin_manager_modal
    from lanctl.apps.ip.interfaces.tui.render import RichTuiRenderer
    from lanctl.core.terminal.text import wrapped_lines

    manifest = PluginManifest.from_dict({"id": "test.frame", "runtime": "trusted"})
    plugin = InstalledPlugin(manifest, Path("fixture"), signature="VALID_ED25519:" + "a" * 64)
    tui = LanctlTui.__new__(LanctlTui)
    stream = io.StringIO()
    renderer = RichTuiRenderer(stream)
    tui.renderer = Mock(wraps=renderer)
    with language_context(language):
        tui.modal = plugin_manager_modal([plugin])
        tui.modal.tab_index = 1
        tui._render_modal(*size)
        # Match the width supplied by the actual flow, not an arbitrary test width.
        from lanctl.apps.ip.interfaces.tui.layout import adaptive_layout

        width = max(24, min(adaptive_layout(*size).modal_width, 100) - 6)
        requirement = t("LANCTL.PLUGIN.TRUSTED.REQUIREMENTS")
        assert ("requiere" if language == "es" else "requires") in requirement
        chunks = wrapped_lines(requirement, width)
        assert " ".join(chunks) == requirement
        page = tui._modal_page(tui.modal, content_width=width)
        assert page[-len(chunks) :] == chunks
        seen = set()
        for scroll in range(len(page) + 2):
            tui.modal.scroll = scroll
            stream.seek(0)
            stream.truncate()
            tui._render_modal(*size)
            visible = tui.renderer.render_modal.call_args.kwargs["body"]
            rendered = Text.from_ansi(stream.getvalue()).plain
            for row in visible:
                assert row in rendered
                seen.add(row)
        assert set(chunks) <= seen
        tui.modal.scroll = 999
        tui._render_modal(*size)
        assert chunks[-1] in tui.renderer.render_modal.call_args.kwargs["body"]
