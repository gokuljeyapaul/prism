"use strict";
const library =
  "https://cdn.jsdelivr.net/npm/@mlc-ai/web-llm@0.2.89/lib/index.js";
const progress = (text) => self.postMessage({ type: "progress", text });
let engine;

async function load(model) {
  progress("Checking WebGPU support…");
  if (!self.navigator.gpu || !(await self.navigator.gpu.requestAdapter())) {
    self.postMessage({
      type: "error",
      text: "No compatible WebGPU adapter available.",
    });
    return;
  }
  progress("Loading WebLLM and local model files…");
  const { CreateMLCEngine } = await import(library);
  engine = await CreateMLCEngine(model, {
    initProgressCallback: ({ text }) => progress(text),
    logLevel: "ERROR",
  });

  // No further fetches are needed after loading the model and its runtime.
  self.fetch = async () => {
    throw new Error("Network disabled during inference");
  };
  self.postMessage({ type: "ready" });
}

async function compare({ prompts, schema, settings, system }) {
  const outputs = {};
  const { seed, temperature, max_tokens } = settings;
  const modes = ["direct", "prompted", "prism"];
  for (const [i, mode] of modes.entries()) {
    progress(`Running ${mode} locally (${i + 1}/3)…`);
    await engine.resetChat();
    const response = await engine.chat.completions.create({
      messages: [
        { role: "system", content: system },
        { role: "user", content: prompts[mode] },
      ],
      seed,
      temperature,
      max_tokens,
      stream: false,
      response_format: { type: "json_object", schema: JSON.stringify(schema) },
    });
    const raw = response.choices[0].message.content;
    if (typeof raw !== "string") throw new Error("Missing completion");
    // Preserve even empty, invalid or truncated model responses for scoring.
    outputs[mode] = raw;
  }
  self.postMessage({ type: "done", outputs });
}

self.onmessage = async ({ data }) => {
  try {
    if (data.type === "load") await load(data.model);
    else if (data.type === "compare") await compare(data.prepared);
  } catch {
    // Avoid forwarding runtime exceptions containing prompt text or generated data.
    self.postMessage({
      type: "error",
      text:
        data.type === "load"
          ? "WebLLM could not load. Check download access, GPU memory and browser storage."
          : "Local inference failed. Check GPU memory and model context limits.",
    });
  }
};
