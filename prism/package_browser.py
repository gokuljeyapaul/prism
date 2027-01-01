"""Build the pure Python module bundle served by GitHub Pages."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = (
    "__init__",
    "arena",
    "audit",
    "benchmark",
    "browser",
    "cameras",
    "core",
    "eval_gpu",
    "eval_memory",
    "eval_press",
    "evidence",
    "gpu",
    "hackorbit",
    "inspector",
    "judges",
    "memory",
    "model",
    "press",
)


def bundle():
    files = {
        name + ".py": (ROOT / (name + ".py")).read_text(encoding="utf8")
        for name in MODULES
    }
    return json.dumps(files, ensure_ascii=True, indent=2) + "\n"


if __name__ == "__main__":
    (ROOT.parent / "docs" / "engine.json").write_text(bundle(), encoding="utf8")
