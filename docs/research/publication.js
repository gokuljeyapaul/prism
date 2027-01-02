"use strict";
(() => {
  const picker = document.getElementById("theme");
  const storageKey = "prism.arena.theme";
  try {
    const theme = localStorage.getItem(storageKey);
    if ([...picker.options].some((opt) => opt.value === theme)) picker.value = theme;
  } catch { /* The page also works without storage. */ }
  picker.onchange = () => {
    document.documentElement.dataset.theme = picker.value;
    try { localStorage.setItem(storageKey, picker.value); } catch { /* Session only. */ }
  };
  picker.onchange();
  function openReference() {
    if (!/^#ref-\d+$/.test(location.hash)) return;
    const entry = document.getElementById(location.hash.slice(1));
    if (entry) {
      entry.open = true;
      entry.querySelector("summary").focus();
      entry.scrollIntoView();
    }
  }
  openReference();
  window.addEventListener("hashchange", openReference);
})();
