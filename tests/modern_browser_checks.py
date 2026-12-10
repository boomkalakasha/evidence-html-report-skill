"""Offline, real Chromium regression for the default modern multi-tab reader."""
import argparse
import importlib.util
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, Error

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("builder", ROOT / "scripts/build_report.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def run(output: Path):
    output.mkdir(parents=True, exist_ok=True)
    showcase = output / "modern-tabs-matrix.html"
    builder.build(ROOT / "examples/modern-tabs-matrix.json", showcase, strict=True)

    audit_tabs = output / "audit-tabs.html"
    audit_data = json.loads((ROOT / "examples/audit.json").read_text(encoding="utf-8"))
    builder.validate(audit_data)
    audit_tabs.write_text(builder.Renderer(audit_data, ROOT / "examples").render(), encoding="utf-8")

    records, errors, requests = [], [], []

    def check(value, name):
        records.append({"name": name, "pass": bool(value)})
        assert value, name

    def watch(page):
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url) if r.url.startswith(("http:", "https:")) else None)

    def active_panels(page):
        return page.locator("#report-main > .tab-panel:visible")

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Error:
            browser = p.chromium.launch(channel="chrome")
        try:
            context = browser.new_context(offline=True, viewport={"width": 1440, "height": 960})
            page = context.new_page()
            watch(page)
            page.goto(showcase.as_uri())

            # 1. Dark overview & persistent KPI strip
            check(page.locator("html").get_attribute("data-theme") == "dark", "showcase defaults to dark theme")
            check(active_panels(page).count() == 1 and active_panels(page).get_attribute("id") == "overview", "default shows only overview tab")
            check(page.locator(".kpi-strip .kpi-card").count() == 4, "renders 4 persistent KPI cards")
            check(page.locator("#report-tabs [role='tab']").count() == 5, "renders 5 horizontal pill tabs")
            check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "desktop dark overview has zero overflow")
            dark_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
            page.screenshot(path=str(output / "modern-dark-overview.png"), full_page=True)

            # 2. Switch to Light theme and capture
            page.locator("#theme-toggle").click()
            page.wait_for_timeout(260)
            check(page.locator("html").get_attribute("data-theme") == "light", "theme toggle switches to light")
            light_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
            check(dark_bg != light_bg, "dark and light backgrounds are visually distinct")
            page.screenshot(path=str(output / "modern-light-overview.png"), full_page=True)

            # Toggle back to dark for dark matrix inspection
            page.locator("#theme-toggle").click()
            page.wait_for_timeout(260)
            check(page.locator("html").get_attribute("data-theme") == "dark", "theme toggle switches back to dark")

            # 3. Switch to Matrix tab, check 3-col alignment & hover popover (dark + light)
            page.locator('#report-tabs [data-tab="matrix"]').click()
            page.wait_for_timeout(260)
            check(active_panels(page).get_attribute("id") == "matrix", "clicking pill tab switches to matrix")
            check(page.locator("#matrix .matrix-row").count() == 2, "matrix renders 2 aligned groups")
            check(page.locator("#matrix .matrix-row").first.locator(".matrix-col").count() == 3, "matrix renders 3 aligned columns")
            pill = page.locator('#matrix [data-detail="cap-auth"]').first
            pill.hover()
            page.wait_for_timeout(200)
            pop = page.locator("#detail-popover")
            check(pop.is_visible() and "GW-01" in pop.inner_text(), "hovering matrix capsule shows Layer 2 popover")
            check(
                pop.evaluate("(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}"),
                "popover stays inside viewport bounds",
            )
            page.screenshot(path=str(output / "modern-dark-matrix-popover.png"))

            page.locator("#theme-toggle").click()
            page.wait_for_timeout(260)
            pill.hover()
            page.wait_for_timeout(200)
            check(pop.is_visible(), "light mode hover popover is visible")
            page.screenshot(path=str(output / "modern-light-matrix-popover.png"))
            page.keyboard.press("Escape")
            check(not pop.is_visible(), "Escape dismisses hover popover")
            page.locator("#theme-toggle").click()
            page.wait_for_timeout(200)

            # 4. Click capsule -> Layer 3 right detail drawer & Esc focus return
            pill.click()
            drawer = page.locator("#detail-drawer")
            check(drawer.is_visible() and "统一身份鉴权" in drawer.inner_text(), "clicking capsule opens Layer 3 detail drawer")
            check("评审纪要" in drawer.inner_text(), "drawer resolves linked evidence entry")
            page.screenshot(path=str(output / "modern-dark-drawer.png"))
            page.keyboard.press("Escape")
            check(not drawer.is_visible(), "Escape closes detail drawer")
            check(pill.evaluate("(e)=>e===document.activeElement"), "closing drawer restores focus to trigger capsule")

            # 5. Keyboard ArrowRight / ArrowLeft + browser history Back/Forward
            page.locator('#report-tabs [data-tab="matrix"]').focus()
            page.keyboard.press("ArrowRight")
            check(active_panels(page).get_attribute("id") == "changes", "ArrowRight advances to changes tab")
            page.go_back()
            check(active_panels(page).get_attribute("id") == "matrix", "browser Back restores matrix tab")
            page.go_forward()
            check(active_panels(page).get_attribute("id") == "changes", "browser Forward restores changes tab")

            # 6. Sub-filters, copyable callout, dropdown fold + image lightbox + glossary term
            page.locator('#changes .sub-btn[data-filter-value="s2"]').click()
            check(page.locator('#changes [data-filter-tag]:visible').count() == 1, "sub-filter filters cards inside tab")
            page.locator('#changes .sub-btn[data-filter-value=""]').click()
            check(page.locator('#changes [data-filter-tag]:visible').count() == 3, "resetting sub-filter shows all cards")

            fold_summary = page.locator("#changes details.fold > summary").first
            fold_summary.click()
            img = page.locator("#changes .report-figure img")
            check(img.is_visible(), "expanding dropdown reveals embedded figure")
            img.click()
            fig_dialog = page.locator("#figure-dialog")
            check(fig_dialog.is_visible(), "figure opens lightbox")
            fig_dialog.locator("img").click()
            check(not fig_dialog.is_visible(), "second image click closes lightbox")
            img.click()
            page.mouse.click(1, 1)
            check(not fig_dialog.is_visible(), "backdrop click closes lightbox")
            img.click()
            fig_dialog.locator("[data-close-dialog]").click()
            check(not fig_dialog.is_visible(), "close button closes lightbox")
            img.focus()
            page.keyboard.press("Enter")
            page.keyboard.press("Escape")
            check(not fig_dialog.is_visible() and img.evaluate("(e)=>e===document.activeElement"), "Esc closes lightbox and restores focus")

            term = page.locator("#changes a.term").first
            term.hover()
            check(page.locator("#term-popover").is_visible(), "glossary term hover preview works in tabs mode")
            term.click()
            check(page.locator("#term-dialog").is_visible(), "glossary term opens full dialog")
            page.keyboard.press("Escape")

            # 7. Deep links (?open= and #hash)
            page.goto(showcase.as_uri() + "?open=cap-canary#verify")
            check(active_panels(page).get_attribute("id") == "verify", "hash deep link selects verify tab")
            check(page.locator("#detail-drawer").is_visible() and "GW-06" in page.locator("#detail-drawer").inner_text(), "?open= query opens detail drawer")
            page.keyboard.press("Escape")

            # 8. Mobile 390px zero horizontal overflow across EVERY tab
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(showcase.as_uri())
            for tid in ["overview", "matrix", "changes", "verify", "appendix"]:
                page.locator(f'#report-tabs [data-tab="{tid}"]').click()
                page.wait_for_timeout(260)
                check(
                    page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                    f"390px tab {tid} has zero horizontal overflow",
                )
                if tid == "overview":
                    page.screenshot(path=str(output / "modern-mobile-390-overview.png"))
                if tid == "matrix":
                    check(page.locator("#matrix .col-mob-label").first.is_visible(), "390px stacked matrix shows mobile column labels")
                    page.screenshot(path=str(output / "modern-mobile-390-matrix.png"), full_page=True)

            # 9. Print / A4 PDF full expansion & light background
            page.set_viewport_size({"width": 1440, "height": 960})
            page.locator('#report-tabs [data-tab="matrix"]').click()
            page.emulate_media(media="print")
            check(page.evaluate('matchMedia("print").matches'), "print media emulation active")
            check(active_panels(page).count() == 5, "print displays all 5 tab panels simultaneously")
            check(page.locator("#matrix .print-state").first.is_visible(), "print displays matrix state text labels")
            page.pdf(path=str(output / "modern-print.pdf"), format="A4", print_background=True)
            page.emulate_media(media="screen")
            check(active_panels(page).count() == 1 and active_panels(page).get_attribute("id") == "matrix", "screen selection preserved after print")

            # 10. Findings audit report works in default tabs mode
            page.goto(audit_tabs.as_uri())
            check(active_panels(page).get_attribute("id") == "overview", "audit report defaults to tabs overview")
            page.locator('#report-tabs [data-tab="findings-section"]').click()
            check(page.locator("#finding-rows tr:visible").count() == 3, "audit findings tab renders rows")
            page.locator(".finding").first.click()
            check(page.locator("#drawer").is_visible(), "audit finding detail drawer works in tabs mode")
            page.keyboard.press("Escape")

            # 11. No-JS static accessibility & fragment jump
            nojs = browser.new_context(offline=True, java_script_enabled=False, viewport={"width": 390, "height": 844})
            np = nojs.new_page()
            watch(np)
            np.goto(showcase.as_uri())
            check(active_panels(np).count() == 5, "no-JS displays every tab panel")
            check(np.locator(".noscript-nav a").count() == 5, "no-JS shows static anchor navigation")
            np.locator('#matrix [data-detail="cap-auth"]').first.click()
            check(np.locator("#detail-entry-8").is_visible() or "#" in np.url, "no-JS capsule anchor navigates to appendix inventory")
            check(np.evaluate("document.documentElement.scrollWidth <= innerWidth"), "no-JS 390px has zero overflow")
            np.screenshot(path=str(output / "modern-nojs-390.png"))
            nojs.close()

            check(not errors, f"no page errors: {errors}")
            check(not requests, f"no external HTTP requests: {requests}")
        finally:
            browser.close()
            (output / "modern-results.json").write_text(
                json.dumps({"checks": records, "errors": errors, "externalRequests": requests}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
    print(json.dumps({"checks": len(records), "passed": sum(r["pass"] for r in records)}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output:
        run(args.output.resolve())
    else:
        with tempfile.TemporaryDirectory() as directory:
            run(Path(directory))
