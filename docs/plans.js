"use strict";
(() => {
  const { cases, totals } = window.PRISM_PLANS;
  const dropdown = el("planCase"),
    mode = el("planMode"),
    size = el("planSize");
  const controls = ["startPlan", "moveP", "moveQ"].map(el);
  cases.forEach(({ title }, index) =>
    dropdown.add(new Option(index + 1 + " · " + title, index)),
  );
  controls.forEach((select, i) => {
    for (const value of i ? "XYZ" : "ABC") select.add(new Option(value, value));
    select.onchange = trial;
  });
  function scores(payoff, [a, p, q]) {
    return [payoff[a].P[p], payoff[a].Q[q]];
  }
  function verdict(payoff, plan) {
    const [p, q] = scores(payoff, plan);
    const max = (row) => Math.max(...Object.values(row));
    const best = Object.values(payoff).map((row) =>
      Math.min(max(row.P), max(row.Q)),
    );
    const row = payoff[plan[0]];
    return p === max(row.P) &&
      q === max(row.Q) &&
      Math.min(p, q) === Math.max(...best)
      ? "Pass"
      : "Fail";
  }
  function trial() {
    const { payoff, shock } = cases[dropdown.selectedIndex];
    const plan = controls.map((s) => s.value).join("");
    const [p, q] = scores(payoff, plan);
    el("planTry").textContent =
      plan +
      " · " +
      verdict(payoff, plan) +
      " · P scores " +
      p +
      " · Q scores " +
      q +
      ". The simulation drew " +
      shock +
      ", so you played " +
      plan[shock === "P" ? 1 : 2] +
      ".";
  }
  function row(id, values) {
    const tr = node("tr");
    for (const v of values) tr.append(node("td", v));
    el(id).append(tr);
  }
  function render() {
    const episode = cases[dropdown.selectedIndex],
      { arms, selector } = episode[size.value],
      arm = arms[mode.value + "_wide"];
    el("planFacts").textContent = episode.text;
    el("planTool").textContent =
      (mode.value === "adaptive"
        ? "Model chose " +
          (selector === "L" ? "ledger L" : "forecast " + selector) +
          ". "
        : "") +
      arm.tokens +
      " planning input tokens.";
    el("planAid").textContent =
      arm.aid ||
      (mode.value === "direct"
        ? "No additional evidence."
        : "96 space tokens, no evidence added.");
    el("proposals").replaceChildren();
    for (const plan of arm.plans) {
      const [p, q] = scores(episode.payoff, plan);
      row("proposals", [plan, p, q, Math.min(p, q)]);
    }
    const label = (plan) => plan + " (" + verdict(episode.payoff, plan) + ")";
    el("planPicked").textContent =
      "Model chose " +
      label(arm.pick) +
      ". Checker chose " +
      label(arm.chosen) +
      ".";
    controls.forEach((field, i) => (field.value = arm.pick[i]));
    trial();
    el("planTotals").replaceChildren();
    const total = totals[size.value];
    const format = (v) =>
      v === undefined ? "Not run" : v.success + " / " + cases.length;
    for (const opt of mode.options) {
      const prefix = opt.value + "_";
      row("planTotals", [
        opt.text,
        total[prefix + "short"] ? format(total[prefix + "short"]) : "Not run",
        format(total[prefix + "wide"]),
        format(total[prefix + "wide_verified"]),
      ]);
    }
    const ref = totals.controls;
    el("planReference").textContent =
      "Full symbolic search solved " +
      format(ref.symbolic) +
      ". Checking three random proposals yields " +
      ref.random_verified.success.toFixed(2) +
      " successes in expectation. The older challenge below scores a different task.";
  }
  dropdown.onchange = mode.onchange = size.onchange = render;
  render();
})();
