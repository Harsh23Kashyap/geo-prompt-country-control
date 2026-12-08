import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Method = "default" | "country_in_prompt" | "country_llm" | "country_in_prompt_llm" | "shuffled";
interface Case { id: string; region: string; country: string; swapped_country: string; label: string; right_side: "correct" | "swapped"; pred: Record<Method, string> }
interface GeoData extends StudyData { totals: Record<Method, number>; n_images: number; cases: Case[] }

const PREFS_KEY = "geoknowledge-prompts-bench";
const SAVED_CASE = "5d4bee7dcf0b3a0f3f3517be";
const METHOD_NAMES: Record<Method, string> = {
  default: "Default prompt",
  country_in_prompt: "CountryInPrompt",
  country_llm: "CountryLLM",
  country_in_prompt_llm: "CountryInPrompt+LLM, own country",
  shuffled: "CountryInPrompt+LLM, swapped country",
};
const ORDER: Method[] = ["default", "country_in_prompt", "country_llm", "country_in_prompt_llm", "shuffled"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function el(tag: string, cls = "", text = ""): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

function mark(pred: string, truth: string): HTMLElement {
  const right = pred === truth;
  return el("span", right ? "mark-right" : "mark-wrong", right ? "right" : "wrong");
}

function stamp(kind: "own" | "swap", country: string, pred: string, truth: string): HTMLElement {
  const s = el("div", kind === "own" ? "stamp" : "stamp swap");
  s.append(el("span", "tag", kind === "own" ? `Own country: ${country}` : `Swapped country: ${country}`));
  const p = el("span", "pred", `Predicted ${pred}, `);
  p.append(mark(pred, truth));
  s.append(p);
  return s;
}

function caseCard(c: Case, heading: "h3" | "h4" = "h3"): HTMLElement {
  const card = el("article", "card");
  card.append(el(heading, "", `${c.label}, ${c.country}`));
  card.append(el("p", "muted mono", `Dollar Street image ${c.id}, ${c.region}`));
  card.append(el("p", "truth", `True class: ${c.label}`));
  const stamps = el("div", "stamps");
  stamps.append(stamp("own", c.country, c.pred.country_in_prompt_llm, c.label), stamp("swap", c.swapped_country, c.pred.shuffled, c.label));
  card.append(stamps);
  const dl = el("dl", "preds pair-list");
  for (const m of ["default", "country_in_prompt", "country_llm"] as Method[]) {
    dl.append(el("dt", "", METHOD_NAMES[m]));
    const dd = el("dd", "", `${c.pred[m]}, `);
    dd.append(mark(c.pred[m], c.label));
    dl.append(dd);
  }
  card.append(dl);
  return card;
}

function chart(data: GeoData): HTMLElement {
  const vals = ORDER.map((m) => data.totals[m]);
  const lo = Math.floor(Math.min(...vals)) - 0.5, hi = Math.ceil(Math.max(...vals)) + 0.5;
  const list = el("ul", "dots");
  for (const m of ORDER) {
    const li = el("li", "dot-row");
    li.append(el("span", "dot-label", METHOD_NAMES[m]));
    const track = el("span", "dot-track");
    track.setAttribute("aria-hidden", "true");
    const dot = el("span", m === "country_in_prompt_llm" ? "dot own" : m === "shuffled" ? "dot swap" : "dot");
    dot.style.left = `${((data.totals[m] - lo) / (hi - lo)) * 100}%`;
    track.append(dot);
    li.append(track, el("span", "dot-val", `${data.totals[m].toFixed(1)}%`));
    list.append(li);
  }
  return list;
}

function render(data: GeoData): void {
  const byId = new Map(data.cases.map((c) => [c.id, c]));
  const saved = byId.get(SAVED_CASE) ?? data.cases[0];
  const savedBox = $("#saved-case");
  savedBox.replaceChildren(caseCard(saved, "h3"));
  savedBox.append(el("p", "muted", "Here only the own-country prompt set got the class right. The bench holds the other images where the two disagree, including those that went the other way."));

  const prefs = readPrefs(PREFS_KEY, { region: "", side: "" });
  const fRegion = $<HTMLSelectElement>("#f-region"), fSide = $<HTMLSelectElement>("#f-side");
  if ([...fRegion.options].some((o) => o.value === prefs.region)) fRegion.value = String(prefs.region);
  if ([...fSide.options].some((o) => o.value === prefs.side)) fSide.value = String(prefs.side);

  const list = $("#case-list"), detail = $("#case-detail"), count = $("#list-count");
  const note: string[] = [];
  let shown: Case[] = [];
  let current: Case = saved;

  const select = (c: Case) => {
    current = c;
    detail.replaceChildren(caseCard(c, "h3"));
    list.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === c.id)));
    $("#add-note").textContent = note.includes(c.id) ? "Remove this image from the note" : "Add this image to the note";
  };

  const fill = () => {
    shown = data.cases.filter((c) => (!fRegion.value || c.region === fRegion.value) && (!fSide.value || c.right_side === fSide.value));
    count.textContent = `${shown.length} images match`;
    list.replaceChildren(...shown.map((c) => {
      const li = el("li");
      const b = el("button") as HTMLButtonElement;
      b.type = "button";
      b.dataset.id = c.id;
      b.append(el("span", "", `${c.label}, ${c.country}`), el("span", "sub", c.right_side === "correct" ? "Right only with own country" : "Right only with swapped country"));
      b.addEventListener("click", () => select(c));
      li.append(b);
      return li;
    }));
    if (shown.length) select(shown.includes(current) ? current : shown[0]);
    else detail.replaceChildren(el("p", "muted", "No image matches these filters."));
    writePrefs(PREFS_KEY, { region: fRegion.value, side: fSide.value });
    setupPlayback();
  };

  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), playstate = $("#playstate");
  let pb = new Playback(1, 1500, () => {}, () => {});
  function setupPlayback() {
    pb.pause();
    pb = new Playback(Math.max(shown.length, 1), 1500, (i) => { if (shown[i]) select(shown[i]); }, (s) => {
      playstate.textContent = s;
      pause.hidden = s !== "playing";
      play.hidden = s === "playing" || reducedMotion.matches;
    });
    pause.hidden = true;
    play.hidden = reducedMotion.matches;
    playstate.textContent = "paused";
  }
  play.addEventListener("click", () => { pb.jump(Math.max(0, shown.indexOf(current))); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  reducedMotion.addEventListener("change", () => setupPlayback());

  const exportBtn = $<HTMLButtonElement>("#export"), noteState = $("#note-state");
  const updateNote = () => {
    exportBtn.disabled = note.length === 0;
    noteState.textContent = note.length ? `${note.length} image${note.length === 1 ? "" : "s"} in the note` : "The note is empty. Add at least one image to export.";
  };
  $("#add-note").addEventListener("click", () => {
    const i = note.indexOf(current.id);
    if (i >= 0) note.splice(i, 1); else note.push(current.id);
    updateNote();
    select(current);
  });
  exportBtn.addEventListener("click", () => {
    const images = note.map((id) => byId.get(id)!);
    downloadJson("geoknowledge-prompts-note.json", { images }, data, ["C1", "C2", "C3", "C16"]);
  });

  fRegion.addEventListener("change", fill);
  fSide.addEventListener("change", fill);
  fill();
  updateNote();
  $("#chart").replaceChildren(chart(data));
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as GeoData;
    if (!Array.isArray(data.cases) || !data.totals) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: ${data.cases.length} images on the bench`;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
