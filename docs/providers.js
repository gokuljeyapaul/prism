"use strict";
// Loading the page registers choices only. Run starts a fresh dedicated worker.
(() => {
  const providers = (window.PRISMProviders ??= new Map());
  const workerURL = new URL(
    "inference-worker.js",
    document.currentScript?.src || document.baseURI,
  );
  const models = [
    ["SmolLM2-360M-Instruct-q4f32_1-MLC", "SmolLM2 360M · 204 MB weights"],
    ["Qwen2.5-0.5B-Instruct-q4f32_1-MLC", "Qwen2.5 0.5B · 278 MB weights"],
  ];

  async function run(model, prepared, progress = () => {}, signal) {
    if (signal?.aborted) throw new DOMException("Cancelled", "AbortError");
    if (!navigator.gpu) {
      throw new Error(
        "Local models require WebGPU. Use a supported browser on HTTPS or localhost.",
      );
    }

    return new Promise((resolve, reject) => {
      const worker = new Worker(workerURL, { type: "module" });
      const timer = setTimeout(() => {
        finish(
          reject,
          new Error(
            "Local model timed out after ten minutes. Try a smaller model.",
          ),
        );
      }, 600_000);

      function finish(callback, value) {
        clearTimeout(timer);
        signal?.removeEventListener("abort", cancel);
        worker.terminate();
        callback(value);
      }
      function cancel() {
        finish(reject, new DOMException("Cancelled", "AbortError"));
      }
      signal?.addEventListener("abort", cancel, { once: true });
      worker.onerror = worker.onmessageerror = () =>
        finish(reject, new Error("Could not run the local inference worker."));
      worker.onmessage = ({ data }) => {
        try {
          switch (data.type) {
            case "progress":
              progress(data.text);
              break;
            case "ready":
              // Keep the prompts on this page until all downloads have completed.
              worker.postMessage({ type: "compare", prepared });
              break;
            case "done":
              finish(resolve, data.outputs);
              break;
            default:
              finish(reject, new Error(data.text || "Local inference failed."));
          }
        } catch (error) {
          finish(reject, error);
        }
      };
      worker.postMessage({ type: "load", model });
    });
  }

  for (const [id, label] of models)
    providers.set(id, {
      label,
      help: "WebGPU · Downloads model files on first run. Three independent calls on your device.",
      run: run.bind(null, id),
    });
})();
