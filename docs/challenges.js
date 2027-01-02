"use strict";
(() => {
  const { cases, summary } = window.PRISM_V3;
  const ids = "ABC";
  const id = (p) => ids.indexOf(p[0]) + 1;
  const pick = el("v3case");
  const challenge = el("challenges-v3");
  let letterSet = 0,
    rowSet = 0,
    previous;
  const total = summary.episodes;
  function metric(value, denominator, caption) {
    const box = node("div");
    box.append(
      node("strong", value + " / " + denominator),
      node("span", caption),
    );
    el("v3stats").append(box);
  }
  metric(summary.stable, total, "Cases with the same pick every time");
  metric(summary.label_switches, total * 3, "Groups that changed with letters");
  metric(
    summary.order_switches,
    total * 3,
    "Groups that changed with row order",
  );
  cases.forEach((item, i) =>
    pick.add(new Option(i + 1 + " · " + item.title, i)),
  );
  const unique = (items, key) => [...new Set(items.map((item) => item[key]))];
  function display() {
    const item = cases[pick.selectedIndex];
    const labels = unique(item.ballots, "labels")[letterSet];
    const order = unique(item.ballots, "order")[rowSet];
    const vote = item.ballots.find(
      (b) => b.labels === labels && b.order === order,
    );
    const cards = [...order].map((start) => {
      const n = ids.indexOf(start),
        plan = Object.keys(item.votes).find((p) => p[0] === start);
      const card = node("div", undefined, "v3card");
      card.append(
        node("b", labels[n]),
        node("strong", "Plan " + (n + 1)),
        node("span", "P → " + plan[1] + "   Q → " + plan[2]),
      );
      if (plan === vote.plan) {
        card.classList.add("picked");
        card.append(node("small", "✓ Picked"));
      }
      return card;
    });
    el("v3list").replaceChildren(...cards);
    el("v3change").textContent = previous
      ? previous === vote.plan
        ? "Same choice · Plan " + id(vote.plan)
        : "Changed from Plan " + id(previous) + " to Plan " + id(vote.plan)
      : "Each plan number is its starting choice. P and Q are possible events. X, Y and Z are responses.";
    previous = vote.plan;
    el("v3pick").textContent =
      "Picked " + vote.answer + " · Plan " + id(vote.plan);
    el("v3outcome").textContent =
      (item.success[vote.plan] ? "Pass" : "Fail") +
      " · Scores under P and Q were " +
      item.scores[vote.plan].join(" and ") +
      ".";
    const tally = el("v3votes");
    tally.replaceChildren(node("strong", "Across nine layouts"));
    for (const [plan, n] of Object.entries(item.votes)) {
      const line = node("div");
      const bar = node("progress");
      bar.max = 9;
      bar.value = n;
      bar.setAttribute("aria-label", "Plan " + id(plan) + " votes");
      line.append(node("span", "Plan " + id(plan)), bar, node("b", String(n)));
      tally.append(line);
    }
    const describe = (p) =>
      p
        ? "Plan " + id(p) + " (" + (item.success[p] ? "pass" : "fail") + ")"
        : "Tie (no pick)";
    el("v3check").textContent =
      "Most votes · " +
      describe(item.plurality) +
      ". Symbolic check · " +
      describe(item.checker) +
      ".";
    el("v3facts").textContent = item.evidence;
    const [a, p, q] = item.optimal;
    el("v3best").textContent =
      "Best possible policy · Start " +
      id(a) +
      ", use " +
      p +
      " after P and " +
      q +
      " after Q. " +
      (item.success[item.optimal]
        ? "The model proposed it."
        : "The model did not propose it, so the checker could not select it.");
  }
  function showChoice() {
    display();
    const controls = challenge.querySelector(".v3controls");
    if (
      controls.getBoundingClientRect().top < 0 ||
      el("v3outcome").getBoundingClientRect().bottom > window.innerHeight
    ) {
      controls.scrollIntoView({ block: "start" });
    }
  }
  function reset() {
    previous = null;
    letterSet = rowSet = 0;
    showChoice();
  }
  pick.onchange = el("v3reset").onclick = reset;
  el("v3labels").onclick = () => {
    letterSet = (letterSet + 1) % 3;
    showChoice();
  };
  el("v3order").onclick = () => {
    rowSet = (rowSet + 1) % 3;
    showChoice();
  };
  const s = summary.passes;
  el("v3summary").textContent =
    "Each case has nine layouts. Each group compares three layouts while changing only letters or only order. Across " +
    total +
    " cases, the original model choice passed " +
    s.original +
    ", the vote passed " +
    s.plurality +
    " and the checker passed " +
    s.checker +
    ". Ties count as failures. These repeated votes are not independent trials.";
  display();
  function openShared() {
    if (location.hash !== "#challenges-v3") return;
    el("scoresTab").click();
    challenge.open = true;
    challenge.scrollIntoView();
  }
  window.addEventListener("hashchange", openShared);
  openShared();
})();
