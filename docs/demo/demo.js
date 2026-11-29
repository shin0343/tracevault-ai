"use strict";

const get = id => document.getElementById(id);
const integer = new Intl.NumberFormat("en-US");
const tiers = {
  raw: { label: "Raw", color: "#37644c" },
  pc1: { label: "PC1", color: "#9eb976" },
  lost: { label: "Omitted", color: "#d8ded1" },
};
const policies = {
  "combined-ring": "Matched ring",
  "adaptive-25": "Adaptive · 25% routine",
  adaptive: "Adaptive · 50% routine",
};

function canvasContext(canvas) {
  const { clientWidth: width, clientHeight: height } = canvas;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const context = canvas.getContext("2d");
  context.scale(ratio, ratio);
  return { context, width, height };
}

function chartBounds(width, height) {
  return { left: 38, top: 14, right: width - 15, bottom: height - 28 };
}

function paintChart(canvas, raw, selected, ceiling) {
  const { context: ctx, width, height } = canvasContext(canvas);
  const { left, top, right, bottom } = chartBounds(width, height);
  const first = raw[0][0];
  const last = raw.at(-1)[0];
  const x = id => left + (id - first) / Math.max(1, last - first) * (right - left);
  const y = latency => bottom - latency / 1e6 / ceiling * (bottom - top);

  ctx.font = "11px ui-monospace, monospace";
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  for (let tick = 0; tick <= 4; tick++) {
    const level = ceiling * tick / 4;
    const gridY = y(level * 1e6);
    ctx.strokeStyle = "#43564a";
    ctx.beginPath();
    ctx.moveTo(left, gridY);
    ctx.lineTo(right, gridY);
    ctx.stroke();
    ctx.fillStyle = "#bdcbbb";
    ctx.fillText(String(level), left - 8, gridY);
  }

  ctx.textAlign = "center";
  for (let i = 0; i < raw.length; i++) {
    const [id] = raw[i];
    if ((width >= 440 && i % 2 === 0) || i === 0 || i === raw.length - 1 || id === selected) {
      ctx.fillStyle = id === selected ? "#d2f786" : "#bdcbbb";
      ctx.fillText(String(id), x(id), bottom + 15);
    }
  }

  const active = raw.find(record => record[0] === selected);
  if (active) {
    ctx.fillStyle = "#d2f78618";
    ctx.fillRect(x(active[0]) - 9, top, 18, bottom - top);
    ctx.strokeStyle = "#d2f78a80";
    ctx.setLineDash([3, 4]);
    ctx.beginPath();
    ctx.moveTo(x(active[0]), top);
    ctx.lineTo(x(active[0]), bottom);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  ctx.strokeStyle = "#d2f786";
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (let i = 0; i < raw.length; i++) {
    const [id, , , , [latency]] = raw[i];
    if (i === 0 || id !== raw[i - 1][0] + 1) ctx.moveTo(x(id), y(latency));
    else ctx.lineTo(x(id), y(latency));
  }
  ctx.stroke();

  for (const [id, , trigger, , [latency]] of raw) {
    const highlighted = id === selected;
    if (!trigger && !highlighted) continue;
    ctx.beginPath();
    ctx.arc(x(id), y(latency), highlighted ? 5.5 : 3, 0, Math.PI * 2);
    ctx.fillStyle = highlighted ? "#f5ffd9" : "#d2f786";
    ctx.fill();
  }
}

function paintStrip(canvas, events, selected) {
  const { context: ctx, width, height } = canvasContext(canvas);
  const scale = width / events.length;
  for (const [id, , trigger, tier] of events) {
    const left = Math.floor(id * scale);
    const right = Math.ceil((id + 1) * scale);
    ctx.fillStyle = tiers[tier].color;
    ctx.fillRect(left, 0, right - left, height);
    if (trigger) {
      ctx.fillStyle = "#19331f";
      ctx.fillRect(left, 0, right - left, 4);
    }
  }
  const cursor = Math.min(width - 2, Math.max(0, (selected + .5) * scale - 1));
  ctx.fillStyle = "#fff";
  ctx.fillRect(cursor - 1, 0, 4, height);
  ctx.fillStyle = "#19231d";
  ctx.fillRect(cursor, 0, 2, height);
}

function renderValues(items) {
  get("values").replaceChildren(...items.map(([label, value]) => {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = value;
    row.append(term, detail);
    return row;
  }));
}

function renderBenchmark(holdout) {
  get("budget").textContent = integer.format(holdout.capBytes) + " bytes";
  get("experiment").textContent =
    `Separate QNX holdout with ${holdout.faultRuns} fault runs at the same complete-file cap.`;
  for (const { policy, raw, expected, pc1 } of holdout.policies) {
    const row = get("comparison").insertRow();
    if (policy === "adaptive-25") row.className = "featured";
    for (const value of [policies[policy], `${raw}/${expected}`, integer.format(pc1)]) {
      row.insertCell().textContent = value;
    }
  }
}

function explorer({ capture, weights, holdout }) {
  const storedById = new Map(capture.events.map(record => [record[0], record]));
  const events = Array.from({ length: capture.expected }, (_, id) =>
    storedById.get(id) ?? [id, null, 0, "lost", []]);
  const raw = events.filter(record => record[3] === "raw");
  const peak = raw.reduce((best, record) => record[4][0] > best[4][0] ? record : best);
  const maxLatency = peak[4][0] / 1e6;
  const ceiling = Math.max(1, Math.ceil(maxLatency));
  const counts = { raw: 0, pc1: 0, lost: 0 };
  for (const record of events) counts[record[3]]++;
  if (counts.lost !== capture.discarded) throw new Error("Incomplete archive export");

  const chart = get("chart");
  const strip = get("strip");
  const slider = get("event");
  const replay = get("replay");
  const result = get("replay-result");
  const filters = [...document.querySelectorAll("[data-filter]")];
  let selected = peak;
  let selection = events;

  function paint() {
    paintChart(chart, raw, selected[0], ceiling);
    paintStrip(strip, events, selected[0]);
  }

  function select(index) {
    selected = selection[index];
    const [id, time, trigger, tier, values] = selected;
    slider.value = index;
    slider.setAttribute("aria-valuetext", `Event ${id}, ${tiers[tier].label}`);
    get("previous").disabled = index === 0;
    get("next").disabled = index === selection.length - 1;
    get("event-id").textContent = "#" + id;
    get("event-time").textContent = time === null ? "" : (time / 1e6).toFixed(3) + " ms since start";
    get("tier").textContent = tiers[tier].label;
    get("tier").dataset.tier = tier;
    replay.disabled = tier !== "raw";

    if (tier === "raw") {
      const [latency, x, y, probability] = values;
      renderValues([
        ["Latency", (latency / 1e6).toFixed(4) + " ms"],
        ["Original sensor inputs", `${x.toFixed(6)}, ${y.toFixed(6)}`],
        ["Stored probability", probability.toFixed(9)],
      ]);
      result.textContent = trigger ? "Delay trigger in the recorded workload." : "";
    } else if (tier === "pc1") {
      renderValues([
        ["Reconstructed inputs", values.map(value => value.toFixed(6)).join(", ")],
        ["Stored probability", "Unavailable"],
      ]);
      result.textContent = "PC1 reconstructs approximate inputs. Exact replay requires a raw event.";
    } else {
      renderValues([["Payload", "Discarded by retention policy"]]);
      result.textContent = "Choose a raw event to replay its prediction.";
    }
    paint();
  }

  function filter(tier, preferredId = selected[0]) {
    selection = tier === "all" ? events : events.filter(record => record[3] === tier);
    for (const button of filters) {
      button.setAttribute("aria-pressed", String(tier === button.dataset.filter));
    }
    slider.max = selection.length - 1;
    select(Math.max(0, selection.findIndex(record => record[0] === preferredId)));
  }

  get("peak").textContent = maxLatency.toFixed(2) + " ms";
  get("window").textContent = `Events ${raw[0][0]}–${raw.at(-1)[0]} · latency in ms`;
  get("archive-summary").textContent =
    `${integer.format(capture.expected)} source events · ${integer.format(capture.archiveBytes)}-byte archive · CRC verified`;
  for (const [tier, count] of Object.entries(counts)) {
    get(tier + "-count").textContent = tiers[tier].label + " " + integer.format(count);
  }
  renderBenchmark(holdout);

  for (const button of filters) {
    button.disabled = button.dataset.filter !== "all" && !counts[button.dataset.filter];
    button.addEventListener("click", () => filter(button.dataset.filter));
  }
  slider.addEventListener("input", () => select(Number(slider.value)));
  get("previous").addEventListener("click", () => select(Number(slider.value) - 1));
  get("next").addEventListener("click", () => select(Number(slider.value) + 1));
  get("jump").addEventListener("click", () => {
    filter("raw", peak[0]);
    const heading = get("inspector-title");
    heading.focus({ preventScroll: true });
    heading.scrollIntoView({ block: "nearest" });
  });
  strip.addEventListener("click", event => {
    const offset = event.clientX - strip.getBoundingClientRect().left - strip.clientLeft;
    const index = Math.floor(offset / strip.clientWidth * events.length);
    filter("all", Math.max(0, Math.min(events.length - 1, index)));
  });
  chart.addEventListener("click", event => {
    const { left } = chart.getBoundingClientRect();
    const bounds = chartBounds(chart.clientWidth, chart.clientHeight);
    const fraction = (event.clientX - left - bounds.left) / (bounds.right - bounds.left);
    const target = raw[0][0] + fraction * (raw.at(-1)[0] - raw[0][0]);
    const nearest = raw.reduce((best, record) =>
      Math.abs(record[0] - target) < Math.abs(best[0] - target) ? record : best);
    filter("raw", nearest[0]);
  });
  replay.addEventListener("click", () => {
    const [, x, y, stored] = selected[4];
    const probability = 1 / (1 + Math.exp(-(weights[0] * x + weights[1] * y + weights[2])));
    const error = Math.abs(probability - stored);
    const match = document.createElement("strong");
    match.textContent = error < 1e-12 ? "Prediction matched." : "Prediction differs.";
    result.replaceChildren(match, ` Replayed ${probability.toFixed(9)} · absolute error ${error.toExponential(2)}`);
  });

  get("explorer").hidden = false;
  get("load-status").hidden = true;
  filter("all");
  const observer = new ResizeObserver(paint);
  observer.observe(chart);
  observer.observe(strip);
}

fetch("recording.json")
  .then(response => {
    if (!response.ok) throw new Error("Recording unavailable");
    return response.json();
  })
  .then(explorer)
  .catch(() => {
    get("explorer").hidden = true;
    get("load-status").hidden = false;
    get("load-status").textContent = "The recording could not be opened. Reload the page to try again.";
    get("load-status").classList.add("error");
  });
