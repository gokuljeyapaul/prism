"use strict";
const { model } = window.PRISM;
const episodes = [
  ...window.PRISM.episodes,
  ...(window.SUPPLEMENT?.episodes || []),
];
const el = (id) => document.getElementById(id);
const names = {
  direct: "Direct LLM",
  prompted: "Prompted",
  prism: "PRISM + LLM",
  reference: "Engine alone",
};
const worlds = [...new Set(episodes.map((e) => e.world))];
const label = (w) =>
  ({
    press: "Press",
    memory: "Memory",
    evidence: "Water",
    cameras: "Cameras",
    gpu: "GPU",
  })[w] || w;
const readable = (s) => s.replaceAll("_", " ");
const value = (v) =>
  v === null
    ? "unknown"
    : typeof v === "object"
      ? JSON.stringify(v)
      : String(v);
function node(tag, text, cls) {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = text;
  if (cls) item.className = cls;
  return item;
}
let current, stage, custom, snapshot, operation;
const provider = el("provider");
const providers = window.PRISMProviders;
for (const [id, adapter] of providers)
  provider.add(new Option("Live · " + adapter.label, id));
function specOf(episode) {
  const { world, variant, seed, difficulty, skin, split } = episode;
  return episode.spec || { world, variant, seed, difficulty, skin, split };
}
function busy(controller) {
  operation = controller;
  el("cancel").hidden = !controller;
  el("generate").disabled = !!controller;
  el("compare").disabled = !!controller;
}
function stopOperation() {
  operation?.abort();
  busy(null);
  el("status").textContent = "";
  el("generation").textContent = "";
}
el("cancel").onclick = () => {
  stopOperation();
  el("status").textContent = "Cancelled.";
};
el("builder").onsubmit = async (event) => {
  event.preventDefault();
  const spec = Research.build(current.world);
  show(stage);
  const controller = new AbortController();
  busy(controller);
  el("generation").textContent =
    "Generating in Pyodide… First use downloads the Python runtime.";
  try {
    const episode = await PRISMRuntime.generate(spec, controller.signal);
    if (controller.signal.aborted) return;
    custom = episode;
    const select = el("scenario");
    select.querySelector('[value="custom"]')?.remove();
    select.add(
      new Option("Custom · " + spec.difficulty + " · " + spec.seed, "custom"),
    );
    select.value = "custom";
    changeCase();
    el("generation").textContent =
      "Custom case loaded. Run the current stage below.";
  } catch (e) {
    if (controller.signal.aborted) return;
    busy(null);
    el("generation").textContent = "Case unchanged. " + e.message;
  }
};
function describeProvider() {
  const id = provider.value;
  const live = providers.has(id);
  el("compare").textContent = live
    ? "Run live"
    : id === "engine"
      ? "Run engine"
      : "Play responses";
  el("providerHelp").hidden = id === "replay";
  el("providerHelp").textContent = live
    ? (providers.get(id).help ||
        "Runs a three-way comparison with the selected provider.") +
      " If unavailable, " +
      (current === custom
        ? "the engine runs alone."
        : "the matching recording plays instead.")
    : "Pyodide · Computes a new decision locally without calling an LLM. The first run downloads Python.";
  el("source").textContent = live
    ? "Live selected"
    : id === "engine"
      ? "Engine selected"
      : "Recorded inference";
  el("model").textContent = live
    ? providers.get(id).label
    : id === "engine"
      ? "Python in browser"
      : model +
        " · " +
        (current.split === "supplement"
          ? "HackOrbit supplement"
          : "Published trial");
}
function recorded() {
  return { ...current.stages[stage], source: "Replay · " + model };
}
async function compareStage() {
  const id = provider.value;
  if (id === "replay") {
    play(recorded());
    return;
  }
  const controller = new AbortController();
  const { signal } = controller;
  busy(controller);
  const spec = specOf(current);
  const progress = (text) => {
    if (!signal.aborted) el("status").textContent = text;
  };
  const adapter = providers.get(id);
  try {
    let result;
    try {
      const data = await PRISMRuntime.evaluate(
        spec,
        stage,
        adapter,
        progress,
        signal,
      );
      result = {
        ...data,
        source: adapter ? "Live · " + id : "Engine alone · Pyodide",
      };
      progress("");
    } catch (e) {
      if (signal.aborted) return;
      if (!adapter) throw e;
      if (current !== custom) {
        result = recorded();
        progress(
          "Live unavailable. " +
            e.message +
            " Showing the matching saved replay.",
        );
      } else {
        const data = await PRISMRuntime.evaluate(
          spec,
          stage,
          null,
          progress,
          signal,
        );
        result = { ...data, source: "Engine alone · Pyodide" };
        progress(
          "Live unavailable. " +
            e.message +
            " No custom replay exists. Showing the engine alone.",
        );
      }
    }
    if (!signal.aborted) play(result);
  } catch (e) {
    progress(e.message);
  } finally {
    if (!signal.aborted) busy(null);
  }
}

