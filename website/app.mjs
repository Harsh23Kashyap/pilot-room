import {
  selectors,
  names,
  record,
  location as pointAt,
  snapshot,
} from "./engine.mjs";
const $ = (id) => document.getElementById(id),
  ids = [
    "room",
    "budget",
    "selector",
    "estimator",
    "gain",
    "phase",
    "noise",
    "seed",
  ],
  cache = new Map();
let room,
  records,
  state,
  index = 0,
  request = 0,
  note = "",
  previousNote = null,
  pulseTimer;
const fmt = (x) => Number(x).toPrecision(5),
  complex = (z) =>
    `${fmt(z[0])} ${z[1] < 0 ? "−" : "+"} ${fmt(Math.abs(z[1]))}i`;
try {
  note = localStorage.getItem("pilot-room-note") || "";
  if (localStorage.getItem("pilot-room-dark") === "true")
    document.body.classList.add("dark");
} catch {}
$("theme").setAttribute(
  "aria-pressed",
  String(document.body.classList.contains("dark")),
);
const params = new URLSearchParams(location.search);
for (const id of ids) {
  const value = params.get(id);
  if (value && Array.from($(id).options).some((o) => o.value === value))
    $(id).value = value;
}
if (params.has("point")) index = Math.max(0, Number(params.get("point")) || 0);
function read() {
  return {
    room: $("room").value,
    budget: +$("budget").value,
    selector: $("selector").value,
    estimator: $("estimator").value,
    gain: +$("gain").value,
    phase: +$("phase").value,
    noisy: $("noise").value === "1",
    seed: +$("seed").value,
    index,
  };
}
async function get(path) {
  if (!cache.has(path)) {
    const promise = fetch(path)
      .then((r) => {
        if (!r.ok) throw Error(`HTTP ${r.status}`);
        return r.json();
      })
      .catch((e) => {
        cache.delete(path);
        throw e;
      });
    cache.set(path, promise);
  }
  return cache.get(path);
}
function url() {
  const p = new URLSearchParams();
  for (const id of ids) p.set(id, $(id).value);
  p.set("point", String(index));
  history.replaceState(null, "", `${location.pathname}?${p}#desk`);
}
function syncNote() {
  $("note-preview").textContent = note || "No note yet.";
  $("undo").disabled = previousNote === null;
}
function stopPulse() {
  clearTimeout(pulseTimer);
  $("map").classList.remove("trace");
}
async function load() {
  const token = ++request;
  stopPulse();
  state = read();
  $("workspace").hidden = true;
  $("retry").hidden = true;
  $("status").textContent = "Loading saved measurements…";
  $("pulse").disabled = true;
  try {
    const [r, rows] = await Promise.all([
      get(`data/${state.room}.json`),
      get(
        `data/${state.room}-${state.gain}-${state.phase}-${Number(state.noisy)}.json`,
      ),
    ]);
    if (token !== request) return;
    room = r;
    records = rows;
    const test = room.rows.filter((x) => x.partition === "test");
    index = Math.min(index, test.length - 1);
    $("point").replaceChildren(
      ...test.map((p, i) => new Option(`Receiver ${p.id}`, i)),
    );
    $("workspace").hidden = false;
    $("pulse").disabled = false;
    render();
    $("status").textContent =
      `Loaded ${room.environment}: ${test.length} test locations. Displaying one fixed noise draw.`;
  } catch (e) {
    if (token !== request) return;
    $("status").textContent =
      `Measurements could not load (${e.message}). No comparison is displayed.`;
    $("retry").hidden = false;
  }
}
function render() {
  state = read();
  const row = record(records, state);
  if (!row) throw Error("Recorded comparison unavailable");
  const test = room.rows.filter((x) => x.partition === "test"),
    chosen = pointAt(room, row, index);
  $("point").value = index;
  $("point-id").textContent = `Receiver ${chosen.point.id}`;
  $("counts").textContent =
    `${room.pool_order.length} candidates / ${row.pilot_ids.length} pilots`;
  $("budget").disabled = $("selector").disabled = state.estimator === "raw";
  $("prev").disabled = index === 0;
  $("next").disabled = index === test.length - 1;
  drawMap(row, chosen);
  drawPhasor(chosen);
  drawBars();
  $("location").textContent =
    `Position: ${chosen.point.position.map(fmt).join(", ")} metres · XY projection; height is not shown.`;
  $("values").innerHTML =
    `<dt>Target</dt><dd>${complex(chosen.target)}</dd><dt>Calibrated</dt><dd>${complex(chosen.calibrated)}</dd><dt>Raw model</dt><dd>${complex(chosen.raw)}</dd><dt>Squared error</dt><dd>${fmt(chosen.squared_error)}</dd><dt>Fitted coefficient</dt><dd>${complex(row.alpha)}</dd>`;
  syncNote();
  url();
}
function drawMap(row, chosen) {
  const rows = room.rows,
    xs = rows.map((r) => r.position[0]),
    ys = rows.map((r) => r.position[1]),
    xmin = Math.min(...xs),
    xmax = Math.max(...xs),
    ymin = Math.min(...ys),
    ymax = Math.max(...ys),
    scale = Math.min(550 / (xmax - xmin || 1), 325 / (ymax - ymin || 1)),
    x = (x) => 320 + (x - (xmin + xmax) / 2) * scale,
    y = (y) => 200 - (y - (ymin + ymax) / 2) * scale,
    pilots = new Set(row.pilot_ids);
  let content =
    "<title>Receiver coordinates and selected calibration pilots</title>";
  for (let i = 0; i < 5; i++) {
    const xx = 50 + i * 135,
      yy = 35 + i * 80;
    content += `<path class="grid" d="M${xx} 25V370 M40 ${yy}H600"/>`;
  }
  content +=
    '<text x="45" y="400">X / metres</text><text x="45" y="18">Y / metres</text>';
  for (const r of rows) {
    const selected = r.id === chosen.point.id,
      cl = selected
        ? "selected-point"
        : pilots.has(r.id)
          ? "pilot-point"
          : r.partition === "test"
            ? "test-point"
            : "pool";
    content += `<circle class="${cl}" cx="${x(r.position[0])}" cy="${y(r.position[1])}" r="${selected ? 7 : pilots.has(r.id) ? 6 : r.partition === "test" ? 4 : 3}" ${r.partition === "test" ? `data-index="${rows.filter((z) => z.partition === "test").findIndex((z) => z.id === r.id)}"` : ""}><title>Receiver ${r.id}: ${selected ? "selected test" : pilots.has(r.id) ? "pilot" : r.partition}</title></circle>`;
  }
  $("map").innerHTML = content;
}
function drawPhasor(c) {
  const max = Math.max(
      ...[c.raw, c.target, c.calibrated].map((z) => Math.hypot(...z)),
      1e-15,
    ),
    scale = 120 / max;
  let text =
    '<title>Raw, calibrated and target complex channel amplitudes</title><path class="axis" d="M35 170H365 M200 20V320"/><circle class="grid" fill="none" cx="200" cy="170" r="120"/><circle class="grid" fill="none" cx="200" cy="170" r="60"/><text x="320" y="190">Real</text><text x="210" y="30">Imaginary</text>';
  for (const [key, cl] of [
    ["target", "target"],
    ["raw", "raw"],
    ["calibrated", "calibrated"],
  ]) {
    const z = c[key],
      x = 200 + z[0] * scale,
      y = 170 - z[1] * scale;
    text += `<path class="${cl}-vector" d="M200 170L${x} ${y}"/><circle class="${cl === "raw" ? "tip" : cl === "target" ? "test-point" : "pilot-point"}" cx="${x}" cy="${y}" r="4"/>`;
  }
  text += `<text x="40" y="330">Outer radius: ${fmt(max)}</text>`;
  $("phasor").innerHTML = text;
}
function drawBars() {
  const rows = (state.estimator === "raw" ? ["none"] : selectors).map((s) =>
    record(records, state, s),
  );
  const max = Math.max(...rows.map((r) => r.nmse), 1e-15);
  let text = "<title>Test NMSE for each calibration strategy</title>";
  rows.forEach((r, i) => {
    const y = 25 + i * 55;
    text += `<text x="0" y="${y + 15}">${names[r.selector]}</text><rect x="150" y="${y}" width="${(320 * r.nmse) / max}" height="24" fill="${r.selector === state.selector || state.estimator === "raw" ? "var(--pilot)" : "var(--test)"}"/><text x="485" y="${y + 16}">${fmt(r.nmse)}</text>`;
  });
  $("bars").innerHTML = text;
  $("metrics").innerHTML = rows
    .map(
      (r) =>
        `<tr><th scope="row">${names[r.selector]}</th><td>${r.nmse.toPrecision(9)}</td></tr>`,
    )
    .join("");
}
for (const id of ids)
  $(id).addEventListener("change", () => {
    if (["room", "gain", "phase", "noise"].includes(id)) {
      if (id === "room") index = 0;
      load();
    } else if (room && records && !$("workspace").hidden) {
      stopPulse();
      render();
    }
  });
