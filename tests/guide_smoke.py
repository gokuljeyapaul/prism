"""Run with PRISM_DEMO_URL pointing at the static Pages directory."""

import os
import shutil

from playwright.sync_api import sync_playwright

url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7860/arena/")
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url)
    guide = page.locator('link[rel="alternate"]').evaluate("link=>link.href")
    assert "# PRISM Arena" in page.request.get(guide).text()
    for theme in ["contrast", "dark", "light"]:
        page.select_option("#theme", theme)
        page.reload()
        assert page.locator("html").get_attribute("data-theme") == theme
        for width in (320, 820, 1280):
            page.set_viewport_size({"width": width, "height": 720})
            page.click("#guide summary")
            tips = set()
            for tab in ("story", "scores", "research", "lab"):
                page.click(f"#{tab}Tab")
                assert page.is_visible("#tips")
                tips.add(page.inner_text("#steps"))
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert len(tips) == 4
            page.click("#guide summary")
            for stage in range(1, 4):
                assert page.inner_text("#stage") == f"Stage {stage} of 3"
                assert page.inner_text("#compare") == "Play responses"
                page.click("#compare")
                assert page.inner_text("#compare") == "Reveal verdict"
                assert page.is_hidden("#verdict")
                page.keyboard.press("Enter")  # focused verdict control
                assert page.is_visible("#verdict")
                assert page.inner_text("#compare") == "View verdict"
                page.click("#compare")
                assert page.evaluate("document.activeElement.id") == "continueStage"
                assert ("Restart" if stage == 3 else "Next") in page.inner_text(
                    "#continueStage"
                )
                page.click("#continueStage")
            assert page.inner_text("#stage") == "Stage 1 of 3"
    assert not errors, errors
    browser.close()
    print(
        "Guides, theme persistence, LLM link and replay passed at 3 widths in 3 themes."
    )
