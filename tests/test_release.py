"""Release inputs must stay aligned with the guide and with the measured trials."""

import json
from pathlib import Path

from tools.tour import subtitles


def test_tour_captions(tmp_path):
    timings = json.loads(Path("docs/timing.json").read_text())
    blocks = Path("tools/narration.txt").read_text().strip().split("\n\n")
    assert all(len(c.splitlines()) == 3 for c in blocks)
    assert len(timings) == len(blocks) * 3
    assert all(0 <= a < b for a, b in timings)
    assert all(b <= c for (_, b), (c, _) in zip(timings, timings[1:]))
    target = tmp_path / "guide.srt"
    subtitles(target, timings)
    captions = target.read_text().strip().split("\n\n")
    assert " ".join(s.splitlines()[2] for s in captions) == " ".join(
        " ".join(blocks).split()
    )
    assert Path("docs/voice.mp3").stat().st_size > 0
