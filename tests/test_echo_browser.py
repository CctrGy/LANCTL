"""Optional real-browser regression for the LanEcho inventory filter."""

import os
from pathlib import Path

import pytest

from lanctl.shared.i18n import ENGLISH_STRINGS, SPANISH_STRINGS

pytestmark = pytest.mark.skipif(
    os.environ.get("LANCTL_GUI_BROWSER_TESTS") != "1", reason="optional browser runtime"
)


def test_echo_filter_preserves_historical_offline_devices(tmp_path):
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as runtime:
        browser = runtime.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((Path(__file__).resolve().parents[1] / "gui/index.html").as_uri())
        page.evaluate("""() => {
          const base = {mac:'',name:'',description:'',manufacturer:'',groups:[],protocols:[],
            cnf:'X',responseMs:null,iconId:'',lastSeen:''};
          const inventory = {ok:true,devices:[
            {...base,id:'echo',ip:'192.0.2.1',alias:'ECHO-HOST',active:false,echoKnown:true},
            {...base,id:'plain',ip:'192.0.2.2',alias:'PLAIN-HOST',active:true,echoKnown:false}
          ],summary:{total:2,active:1},editHistory:{}};
          window.pywebview = {api:{
            bootstrap:async()=>({...inventory,theme:{},projects:[],icons:[],version:'test'}),
            project_state:async()=>({ok:true,dirty:false}),
            list_devices:async()=>inventory
          }};
          window.dispatchEvent(new Event('pywebviewready'));
        }""")
        page.get_by_role("cell", name="ECHO-HOST", exact=True).wait_for()
        assert page.locator("#device-rows tr").count() == 2
        page.locator("#state-filter").select_option("echo")
        assert page.locator("#device-rows tr").count() == 1
        assert "ECHO-HOST" in page.locator("#device-rows").inner_text()
        for code, strings in (("en", ENGLISH_STRINGS), ("es", SPANISH_STRINGS)):
            page.evaluate(
                "catalog => LanctlI18n.setCatalog(catalog)", {"code": code, "strings": strings}
            )
            assert (
                page.locator('option[value="echo"]').inner_text()
                == strings["LANCTL.ECHO.FILTER.KNOWN"]
            )
        page.screenshot(path=str(tmp_path / "echo-filter.png"))
        page.locator("#state-filter").select_option("all")
        assert page.locator("#device-rows tr").count() == 2
        assert not errors
        browser.close()
