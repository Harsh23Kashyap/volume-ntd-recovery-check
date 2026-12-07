import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Trial {
  density: number; trial: number; restarts: number;
  logdet_true: number[]; logdet_est: number[]; rel_fro: number[];
  true_zero_min: number[]; est_near_zero_min: number[]; success: boolean;
}
interface Cell { density: number; restarts: number; success: number; trials: number }
interface Fig3 { density: string; reading: string }
type Data = StudyData & { trials: Trial[]; cells: Cell[]; paper_fig3: Fig3[] };

const PREFS_KEY = "ntd-volume-bench";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const footer = document.querySelector<HTMLElement>("footer")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmtD = (d: number) => d.toFixed(2);
const fmtV = (v: number) => v.toFixed(3);
const fmtE = (v: number) => v.toExponential(1);
let playback: Playback | undefined;

function claimText(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

// One number line per mode: hollow ring for the true factor, solid mark and gap segment for the returned one.
// Values sit in the table under the rule so they grow with the page text.
function volumeRule(t: Trial, label: string): HTMLElement {
  const all = [...t.logdet_true, ...t.logdet_est];
  const lo = Math.min(...all), hi = Math.max(...all);
  const pad = Math.max((hi - lo) * 0.12, 0.02);
  const W = 420, left = 64, right = 16, rowH = 40;
  const x = (v: number) => left + ((v - (lo - pad)) / (hi - lo + 2 * pad)) * (W - left - right);
  const svg = el("svg", { viewBox: `0 0 ${W} ${rowH * 3}`, role: "img", class: "rule" });
  const parts = t.logdet_true.map((tv, i) => {
    const ev = t.logdet_est[i];
    const rel = ev > tv + 1e-9 ? "larger than" : ev < tv - 1e-9 ? "smaller than" : "equal to";
    return `mode ${i + 1}: returned ${fmtV(ev)}, ${rel} the true ${fmtV(tv)}`;
  });
  svg.setAttribute("aria-label", `${label}. Log-volume by mode, ${parts.join("; ")}.`);
  t.logdet_true.forEach((tv, i) => {
    const ev = t.logdet_est[i];
    const y = 20 + i * rowH;
    svg.append(el("text", { x: 0, y: y + 5, class: "rule-label" }, `Mode ${i + 1}`));
    svg.append(el("line", { x1: left, x2: W - right, y1: y, y2: y, class: "rule-axis" }));
    svg.append(el("line", { x1: x(tv), x2: x(ev), y1: y, y2: y, class: "rule-gap" }));
    svg.append(el("circle", { cx: x(tv), cy: y, r: 7, class: "rule-true" }));
    svg.append(el("rect", { x: x(ev) - 4, y: y - 9, width: 8, height: 18, class: "rule-est" }));
  });
  const table = document.createElement("table");
  table.className = "data-table rule-table";
  table.innerHTML = "<thead><tr><th scope='col'>Mode</th><th scope='col'>True log-volume</th><th scope='col'>Returned</th></tr></thead>";
  const body = document.createElement("tbody");
  t.logdet_true.forEach((tv, i) => {
    const tr = document.createElement("tr");
    for (const v of [String(i + 1), fmtV(tv), fmtV(t.logdet_est[i])]) { const td = document.createElement("td"); td.textContent = v; tr.append(td); }
    body.append(tr);
  });
  table.append(body);
  const wrap = document.createElement("div");
  const region = document.createElement("div");
  region.className = "scroll-region";
  region.setAttribute("role", "region");
  region.setAttribute("aria-label", `${label}, values`);
  region.tabIndex = 0;
  region.append(table);
  wrap.append(svg, region);
  return wrap;
}

function chart(data: Data): SVGSVGElement {
  const single = data.cells.filter((c) => c.restarts === 1).sort((a, b) => a.density - b.density);
  const W = 640, H = 300, L = 56, R = 24, T = 24, B = 48;
  const xs = (i: number) => L + (i + 0.5) * ((W - L - R) / single.length);
  const ys = (p: number) => T + (1 - p) * (H - T - B);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", class: "chart",
    "aria-label": "Success share by density. Our per-column zero runs fall from near full success at density 0.70 to none from 0.85 up; the paper's Fig. 3 readings stay at or near 1.0 through 0.90. The table below lists every value." });
  for (const p of [0, 1]) {
    svg.append(el("line", { x1: L, x2: W - R, y1: ys(p), y2: ys(p), class: "grid" }));
    svg.append(el("text", { x: L - 10, y: ys(p) + 4, "text-anchor": "end", class: "tick" }, p === 0 ? "0" : "1.0"));
  }
  single.forEach((c, i) => {
    const cx = xs(i);
    svg.append(el("text", { x: cx, y: H - B + 22, "text-anchor": "middle", class: "tick" }, fmtD(c.density)));
    const paper = data.paper_fig3.find((p) => Number(p.density) === c.density);
    if (paper) {
      const val = Number(paper.reading.replace("about ", ""));
      svg.append(el("circle", { cx, cy: ys(val), r: 9, class: "paper-ring" }));
    }
    const y = ys(c.success / c.trials);
    svg.append(el("circle", { cx, cy: y, r: 6, class: "ours-dot" }));
    svg.append(el("text", { x: cx, y: y < T + 40 ? y + 26 : y - 14, "text-anchor": "middle", class: "dot-label" }, `${c.success} of ${c.trials}`));
  });
  svg.append(el("text", { x: L, y: H - 6, class: "legend" }, "Solid dot: ours, one start. Ring: paper, Fig. 3."));
  return svg;
}

