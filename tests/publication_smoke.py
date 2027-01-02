"""Run against the static publication from the repository root."""

import os
import shutil
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

base = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7900/")
url = urljoin(base, "research/")
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=None
        if os.getenv("GITHUB_ACTIONS")
        else shutil.which("chromium")
    )
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base)
    page.locator(".publication").focus()
    page.keyboard.press("Enter")
    page.wait_for_url(url)
    assert page.locator("article").count() == 5
    for label, passes in [
        ("Checked feasibility + gain (prespecified)", 6),
        ("Checked gain + cost (post hoc best)", 8),
    ]:
        bar = page.get_by_role("progressbar", name=label, exact=True)
        assert bar.evaluate("p => [p.value, p.max]") == [passes, 18]
    assert page.locator("#references details").count() >= 31
    for width in [320, 375, 768, 1280]:
        page.set_viewport_size({"width": width, "height": 800})
        for theme in ["dark", "contrast", "light"]:
            page.select_option("#theme", theme)
            page.reload()
            assert page.locator("html").get_attribute("data-theme") == theme
            assert page.evaluate("""()=>{
              document.querySelectorAll('details').forEach(x=>x.open=true);
              return document.documentElement.scrollWidth<=innerWidth &&
                [...document.querySelectorAll('progress')].every(p=>p.value<=p.max && p.clientWidth>0)
            }""")
            page.screenshot(path=f"/tmp/publication-{width}-{theme}.png")
    for world in ["press", "memory", "evidence", "cameras", "gpu"]:
        page.goto(url)
        summary = page.locator("#framework summary")
        summary.focus()
        page.keyboard.press("Enter")
        link = page.locator(f'.concepts a[href="../#arena-{world}"]')
        link.focus()
        page.keyboard.press("Enter")
        page.wait_for_selector(f'#worlds [data-key="{world}"][aria-pressed=true]')
        assert page.input_value("#provider") == "replay"
        assert page.evaluate("[current.split, current.variant]") == ["original", "base"]
        if world == "press":
            page.click("#next")
            back = page.get_by_role("button", name="Back to previous evidence")
            assert back.is_enabled()
            back.focus()
            page.keyboard.press("Enter")
            assert back.is_disabled()
        page.click("#compare")
        page.click("#judge")
        assert page.is_visible("#verdict")
    for anchor in ["plans", "branch", "challenges-v3"]:
        page.goto(url)
        page.click(f'article a[href="../#{anchor}"]')
        page.wait_for_selector(f"#{anchor}[open]")
        assert page.is_visible("#scores")
    page.set_viewport_size({"width": 320, "height": 800})
    page.goto(base + "#scores")
    table = page.get_by_role("region", name="Stage results")
    assert table.evaluate("el => el.scrollWidth > el.clientWidth")
    table.focus()
    page.keyboard.press("ArrowRight")
    page.wait_for_function("document.activeElement.scrollLeft > 0")
    page.goto(url + "#ref-2")
    page.wait_for_selector("#ref-2[open]")
    page.goto(base + "#builder")
    page.wait_for_selector("#builder")
    assert not errors, errors
    browser.close()
    print(
        "Research navigation, keyboard access, citations, charts, five simulations, studies and Lab passed."
    )