el("model").textContent = model;
function chooseWorld(world) {
  Research.configure(world);
  custom = null;
  for (const b of el("worlds").children)
    b.setAttribute("aria-pressed", b.dataset.key === world);
  el("scenario").replaceChildren();
  episodes.forEach((episode, index) => {
    if (episode.world !== world) return;
    const desc =
      episode.label ||
      (episode.split === "original"
        ? world === "memory"
          ? "Original benchmark · after withdrawal"
          : "Original"
        : (episode.skin || "Generated") +
          " · " +
          episode.difficulty +
          " · " +
          episode.seed);
    el("scenario").add(new Option(desc, index));
  });
  const preferred = episodes.findIndex(
    (e) => e.world === world && e.variant === "visitor-pdf",
  );
  if (preferred >= 0) el("scenario").value = String(preferred);
  changeCase();
}
function chooseVariant(key, step = 0) {
  const index = episodes.findIndex(
    (e) => e.world === current.world && e.variant === key,
  );
  if (index < 0) return;
  el("scenario").value = String(index);
  changeCase(step);
}
function changeCase(step = 0) {
  current =
    el("scenario").value === "custom"
      ? custom
      : episodes[Number(el("scenario").value)];
  provider.options[0].disabled = current === custom;
  if (current === custom && provider.value === "replay")
    provider.value = "engine";
  el("category").textContent =
    "HackOrbit  /  " +
    String(worlds.indexOf(current.world) + 1).padStart(2, "0") +
    "  ·  " +
    current.audience +
    " / " +
    current.purpose;
  el("title").textContent = current.case;
  el("task").textContent = current.task;
  show(Math.min(step, current.stages.length - 1));
}
function show(i) {
  stopOperation();
  snapshot = null;
  stage = i;
  const steps = current.stages;
  el("answers").hidden = true;
  el("empty").hidden = false;
  el("verdict").hidden = true;
  for (const id of ["pair", "prompted", "diff", "math", "trace", "verdict"])
    el(id).replaceChildren();
  el("judge").disabled = true;
  el("previous").disabled = i === 0;
  document.body.dataset.world = current.world;
  el("simulation").replaceChildren();
  PRISMLabs.mount(el("simulation"), current, i, chooseVariant);
  describeProvider();
  if (el("labTab").getAttribute("aria-pressed") === "true") showGuide("lab");
  el("compare").disabled = false;
  el("next").disabled = stage === steps.length - 1;
  el("stage").textContent = "Stage " + (i + 1) + " of " + steps.length;
  el("progress").replaceChildren(
    ...steps.map((_, j) => node("i", "", j <= i ? "on" : "")),
  );
  document
    .querySelectorAll("#answers details")
    .forEach((d) => (d.open = false));
  const list = el("events");
  list.replaceChildren();
  // Present the most recent delivery first, preserving order within each group.
  for (let j = i; j >= 0; j--) {
    for (const event of steps[j].events) {
      const card = node("div", undefined, j === i ? "event new" : "event");
      const times = [
        event.issued_at && "Issued " + event.issued_at,
        event.received_at && "Received " + event.received_at,
      ];
      card.append(
        node("b", event.id + " · " + event.kind),
        node(
          "small",
          ["Stage " + (j + 1), ...times].filter(Boolean).join(" / "),
        ),
      );
      for (const [key, val] of Object.entries(event.data))
        card.append(node("p", readable(key) + " · " + value(val)));
      if (event.parents.length)
        card.append(node("small", "From " + event.parents.join(", ")));
      if (event.replaces.length)
        card.append(node("small", "Replaces " + event.replaces.join(", ")));
      list.append(card);
    }
  }
  list.scrollTop = 0;
  el("count").textContent =
    steps[i].events.length + " new / " + list.children.length + " total";
}
function answerCard(title, answer) {
  const card = node("article");
  card.append(
    node("h3", title),
    node("strong", answer.action || "No valid response"),
  );
  const fields = node("dl");
  for (const [k, v] of Object.entries(answer)) {
    if (k === "action" || k === "reason") continue;
    fields.append(node("dt", readable(k)), node("dd", value(v)));
  }
  card.append(fields, node("p", answer.reason || ""));
  return card;
}
function play(result) {
  snapshot = result;
  const [kind, ...details] = result.source.split(" · ");
  el("source").textContent = kind;
  el("model").textContent = details.join(" · ");
  const fallback = providers.has(provider.value) && kind !== "Live";
  el("decisionSource").textContent =
    (fallback ? "Live unavailable. Showing " : "") + snapshot.source;
  const measured = !!snapshot.results.direct;
  el("prompted").parentElement.hidden = !measured;

  const card = (m) => answerCard(names[m], snapshot.results[m].answer);
  el("pair").replaceChildren(
    ...(measured ? [card("direct"), card("prism")] : [card("reference")]),
  );
  if (measured) el("prompted").replaceChildren(card("prompted"));
  const changes = Object.keys(snapshot.drift);
  el("diff").textContent = changes.length
    ? "Model differs from engine on " +
      changes.map(readable).join(", ") +
      ". Review both decisions."
    : "";
  el("math").replaceChildren(
    ...snapshot.calculations.map((line) => node("p", line)),
  );
  el("trace").textContent = JSON.stringify(
    { recommendation: snapshot.recommendation, ...snapshot.trace },
    null,
    2,
  );
  el("empty").hidden = true;
  el("answers").hidden = false;
  el("compare").disabled = false;
  el("compare").textContent = "Reveal verdict";
  el("judge").disabled = false;
  el("judge").focus({ preventScroll: true });
  el("decisions").scrollIntoView({ block: "start" });
}
function judge() {
  if (el("answers").hidden || el("judge").disabled) return;
  Research.log(specOf(current), stage, snapshot.source, snapshot);
  const box = el("verdict");
  box.replaceChildren(
    answerCard("Independent judge · one valid answer", snapshot.gold),
  );
  for (const [key, name] of Object.entries(names)) {
    const result = snapshot.results[key];
    if (!result) continue;
    const line = node("p");
    line.append(
      node(
        "b",
        name + " · " + (result.passed ? "Pass" : "Fail"),
        result.passed ? "good" : "bad",
      ),
    );
    if (result.errors.length)
      line.append(node("p", result.errors.map(readable).join(" · ")));
    box.append(line);
  }
  box.hidden = false;
  el("judge").disabled = true;
  el("compare").textContent = "View verdict";
  const last = el("next").disabled;
  const forward = node(
    "button",
    last ? "Restart case ↻" : "Next evidence →",
    "primary",
  );
  forward.id = "continueStage";
  forward.onclick = () => el(last ? "reset" : "next").click();
  box.append(
    node(
      "p",
      last
        ? "Final stage. Restart or choose another scenario."
        : el("stage").textContent,
    ),
    forward,
  );
  forward.focus({ preventScroll: true });
  el("decisionSource").scrollIntoView({ block: "start" });
}
function score() {
  const subset = episodes.filter((e) =>
    el("split").value
      ? e.split === el("split").value
      : e.split !== "supplement",
  );
  el("scoreNote").textContent =
    el("split").value === "supplement"
      ? "This separate experiment tests changes in authorization, consent and clock precision. It does not change the published trial."
      : "The published trial uses the original 65 scenarios. Choose HackOrbit supplement for the additional cases.";
  const frames = subset.flatMap((e) => e.stages);
  el("totals").textContent =
    subset.length + " scenarios · " + frames.length + " stages";
  el("summary").replaceChildren();
  for (const key of [...worlds, null]) {
    const rows = subset
      .filter((e) => !key || e.world === key)
      .flatMap((e) => e.stages);
    if (!rows.length) continue;
    const row = node("tr");
    row.append(node("td", key ? label(key) : "All stages"));
    for (const m of Object.keys(names)) {
      const n = rows.filter((f) => f.results[m].passed).length;
      row.append(node("td", n + " / " + rows.length));
    }
    el("summary").append(row);
  }
  const counts = [0, 0, 0, 0];
  for (const { results: r } of frames)
    counts[2 * Number(r.direct.passed) + Number(r.prism.passed)]++;
  el("paired").textContent =
    "Direct vs PRISM · Both passed " +
    counts[3] +
    " · Direct only " +
    counts[2] +
    " · PRISM only " +
    counts[1] +
    " · Neither " +
    counts[0];
}
for (const key of worlds) {
  const button = node("button", label(key));
  button.prepend(
    node("span", String(worlds.indexOf(key) + 1).padStart(2, "0")),
  );
  button.dataset.key = key;
  button.onclick = () => chooseWorld(key);
  el("worlds").append(button);
}
const tabs = ["story", "lab", "research", "scores"];
for (const tab of tabs) {
  el(tab + "Tab").onclick = () => {
    for (const key of tabs)
      el(key + "Tab").setAttribute("aria-pressed", tab === key);
    el("research").hidden = tab !== "research";
    el("lab").hidden = tab === "scores" || tab === "story";
    el("story").hidden = tab !== "story";
    showGuide(tab);
    if (tab === "story" && operation) stopOperation();
    el("scores").hidden = tab !== "scores";
    if (tab === "scores") {
      if (operation) stopOperation();
      score();
    }
  };
}
provider.onchange = () => show(stage);
el("split").onchange = score;
el("scenario").onchange = () => changeCase();
function revisit(index) {
  show(index);
  el("title").tabIndex = -1;
  el("title").focus({ preventScroll: true });
  el("title").scrollIntoView({ block: "start" });
}
el("previous").onclick = () => revisit(stage - 1);
el("reset").onclick = () => revisit(0);
el("next").onclick = () => revisit(stage + 1);
el("compare").onclick = () => {
  if (!snapshot) return compareStage();
  if (el("verdict").hidden) return judge();
  el("continueStage").focus({ preventScroll: true });
  el("decisionSource").scrollIntoView({ block: "start" });
};
el("judge").onclick = judge;
chooseWorld(worlds[0]);
