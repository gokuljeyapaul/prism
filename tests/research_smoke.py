"""In-browser Python, end-to-end adapter contract and fallback checks.

Uses pinned Pyodide and a tiny test double for WebLLM, no model downloads.
Set PRISM_DEMO_URL to a running viewer with trailing slash.
"""

import json
import os
import shutil
import subprocess

from playwright.sync_api import sync_playwright

url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7860/arena/")
mock = """
export async function CreateMLCEngine(model) {
 let clean=false;
 let previous;
 return {
  resetChat(){clean=true},
  chat:{completions:{async create(opts){
    const task=JSON.parse(opts.messages[1].content);
    if(!clean || opts.messages.length!==2 || opts.temperature!==0 || opts.seed!==42 || task.gold) throw Error();
    clean=false;
    const obs=JSON.stringify(task.observations);
    if(previous && previous!==obs)throw Error();
    previous=obs;
    const content=task.tools?JSON.stringify(task.tools.recommendation):"invalid";
    return {choices:[{message:{content}}]};
  }}}
 };
}
"""
with sync_playwright() as runner:
    b = runner.chromium.launch(
        executable_path=shutil.which("chromium"),
        args=[
            "--enable-unsafe-webgpu",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
        ],
    )
    p = b.new_page()
    p.set_default_timeout(20000)
    issues = []
    p.on("pageerror", lambda exc: issues.append(str(exc)))
    p.add_init_script(
        """window.PRISMProviders = new Map([["cpu-test", {label:"CPU fixture"}]])"""
    )
    # Chromium may lack the workspace's system CA. Keep TLS verification
    # enabled by fetching only the pinned runtime via the system curl.
    if os.getenv("PRISM_CDN_CURL") == "1":

        def serve_cdn(route):
            resource = route.request.url
            route.fulfill(
                body=subprocess.check_output(
                    ["curl", "-fsSL", "--retry", "2", resource]
                ),
                headers={"Access-Control-Allow-Origin": "*"},
                content_type="application/wasm"
                if resource.endswith(".wasm")
                else "application/javascript",
            )

        p.route("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/*", serve_cdn)
    p.goto(url)
    p.click("#researchTab")
    p.select_option("#provider", value="cpu-test")
    assert "WebGPU" not in p.inner_text("#providerHelp")
    p.select_option("#provider", value="replay")

    def click(selector):
        p.locator(selector).click()

    def wait():
        p.locator("#cancel").wait_for(state="hidden", timeout=95000)

    def run():
        click("#compare")
        wait()
        assert p.locator("#answers").is_visible(), p.inner_text("#status")
        assert not p.locator("#verdict").is_visible()
        click("#judge")

    def world(key):
        click(f'[data-key="{key}"]')

    click("#researchTab")
    for name in ("evidence", "press", "memory", "gpu", "cameras"):
        world(name)
        if name == "evidence":
            p.fill('[name="corrected"]', "18000")
        click("#generate")
        wait()
        assert p.input_value("#scenario") == "custom", p.inner_text("#generation")
        assert p.input_value("#provider") == "engine"
        while True:
            run()
            assert "Engine alone · Pass" in p.inner_text("#verdict")
            if p.is_disabled("#next"):
                break
            click("#next")
        if name == "evidence":
            assert (
                json.loads(p.locator("#trace").text_content())["recommendation"][
                    "company_total"
                ]
                == 20
            )
            assert "corrected=18000" in p.locator("#history").text_content()
        p.set_viewport_size({"width": 360, "height": 850})
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.set_viewport_size({"width": 1320, "height": 900})
    with p.expect_download() as download:
        click("#download")
    records = json.loads(download.value.path().read_text())
    assert len(records) >= 10 and all(
        r["source"] == "Engine alone · Pyodide" for r in records
    )
    assert records[0]["spec"]["parameters"]["corrected"] == 18000
    # A broken model download should fall back to engine on custom cases,
    # and a matching replay on measured cases.
    pattern = "**/@mlc-ai/web-llm@*/lib/index.js"
    p.route(pattern, lambda route: route.abort())
    p.select_option("#provider", value="SmolLM2-360M-Instruct-q4f32_1-MLC")
    run()
    assert "Engine alone" in p.inner_text(
        "#source"
    ) and "No custom replay" in p.inner_text("#status")
    world("evidence")
    click("#labTab")
    run()
    assert "Replay" in p.inner_text("#source") and "Live unavailable" in p.inner_text(
        "#status"
    )
    assert "Live unavailable. Showing Replay" in p.inner_text("#decisionSource")
    p.unroute(pattern)
    p.route(
        pattern,
        lambda route: route.fulfill(
            body=mock,
            content_type="application/javascript",
            headers={"Access-Control-Allow-Origin": "*"},
        ),
    )
    click("#next")
    run()
    assert p.inner_text("#source") == "Live", p.inner_text("#status")
    assert "Direct LLM · Fail" in p.inner_text("#verdict")
    assert "PRISM + LLM · Pass" in p.inner_text("#verdict")
    click("#researchTab")
    click("#generate")
    wait()
    run()
    assert p.inner_text("#source") == "Live"
    p.unroute(pattern)
    p.route(
        pattern,
        lambda route: route.fulfill(
            body=mock.replace(
                "let clean=false;", "await new Promise(()=>{});let clean=false;"
            ),
            content_type="application/javascript",
            headers={"Access-Control-Allow-Origin": "*"},
        ),
    )
    click("#next")
    click("#compare")
    click("#cancel")
    assert not p.is_visible("#answers")
    click("#compare")
    world("press")
    assert not p.is_visible("#answers")
    assert not issues, issues
    print(
        f"Passed {len(records)} generated stages, JSON export, adapter double, fallback and cancellation."
    )
    b.close()
