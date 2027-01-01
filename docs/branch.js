"use strict";
(() => {
  const { games, results } = window.PRISM_BRANCH;
  const count = results.n + (results.n === 1 ? " episode" : " episodes");
  el("branchCount").textContent = count;
  el("branchSample").textContent = "Each policy faced " + count + ".";
  el("branchProtocol").hidden = Boolean(results.track);
  const names = {
    uniform: "Uniform play (expected)",
    greedy: "Symbolic · greedy",
    planner: "Symbolic · lookahead",
    small: "1.5B direct",
    "small+": "1.5B + partial PRISM",
    large: "7B direct",
    "large+": "7B + partial PRISM",
  };
  const select = el("branchCase");
  const totals = el("branchTotals");
  for (const [key, name] of Object.entries(names)) {
    const tr = node("tr");
    tr.append(node("td", name));
    for (const field of ["plan", "finish", "success"])
      tr.append(node("td", results.totals[key][field] + " / " + results.n));
    totals.append(tr);
  }
  const paired = results.paired.find(
    (x) => x.left === "large" && x.right === "large+",
  );
  el("branchDelta").textContent =
    "7B episode outcomes · Both policies passed " +
    paired.both +
    " · Direct only " +
    paired.left_only +
    " · With aid only " +
    paired.right_only +
    " · Neither " +
    paired.neither +
    ".";
  games.forEach((game, i) =>
    select.add(new Option(i + 1 + " · " + game.title, i)),
  );
  const list = (obj) =>
    Object.entries(obj)
      .map(([k, v]) => k + " = " + v)
      .join("   ");
  const taskText = el("branchTask"),
    turn = el("branchTurn"),
    choices = el("branchChoices"),
    state = el("branchState"),
    result = el("branchOutcome");
  function play(start = "", move = "", focus = true) {
    const game = games[select.selectedIndex];
    const row = results.episodes[select.selectedIndex];
    const path = game.paths[start];
    const [task, ...facts] = (path?.text ?? game.text).split("\n");
    taskText.textContent = task;
    el("branchFacts").textContent = facts.join("\n");
    el("branchAid").textContent = path
      ? start + path.observed + " = " + path.state
      : list(game.balance);
    choices.replaceChildren();
    result.replaceChildren();
    result.hidden = !move;
    turn.textContent = move
      ? "Your result"
      : start
        ? "2 · Choose a final move"
        : "1 · Lock in a start";
    state.textContent = path
      ? start +
        " locked · Shock " +
        path.observed +
        " arrived. " +
        (game.hasLocks ? "Only the unlocked moves are available." : "")
      : "You will learn which shock arrived after you commit.";
    if (!move) {
      for (const letter of Object.keys(path ? path.moves : game.paths)) {
        const b = node("button", letter, "primary");
        b.onclick = () => (start ? play(start, letter) : play(letter));
        choices.append(b);
      }
    } else {
      const judgment = path.moves[move];
      result.append(
        node(
          "strong",
          start +
            " → " +
            move +
            " · " +
            (judgment.success ? "Both passed" : "Try again"),
        ),
        node(
          "p",
          "Plan " +
            (judgment.plan ? "passed" : "missed") +
            " · Finish " +
            (judgment.finish ? "passed" : "missed") +
            " · Final score " +
            judgment.points,
        ),
        node(
          "p",
          "Guaranteed scores with best follow-up per shock · " +
            list(game.guarantees),
        ),
        node(
          "p",
          "Final scores for your branch · " +
            list(
              Object.fromEntries(
                Object.entries(path.moves).map(([k, v]) => [k, v.points]),
              ),
            ),
        ),
      );
      for (const [key, name] of Object.entries(names)) {
        if (!row[key].actions) continue;
        const [a, b] = row[key].actions;
        result.append(
          node(
            "div",
            name +
              " · " +
              a +
              " → " +
              b +
              " · " +
              (row[key].success ? "Pass" : "Fail"),
          ),
        );
      }
      const again = node("button", "Try another start");
      again.onclick = () => play();
      result.append(again);
    }
    if (focus) {
      const target = move ? turn : taskText;
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: "start" });
    }
  }
  select.onchange = () => play("", "", false);
  el("branchReset").onclick = () => play();
  play("", "", false);
})();
