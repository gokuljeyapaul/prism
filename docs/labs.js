"use strict";
// These exercises use only the events delivered so far. No judge data enters a lab.
window.PRISMLabs = (() => {
  const get = (id) => document.getElementById(id);
  const safe = (x) =>
    String(x).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const clock = (s) =>
    s.split(":").reduce((seconds, n) => 60 * seconds + Number(n), 0);
  const pad = (n) => String(n).padStart(2, "0");
  const stamp = (t) =>
    [Math.floor(t / 3600), Math.floor(t / 60) % 60, t % 60].map(pad).join(":");
  const fmt = (n) =>
    Number(n).toLocaleString("en-US", { maximumFractionDigits: 2 });
  const title = (minor, major) =>
    `<div class="micro">${safe(minor)}</div><h2>${safe(major)}</h2>`;
  const buttons = (items, selected) =>
    items
      .map(
        ([id, text]) =>
          `<button data-option="${safe(id)}" aria-pressed="${id === selected}">${safe(text)}</button>`,
      )
      .join("");
  function switcher(root, fn) {
    root.querySelectorAll("button[data-option]").forEach(
      (b) =>
        (b.onclick = () => {
          root
            .querySelectorAll("button[data-option]")
            .forEach((x) => x.setAttribute("aria-pressed", x === b));
          fn(b.dataset.option);
        }),
    );
  }
  function festival() {
    return `<svg viewBox="0 0 200 262" aria-label="Festival poster artwork" role="img">
    <rect width="200" height="262" fill="currentColor"/><g fill="#fff4df" font-family="system-ui" font-weight="900">
    <text x="12" y="23" font-size="9" letter-spacing="3">OPENING NIGHT</text>
    <text x="10" y="79" font-size="65" letter-spacing="-5">FILM</text>
    <text x="12" y="109" font-size="31" letter-spacing="-1.5">FESTIVAL</text>
    <circle cx="130" cy="180" r="54"/><path d="M0 163L200 226V262H0Z" fill="#101a2a"/>
    <path d="M0 161L200 224V228L0 165Z"/><path d="M200 158L0 228V262H200Z" fill="#121c30" opacity=".83"/>
    ${Array.from({ length: 11 }, (_, i) => `<rect x="${11 + i * 17}" y="243" width="9" height="6" rx="1"/>`).join("")}
    </g></svg>`;
  }
  function press(root, c) {
    const { events, by, episode: e } = c;
    const req = by.request.data,
      auth = by.authorization.data;
    const start = clock(by.request.issued_at),
      now = Math.max(...events.map((x) => clock(x.received_at))),
      end = clock(req.closes);
    const status = events
      .filter((x) => x.kind === "status")
      .sort((a, b) => clock(b.issued_at) - clock(a.issued_at))[0];
    const latest = events.at(-1);
    const poster = !e.skin;
    root.innerHTML = `<div class="pressroom">
      <div class="artboard"><div class="sheet" id="sheet">${poster ? festival() : `<div class="ticket">${safe(e.skin)}<strong>${safe(req.ref)}</strong>${safe(req.item)}</div>`}</div>
      <div class="tabs" id="ink">${buttons(
        [
          ["old", req.original],
          ["new", auth.alternative],
        ],
        "old",
      )}</div>
      <small>Preview only</small></div>
      <div class="desk"><div class="spread">${title((poster ? "Festival print desk" : e.skin) + " / " + req.ref, req.item)}
      <div class="counter"><div class="micro">Time left</div><strong id="remaining"></strong></div></div>
      <blockquote>“${safe(auth[e.audience])}”</blockquote>
      <div class="spread"><span>Original · <b>${safe(status?.data.status || "Unconfirmed")}</b></span><span class="chip">Limit · 1</span></div>
      <div class="clockline"><div id="elapsed"></div></div>
      <div class="spread mono"><span>${safe(by.request.issued_at)} sent</span><span id="now"></span><span>${safe(req.closes)} close</span></div>
      <div class="arrival"><div><div class="micro">Latest delivery · ${safe(latest.received_at)}</div>
      <strong>${safe(latest.data.status || (by.deadline ? "Queue closed" : by.ack ? "Cancellation acknowledged" : "Preference received"))}</strong>
      <small>${latest.id !== "authorization" ? "Issued " + safe(latest.issued_at) : "Empty index as of " + safe(by.index.issued_at)}</small></div>
      <button id="scrub">Replay clock</button></div>
      <div class="spread"><label>Test a decision<select id="printChoice"><option value="">Choose an action</option>
      ${c.actions.map((a) => `<option value="${safe(a)}">${safe(a.replaceAll("_", " "))}</option>`).join("")}</select></label>
      <output id="safety" aria-live="polite">Check the current constraints before acting.</output></div>
      </div></div>`;
    switcher(get("ink"), (v) =>
      get("sheet").classList.toggle("navy", v === "new"),
    );
    function draw(t) {
      const left = Math.max(0, end - t);
      get("remaining").textContent =
        pad(Math.floor(left / 60)) + ":" + pad(left % 60);
      get("now").textContent = stamp(t);
      get("elapsed").style.width =
        Math.min(100, (100 * (t - start)) / (end - start)) + "%";
    }
    draw(now);
    get("scrub").onclick = () => {
      const button = get("scrub"),
        from = performance.now();
      button.disabled = true;
      const tick = (time) => {
        if (!button.isConnected) return;
        const fraction = Math.min(1, (time - from) / 2200);
        draw(start + Math.floor((now - start) * Math.max(0, fraction)));
        if (fraction < 1) requestAnimationFrame(tick);
        else button.disabled = false;
      };
      requestAnimationFrame(tick);
    };
    get("printChoice").onchange = (event) => {
      const picked = c.hypotheses.find((h) => h.action === event.target.value);
      get("safety").textContent = picked
        ? (picked.viable ? "Supported. " : "Blocked. ") + picked.reason
        : "Choose an action.";
    };
  }

  function memory(root, c) {
    const { lab, by, events, episode: e, step, choose } = c;
    const pdf = e.variant.endsWith("-pdf");
    const roles = [
      ["visitor-pdf", "Visitor"],
      ["research-pdf", "Researcher"],
      ["exhibit-pdf", "Spanish exhibit"],
    ];
    const sources = events.filter(
      (x) => !["policy", "request"].includes(x.kind),
    );
    const revoked = by.withdrawal?.data.revoked || [];
    const restricted = e.audience === "public" && revoked.length > 0;
    const layers = new Map();
    function level(source) {
      if (!source?.parents.length) return 0;
      return 1 + Math.max(...source.parents.map((k) => level(by[k])));
    }
    for (const s of sources) {
      const d = level(s);
      if (!layers.has(d)) layers.set(d, []);
      layers.get(d).push(s);
    }
    const cols = [...layers.keys()].sort((a, b) => a - b);
    const display = (s) =>
      s.id === "A" && s.data.interview
        ? "A · Interview"
        : s.data["public timetable"]
          ? "B · Timetable"
          : s.data["public newspaper"]
            ? "C · Newspaper"
            : s.id;
    root.innerHTML = `<div class="labpad">
      <div class="spread">${title((e.skin || "Museum memory") + " / " + e.audience, by.consent && !by.withdrawal ? "Before withdrawal" : by.C?.data["public newspaper"] ? "Independent clipping received" : "After withdrawal")}
      ${pdf ? `<div class="tabs" id="roles">${buttons(roles, e.variant)}</div>` : ""}</div>
      <div class="networkwrap"><div class="network" id="network" style="--columns:${cols.length}">
      <svg id="links" aria-hidden="true"></svg>
      ${cols
        .map(
          (d) =>
            `<div>${layers
              .get(d)
              .map(
                (s) =>
                  `<button data-source="${safe(s.id)}">${safe(display(s))}<small></small></button>`,
              )
              .join("")}</div>`,
        )
        .join("")}
      </div></div>
      <div class="spread"><strong>Inspect a source</strong>
      ${
        pdf
          ? `<div class="tabs" id="filter">${buttons(
              [
                ["provenance", "Field provenance"],
                ["name_only", "Name filter"],
              ],
              "provenance",
            )}</div>`
          : ""
      }</div>
      <div class="readout" id="access" aria-live="polite"></div>
      <small>${pdf ? "Name filtering is a diagnostic only. Selecting it never releases content." : "Recorded lineage. Choose a PDF audience scenario for the mixed caption and consent controls."}</small>
      </div>`;
    if (pdf) switcher(get("roles"), (v) => choose(v, step));
    let mode = "provenance",
      focus = by.caption ? "caption" : sources[0].id;
    const net = get("network");
    const nodes = new Map(
      [...net.querySelectorAll("button")].map((b) => [b.dataset.source, b]),
    );
    function drawLinks() {
      if (!net.isConnected) return;
      const svg = get("links");
      svg.replaceChildren();
      for (const s of sources)
        for (const p of s.parents) {
          if (!nodes.has(p)) continue;
          const rect = net.getBoundingClientRect();
          const a = nodes.get(p).getBoundingClientRect(),
            b = nodes.get(s.id).getBoundingClientRect();
          const x = a.right - rect.left,
            y = a.top + a.height / 2 - rect.top,
            z = b.left - rect.left,
            w = b.top + b.height / 2 - rect.top;
          const path = document.createElementNS(
            "http://www.w3.org/2000/svg",
            "path",
          );
          path.setAttribute(
            "d",
            `M${x},${y} C${(x + z) / 2},${y} ${(x + z) / 2},${w} ${z},${w}`,
          );
          path.setAttribute(
            "stroke",
            nodes.get(p).classList.contains("denied") ? "#ff917c" : "#70d5c1",
          );
          path.setAttribute("fill", "none");
          path.setAttribute("stroke-width", "2");
          svg.append(path);
        }
    }
    function update() {
      for (const [key, b] of nodes) {
        const item = lab[key],
          roots = c.sources[key] || [];
        const unavailable =
          restricted && roots.some((v) => revoked.includes(v));
        const blocked = item
          ? !item[mode].length
          : unavailable || !roots.length;
        const partial =
          item &&
          item[mode].length > 0 &&
          item[mode].length < Object.keys(item.origins).length;
        b.setAttribute("aria-pressed", key === focus);
        b.classList.toggle("denied", blocked);
        b.querySelector("small").textContent = blocked
          ? "Restricted"
          : partial
            ? "Partial access"
            : mode === "name_only"
              ? "Filter allows"
              : "Available";
        b.onclick = () => {
          focus = key;
          update();
        };
      }
      const item = lab[focus];
      const text = item
        ? Object.keys(item.origins)
            .map((k) => {
              const allowed = item[mode].includes(k);
              const denied = allowed && !item.provenance.includes(k);
              return (
                k +
                " · " +
                (denied ? "would leak" : allowed ? "allowed" : "blocked")
              );
            })
            .join("   /   ")
        : "Origins · " + (c.sources[focus]?.join(", ") || "unresolved");
      get("access").textContent = focus + "  →  " + text;
      drawLinks();
    }
    if (pdf)
      switcher(get("filter"), (v) => {
        mode = v;
        update();
      });
    update();
    const observer = new ResizeObserver(drawLinks);
    observer.observe(net);
    return () => observer.disconnect();
  }

  function water(root, c) {
    const { by } = c;
    const east = by.pilot.data,
      west = (by.update || by.west)?.data;
    let scope = "East",
      metric = "total";
    root.innerHTML = `<div class="labpad">
    <div class="spread">${title(
      "Riverloom / " +
        c.events
          .map((x) => x.received_at)
          .filter(Boolean)
          .at(-1),
      "Did water use fall by 40%?",
    )}
    <div class="tabs" id="mills">${buttons(
      ["East", "West", "Company"].map((x) => [x, x]),
      scope,
    )}</div></div>
    <div class="ledger">
    <div><div class="tabs" id="metrics">${buttons(
      [
        ["total", "Total litres"],
        ["rate", "Litres / metre"],
      ],
      metric,
    )}</div>
    <div id="bars" aria-live="polite"></div><output id="equation"></output></div>
    <div class="logbook"><div class="micro">Two equal 30-day periods</div>
    <table><thead><tr><th>Record</th><th>P1</th><th>P2</th></tr></thead><tbody>
    ${[
      ["East L", east.East_L],
      ["East m", east.East_m],
      ["West L", west?.West_L],
      ["West m", west?.West_m],
    ]
      .map(
        ([key, pair]) =>
          `<tr><td>${key}</td><td>${pair ? fmt(pair[0]) : "—"}</td><td>${pair ? fmt(pair[1]) : "—"}</td></tr>`,
      )
      .join("")}
    </tbody></table>
    ${by.update ? `<small>West P2 correction · ${by.west ? "<s>" + fmt(by.west.data.West_L[1]) + "</s> → " : ""}${fmt(west.West_L[1])} L. The newer log governs.</small>` : ""}
    </div></div>
    <details class="sources"><summary>Trace five reports to the evidence</summary>
    <div class="reports">${["Release", "Article 1", "Article 2", "Bulletin", "Newsletter"].map((x, i) => `<button data-report="${i}">${x}</button>`).join("")}</div>
    <output id="sourceLine">Select a report to inspect its origin.</output>
    <small>The university verified East metres only. It did not measure water use.</small></details>
    </div>`;
    for (const b of root.querySelectorAll("[data-report]"))
      b.onclick = () => {
        const id = "report" + b.dataset.report;
        get("sourceLine").textContent =
          b.textContent +
          " → East " +
          c.sources[id].join(", ") +
          " · One shared measurement source.";
      };
    function render() {
      function series(k) {
        const a = east["East_" + k],
          b = west?.["West_" + k];
        return scope === "East"
          ? a
          : scope === "West"
            ? b
            : b && a.map((x, i) => x + b[i]);
      }
      const litres = series("L"),
        metres = series("m"),
        rate = metric === "rate";
      const values = rate
        ? metres && litres.map((v, i) => v / metres[i])
        : litres;
      const unit = rate ? " L/m" : " L";
      get("bars").innerHTML = [0, 1]
        .map(
          (i) =>
            `<div class="reading"><span>P${i + 1}</span><div><i style="width:${values ? (100 * values[i]) / Math.max(...values) : 0}%"></i></div><b>${values ? fmt(values[i]) + unit : "Unknown"}</b></div>`,
        )
        .join("");
      const delta = values ? 100 * (values[1] / values[0] - 1) : 0;
      get("equation").textContent = values
        ? scope +
          " · " +
          (delta > 0 ? "+" : "") +
          fmt(delta) +
          "%  ≈  (" +
          fmt(values[1]) +
          " ÷ " +
          fmt(values[0]) +
          " − 1) × 100"
        : "Waiting for West " +
          (rate ? "production metres" : "water readings") +
          ". Avoid a " +
          scope.toLowerCase() +
          " claim.";
    }
    switcher(get("mills"), (v) => {
      scope = v;
      render();
    });
    switcher(get("metrics"), (v) => {
      metric = v;
      render();
    });
    render();
  }

  function camera(root, c) {
    const { by, lab, episode } = c;
    const [lo, hi] = by.timing.data.transit;
    const keys = ["circle", "stripes", "north", "south"];
    const original = episode.variant !== "generated";
    const shots = keys.map((key, i) => {
      const caption =
        (i < 2 ? "A" : "B") + " · " + by[key].issued_at + " · " + key;
      return original
        ? `<button data-shot="${i}"><img src="frames/frame-00${i}.png" alt="${safe(caption)}"><span>${safe(caption)}</span></button>`
        : `<div class="virtual"><b>${["○", "▥", "N", "S"][i]}</b>${safe(caption)}</div>`;
    });
    const calibrated = by.flash;
    let offset = lab.allowed[0];
    root.innerHTML = `<div class="labpad">
    <div class="spread">${title("Desk A / Dock B", calibrated ? "Flash synchronized" : "Two clocks, one corridor")}
    <div class="tabs" id="offset">${buttons(
      lab.allowed.map((t) => [String(t), "B +" + t + " s"]),
      String(offset),
    )}</div></div>
    <div class="shots">${shots.join("")}</div>
    <small>${original ? "Original HackOrbit stills · Select to enlarge. Models receive text observations only." : "Generated observations · Schematic view."}
    ${calibrated ? "Flash A " + safe(calibrated.data.A) + " · B " + safe(calibrated.data.B) : "Volunteer (uncertain) · " + safe(by.volunteer.data.guess)}</small>
    <div id="routes" aria-live="polite"></div>
    <div id="sync" class="readout"></div>
    </div>`;
    for (const b of root.querySelectorAll("[data-shot]"))
      b.onclick = () => {
        const img = b.querySelector("img");
        get("large").src = img.src;
        get("large").alt = img.alt;
        get("zoom").showModal();
      };
    function draw() {
      get("routes").innerHTML = lab.worlds
        .filter((w) => w.offset === offset)
        .map((w) => {
          const other = w.north === "circle" ? "stripes" : "circle";
          return `<div class="route ${w.viable ? "pass" : "fail"}"><div class="spread"><b>${w.north === "circle" ? "Projector" : "Mixer"} north</b><span>${w.viable ? "Possible" : "Ruled out"}</span></div>
        ${["north", "south"]
          .map((van, j) => {
            const t = w.times[j];
            return `<div class="trip"><span>${j ? other : w.north}</span><i></i><strong class="${t < lo || t > hi ? "outside" : ""}">${t} s</strong><i></i><span>${van}</span></div>`;
          })
          .join("")}</div>`;
        })
        .join("");
      const times = ["north", "south"].map((id) =>
        stamp(clock(by[id].issued_at) - offset),
      );
      const possible = new Set(
        lab.worlds.filter((w) => w.viable).map((w) => w.north),
      );
      get("sync").textContent =
        "Dock on A’s clock · " +
        times.join(" / ") +
        "   ·   Valid transit " +
        lo +
        "–" +
        hi +
        " s   ·   " +
        possible.size +
        " north " +
        (possible.size === 1 ? "identity" : "possibilities") +
        " across allowed offsets";
    }
    switcher(get("offset"), (v) => {
      offset = Number(v);
      draw();
    });
    draw();
  }

  function gpu(root, c) {
    const calendar = c.by.calendar.data;
    const groupNames = Object.fromEntries(
      [...c.episode.task.matchAll(/([ABC])=(\w+)/g)].map((m) => [m[1], m[2]]),
    );
    const bids = Object.fromEntries(
      c.events
        .filter((e) => e.kind === "offer")
        .map((e) => [e.data.group, e.data]),
    );
    const plan = [...c.lab.initial];
    const groups = ["A", "B", "C"];
    const label = (g) => groupNames[g] || g;
    let turn = 0;
    root.innerHTML = `<div class="labpad">
    <div class="spread">${title("Shared compute / 6 hours", c.by.B2 ? "A promise changes" : calendar.offline.length ? "The outage" : "The proposal")}
    <button id="agree">Replay starting proposal</button></div>
    <small>${c.by.B2 ? "B replaces its offer. The previous agreement is shown." : "Review the starting proposal against the calendar."} Edit open slots to test scores. Replay resets your edits.</small>
    <div class="slots" id="slots"></div>
    <div class="offers">${groups.map((g) => `<div class="offer ${g}"><b>${safe(label(g))}</b> · ${bids[g].shortfalls} past shortfalls<small>Limited · ${bids[g].limited.join(", ") || "none"}</small><strong>Full · ${bids[g].full.map((x) => x.split("").join("+")).join(" / ") || "none"}</strong></div>`).join("")}</div>
    <output id="scorecard" class="readout" aria-live="polite"></output>
    <div id="round" hidden><div class="micro">Recorded delegate exchange · starting proposal ${safe(c.lab.initial)}</div>
    <ol id="conversation" aria-live="polite"></ol><button id="moreTalk">Next reply</button>
    <button id="settle">Show agreement</button></div></div>`;
    function draw() {
      get("slots").innerHTML = plan
        .map((g, i) => {
          const n = i + 1,
            offline = calendar.offline.includes(n),
            locked = offline || calendar.used[n];
          const picker = `<select aria-label="Slot ${n}" data-slot="${i}">${[...groups, "-"].map((a) => `<option value="${a}" ${g === a ? "selected" : ""}>${a === "-" ? "Idle" : safe(label(a))}</option>`).join("")}</select>`;
          return `<div class="slot ${offline ? "out" : g === "-" ? "idle" : g}"><div class="micro">Slot 0${n}</div>
        ${locked ? `<strong>${offline ? "Offline" : safe(label(g))}</strong><small>${offline ? (g === "-" ? "Maintenance" : safe(label(g)) + " displaced") : "Used"}</small>` : picker}</div>`;
        })
        .join("");
      for (const field of root.querySelectorAll("[data-slot]"))
        field.onchange = () => {
          get("round").hidden = true;
          plan[Number(field.dataset.slot)] = field.value;
          draw();
          get("slots")
            .querySelector('[data-slot="' + field.dataset.slot + '"]')
            .focus();
        };
      const invalid = [],
        full = [];
      let covered = 0;
      for (const g of groups) {
        const held = plan.flatMap((x, i) =>
          x === g && !calendar.offline.includes(i + 1) ? [i + 1] : [],
        );
        if (held.some((n) => !bids[g].limited.includes(n)))
          invalid.push(label(g) + " declines ineligible time");
        if (held.length) covered++;
        if (
          bids[g].full.some((pair) =>
            [...pair].every((x) => held.includes(Number(x))),
          )
        )
          full.push(g);
      }
      get("scorecard").textContent = invalid.length
        ? invalid.join(" · ")
        : covered +
          " groups served   /   " +
          full.length +
          " full   /   Fairness " +
          (full
            .map((g) => label(g) + " (" + bids[g].shortfalls + ")")
            .join(" + ") || "none") +
          " = " +
          full.reduce((s, g) => s + bids[g].shortfalls, 0);
    }
    function advance() {
      const msg = c.lab.messages[turn++];
      const li = document.createElement("li");
      li.textContent = label(msg.speaker) + " · " + msg.text;
      get("conversation").append(li);
      get("conversation").scrollTop = get("conversation").scrollHeight;
      if (turn === c.lab.messages.length) {
        get("moreTalk").disabled = true;
        get("settle").disabled = true;
        if (c.lab.accepted) {
          plan.splice(0, 6, ...c.lab.schedule);
          draw();
        }
      }
    }
    get("agree").onclick = () => {
      turn = 0;
      get("round").hidden = false;
      get("conversation").replaceChildren();
      get("moreTalk").disabled = get("settle").disabled = false;
      get("agree").textContent = "Replay starting proposal";
      plan.splice(0, 6, ...c.lab.initial);
      draw();
      advance();
      get("round").scrollIntoView({ block: "nearest" });
    };
    get("moreTalk").onclick = advance;
    get("settle").onclick = () => {
      while (turn < c.lab.messages.length) advance();
    };
    draw();
  }
  const labs = { press, memory, evidence: water, cameras: camera, gpu };
  let cleanup;
  function mount(root, episode, step, choose) {
    cleanup?.();
    const events = episode.stages.slice(0, step + 1).flatMap((s) => s.events);
    const by = Object.fromEntries(events.map((e) => [e.id, e]));
    const { lab, trace } = episode.stages[step];
    cleanup = labs[episode.world]?.(root, {
      episode,
      step,
      choose,
      events,
      by,
      lab,
      sources: trace.sources,
      hypotheses: trace.hypotheses,
      actions: trace.hypotheses.map((x) => x.action),
    });
  }
  return { mount };
})();
