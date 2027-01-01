"""Check the guide, links to the measured cases and the locally hosted narration."""

import os
import shutil

from playwright.sync_api import sync_playwright

url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7860/arena/")
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(10000)
    issues = []
    page.on("pageerror", lambda error: issues.append(str(error)))
    page.goto(url)
    assert page.is_visible("#story") and not page.is_visible("#lab")
    assert "print" in page.inner_text("#journey h1")
    page.click("#storyRisk")
    assert "second run" in page.inner_text(".lesson")
    page.click("#storyBack")
    page.click("#listen")
    page.wait_for_function("document.querySelector('audio').currentTime > 0.15")
    page.evaluate("document.querySelector('audio').currentTime=135")
    page.wait_for_selector(".lesson")
    assert "169 / 174" in page.inner_text("#journey")
    page.click("#storyOpen")
    assert page.evaluate("document.querySelector('audio').paused")
    assert page.is_visible("#scores")
    page.click("#storyTab")
    for width in [1280, 375, 320]:
        page.set_viewport_size(dict(width=width, height=810))
        page.reload()
        for index in range(10):
            for answer in (False, True):
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if not answer:
                    page.locator("#storyTry").evaluate("el=>el.click()")
            assert page.inner_text(".lesson")
            if index == 8:
                page.click("#storyOpen")
                assert "1008" in page.locator("#scenario option:checked").inner_text()
                assert page.inner_text("#stage") == "Stage 2 of 2"
                page.click("#storyTab")
            page.locator("#storyNext").evaluate("el=>el.click()")
        assert page.is_visible("#builder")
        assert page.input_value('[name="corrected"]') == "18000"
        assert page.input_value("#provider") == "engine"
    assert not issues, issues
    print(
        "Story passed at 3 widths, including real audio sync, both choices, failure and experiment links."
    )
    browser.close()
