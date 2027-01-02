"""Check all recorded layouts and the shareable challenge link, no live model."""

import json
import os
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def assert_feedback_visible(page):
    for selector in (".v3controls", "#v3change", "#v3pick", "#v3outcome"):
        expect(page.locator(selector)).to_be_in_viewport(ratio=1)


url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7900/")
data = json.loads(Path("reports/challenges-v3/results.json").read_text())
with sync_playwright() as pw:
    executable = None if os.getenv("GITHUB_ACTIONS") else shutil.which("chromium")
    browser = pw.chromium.launch(executable_path=executable)
    errors = []
    page = browser.new_page(reduced_motion="reduce")
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(10000)
    for width, height, theme in [
        (1280, 750, "light"),
        (375, 750, "dark"),
        (320, 680, "contrast"),
        (320, 568, "contrast"),
    ]:
        page.set_viewport_size({"width": width, "height": height})
        page.goto(url + "#challenges-v3")
        assert page.is_visible("#v3case")
        assert page.locator("#scoresTab").get_attribute("aria-pressed") == "true"
        expect(page.locator("#challenges-v3 > summary")).to_be_in_viewport(ratio=1)
        page.select_option("#theme", theme)
        page.select_option("#v3case", "1")
        assert page.inner_text("#v3outcome").startswith("Fail")
        assert_feedback_visible(page)
        page.click("#v3labels")
        expect(page.locator("#v3labels")).to_be_focused()
        assert page.inner_text("#v3outcome").startswith("Pass")
        assert_feedback_visible(page)
        page.click("#v3order")
        expect(page.locator("#v3order")).to_be_focused()
        assert_feedback_visible(page)
        page.click("#v3reset")
        expect(page.locator("#v3reset")).to_be_focused()
        assert_feedback_visible(page)
        assert page.inner_text("#v3outcome").startswith("Fail")
        for i, case in enumerate(data["cases"]):
            page.select_option("#v3case", str(i))
            states = page.evaluate("""()=>{
              const states=[];
              const q=id=>document.getElementById(id);
              for(let r=0;r<3;r++){
                for(let l=0;l<3;l++){
                  const cards=[...document.querySelectorAll('.v3card')];
                  if(document.documentElement.scrollWidth>innerWidth || cards.length!==3)
                    throw Error('bad layout at '+innerWidth);
                  const chosen=cards.find(c=>c.classList.contains('picked'));
                  const order=cards.map(c=>"ABC"[+c.querySelector("strong").textContent.slice(-1)-1]);
                  const letters=cards.map(c=>c.querySelector("b").textContent);
                  const labels=[..."ABC"].map(k=>letters[order.indexOf(k)]).join("");
                  states.push([labels,order.join(""),chosen.querySelector("b").textContent,
                    cards.indexOf(chosen)+1,q('v3pick').textContent,q('v3outcome').textContent.split(" · ")[0]]);
                  q('v3labels').click();
                }
                q('v3order').click();
              }
              return states;
            }""")
            expected = []
            for b in case["ballots"]:
                p = b["plan"]
                expected.append(
                    [
                        b["labels"],
                        b["order"],
                        b["answer"],
                        b["position"],
                        f"Picked {b['answer']} · Plan {'ABC'.index(p[0]) + 1}",
                        "Pass" if case["success"][p] else "Fail",
                    ]
                )
            assert sorted(states) == sorted(expected)
    page.click("#storyTab")
    assert page.is_visible("#story")
    assert not errors, errors
    browser.close()
    print("PRISM Challenges v3 deep link and all 108 layouts passed at four viewport sizes.")
