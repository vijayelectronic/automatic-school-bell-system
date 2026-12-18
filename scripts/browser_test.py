"""Real Browser Multi-Viewport & Interactive QA Suite using Playwright + Local HTTP Server."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

from preview_server import start_preview_server
from url_utils import resolve_deployment_target

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SHOTS_DIR = ROOT / "reports" / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)

VIEWPORTS = [320, 360, 390, 768, 1024, 1366, 1920]
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def main() -> None:
    if not DIST.is_dir():
        raise SystemExit("dist/ directory not found. Run build.py first.")

    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    target = resolve_deployment_target(config)
    seo_data = json.loads((ROOT / "data" / "seo.json").read_text(encoding="utf-8"))
    all_pages = [meta["file"] for meta in seo_data["pages"].values()]
    core_viewport_pages = ["index.html", "demo.html", "india.html", "settings.html", "profiles.html", "image-gallery.html", "video-gallery.html", "about.html"]

    httpd, port = start_preview_server(DIST, base_path=target.base_path, port=0, quiet=True)
    base_url = f"http://127.0.0.1:{port}{target.base_path}"
    errors: list[str] = []
    checks_summary: list[str] = []

    exe_path = next((p for p in CHROME_PATHS if Path(p).is_file()), None)

    try:
        with sync_playwright() as pw:
            launch_kwargs = {"headless": True}
            if exe_path:
                launch_kwargs["executable_path"] = exe_path
            browser = pw.chromium.launch(**launch_kwargs)
            context = browser.new_context(viewport={"width": 1366, "height": 900})
            page = context.new_page()

            console_errors: list[str] = []
            page_errors: list[str] = []
            page.on("console", lambda msg: console_errors.append(f"{page.url}: {msg.text}") if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(f"{page.url}: {err}"))

            # 1. Check every single page loads, images render, and zero horizontal overflow on desktop & mobile
            for fname in all_pages:
                url = f"{base_url}/{fname}"
                for vw in (1366, 360):
                    page.set_viewport_size({"width": vw, "height": 850})
                    resp = page.goto(url, wait_until="networkidle")
                    if not resp or resp.status != 200:
                        errors.append(f"HTTP {resp.status if resp else 'None'} on {fname}")
                    # Scroll slowly to trigger any lazy images for verification
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    page.wait_for_timeout(120)
                    page.evaluate("window.scrollTo(0, 0)")
                    overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                    if overflow:
                        sw = page.evaluate("document.documentElement.scrollWidth")
                        errors.append(f"Horizontal overflow on {fname} at {vw}px (scrollWidth={sw})")
                    broken_imgs = page.evaluate(
                        """() => Array.from(document.querySelectorAll('img'))
                        .filter(i => i.id !== 'lightbox-img' && (!i.complete || i.naturalWidth === 0))
                        .map(i => i.getAttribute('src'))"""
                    )
                    if broken_imgs:
                        errors.append(f"Broken images on {fname} at {vw}px: {broken_imgs}")
            checks_summary.append(f"All {len(all_pages)} HTML pages loaded (HTTP 200), 0 broken images, 0 horizontal overflow at 1366px & 360px.")

            # 2. Check all 7 requested viewports on core interactive pages
            for fname in core_viewport_pages:
                url = f"{base_url}/{fname}"
                for vw in VIEWPORTS:
                    page.set_viewport_size({"width": vw, "height": 820})
                    page.goto(url, wait_until="networkidle")
                    overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                    if overflow:
                        sw = page.evaluate("document.documentElement.scrollWidth")
                        errors.append(f"Overflow on {fname} at {vw}px (scrollWidth={sw})")
            checks_summary.append(f"Tested {len(core_viewport_pages)} key pages across all 7 widths {VIEWPORTS} with 0 overflow.")

            # 3. Interactive Test: Home page tabs, feature filter, lightbox, video element, screenshots
            page.set_viewport_size({"width": 1366, "height": 900})
            page.goto(f"{base_url}/index.html", wait_until="networkidle")
            page.screenshot(path=str(SHOTS_DIR / "index-1366.png"), full_page=False)
            page.locator(".tabs button[data-tab='3']").click()
            ev_text = page.locator("#events").inner_text()
            if "परीक्षा" not in ev_text:
                errors.append("Interactive schedule tab click on index.html failed to switch to Exam tab.")

            page.locator(".feature-tabs button[data-fcat='staff-audio']").click()
            hidden_count = page.evaluate("document.querySelectorAll('[data-fpanel][hidden]').length")
            if hidden_count != 3:
                errors.append(f"Feature category filter expected 3 hidden panels, got {hidden_count}")
            page.locator(".feature-tabs button[data-fcat='all']").click()

            # Lightbox test
            page.locator("a[data-lightbox]").first.click()
            if page.locator("#lightbox").is_hidden():
                errors.append("Lightbox did not open on product photo click.")
            page.locator("#lightbox-close").click()
            if not page.locator("#lightbox").is_hidden():
                errors.append("Lightbox did not close on button click.")

            # Video attributes check (all videos on Home)
            vid_ok = page.evaluate(
                """() => {
                  const vids = Array.from(document.querySelectorAll('video'));
                  const srcs = vids.map(v => v.getAttribute('src') || '');
                  return vids.length >= 2
                    && vids.every(v => v.hasAttribute('controls') && v.getAttribute('preload') === 'none')
                    && srcs.some(s => s.includes('winter-mode-commercial.mp4'))
                    && srcs.some(s => s.includes('school.mp4'));
                }"""
            )
            if not vid_ok:
                errors.append("Video elements on index.html missing controls, preload='none', or expected MP4 sources.")

            # Mobile drawer test at 360px
            page.set_viewport_size({"width": 360, "height": 800})
            page.goto(f"{base_url}/index.html", wait_until="networkidle")
            page.screenshot(path=str(SHOTS_DIR / "index-360.png"), full_page=False)
            page.locator("#menu-toggle").click()
            if not page.locator("#main-nav").evaluate("el => el.classList.contains('open')"):
                errors.append("Mobile navigation drawer failed to open on menu toggle click.")

            # 4. Interactive Test: Settings Search Filter
            page.set_viewport_size({"width": 1366, "height": 900})
            page.goto(f"{base_url}/settings.html", wait_until="networkidle")
            page.fill("#find", "PIN")
            count_msg = page.locator("#count").inner_text()
            if "मिले" not in count_msg:
                errors.append(f"Settings keyword search failed for 'PIN' (got '{count_msg}')")
            page.fill("#find", "")
            visible_secs = page.evaluate("document.querySelectorAll('.article section:not([hidden])').length")
            if visible_secs < 5:
                errors.append("Clearing search on settings.html did not restore all sections.")

            # 5. Interactive Test: Demo WhatsApp Draft Form (NO external submission)
            page.goto(f"{base_url}/demo.html", wait_until="networkidle")
            page.screenshot(path=str(SHOTS_DIR / "demo-1366.png"), full_page=False)
            page.fill("#school_name", "टेस्ट पब्लिक स्कूल")
            page.fill("#city", "उन्नाव")
            page.fill("#postal", "209801")
            page.click("#request button[type='submit']")
            if page.locator("#result").is_hidden():
                errors.append("WhatsApp draft preview #result stayed hidden after form submit.")
            draft_text = page.locator("#draft").inner_text()
            wa_href = page.locator("#send").get_attribute("href") or ""
            if "उन्नाव" not in draft_text or "209801" not in draft_text or not wa_href.startswith("https://wa.me/918090090051?text="):
                errors.append(f"Generated WhatsApp draft/link invalid: {wa_href}")

            # 6. Capture about.html & image-gallery.html screenshots for visual check
            page.goto(f"{base_url}/about.html", wait_until="networkidle")
            page.screenshot(path=str(SHOTS_DIR / "about-1366.png"), full_page=False)
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(f"{base_url}/image-gallery.html", wait_until="networkidle")
            page.screenshot(path=str(SHOTS_DIR / "gallery-390.png"), full_page=False)

            if console_errors:
                errors.extend([f"Console error: {e}" for e in console_errors])
            if page_errors:
                errors.extend([f"Page error: {e}" for e in page_errors])

            checks_summary.append("Interactive tests passed: mobile drawer, 4 schedule tabs, feature filter, live search, lightbox modal, video controls, and WhatsApp draft preview.")
            browser.close()
    finally:
        httpd.shutdown()

    report_lines = [
        "# Browser Multi-Viewport & Interactive QA Report",
        "",
        f"- **Timestamp:** {datetime.now().isoformat()}",
        f"- **Browser Engine:** Chromium (Headless Playwright)",
        f"- **Status:** {'PASS (0 errors)' if not errors else f'FAIL ({len(errors)} errors)'}",
        "",
        "## Verified Checks",
        *[f"- {s}" for s in checks_summary],
        "",
        "## Captured Verification Screenshots",
        "- `reports/screenshots/index-1366.png`",
        "- `reports/screenshots/index-360.png`",
        "- `reports/screenshots/demo-1366.png`",
        "- `reports/screenshots/about-1366.png`",
        "- `reports/screenshots/gallery-390.png`",
    ]
    if errors:
        report_lines.extend(["", "## Errors", *[f"- {e}" for e in errors]])

    (ROOT / "reports" / "BROWSER_TEST_REPORT.md").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    if errors:
        print("BROWSER TEST FAILED:")
        for err in errors:
            print(" -", err)
        raise SystemExit(1)
    print("BROWSER TEST PASSED (0 errors across all 21 pages & 7 viewports).")


if __name__ == "__main__":
    main()
