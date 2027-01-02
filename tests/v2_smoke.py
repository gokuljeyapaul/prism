"""Check the static PRISM Challenges v2 explorer against independent Python scoring."""

import json
import os
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prism.v2_judge import grade, sample
from prism.v2_report import FROZEN_DOMAINS, NONCE, OUT

url = os.getenv("PRISM_DEMO_URL", "http://127.0.0.1:7860/arena/")
data = json.loads((OUT / "results.json").read_text())
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url)
    page.click("#scoresTab")
    page.click("#plans summary")
    for width, theme in ((1280, "light"), (375, "dark"), (320, "contrast")):
        page.set_viewport_size({"width": width, "height": 750})
        page.select_option("#theme", theme)
        for i, t in enumerate(sample(NONCE, FROZEN_DOMAINS)):
            outputs = page.evaluate(
                """i=>{
              const id=x=>document.getElementById(x);
              function set(name,value){
                const el=id(name); el.value=value; el.dispatchEvent(new Event("change"));
              }
              set("planCase",i);
              const rows=[];
              for(const model of ["7B","1.5B"]){
                set("planSize",model);
                for(const option of id("planMode").options){
                  set("planMode",option.value);
                  if (document.documentElement.scrollWidth>innerWidth)throw Error("overflow "+model);
                  if(id("proposals").children.length!==3)throw Error("proposals");
                  rows.push([model,option.value,id("planPicked").textContent]);
                }
              }
              const wins=[];
              for(const a of "ABC")for(const p of "XYZ")for(const q of "XYZ"){
                id("startPlan").value=a;id("moveP").value=p;set("moveQ",q);
                if(id("planTry").textContent.includes("· Pass ·"))wins.push(a+p+q);
              }
              return {rows,wins}
            }""",
                i,
            )
            for model, method, text in outputs["rows"]:
                r = data["episodes"][i][model]
                for word, suffix in (("Model", ""), ("Checker", "_verified")):
                    result = r[method + "_wide" + suffix]
                    label = "Pass" if result["success"] else "Fail"
                    assert f"{word} chose {result['plan']} ({label})" in text
            assert len(outputs["wins"]) == 1
            assert grade(t, outputs["wins"][0])["success"]
    assert not errors, errors
    browser.close()
    print("648 policies and 192 model/aid views verified at three widths.")
