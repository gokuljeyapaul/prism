"""Exercise all human planning branches on Pages or a local static server."""

import os
import shutil

from playwright.sync_api import sync_playwright

url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7860/arena/")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    page.click("#scoresTab")
    page.click("#branch > summary")
    page.click("#branchHelp summary")
    assert page.locator("#branchCase option").count() == 24
    assert page.locator("#branchCount").inner_text() == "24 episodes"
    assert (
        page.locator("#branchSample").inner_text() == "Each policy faced 24 episodes."
    )
    assert page.locator("#branchProtocol").is_visible()
    assert page.locator("#branchTotals tr").count() == 7
    # Real taps can leave new evidence above the viewport on a narrow screen.
    page.set_viewport_size({"width": 375, "height": 670})
    page.select_option("#branchCase", "15")

    def check_focus(selector):
        assert page.locator(selector).evaluate("""element => {
            const rect = element.getBoundingClientRect();
            return element === document.activeElement &&
                   rect.top >= 0 && rect.bottom <= innerHeight;
        }""")

    page.locator("#branchChoices").get_by_role("button", name="C").click()
    check_focus("#branchTask")
    assert page.locator("#branchFacts").bounding_box()["y"] < 670
    page.locator("#branchChoices button").first.click()
    check_focus("#branchTurn")
    page.get_by_role("button", name="Try another start").click()
    check_focus("#branchTask")
    assert page.locator("#branchFacts").bounding_box()["y"] < 670

    for theme, width in (("light", 1280), ("dark", 375), ("contrast", 320)):
        page.set_viewport_size({"width": width, "height": 760})
        page.select_option("#theme", theme)
        n = page.evaluate("""()=>{
        const pick=document.querySelector('#branchCase');
        const el=id=>document.getElementById(id);
        const buttons=()=>Array.from(el('branchChoices').children);
        const check=()=>{
          if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+pick.value);
        };
        let count=0;
        for(const [index,game] of PRISM_BRANCH.games.entries()){
          pick.selectedIndex=index;pick.dispatchEvent(new Event('change'));
          if(!game.title||!pick.options[index].text.endsWith(game.title))throw Error('title');
          for(const [start,path] of Object.entries(game.paths)){
            for(const [move,score] of Object.entries(path.moves)){
              el('branchReset').click();
              if(!el('branchOutcome').hidden||buttons().length!==3)throw Error('stale');
              check();
              buttons().find(b=>b.textContent===start).click();
              if(el('branchState').textContent.includes('unlocked')!==game.hasLocks)throw Error('locks');
              if(buttons().length!==Object.keys(path.moves).length||!el('branchAid').textContent.includes(path.state.join(',')))throw Error('branch');
              buttons().find(b=>b.textContent===move).click();
              if(el('branchOutcome').hidden||el('branchOutcome').textContent.includes("Both passed")!==score.success)throw Error('score');
              check();count++;
            }
          }
        }
        return count
        }""")
        assert n == 180
    # Substitute a one-case track before the UI reads the generated data.
    custom = page.evaluate("""() => {
        const { games, results } = PRISM_BRANCH;
        delete results.freeze;
        results.track = "sample";
        results.n = 1;
        results.episodes.length = games.length = 1;
        results.totals = results.episodes[0];
        return "window.PRISM_BRANCH = " + JSON.stringify({ games, results });
    }""")
    page.route(
        "**/branch-data.js",
        lambda route: route.fulfill(content_type="application/javascript", body=custom),
    )
    page.goto(url)
    page.click("#scoresTab")
    page.click("#branch > summary")
    assert page.locator("#branchCase option").count() == 1
    assert page.locator("#branchCount").inner_text() == "1 episode"
    assert page.locator("#branchSample").inner_text() == "Each policy faced 1 episode."
    assert page.locator("#branchProtocol").is_hidden()
    assert not errors, errors
    print("All 180 paths passed in three themes. Single-episode labels passed.")
    browser.close()
