"""Record an actual guided session. Match browser actions to the local voice track."""

import json
import math
from pathlib import Path
from subprocess import run
from time import monotonic

ROOT = Path(__file__).parent
SIZE = {"width": 1280, "height": 720}


def timestamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{ms // 1000:02d},{ms % 1000:03d}"


def subtitles(out, times):
    lines = [line for line in (ROOT / "narration.txt").read_text().splitlines() if line]
    cues = []
    for line, (start, end) in zip(lines, times, strict=True):
        parts = []
        remaining = line
        for n in range(math.ceil(len(line) / 74), 1, -1):
            # Keep caption lengths similar so a trailing word doesn't flash.
            boundary = min(
                (i for i, c in enumerate(remaining) if c == " "),
                key=lambda i: (
                    abs(i - len(remaining) / n)
                    - (6 if remaining[i - 1] in ".,?!" else 0)
                ),
            )
            parts.append(remaining[:boundary])
            remaining = remaining[boundary + 1 :]
        parts.append(remaining)
        total = sum(map(len, parts))
        for part in parts:
            stop = start + (end - start) * len(part) / total
            cues.append(
                f"{len(cues) + 1}\n{timestamp(start)} --> {timestamp(stop)}\n{part}\n\n"
            )
            total -= len(part)
            start = stop
    out.write_text("".join(cues))


def tour(browser, url, out, tmp, issues):
    times = json.loads((ROOT.parent / "docs" / "timing.json").read_text())
    subtitles(out / "PRISM-tour.srt", times)
    ctx = browser.new_context(
        viewport=SIZE, record_video_dir=tmp, record_video_size=SIZE
    )
    page = ctx.new_page()
    page.on("pageerror", lambda exc: issues.append(str(exc)))
    page.goto(url)
    page.add_style_tag(
        content="""
      #guide,#storyNav,.storyLinks,footer{display:none!important}
      #story{padding-top:34px}
      .canvas{max-height:494px}
      .canvas.c5{gap:7px;padding:18px}
      #journey{min-height:500px}
      #pointer{position:fixed;z-index:9999;pointer-events:none;left:0;top:0;
      width:22px;height:22px;border-radius:50%;background:#ff9354;
      box-shadow:0 0 0 6px #ffa55c59;border:3px solid white;transition:transform .6s ease}
      .canvas .storyRow,.canvas .storyCards,.timeNote,.posterScene aside,.miniSlots{transition:box-shadow .34s}
      .spot{box-shadow:0 0 0 3px #ffb676,0 0 28px #ffaf6430!important}
    """
    )
    page.evaluate("""()=>{const cursor=document.createElement('i');cursor.id='pointer';
      document.body.append(cursor);cursor.style.display='none'}""")
    page.wait_for_timeout(600)
    video = page.video
    if page.locator("#chapters button").count() * 3 != len(times):
        raise ValueError("Update narration when the story changes")
    start = monotonic()

    def until(t):
        delay = t - (monotonic() - start)
        if delay < -1.5:
            raise RuntimeError("Capture fell behind the narration")
        if delay > 0:
            page.wait_for_timeout(delay * 1000)

    def point(selector):
        page.locator(selector).first.evaluate("""el=>{
          document.querySelectorAll('.spot').forEach(n=>n.classList.remove('spot'));
          const r=el.getBoundingClientRect(),p=document.getElementById('pointer');
          p.style.display='block'; p.style.transform='translate('+(r.right-24)+'px,'+(r.bottom-22)+'px)';
          if(el.tagName!=='BUTTON')el.classList.add('spot')
        }""")

    # Cue the evidence and then reveal its consequence. Keep the inspector
    # visible while the narrator explains the result.
    for i, selector in enumerate(
        [
            ".timeNote",
            ".storyRow.green",
            ".storyCards",
            ".storyCards",
            ".storyCards",
            ".storyRow:last-child",
            ".miniSlots:nth-last-child(2)",
            ".storyRow.green",
            ".storyRow.amber",
            ".storyRow.green",
        ]
    ):
        base = 3 * i
        if i:
            until(times[base][0] - 0.12)
            page.click("#storyNext")
        if i in (2, 7, 8):
            reveal = times[base + 1][0]
        elif i == 9:
            reveal = times[base + 2][0]
        else:
            reveal = times[base + 2][0] - 0.1
        until(times[base][0] + 0.65)
        point(".canvas .posterScene aside" if not i else ".canvas h2")
        until(reveal - 1.1)
        point("#storyTry")
        until(reveal)
        page.click("#storyTry")
        until(reveal + 0.6)
        point(".canvas " + selector)
        until(times[base + 2][1] - 1)
        point("#storyNext")
        print("Chapter", i + 1, flush=True)
    until(times[-1][1] + 0.4)
    page.click("#storyNext")
    page.locator("#pointer").evaluate("el=>el.remove()")
    page.wait_for_timeout(2600)
    duration = monotonic() - start
    ctx.close()
    path = video.path()
    # The recorder starts on a blank tab. Trim the pre-roll by matching the
    # end of the captured timeline, keeping chapter timestamps relative to it.
    length = float(
        run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                path,
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    if length < duration - 1:
        raise RuntimeError("Truncated browser video")
    run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(max(0, length - duration)),
            "-i",
            path,
            "-i",
            (ROOT.parent / "docs" / "voice.mp3").resolve(),
            "-vf",
            "drawbox=x=0:y=628:w=iw:h=92:color=0x101829:t=fill,subtitles=PRISM-tour.srt:force_style='FontName=DejaVu Sans,FontSize=13,Outline=0,Shadow=0,MarginV=9'",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-crf",
            "17",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "144k",
            "-movflags",
            "+faststart",
            "PRISM-tour.mp4",
        ],
        cwd=out,
        check=True,
    )