$("point").addEventListener("change", () => {
  index = +$("point").value;
  render();
});
$("map").addEventListener("click", (e) => {
  const target = e.target.closest("[data-index]");
  if (target) {
    index = +target.dataset.index;
    render();
  }
});
$("prev").onclick = () => {
  index = Math.max(0, index - 1);
  render();
};
$("next").onclick = () => {
  index = Math.min(room.test_order.length - 1, index + 1);
  render();
};
$("retry").onclick = load;
$("pulse").onclick = () => {
  stopPulse();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    $("status").textContent =
      "Pilot positions are shown without animation because reduced motion is enabled.";
    return;
  }
  $("map").classList.add("trace");
  pulseTimer = setTimeout(stopPulse, 1500);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stopPulse();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stopPulse();
}).observe($("map"));
$("theme").onclick = () => {
  const dark = document.body.classList.toggle("dark");
  $("theme").setAttribute("aria-pressed", String(dark));
  try {
    localStorage.setItem("pilot-room-dark", String(dark));
  } catch {}
};
$("edit").onclick = () => {
  $("note").value = note;
  $("storage-status").textContent = "";
  $("editor").showModal();
  $("note").focus();
};
$("save").onclick = () => {
  previousNote = note;
  note = $("note").value;
  try {
    localStorage.setItem("pilot-room-note", note);
    $("editor").close();
  } catch {
    $("status").textContent =
      "Browser storage is unavailable. Your note remains in this tab and can be exported.";
    $("editor").close();
  }
  syncNote();
};
$("undo").onclick = () => {
  if (previousNote === null) return;
  const old = note;
  note = previousNote;
  previousNote = old;
  try {
    localStorage.setItem("pilot-room-note", note);
  } catch {}
  syncNote();
};
$("export").onclick = () => {
  const body = snapshot(room, records, read(), note),
    blob = new Blob([JSON.stringify(body, null, 2) + "\n"], {
      type: "application/json",
    }),
    href = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = href;
  a.download = `pilot-room-${state.room}-receiver-${body.selected_location.point.id}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
  $("status").textContent =
    "Comparison exported with exact saved coefficients, test errors, your note and study limits.";
};
syncNote();
load();
