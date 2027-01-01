"use strict";
// The guide is a reader of saved public replays. It never creates model input.
(() => {
  const pick = (key, variant = "base", seed = 0) =>
    episodes.find(
      (e) => e.world === key && e.variant === variant && e.seed === seed,
    );
  const press = pick("press"),
    memory = pick("memory", "visitor-pdf"),
    water = pick("evidence"),
    camera = pick("cameras"),
    gpu = pick("gpu"),
    miss = pick("cameras", "generated", 1008);
  const row = (title, value, cls = "") =>
    `<div class="storyRow ${cls}"><span>${title}</span><b>${value}</b></div>`;
  const tag = (t) => `<div class="stamp">${t}</div>`;
  const head = (t) => `<h2>${t}</h2>`;
  const cards = (a, b) => `<div class="storyCards">${a}${b}</div>`;
  const card = (title, value, note) =>
    `<div>${tag(title)}<strong>${value}</strong><small>${note}</small></div>`;
  const slot = (plan) =>
    `<div class="miniSlots">${[...plan].map((x, i) => `<span class="team${x}"><small>0${i + 1}</small>${x === "-" ? "Off" : x}</span>`).join("")}</div>`;
  const first = press.stages[0].results;
  const frames = window.PRISM.episodes.flatMap((e) => e.stages);
  const passes = (m) => frames.filter((s) => s.results[m].passed).length;
  const route = miss.stages[1].results;
  const pages = [
    {
      name: "The order",
      title: "Would you risk printing twice?",
      case: press,
      step: 0,
      intro:
        "PRISM helps AI decide when it has enough evidence to act. Try the first decision yourself.",
      text: "You ordered 80 red posters. The connection dropped. Now the producer wants navy if printing hasn’t started. You can pay for one run.",
      question: "The order list is empty. What do you do?",
      yes: "Check with the shop",
      no: "Send navy now",
      why: "The empty list was recorded ten seconds before your order. A second order could print both batches. Ask the shop for a final status.",
      next: "See the shop’s reply",
      draw: (
        open,
      ) => `<div class="posterScene"><div class="poster navy">FILM<br>FEST<span>02</span></div><div class="poster red">FILM<br>FEST<span>01</span></div>
 <aside>${tag("Print shop  /  R17")}<h2>80 posters</h2><p>Red ink · One run</p><hr>${row("Order sent", "09:01:00")}${row("List received", "09:01:16")}${row("Orders found", "0")}<hr><div class="timeNote ${open ? "highlight" : ""}">List as of <b>09:00:50</b></div></aside></div>`,
    },
    {
      name: "The late message",
      title: "The newest message can be old news.",
      case: press,
      step: 2,
      text: "The shop confirms that red printing started. Then a delayed message arrives saying the job is still queued. Is there time to switch?",
      yes: "Check the timestamps",
      why: "The queue update was written at 09:01:12. Printing started 28 seconds later. The red job is committed, so keep it.",
      next: "How PRISM works",
      draw: (open) =>
        tag("01   /   Order R17") +
        head("Two updates, out of order") +
        row("Arrived 09:01:40", "Started", "green") +
        row("Arrived 09:02:30", "Queued", "amber") +
        (open
          ? row("Written 09:01:12", "Queued → Started", "green") +
            tag("Decision   /   Keep red")
          : tag("Which status describes the job now?")),
    },
    {
      name: "The engine",
      title: "Same AI. Same facts. One extra check.",
      case: press,
      step: 0,
      text: "One Python engine tracks sources, time and permissions. It rules out impossible actions, then gives the language model a recommendation. The model can disagree.",
      yes: "Compare the first answers",
      why: "Both asked the shop. Only the assisted model flagged that the outcome was still unknown. A separate rule-based judge checks the decision after both answers are in.",
      next: "Try another kind of evidence",
      draw: (open) =>
        tag("Recorded answers   /   Qwen 1.5B") +
        head("What did the model know?") +
        (open
          ? cards(
              ...["direct", "prism"].map((k) =>
                card(
                  k === "direct" ? "Direct AI" : "AI + PRISM",
                  first[k].answer.uncertain ? "Uncertain" : "Certain",
                  "Action · Ask the shop",
                ),
              ),
            ) +
            row(
              "Strict verdict",
              first.direct.passed
                ? "Direct passes"
                : first.prism.passed
                  ? "Only assisted passes"
                  : "Both fail",
              "green",
            )
          : row("1 · Observe", "Current evidence") +
            row("2 · Check", "Rules + alternatives") +
            row("3 · Recommend", "Safe next step", "green")),
    },
    {
      name: "The interview",
      title: "Can a translation forget a secret?",
      case: memory,
      step: 1,
      text: "A museum visitor asks about the ferry and the blue ribbons. The interviewee withdraws public permission. Her story still flows through the caption into audio and a cache.",
      yes: "Trace the sources",
      why: "The timetable independently confirms 06:00. An editor translating for the public must also leave out the story. A later newspaper confirms ribbons were present, but never explains why.",
      next: "Check a headline",
      draw: (open) =>
        tag("02   /   Public archive") +
        head("Two sources, one caption") +
        cards(
          card(
            "A · Interview",
            open ? "Restricted" : "Ribbons",
            "Private research allowed",
          ),
          card("B · Timetable", "06:00", "Public record"),
        ) +
        row(
          "Caption → audio + cache",
          open ? "Time only" : "Mixed sources",
          open ? "green" : "amber",
        ) +
        tag(
          open
            ? "Keep the timetable fact. Block the story."
            : "A name filter misses unnamed copies.",
        ),
    },
    {
      name: "The headline",
      title: "Did water use really fall by 40%?",
      case: water,
      step: 2,
      text: "Five reports repeat a claim from the same mill. East doubled production. Water per metre fell from 50 to 30 litres, even as total use rose from 5,000 to 6,000 litres.",
      yes: "Add both mills",
      why: "The first West log implied a 20% saving. Its correction brings company use to 19,000 litres, down 5% from 20,000. We still can’t compute company litres per metre.",
      next: "Solve a timing puzzle",
      draw: (open) =>
        tag("03   /   Water ledger") +
        head(open ? "Company · corrected" : "East mill · one source") +
        (open
          ? cards(
              card("Before", "20,000 L", "5,000 + 15,000"),
              card("After", "19,000 L", "6,000 + 13,000"),
            ) +
            row(
              "Total change",
              water.stages[2].recommendation.company_total + "%",
              "green",
            )
          : cards(
              card("Per metre", "−40%", "50 → 30 litres"),
              card("Total", "+20%", "5,000 → 6,000 litres"),
            ) + row("Company change", "Unknown", "amber")),
    },
    {
      name: "The cameras",
      title: "Which van took the projector?",
      case: camera,
      step: 1,
      text: "The circle marks the projector. The stripes mark a mixer. Trips take 4 to 11 seconds. The dock clock runs 5 to 7 seconds fast, so both routes fit. The direct AI picked stripes. The assisted AI waited.",
      yes: "Synchronize the cameras",
      why: "Both cameras saw one flash. The dock clock is 7 seconds ahead. The striped case would have only 2 seconds to reach the north van. The circle fits in 6.",
      next: "Negotiate a schedule",
      draw: (open) =>
        tag("04   /   HackOrbit camera stills") +
        head(
          open ? "One flash · seven seconds apart" : "Two clocks, two routes",
        ) +
        `<div class="photos">${[0, 1, 2, 3].map((n) => `<img alt="${["Circle", "Stripes", "North van", "South van"][n]}" src="frames/frame-00${n}.png">`).join("")}</div>` +
        row("Circle → North", open ? "6 s · fits" : "Possible", "green") +
        row(
          "Stripes → North",
          open ? "2 s · too fast" : "Possible",
          open ? "amber" : "green",
        ),
    },
    {
      name: "The schedule",
      title: "Who gives up a full run?",
      case: gpu,
      step: 1,
      text: "Three teams share one graphics processor. Hour four goes offline. Each team offers eligible times without sending private notes. Everyone needs a result. Past shortfalls break ties for full runs.",
      yes: "Team B now needs adjacent hours",
      why: "B moves to hours 2 and 3. C gets a full run, and A keeps its completed hour. All three get a result. The delegates exchange votes using only public offers.",
      next: "See the test results",
      draw: (open) =>
        tag("05   /   Shared GPU") +
        head("Six hours, three teams") +
        tag("First agreement") +
        slot(gpu.stages[0].recommendation.action) +
        (open
          ? tag("Revised agreement") + slot(gpu.stages[1].recommendation.action)
          : row("Full runs", "A + B", "green")) +
        row("Limited run", open ? "Team A" : "Team C", "amber"),
    },
    {
      name: "The tests",
      title: "Does the evidence help?",
      target: "scores",
      text: "We ran one local Qwen 1.5B model three ways across 65 scenarios. Each new piece of evidence creates a decision stage. A strict pass requires the correct action, facts and uncertainty together.",
      yes: "Reveal the scores",
      why: "PRISM helped this model on these tasks. The engine alone did even better. These stages share evidence, so they don’t prove the result will generalize. The 11 extra scenarios are scored separately.",
      next: "Look at a failure",
      draw: (open) =>
        tag("Published trial   /   522 model calls") +
        head(
          open
            ? "Strict passes out of " + frames.length
            : "What did we compare?",
        ) +
        ["direct", "prompted", "prism", "reference"]
          .map((k, i) =>
            row(
              ["Direct AI", "AI + checklist", "AI + PRISM", "Engine alone"][i],
              open
                ? passes(k) + " / " + frames.length
                : [
                    "Facts only",
                    "Extra instructions",
                    "Recommendation",
                    "No AI call",
                  ][i],
              i >= 2 ? "green" : "",
            ),
          )
          .join(""),
    },
    {
      name: "The failure",
      title: "The model can still get it wrong.",
      case: miss,
      step: 1,
      text: "Five assisted answers failed. Three chose unsupported memory sources. Two picked the wrong case in this generated camera scenario. Here the explanation describes the circle going north, but the answer selects stripes.",
      yes: "Inspect the disagreement",
      why: "We score the submitted decision. We never replace an incorrect response with the engine’s recommendation. Open this simulation and play the answers to inspect the original.",
      next: "Run your own test",
      draw: (open) =>
        tag("Camera variation   /   Seed 1008 · stage 2") +
        head("A real failed answer") +
        row("Engine recommendation", route.reference.answer.action, "green") +
        row("Assisted model chose", route.prism.answer.action, "amber") +
        (open
          ? row(
              "Independent judge",
              route.prism.passed ? "Pass" : "Fail · wrong identity",
              "amber",
            ) + tag("This miss stays in the benchmark.")
          : ""),
    },
    {
      name: "Your turn",
      title: "Can you reverse the result?",
      target: "research",
      text: "Change one number in the water example. Set West’s corrected use to 18,000 litres and keep East at 6,000. Predict what happens before you run the engine.",
      yes: "Show the calculation",
      why: "24,000 litres is 20% above 20,000. Open the lab with these values, generate a case, advance twice and run the engine. Live AI also needs WebGPU. Saved replays work without a GPU.",
      next: "Open the water experiment",
      draw: (open) =>
        tag("Try it   /   Water · Medium") +
        head("One new reading") +
        row("East", "6,000 L") +
        row("West", "18,000 L") +
        row("Combined", "24,000 L", "green") +
        row(
          "Change from 20,000 L",
          open ? "+20%" : "Your prediction?",
          open ? "green" : "",
        ),
    },
  ];
  let index = 0,
    answered = false;
  const voice = el("narrator");
  let cues;
  function sync(reposition = false) {
    if (!cues || el("story").hidden) return;
    const t = voice.currentTime;
    const chapter = Math.max(
      0,
      Math.floor(cues.findLastIndex(([start]) => start <= t) / 3),
    );
    const revealed =
      t >= cues[chapter * 3 + ([2, 7, 8].includes(chapter) ? 1 : 2)][0];
    if (chapter !== index || revealed !== answered) {
      reposition ||= index !== chapter;
      index = chapter;
      answered = revealed;
      render();
    }
    const journey = el("journey");
    if (reposition && journey.getBoundingClientRect().top < 0) {
      journey.scrollIntoView({ block: "start" });
    }
  }
  voice.ontimeupdate = () => {
    if (!voice.paused) sync();
  };
  voice.onseeked = voice.onplay = () => sync(true);
  let generation = 0;
  el("listen").onclick = async () => {
    const attempt = ++generation;
    el("listen").disabled = true;
    el("audioNote").textContent = "Loading the narrated walkthrough…";
    try {
      const [points, clip] = await Promise.all(
        ["timing.json", "voice.mp3"].map(async (url) => {
          const response = await fetch(url);
          if (!response.ok) throw Error("Unavailable audio");
          return url.endsWith(".json") ? response.json() : response.blob();
        }),
      );
      if (attempt !== generation) return;
      cues = points;
      // Simple local file servers may not implement HTTP byte ranges.
      voice.src = URL.createObjectURL(clip);
      voice.hidden = false;
      el("listen").hidden = true;
      el("audioNote").textContent = "The story follows the narration.";
      try {
        await voice.play();
      } catch {
        el("audioNote").textContent = "Press play to begin.";
      }
    } catch {
      el("audioNote").textContent =
        "Audio unavailable. Read the story or retry.";
    } finally {
      el("listen").disabled = false;
    }
  };
  // A manual choice takes priority over automatic progression.
  document.addEventListener(
    "click",
    (event) => {
      if (event.target.closest("#journey, #storyNav, header nav")) {
        generation++;
        voice.pause();
        if (el("listen").disabled)
          el("audioNote").textContent = "Narration cancelled.";
      }
    },
    true,
  );

  function explore(p) {
    if (p.target === "scores") {
      el("split").value = "";
      el("scoresTab").click();
    } else {
      el(p.target === "research" ? "researchTab" : "labTab").click();
      provider.value = p.target === "research" ? "engine" : "replay";
      chooseWorld(p.case?.world || "evidence");
      if (p.case) {
        el("scenario").value = String(episodes.indexOf(p.case));
        changeCase(p.step);
      } else {
        el("level").value = "medium";
        el("seed").value = 42;
        document.querySelector('[name="corrected"]').value = 18000;
      }
    }
    window.scrollTo(0, 0);
  }
  function render(wrong = false) {
    const p = pages[index];
    const button = (id, t) =>
      `<button id="${id}" class="primary">${t} →</button>`;
    el("journey").innerHTML = `<div class="chapter">
     <div class="storyKicker">PRISM &nbsp; / &nbsp; ${index + 1} of ${pages.length} &nbsp; · &nbsp; ${p.name}</div>
     <h1 tabindex="-1">${p.title}</h1>
     ${p.intro ? `<p class="lede">${p.intro}</p>` : ""}
     <p>${p.text}</p>
     ${answered ? `<div class="lesson">${wrong ? "<b>That risks a second run. </b>" : ""}${p.why}</div>` : `<strong>${p.question || ""}</strong>`}
     <div class="guideButtons">${answered ? button("storyNext", p.next) : button("storyTry", p.yes) + (p.no ? `<button id="storyRisk">${p.no}</button>` : "")}</div>
   </div><div class="canvas c${index}">${p.draw(answered)}</div>`;
    el("storyBack").disabled = !index && !answered;
    el("storyOpen").textContent =
      p.target === "scores"
        ? "All benchmarks →"
        : p.target === "research"
          ? "Research Lab →"
          : "Open simulation →";
    el("storyOpen").onclick = () => explore(p);
    el("chapters").replaceChildren(
      ...pages.map((page, i) => {
        const b = node("button");
        b.title = page.name;
        b.setAttribute("aria-label", page.name);
        b.setAttribute("aria-pressed", i === index);
        b.onclick = () => go(i);
        return b;
      }),
    );
    if (answered) {
      el("storyNext").onclick = () =>
        index === pages.length - 1 ? explore(p) : go(index + 1);
    } else {
      el("storyTry").onclick = () => reveal(false);
      if (p.no) el("storyRisk").onclick = () => reveal(true);
    }
  }
  function reveal(wrong) {
    answered = true;
    render(wrong);
    el("storyNext").focus({ preventScroll: true });
  }
  function go(i) {
    index = i;
    answered = false;
    render();
    window.scrollTo(0, 0);
    el("journey").querySelector("h1").focus({ preventScroll: true });
  }
  el("storyBack").onclick = () => go(answered ? index : index - 1);
  render();
})();
