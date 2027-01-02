// Preserve historical #challenges-v3 handling in challenges.js.
"use strict";
(() => {
  function openStudy() {
    const route = location.hash.slice(1);
    if (route.startsWith("arena-") && worlds.includes(route.slice(6))) {
      el("labTab").click();
      provider.value = "replay";
      chooseWorld(route.slice(6));
      chooseVariant("base");
      el("labTab").focus();
    } else if (["plans", "branch", "scores"].includes(route)) {
      el("scoresTab").click();
      if (route !== "scores") {
        const panel = el(route);
        panel.open = true;
        panel.querySelector("summary").focus({ preventScroll: true });
        panel.scrollIntoView();
      }
    } else if (route === "builder") {
      el("researchTab").click();
      el("researchTab").focus();
    }
  }
  window.addEventListener("hashchange", openStudy);
  openStudy();
})();
