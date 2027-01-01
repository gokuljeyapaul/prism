"use strict";
// Only one experiment is active. Inference adapters never receive the viewer,
// the case spec, reports or a reference to the Python interpreter.
window.PRISMRuntime = (() => {
  let python;
  function invoke(request, signal) {
    signal.throwIfAborted();
    if (!python) python = new Worker("python-worker.js");
    const worker = python;
    return new Promise((resolve, reject) => {
      const cancel = () => fail(new DOMException("Cancelled", "AbortError"));
      const timeout = setTimeout(
        () => fail(Error("Python timed out. Check your connection and retry.")),
        90000,
      );
      function clear() {
        clearTimeout(timeout);
        signal.removeEventListener("abort", cancel);
        worker.onmessage = worker.onerror = worker.onmessageerror = null;
      }
      function fail(e) {
        clear();
        worker.terminate();
        python = null;
        reject(e);
      }
      signal.addEventListener("abort", cancel, { once: true });
      const unavailable = () =>
        fail(
          Error(
            "Python unavailable. Check access to the Pyodide CDN, then retry.",
          ),
        );
      worker.onmessageerror = worker.onerror = unavailable;
      worker.onmessage = ({ data }) => {
        if (data.failure) return unavailable();
        clear();
        if (data.result.error) reject(Error(data.result.error));
        else resolve(data.result);
      };
      worker.postMessage({ request });
    });
  }
  async function evaluate(spec, stage, provider, progress, signal) {
    progress("Starting PRISM in Pyodide…");
    const request = { spec, stage };
    let outputs = {};
    if (provider) {
      const prepared = await invoke({ ...request, op: "prepare" }, signal);
      outputs = await provider.run(prepared, progress, signal);
      signal.throwIfAborted();
      if (
        !outputs ||
        !["direct", "prompted", "prism"].every(
          (m) => typeof outputs[m] === "string",
        )
      )
        throw Error("Incomplete comparison from inference provider.");
    }
    progress("Checking decisions locally…");
    return invoke({ ...request, op: "score", outputs }, signal);
  }
  return {
    evaluate,
    generate: (spec, signal) => invoke({ op: "generate", spec }, signal),
  };
})();
