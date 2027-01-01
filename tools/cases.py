"""Capture each replay stage with Playwright and hold it for reading in an indexed MP4."""

import json
import subprocess

SECONDS = 5
STYLE = """
header,footer,#guide,#lab>*:not(#simulation),#story,#scores {display:none!important}
body{margin:0;padding:22px 44px;background:#f1f4f7;}
main.wrap{width:100%;margin:0}
#simulation{zoom:.82;box-shadow:none}
#reel{height:88px;display:flex;align-items:center;justify-content:space-between}
#reel div:last-child{text-align:right}
#reel strong{font-size:26px;letter-spacing:-.04em}
#reel small,#outcomes small{display:block;color:#526775;font-size:15px;font-weight:650}
#outcomes{margin-top:18px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
#outcomes div{padding:13px 17px;background:white;border-radius:10px;border-top:4px solid #c36434}
#outcomes div.ok{border-color:#127363}
#outcomes b{display:block;font-size:19px;margin-top:5px}
#outcomes span{display:block;font-size:14px;color:#455571}
#reel small{font-family:monospace;text-transform:uppercase;letter-spacing:.05em;color:#117260}
#stripe{height:5px;background:#168572;position:fixed;bottom:0;left:0}
"""
SETUP = """()=>{
 const top=node('div');top.id='reel'; document.body.prepend(top);
 const bars=node('div');bars.id='outcomes';document.body.append(bars);
 const stripe=node('div');stripe.id='stripe';document.body.append(stripe);
 return episodes.map((e,i)=>({index:i,world:e.world,variant:e.variant,seed:e.seed,
   split:e.split,skin:e.skin,difficulty:e.difficulty,length:e.stages.length,title:e.case}))
}"""
# Trigger the same handlers as a visitor. Only the filming layout and the
# concise summary beneath the visualization are specific to the capture.
FRAME = """async([index,n])=>{
 const e=episodes[index];
 if(!n){
   document.querySelector('#worlds [data-key="'+e.world+'"]').click();
   el("scenario").value=String(index);
   el("scenario").dispatchEvent(new Event("change"));
 }else el("next").click();
 if(current!==e||stage!==n||!el('verdict').hidden)throw Error('stale stage');
 el('compare').click();
 if(el('answers').hidden||!el('verdict').hidden)throw Error('invalid comparison');
 el('judge').click();
 if(el('verdict').hidden||el('source').textContent!=='Replay')throw Error('missing replay');
 function block(minor,major){
   const box=node('div');box.append(node('small',minor),node('strong',major));return box;
 }
 const title=el('scenario').selectedOptions[0].text;
 el('reel').replaceChildren(
   block('PRISM   /   '+label(e.world)+'   /   Case '+(index+1)+' of '+episodes.length,e.case),
   block('Qwen 1.5B replay   /   Stage '+(stage+1)+' of '+e.stages.length,title));
 const report={};
 el('outcomes').replaceChildren(...Object.entries(names).map(([id,name])=>{
   const result=snapshot.results[id];report[id]=result.passed;
   const box=node('div',undefined,result.passed?'ok':'');
   box.append(node('small',name),node('b',(result.passed?'Pass':'Fail')+' · '+readable(result.answer.action||'invalid')),
      node('span',result.errors.length?readable(result.errors[0]):'All decision checks passed'));
   return box;
 }));
 el('stripe').style.width=100*(index+(n+1)/e.stages.length)/episodes.length+'%';
 window.scrollTo(0,0);
 await Promise.all(Array.from(document.images).filter(i=>i.src).map(i=>i.decode()));
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 if(el('outcomes').getBoundingClientRect().bottom>innerHeight||document.documentElement.scrollWidth>innerWidth)
   throw Error('Frame overflow '+index+' stage '+n);
 return {title,report};
}"""


def record_cases(browser, url, out, tmp, issues):
    page = browser.new_page(
        viewport={"width": 1280, "height": 720}, reduced_motion="reduce"
    )
    page.on("pageerror", lambda exc: issues.append(str(exc)))
    page.goto(url)
    page.click("#labTab")
    page.add_style_tag(content=STYLE)
    episodes = page.evaluate(SETUP)
    if not episodes:
        raise RuntimeError("Empty trial")
    records = []
    chapters = [";FFMETADATA1"]
    for episode in episodes:
        episode["start"] = len(records) * SECONDS
        for stage in range(episode["length"]):
            captured = page.evaluate(FRAME, [episode["index"], stage])
            page.screenshot(
                path=tmp / f"frame{len(records):04}.png", animations="disabled"
            )
            records.append(
                dict(
                    case=episode["index"] + 1,
                    stage=stage + 1,
                    start=len(records) * SECONDS,
                    **captured,
                )
            )
        chapters.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1",
                f"START={episode['start']}",
                f"END={len(records) * SECONDS}",
                f"title={episode['index'] + 1} - {episode['world']} - {captured['title']}",
            ]
        )
        print(
            episode["index"] + 1, episode["world"], len(records), "stages", flush=True
        )
    page.close()
    if issues:
        raise RuntimeError(issues)
    metadata = tmp / "chapters.txt"
    metadata.write_text("\n".join(chapters) + "\n")
    target = out / "PRISM-all-cases.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            f"1/{SECONDS}",
            "-i",
            tmp / "frame%04d.png",
            "-i",
            metadata,
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            "-vf",
            "fps=5",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-g",
            "25",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            target,
        ],
        check=True,
    )
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_chapters",
                "-show_entries",
                "format=duration",
                target,
            ]
        )
    )
    if (
        len(probe["chapters"]) != len(episodes)
        or abs(float(probe["format"]["duration"]) - len(records) * SECONDS) > 0.21
    ):
        raise RuntimeError("Incomplete encoded video")
    (out / "coverage.json").write_text(
        json.dumps(
            dict(cases=episodes, stages=records, seconds_per_stage=SECONDS),
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
