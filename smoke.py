"""Smoke-test a running local Gradio server, without calling any model."""

import os
from urllib.request import urlopen

from gradio_client import Client

from prism.arena import Spec, registry
from prism.benchmark import MODES, REPORTS


def main():
    url = "http://127.0.0.1:" + os.getenv("PRISM_PORT", "7860")
    with urlopen(url, timeout=10) as response:
        assert response.status == 200
    client = Client(url, verbose=False)

    def call(api, *args):
        return client.predict(*args, api_name="/" + api)

    for name in registry.plugins:
        call("lambda", name)
        w = registry.start(Spec(name))
        call("reset", name, "base", 7, "medium")
        for stage in range(w.length):
            if stage:
                call("advance")
            call("execute", "Replay · Qwen 0.5B")
            assert set(call("verdict")) == set(MODES) | {"reference"}
            if (REPORTS / "full.json").exists():
                call("execute", "Replay · Qwen 1.5B")
            scores = call("verdict")
            assert set(scores) == set(MODES) | {"reference"}
            print(name, stage + 1, {k: r["passed"] for k, r in scores.items()})
    call("lambda", "memory")
    call("reset", "memory", "visitor-pdf", 7, "medium")
    call("advance")
    call("execute", "Replay · Qwen 1.5B")
    assert call("verdict")["reference"]["passed"]
    call("reset", "memory", "exhibit", 7, "medium")
    call("execute", "Deterministic reference")
    assert call("verdict")["reference"]["passed"]
    result = call("experiment", "gpu", 7, "medium", 2, False)
    assert result["data"][0][2] == "4/4"
    print("Local app smoke test passed.")


if __name__ == "__main__":
    main()
