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
let current, stage;
el("model").textContent = model;
function chooseWorld(world) {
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
  current = episodes[Number(el("scenario").value)];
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
  el("model").textContent =
    model +
    "  ·  " +
    (current.split === "supplement"
      ? "HackOrbit supplement"
      : "Published trial");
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
function play() {
  const snapshot = current.stages[stage];
  const card = (m) => answerCard(names[m], snapshot.results[m].answer);
  el("pair").replaceChildren(card("direct"), card("prism"));
  el("prompted").replaceChildren(card("prompted"));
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
  el("compare").disabled = true;
  el("judge").disabled = false;
  el("decisions").scrollIntoView({ block: "nearest" });
}
function judge() {
  if (el("answers").hidden) return;
  const snapshot = current.stages[stage];
  const box = el("verdict");
  box.replaceChildren(
    answerCard("Independent judge · one valid answer", snapshot.gold),
  );
  for (const [key, name] of Object.entries(names)) {
    const result = snapshot.results[key];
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
  box.scrollIntoView({ block: "nearest" });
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
for (const tab of ["lab", "scores"]) {
  el(tab + "Tab").onclick = () => {
    for (const key of ["lab", "scores"]) {
      el(key).hidden = tab !== key;
      el(key + "Tab").setAttribute("aria-pressed", tab === key);
    }
    if (tab === "scores") score();
  };
}
el("split").onchange = score;
el("scenario").onchange = () => changeCase();
el("previous").onclick = () => show(stage - 1);
el("reset").onclick = () => show(0);
el("next").onclick = () => show(stage + 1);
el("compare").onclick = play;
el("judge").onclick = judge;
chooseWorld(worlds[0]);
