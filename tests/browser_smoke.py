"""Optional end-to-end checks against the running local server."""

import os
import shutil

from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:" + os.getenv("PRISM_PORT", "7860") + "/arena/"


with sync_playwright() as runner:
    b = runner.chromium.launch(
        executable_path=shutil.which("chromium"),
        headless=True,
        args=["--no-sandbox", "--disable-dev-shm-usage"],
    )
    p = b.new_page(viewport=dict(width=1360, height=950))
    problems = []
    p.on("pageerror", lambda e: problems.append(str(e)))
    p.on(
        "request",
        lambda r: problems.append(r.url) if not r.url.startswith(base) else None,
    )
    p.goto(base)
    p.click("#labTab")
    p.set_default_timeout(5000)

    def world(key):
        p.locator(f'[data-key="{key}"]').click()

    def click(selector):
        p.locator(selector).click()

    def content(selector):
        return p.locator(selector).inner_text()

    click('#ink [data-option="new"]')
    assert "navy" in p.locator("#sheet").get_attribute("class")
    p.select_option("#printChoice", index=1)
    assert content("#safety").startswith(("Supported", "Blocked"))
    click("#scrub")
    click("#next")
    world("memory")
    click('[data-source="caption"]')
    assert "why · allowed" in content("#access")
    click("#next")
    click('[data-source="caption"]')
    assert "why · blocked" in content("#access")
    click('[data-option="name_only"]')
    assert "would leak" in content("#access")
    click('[data-option="research-pdf"]')
    click('[data-source="caption"]')
    assert "why · allowed" in content("#access")
    click('[data-option="exhibit-pdf"]')
    click('[data-source="caption"]')
    assert "why · blocked" in content("#access")
    world("cameras")
    click('[data-option="7"]')
    assert p.locator(".route.pass").count() == 1
    click('[data-shot="2"]')
    assert p.locator("#zoom").is_visible()
    p.keyboard.press("Escape")
    click("#next")
    assert p.locator("#offset button").count() == 1
    world("gpu")
    p.select_option('[data-slot="1"]', "C")
    assert "declines" in content("#scorecard")
    for score in [3, 2]:
        click("#agree")
        click("#moreTalk")
        click("#settle")
        assert content("#scorecard").endswith("= " + str(score))
        if score == 3:
            click("#next")
    world("evidence")
    click('[data-option="rate"]')
    assert "-40%" in content("#equation")
    click(".sources summary")
    click('[data-report="4"]')
    assert "pilot" in content("#sourceLine")
    click('[data-option="Company"]')
    assert "Waiting" in content("#equation")
    p.locator("#next").click()
    p.locator("#next").click()
    click('[data-option="Company"]')
    assert "-5%" in content("#equation")
    p.locator("#compare").click()

    p.set_viewport_size(dict(width=390, height=844))
    p.locator("#judge").click()
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.locator("#scoresTab").click()
    p.select_option("#split", "original")
    assert "12 stages" in p.locator("#totals").inner_text()
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.locator("#labTab").click()
    counts = p.evaluate("""()=>{
 let n=0,cases=0;
 for(const world of document.querySelectorAll('#worlds button')){
 world.click();
 for(const opt of document.querySelectorAll('#scenario option')){
  scenario.value=opt.value;
  scenario.dispatchEvent(new Event('change'));
  cases++;
  while(true){
   if(!answers.hidden||!verdict.hidden)throw Error('stale verdict');
   compare.click();
   if(answers.hidden||!verdict.hidden)throw Error('premature verdict');
   document.getElementById('judge').click();
   if(verdict.hidden)throw Error('no verdict');
   if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+cases);
   n++;
   if(next.disabled)break;
   next.click();
  }
  document.getElementById('reset').click();
 }
 }
 return [cases,n]
}""")
    print(counts, problems)
    assert counts == [76, 204]
    assert not problems
    b.close()