function fillTable(data: Data): void {
  const body = $("#chart-table tbody");
  body.textContent = "";
  for (const c of data.cells.filter((x) => x.restarts === 1).sort((a, b) => a.density - b.density)) {
    const tr = document.createElement("tr");
    const paper = data.paper_fig3.find((p) => Number(p.density) === c.density);
    for (const v of [fmtD(c.density), `${c.success} of ${c.trials}`, paper ? paper.reading : "not shown"]) {
      const td = document.createElement("td");
      td.textContent = v;
      tr.append(td);
    }
    body.append(tr);
  }
}

function render(data: Data): void {
  const text = (sel: string, id: string) => { $(sel).textContent = claimText(data, id); };
  text("#lead-primary", "C1"); text("#lead-control", "C5");
  text("#ours-checks", "C9"); text("#ours-rerun", "C10");
  text("#c-primary", "C1"); text("#c-sides", "C2"); text("#c-high", "C3");
  text("#c-count", "C4"); text("#c-cert", "C6"); text("#c-restart", "C5");
  text("#c-bern", "C8"); text("#c-paper", "C7"); text("#d-primary", "C6"); text("#d-limits", "C11");

  const list = $("#claim-list");
  list.textContent = "";
  for (const c of data.claims) {
    const li = document.createElement("li");
    const tag = document.createElement("span");
    tag.className = "claim-id";
    tag.textContent = `${c.id}, ${(c as { label?: string }).label ?? ""}`;
    li.append(tag, document.createTextNode(` ${c.text}`));
    list.append(li);
  }

  const featured = data.trials.find((t) => t.density === 0.8 && t.restarts === 1 && !t.success)!;
  $("#lead-caption").textContent = `One saved trial: density ${fmtD(featured.density)}, trial ${featured.trial}, one start, not recovered`;
  $("#lead-rule").replaceChildren(volumeRule(featured, "Saved trial at density " + fmtD(featured.density)));

  $("#chart").replaceChildren(chart(data));
  fillTable(data);
  bench(data);
}

