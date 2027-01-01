"use strict";
window.Research = (() => {
  const get = (id) => document.getElementById(id);
  const config = {
    press: [["cutoff_seconds", "Cutoff · seconds", 120, 95, 240]],
    memory: [
      ["depth", "Derivative depth", 3, 1, 5],
      ["private", "Audience", ["Public", "Private staff"]],
    ],
    evidence: [
      ["east", "East P2 · litres", 6000, 1, 100000],
      ["corrected", "Corrected West P2 · litres", 13000, 1, 100000],
    ],
    cameras: [["offset", "Clock B ahead · seconds", 7, 5, 7]],
    gpu: ["A", "B", "C"].map((name, i) => [
      name,
      name + " shortfalls",
      [1, 2, 0][i],
      0,
      100,
    ]),
  };
  function configure(world) {
    get("params").replaceChildren();
    for (const [key, label, value, min, max] of config[world] || []) {
      const wrap = document.createElement("label");
      wrap.textContent = label;
      const field = document.createElement(
        Array.isArray(value) ? "select" : "input",
      );
      if (Array.isArray(value))
        value.forEach((text, i) => field.add(new Option(text, i)));
      else
        Object.assign(field, {
          type: "number",
          min,
          max,
          required: true,
          value,
        });
      field.name = key;
      wrap.append(field);
      get("params").append(wrap);
    }
  }
  function build(world) {
    const parameters = Object.fromEntries(
      Array.from(new FormData(get("builder")), ([name, val]) => [
        name,
        Number(val),
      ]),
    );
    if (world === "gpu") {
      parameters.weights = ["A", "B", "C"].map((k) => parameters[k]);
      for (const k of ["A", "B", "C"]) delete parameters[k];
    }
    if (world === "memory") parameters.private = Boolean(parameters.private);
    return {
      world,
      seed: Number(get("seed").value),
      difficulty: get("level").value,
      variant: "generated",
      parameters,
    };
  }
  const records = [];
  function refresh() {
    get("download").disabled = !records.length;
    get("sessionSummary").textContent =
      "Session results · " +
      (records.length
        ? records.length + " judged stages"
        : "Reveal a verdict to log it");
  }
  function log(spec, stage, source, snapshot) {
    const { results, gold } = snapshot;
    records.push({ spec, stage: stage + 1, source, results, gold });
    const row = get("history").insertRow(0);
    const desc =
      spec.variant === "generated"
        ? [
            spec.skin || spec.world,
            spec.seed,
            spec.difficulty,
            ...Object.entries(spec.parameters || {}).map(
              ([k, v]) => k + "=" + JSON.stringify(v),
            ),
          ].join(" · ")
        : spec.world + " · " + spec.variant;
    for (const v of [
      desc,
      stage + 1,
      source,
      ...["direct", "prompted", "prism", "reference"].map((m) =>
        !results[m] ? "—" : results[m].passed ? "Pass" : "Fail",
      ),
    ])
      row.insertCell().textContent = v;
    refresh();
  }
  get("clearRuns").onclick = () => {
    records.length = 0;
    get("history").replaceChildren();
    refresh();
  };
  get("download").onclick = () => {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(records, null, 2)], {
        type: "application/json",
      }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "prism-session.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  };
  return { configure, build, log };
})();
