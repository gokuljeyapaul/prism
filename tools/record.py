"""Render a release directly from this checkout, without contacting any service."""

import argparse
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from tour import tour

DOCS = Path(__file__).resolve().parents[1] / "docs"


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("dist"))
    parser.add_argument("--only", choices=["tour", "cases"])
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    issues = []
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Quiet, directory=str(DOCS))
        ) as server,
        TemporaryDirectory() as tmp,
        sync_playwright() as pw,
    ):
        url = f"http://127.0.0.1:{server.server_port}/"
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=os.getenv("PRISM_CHROMIUM"))
        try:
            if args.only != "cases":
                tour(browser, url, out, Path(tmp), issues)
            if args.only != "tour":
                from cases import record_cases

                record_cases(browser, url, out, Path(tmp), issues)
            if issues:
                raise RuntimeError(issues)
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
