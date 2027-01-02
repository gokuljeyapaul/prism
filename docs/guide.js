"use strict";

const guides = {
  story: [
    ["Pick an answer", "Read the explanation", "Continue or open a simulation"],
    "Choose either answer to begin. Use Back to try again, the chapter markers to jump, or Listen to the story for a narrated tour.",
  ],
  lab: [
    ["Choose a scenario", "Play responses", "Reveal verdict", "Next evidence"],
    "Replay shows saved answers for one stage. Compare the decisions, then reveal the judge’s checks. Next evidence moves forward even if you skip the answers. Reset starts over. Clock and preview controls only change the illustration.",
  ],
  research: [
    ["Set inputs", "Generate case", "Run engine or live", "Reveal verdict"],
    "Choose a world and edit its inputs. Generate case applies your changes. Custom cases have no recording. For replay, pick a saved Scenario and select Replay under Inference. Reveal verdict adds a row to Session results. Export JSON saves your session.",
  ],
  scores: [
    [
      "Open a challenge",
      "Change one setting",
      "Compare the results",
    ],
    "In Decision consistency, change labels or row order and watch the selected plan. Open Contingent policy reasoning to compare tools and test both outcomes. Expand the original planning challenge to try action-dependent decisions. For the historical stage results, read across a row to compare methods on the same decisions. The last row combines the displayed worlds. The summary below the table compares the direct model with PRISM. On small screens, swipe across the table.",
  ],
};

function showGuide(tab) {
  const [steps, tips] = guides[tab];
  document.getElementById("tips").textContent = tips;
  document.getElementById("steps").replaceChildren(
    ...steps.map((text) => {
      const item = document.createElement("li");
      const mode = document.getElementById("provider").value;
      item.textContent =
        tab === "lab" && text === "Play responses" && mode !== "replay"
          ? mode === "engine"
            ? "Run engine"
            : "Run live"
          : text;
      return item;
    }),
  );
}

(() => {
  const picker = document.getElementById("theme");
  const key = "prism.arena.theme";
  try {
    const saved = localStorage.getItem(key);
    if (Array.from(picker.options).some((option) => option.value === saved))
      picker.value = saved;
  } catch {
    /* Storage may be blocked. Keep this tab usable. */
  }
  const apply = () => (document.documentElement.dataset.theme = picker.value);
  apply();
  picker.onchange = () => {
    apply();
    try {
      localStorage.setItem(key, picker.value);
    } catch {
      /* Session only. */
    }
  };
  showGuide("story");
})();