function bench(data: Data): void {
  const densities = [...new Set(data.trials.filter((t) => t.restarts === 1).map((t) => t.density))].sort();
  const prefs = readPrefs(PREFS_KEY, { density: 0.8, trial: -1, compare: "none" });
  let density = densities.includes(prefs.density) ? prefs.density : 0.8;
  let compare = prefs.compare === "restarts" ? "restarts" : "none";
  const trialSelect = $<HTMLSelectElement>("#trial-select");
  const compareSelect = $<HTMLSelectElement>("#compare");
  const buttons = $("#density-buttons");
  buttons.textContent = "";
  for (const d of densities) {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.density = fmtD(d);
    b.textContent = fmtD(d);
    b.addEventListener("click", () => { playback?.pause(); setDensity(d, -1); });
    buttons.append(b);
  }

  const hasRestarts = (d: number) => data.trials.some((t) => t.density === d && t.restarts === 10);

  function setDensity(d: number, trial: number): void {
    density = d;
    buttons.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.density === fmtD(d))));
    const rows = data.trials.filter((t) => t.density === d && t.restarts === 1);
    trialSelect.textContent = "";
    for (const t of rows) {
      const o = document.createElement("option");
      o.value = String(t.trial);
      o.textContent = `Trial ${t.trial}, ${t.success ? "recovered" : "not recovered"}`;
      trialSelect.append(o);
    }
    const firstFail = rows.find((t) => !t.success) ?? rows[0];
    trialSelect.value = String(rows.some((t) => t.trial === trial) ? trial : firstFail.trial);
    const restartOption = compareSelect.querySelector<HTMLOptionElement>("option[value=restarts]")!;
    restartOption.disabled = !hasRestarts(d);
    compareSelect.value = hasRestarts(d) ? compare : "none";
    show();
  }

  function current(): { one: Trial; ten: Trial | undefined } {
    const n = Number(trialSelect.value);
    const one = data.trials.find((t) => t.density === density && t.restarts === 1 && t.trial === n)!;
    const ten = compareSelect.value === "restarts" ? data.trials.find((t) => t.density === density && t.restarts === 10 && t.trial === n) : undefined;
    return { one, ten };
  }

  function facts(t: Trial): [string, string][] {
    const larger = t.logdet_est.filter((v, i) => v > t.logdet_true[i] + 1e-9).length;
    return [
      ["Recovered all three factors", t.success ? "yes" : "no"],
      ["Modes where the returned log-volume is larger", `${larger} of ${t.logdet_true.length}`],
      ["Largest relative factor error", fmtE(Math.max(...t.rel_fro))],
      ["Fewest zeros in a true column", String(Math.min(...t.true_zero_min))],
      ["Fewest near-zero entries in a returned column", String(Math.min(...t.est_near_zero_min))],
    ];
  }

  function show(): void {
    const { one, ten } = current();
    $("#sheet-title").textContent = `Density ${fmtD(one.density)}, trial ${one.trial}, one start`;
    const larger = one.logdet_est.some((v, i) => v > one.logdet_true[i] + 1e-9);
    $("#sheet-verdict").textContent = one.success
      ? "Recovered: the returned factor matches the truth in every mode."
      : larger
        ? "Not recovered: in at least one mode the returned factor has a larger log-volume than the truth, so the criterion preferred it."
        : "Not recovered, and the returned log-volume is not larger in any mode.";
    $("#sheet-rule").replaceChildren(volumeRule(one, `Density ${fmtD(one.density)}, trial ${one.trial}, one start`));
    const dl = $("#sheet-facts");
    dl.textContent = "";
    for (const [k, v] of facts(one)) {
      const dt = document.createElement("dt"); dt.textContent = k;
      const dd = document.createElement("dd"); dd.textContent = v;
      dl.append(dt, dd);
    }
    const cmp = $("#sheet-compare");
    cmp.textContent = "";
    if (ten) {
      const h = document.createElement("h4");
      h.textContent = `Same trial, 10 restarts per factor: ${ten.success ? "recovered" : "not recovered"}`;
      const same = ten.success === one.success ? "The outcome matches the single start." : "The outcome differs from the single start.";
      const p = document.createElement("p");
      p.textContent = same;
      cmp.append(h, p, volumeRule(ten, `Density ${fmtD(ten.density)}, trial ${ten.trial}, 10 restarts`));
    } else if (!hasRestarts(density)) {
      const p = document.createElement("p");
      p.className = "note";
      p.textContent = "The restart control was run at densities 0.80 and 0.85 only.";
      cmp.append(p);
    }
    writePrefs(PREFS_KEY, { density, trial: one.trial, compare: compareSelect.value });
  }

  trialSelect.addEventListener("change", show);
  compareSelect.addEventListener("change", () => { compare = compareSelect.value; show(); });

  $("#export").onclick = () => {
    const { one, ten } = current();
    const ids = ["C1", "C5", "C6"];
    downloadJson(`ntd-volume-trial-${fmtD(one.density)}-${one.trial}.json`, { kind: "trial-record", trial: one, restart_trial: ten ?? null }, data, ids);
  };

  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $("#playstate");
  const applyMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; $("#reduced-note").hidden = !reducedMotion.matches; };
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
  playback = new Playback(densities.length, 1600, (i) => setDensity(densities[i], -1), (s) => {
    state.textContent = s;
    play.disabled = s === "playing";
    pause.disabled = s !== "playing";
  });
  play.onclick = () => { if (state.textContent === "done") playback!.jump(0); playback!.play(); };
  pause.onclick = () => playback!.pause();

  setDensity(density, prefs.trial);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.trials) || !Array.isArray(data.cells)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    footer.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    footer.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
