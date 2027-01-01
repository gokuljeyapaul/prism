"""Inference boundary. Only visible events and optional engine calculations cross it."""

import json
import os
import time
from functools import lru_cache
from pathlib import Path
from threading import Lock
from urllib.request import Request, urlopen

SETTINGS = dict(seed=42, temperature=0, max_tokens=192)
lock = Lock()


PROMPT_VERSION = 2


def prompt(engine, mode, version=PROMPT_VERSION):
    """Version 1 is retained for exact matching of the original recorded trial."""
    if version not in (1, 2):
        raise ValueError("Unknown prompt version")
    case = engine.case
    data = dict(
        task=case.task,
        audience=case.audience,
        purpose=case.purpose,
        observations=[
            {k: v for k, v in e.items() if v not in ("", (), [])}
            for e in engine.visible_history()
        ],
    )
    fields = {
        **case.schema,
        "uncertain": "boolean",
        "reason": "one short sentence",
    }
    if version == 2:
        if case.guidance:
            data["task"] += " " + case.guidance
        # Keep this prefix identical across modes and leave the tool result last.
        data["required_json"] = fields
    if mode == "prompted":
        data["instruction"] = (
            "Check times, independent origins, permissions and competing possibilities before choosing."
        )
    if mode == "receipt_only":
        # Ablate event time in the tools only, preserving identical raw inputs.
        from dataclasses import replace

        events = [
            replace(e, issued_at=e.received_at or e.issued_at) for e in engine.history
        ]
        engine = engine.snapshot(engine.adapter, case, events)
    if mode in ("prism", "receipt_only"):
        if version == 1:
            data["tools"] = dict(**engine.assess(), recommendation=engine.decide())
        else:
            decision = engine.decide()
            # Competing actions remain in the trace. Sending all candidates as
            # answer-shaped blocks can mix actions and scores across proposals.
            data["tools"] = {
                "instruction": "Review the constraint engine's recommendation against the observations. Preserve signs, nulls and linked fields together unless the evidence contradicts them.",
                "recommendation": {k: decision[k] for k in fields if k in decision},
            }
    if version == 1:
        data["required_json"] = fields
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


def schema(case):
    props = {}
    for k, v in case.schema.items():
        if "|" in v:
            props[k] = {"enum": v.split("|")}
        elif v == "integer or null":
            props[k] = {"type": ["integer", "null"]}
        elif k in case.patterns:
            props[k] = {"type": "string", "pattern": case.patterns[k]}
        else:
            props[k] = {"type": v}
    props.update(uncertain={"type": "boolean"}, reason={"type": "string"})
    return dict(
        type="object",
        properties=props,
        required=list(props),
        additionalProperties=False,
    )


@lru_cache(maxsize=1)
def load(path):
    from llama_cpp import Llama

    return Llama(
        model_path=path, n_ctx=4096, n_threads=4, n_threads_batch=4, verbose=False
    )


class Provider:
    def __init__(self, version=PROMPT_VERSION):
        self.version = version
        self.path = os.getenv("PRISM_GGUF")
        self.name = Path(self.path).name if self.path else os.getenv("PRISM_MODEL")
        self.url = os.getenv("PRISM_URL")
        self.key = os.getenv("PRISM_API_KEY")
        self.ready = bool(self.path or (self.url and self.name and self.key))

    def run(self, engine, mode):
        if not self.ready:
            raise RuntimeError(
                "Configure PRISM_GGUF or PRISM_URL, PRISM_MODEL and PRISM_API_KEY"
            )
        start = time.perf_counter()
        messages = [
            dict(
                role="system",
                content="Solve the task. Return only the requested JSON object.",
            ),
            dict(role="user", content=prompt(engine, mode, self.version)),
        ]
        args = dict(messages=messages, **SETTINGS)
        if self.path:
            with lock:
                llm = load(self.path)
                # llama.cpp caches only the exact common token prefix and
                # discards the unmatched tail. Every request supplies a full chat.
                res = llm.create_chat_completion(
                    **args,
                    response_format={
                        "type": "json_object",
                        "schema": schema(engine.case),
                    },
                )
        else:
            body = dict(
                **args, model=self.name, response_format={"type": "json_object"}
            )
            req = Request(
                self.url,
                json.dumps(body).encode(),
                {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + self.key,
                },
            )
            with urlopen(req, timeout=90) as response:
                res = json.load(response)
        try:
            answer = json.loads(res["choices"][0]["message"]["content"])
            if not isinstance(answer, dict):
                answer = {}
        except (ValueError, TypeError):
            answer = {}
        if hasattr(engine.adapter, "sanitize"):
            answer = engine.adapter.sanitize(engine.case, engine.history, answer)
        return dict(
            answer=answer,
            model=self.name,
            prompt_version=self.version,
            finish_reason=res["choices"][0].get("finish_reason"),
            mode=mode,
            **SETTINGS,
            calls=1,
            seconds=round(time.perf_counter() - start, 3),
            usage=res.get("usage", {}),
        )
