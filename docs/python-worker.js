"use strict";
// Keep the interpreter and all engine state in a worker. No model sees this
// filesystem. Only the bounded prepare() payload crosses to the inference worker.
const cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
async function start() {
  importScripts(cdn + "pyodide.js");
  const [py, files] = await Promise.all([
    loadPyodide({ indexURL: cdn }),
    fetch("engine.json").then((r) => {
      if (!r.ok) throw Error("Engine bundle unavailable");
      return r.json();
    }),
  ]);
  py.FS.mkdir("prism");
  for (const [name, code] of Object.entries(files)) {
    if (!/^[a-z_]+\.py$/.test(name)) throw Error("Bad module name");
    py.FS.writeFile("prism/" + name, code);
  }
  py.runPython("from prism.browser import dispatch");
  return py.globals.get("dispatch");
}
const ready = start();
self.onmessage = async ({ data }) => {
  try {
    const invoke = await ready;
    self.postMessage({
      id: data.id,
      result: JSON.parse(invoke(JSON.stringify(data.request))),
    });
  } catch (e) {
    console.error("PRISM interpreter", e.message);
    self.postMessage({ id: data.id, failure: true });
  }
};
