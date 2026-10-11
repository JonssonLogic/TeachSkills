#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Read and update course-quiz key-point files (*.keypoints.md).

    python keypoints.py summary PATH [PATH ...]
    python keypoints.py list PATH [PATH ...] [--status approved] [--tag pitfall]
                             [--unused] [--not-used-in TEXT]
    python keypoints.py set FILE --strike 3,7,12 [--approve 1,2] [--approve-rest]
    python keypoints.py use FILE ID "DELIVERABLE#QUESTION" [ID "DELIVERABLE#QUESTION" ...]
    python keypoints.py draw PATH [PATH ...] --n 40 [--seed 1234] [--exclude-used-in TEXT]
    python keypoints.py review-page PATH [PATH ...] --out PAGE.html [--title TEXT]
    python keypoints.py compose-page PATH [PATH ...] --out PAGE.html --title TEXT
                             [--suggest ID,ID,...] [--cap 20]
    python keypoints.py apply PATH [PATH ...] --choices CHOICES.txt   (or --choices - for stdin)

PATH can be a key-point file or a folder (searched recursively for *.keypoints.md).
IDs can be written in full (2026-09-08a-07) or as the number alone (7) within one file.

summary  counts per file: proposed / approved / struck, and how many approved points
         each deliverable has used. Use it to plan proportional exams and fresh draws.
list     one line per point, filtered. --unused: approved points used nowhere yet.
         --not-used-in: approved points not used in deliverables matching TEXT.
set      apply the teacher's pruning. --approve-rest turns every remaining
         'proposed' point into 'approved'.
use      record that a question in a deliverable tests a point (the 'used:' line).
draw     pick N approved points at random, spread over the files in proportion to
         their approved points (exam, practice exam, re-exam). Prints the seed so
         the draw can be repeated.
review-page   step 1, once per source: an HTML page where the teacher reviews the list,
         Behåll / Stryk per point (procedure points start as Stryk), with flags and quotes.
compose-page  step 2, once per quiz: an HTML page over the APPROVED points where the
         teacher picks Ta med / Valfri / Inte nu. It shows where each point has been used
         and marks your suggestion with a star (--suggest).
apply    apply the text from either page's "Kopiera mina val" button. From the review
         page: Stryk -> struck, the rest -> approved (written to the files). From the
         compose page: prints the Ta med / Inte nu / Valfria lists; nothing is written.
         Validates everything first; nothing happens if a number is unknown.

The format is described in the skill's reference/key-points.md.
"""
import argparse
import random
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^###\s+(\S+)\s+[·|]\s+(proposed|approved|struck)\s+[·|]\s+([\w-]+)\s*$")
USED = re.compile(r"^(\s*-\s*used:\s*)(.*)$")
FIELD = re.compile(r"^\s*-\s*(source|book|flag):\s*(.*)$")
STATUSES = ("proposed", "approved", "struck")


def frontmatter(path):
    """The simple 'key: value' lines of a key-point file's frontmatter (no YAML needed)."""
    m = re.match(r"^---\s*\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    meta = {}
    for line in (m.group(1).split("\n") if m else []):
        km = re.match(r"^(\w+):\s*(.*?)\s*(#.*)?$", line)
        if km:
            meta[km.group(1)] = km.group(2).strip().strip('"')
    return meta


def find_files(paths):
    out = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(p.rglob("*.keypoints.md"))
        elif p.is_file():
            out.append(p)
        else:
            print(f"warning: {p} not found", file=sys.stderr)
    return out


def parse(path):
    """Return (lines, points). Each point: id, status, tag, line (index of heading),
    claim (body text), source, book, flag, used (list), used_line (index or None)."""
    lines = path.read_text(encoding="utf-8").split("\n")
    points = []
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m:
            points.append({"id": m.group(1), "status": m.group(2), "tag": m.group(3), "line": i,
                           "claim": "", "source": "", "book": "", "flag": "",
                           "used": [], "used_line": None})
        elif points and line.strip() and not line.startswith("#") and not line.startswith("<!--"):
            p = points[-1]
            um = USED.match(line)
            fm = FIELD.match(line)
            if um:
                p["used_line"] = i
                raw = um.group(2).strip()
                p["used"] = [] if raw in ("", "—", "-") else [u.strip() for u in raw.split(",") if u.strip()]
            elif fm:
                p[fm.group(1)] = fm.group(2).strip()
            elif not line.lstrip().startswith("- "):
                p["claim"] = (p["claim"] + " " + line.strip()).strip()
    return lines, points


def resolve(points, ref):
    """Match '7', '07' or a full ID against the points of one file."""
    ref = ref.strip()
    for p in points:
        if p["id"] == ref:
            return p
    if ref.isdigit():
        hits = [p for p in points if re.search(r"-0*" + str(int(ref)) + r"$", p["id"])]
        if len(hits) == 1:
            return hits[0]
    return None


def problems(points):
    out, seen = [], set()
    for p in points:
        if p["id"] in seen:
            out.append(f"duplicate id {p['id']}")
        seen.add(p["id"])
        if p["used_line"] is None:
            out.append(f"{p['id']} has no '- used:' line")
    return out


def cmd_summary(args):
    files = find_files(args.paths)
    tot = dict.fromkeys(STATUSES, 0)
    usage = {}
    for f in files:
        _, pts = parse(f)
        counts = {s: sum(p["status"] == s for p in pts) for s in STATUSES}
        unused = sum(p["status"] == "approved" and not p["used"] for p in pts)
        for s in STATUSES:
            tot[s] += counts[s]
        for p in pts:
            if p["status"] == "approved":
                for u in p["used"]:
                    d = u.split("#")[0]
                    usage[d] = usage.get(d, 0) + 1
        flags = sum(bool(p["flag"]) for p in pts)
        print(f"{f.name}: {len(pts)} points - {counts['proposed']} proposed, "
              f"{counts['approved']} approved ({unused} unused), {counts['struck']} struck"
              + (f", {flags} flagged" if flags else ""))
        for msg in problems(pts):
            print(f"    ! {msg}")
    print(f"\nTotal: {tot['proposed']} proposed, {tot['approved']} approved, {tot['struck']} struck "
          f"in {len(files)} file(s)")
    if usage:
        print("Approved points used per deliverable:")
        for d, n in sorted(usage.items()):
            print(f"    {d}: {n}")


def cmd_list(args):
    for f in find_files(args.paths):
        _, pts = parse(f)
        for p in pts:
            if args.status and p["status"] != args.status:
                continue
            if args.tag and p["tag"] != args.tag:
                continue
            if args.unused and (p["status"] != "approved" or p["used"]):
                continue
            if args.not_used_in and (p["status"] != "approved" or
                                     any(args.not_used_in in u for u in p["used"])):
                continue
            used = ", ".join(p["used"]) or "-"
            mark = " (!)" if p["flag"] else ""
            print(f"{p['id']:<18} {p['status']:<9} [{p['tag']}]{mark} {p['claim'][:90]}  | used: {used}")


def cmd_draw(args):
    files = find_files(args.paths)
    pools = []
    for f in files:
        _, pts = parse(f)
        pool = [p for p in pts if p["status"] == "approved"]
        if args.exclude_used_in:
            pool = [p for p in pool if not any(args.exclude_used_in in u for u in p["used"])]
        if pool:
            pools.append((f, pool))
    total = sum(len(pool) for _, pool in pools)
    if not total:
        sys.exit("no approved points to draw from.")
    n = min(args.n, total)
    if n < args.n:
        print(f"note: only {total} approved points available; drawing all of them.", file=sys.stderr)
    # Proportional to each file's approved points, largest remainder for rounding.
    quotas = [n * len(pool) / total for _, pool in pools]
    alloc = [int(q) for q in quotas]
    for i in sorted(range(len(pools)), key=lambda i: quotas[i] - alloc[i], reverse=True)[:n - sum(alloc)]:
        alloc[i] += 1
    seed = args.seed if args.seed is not None else random.randrange(10_000)
    rng = random.Random(seed)
    drawn = []
    for (f, pool), k in zip(pools, alloc):
        chosen = sorted(rng.sample(pool, k), key=pool.index)
        drawn += chosen
        if not args.ids:
            print(f"{f.name}: {k} of {len(pool)}")
            for p in chosen:
                print(f"    {p['id']:<18} [{p['tag']}] {p['claim'][:90]}")
    if args.ids:  # ready to pass to compose-page --suggest
        print(",".join(p["id"] for p in drawn))
    print(f"\n{n} points drawn, seed {seed} (rerun with --seed {seed} to get the same draw).",
          file=sys.stderr if args.ids else sys.stdout)


PAGE_TEMPLATE = r"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { --bg:#f7f7f5; --card:#fff; --ink:#1d1d1b; --muted:#6b6b66; --line:#dddcd6;
  --green:#1f7a4d; --green-bg:#e3f3ea; --blue:#3b5b8c; --blue-bg:#e6ecf6;
  --red:#a33a2b; --red-bg:#f8e5e2; --flag:#8a5200; --flag-bg:#fff1d6; --star:#9a6a00; }
@media (prefers-color-scheme: dark) { :root { --bg:#161615; --card:#1f1f1d; --ink:#ecebe6;
  --muted:#a3a29b; --line:#383733; --green:#5fcf98; --green-bg:#173226; --blue:#8fb0e3;
  --blue-bg:#1b2639; --red:#ef8f80; --red-bg:#3a1f1b; --flag:#f2b75b; --flag-bg:#33270f;
  --star:#f2c14e; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
.intro { max-width:1000px; margin:0 auto; padding:22px 16px 10px; }
h1 { font-size:21px; margin:0 0 14px; }
.legend { display:grid; grid-template-columns:max-content 1fr; gap:9px 14px; align-items:center;
  background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 18px;
  max-width:620px; }
.chip { display:inline-block; text-align:center; min-width:80px; padding:2px 10px;
  border-radius:6px; font-weight:600; border:1px solid var(--line); }
.chip.green { background:var(--green-bg); color:var(--green); border-color:var(--green); }
.chip.blue { background:var(--blue-bg); color:var(--blue); border-color:var(--blue); }
.chip.red { background:var(--red-bg); color:var(--red); border-color:var(--red); }
.chip.star { color:var(--star); border-color:var(--star); }
.notes { margin:14px 0 4px; padding-left:20px; color:var(--muted); max-width:80ch; }
.notes li { margin:4px 0; }
.notes b { color:var(--ink); }
.toolbar { position:sticky; top:0; z-index:5; background:var(--bg);
  border-bottom:1px solid var(--line); box-shadow:0 2px 8px rgba(0,0,0,.08); padding:10px 16px; }
.bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; max-width:1000px; margin:0 auto; }
.count { font-weight:600; padding:4px 10px; border-radius:999px; white-space:nowrap; }
.count.green { background:var(--green-bg); color:var(--green); }
.count.blue { background:var(--blue-bg); color:var(--blue); }
.count.red { background:var(--red-bg); color:var(--red); }
.count.over { outline:2px solid var(--red); }
select, input, button { font:inherit; color:var(--ink); }
select, input { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:5px 8px; max-width:100%; }
.btn { border:1px solid var(--line); background:var(--card); border-radius:8px; padding:5px 12px; cursor:pointer; }
.btn.primary { background:var(--green); border-color:var(--green); color:var(--bg); font-weight:600; }
main { padding:8px 16px 48px; max-width:1000px; margin:0 auto; }
h2 { font-size:17px; margin:26px 0 2px; }
.file { color:var(--muted); font-size:13px; margin-bottom:6px; }
.card { background:var(--card); border:1px solid var(--line); border-left:6px solid var(--line);
  border-radius:10px; padding:10px 12px; margin:8px 0; display:grid;
  grid-template-columns:auto 1fr; gap:4px 14px; }
.card.green { border-left-color:var(--green); }
.card.blue { border-left-color:var(--blue); }
.card.red { border-left-color:var(--red); opacity:.65; }
.card.red .claim { text-decoration:line-through; }
.choice { display:flex; flex-direction:column; gap:4px; }
.choice button { border:1px solid var(--line); background:transparent; color:var(--muted);
  border-radius:6px; padding:2px 10px; cursor:pointer; min-width:88px; text-align:left; }
.choice button.on.green { background:var(--green-bg); color:var(--green); border-color:var(--green); font-weight:600; }
.choice button.on.blue { background:var(--blue-bg); color:var(--blue); border-color:var(--blue); font-weight:600; }
.choice button.on.red { background:var(--red-bg); color:var(--red); border-color:var(--red); font-weight:600; }
.num { font-weight:700; }
.tag { display:inline-block; font-size:12px; padding:0 8px; border-radius:999px;
  border:1px solid var(--line); color:var(--muted); margin-left:6px; }
.star { color:var(--star); font-weight:600; font-size:13px; margin-left:8px; }
.used { color:var(--muted); font-size:13px; margin-left:8px; }
.claim { margin:2px 0; }
.quote { color:var(--muted); font-size:13px; }
.flag { background:var(--flag-bg); color:var(--flag); border-radius:6px; padding:4px 8px;
  font-size:13px; margin-top:4px; }
dialog { max-width:760px; width:92vw; border:1px solid var(--line); border-radius:12px;
  background:var(--card); color:var(--ink); }
dialog textarea { width:100%; font:13px/1.4 ui-monospace, Consolas, monospace; }
@media (max-width:640px) { .card { grid-template-columns:1fr; } .choice { flex-direction:row; } }
</style>
</head>
<body>
<section class="intro">
  <h1 id="title"></h1>
  <div class="legend" data-mode="review">
    <span class="chip green">Behåll</span><span>Värd att testa – kan användas i övningsquiz och tentor.</span>
    <span class="chip red">Stryk</span><span>Ska aldrig testas.</span>
  </div>
  <ul class="notes" data-mode="review">
    <li>Punkter om hur man gör i programmet är förvalda som <b>Stryk</b>, allt annat som <b>Behåll</b>.</li>
    <li>Du granskar listan en gång – sedan återanvänds den till alla quiz och tentor.</li>
    <li>När du är klar: klicka <b>Kopiera mina val</b> och klistra in texten i chatten med Claude.</li>
  </ul>
  <div class="legend" data-mode="compose">
    <span class="chip green">Ta med</span><span>Ska bli en fråga i quizet.</span>
    <span class="chip blue">Valfri</span><span>Claude får välja den.</span>
    <span class="chip red">Inte nu</span><span>Inte i det här quizet.</span>
    <span class="chip star">★</span><span>Claudes förslag.</span>
  </div>
  <ul class="notes" data-mode="compose">
    <li>Claude tar med alla <b>Ta med</b> och fyller upp till taket med valfria punkter – i första hand ★ och punkter som inte använts än.</li>
    <li>Ändrar du ingenting används Claudes förslag.</li>
    <li>När du är klar: klicka <b>Kopiera mina val</b> och klistra in texten i chatten med Claude.</li>
  </ul>
</section>
<div class="toolbar">
  <div class="bar">
    <span id="counts" class="bar"></span>
    <select id="f-src" aria-label="Källa"></select>
    <select id="f-tag" aria-label="Tagg"></select>
    <select id="f-choice" aria-label="Val"></select>
    <select id="f-use" aria-label="Användning" data-mode="compose">
      <option value="">All användning</option><option value="never">Aldrig använd</option>
      <option value="used">Redan använd</option><option value="star">Bara ★ förslag</option>
    </select>
    <input id="f-q" type="search" placeholder="Sök i texten">
    <button class="btn" id="b-proc" type="button" data-mode="review">Stryk alla procedure</button>
    <button class="btn" id="b-star" type="button" data-mode="compose">Ta med alla ★ förslag</button>
    <button class="btn" id="b-reset" type="button">Återställ</button>
    <button class="btn primary" id="b-copy" type="button">Kopiera mina val</button>
  </div>
</div>
<main id="list"></main>
<dialog id="dlg">
  <p id="dlg-msg"></p>
  <textarea id="dlg-text" rows="12" readonly></textarea>
  <p><button class="btn" id="dlg-close" type="button">Stäng</button></p>
</dialog>
<script>
const DATA = __DATA__;
const REVIEW = DATA.mode === "review";
const CHOICES = REVIEW
  ? [["keep", "Behåll", "green"], ["strike", "Stryk", "red"]]
  : [["take", "Ta med", "green"], ["maybe", "Valfri", "blue"], ["skip", "Inte nu", "red"]];
const LABEL = Object.fromEntries(CHOICES.map(c => [c[0], c[1]]));
const COLOR = Object.fromEntries(CHOICES.map(c => [c[0], c[2]]));
const KEY = "kp-" + DATA.mode + ":" + DATA.key;
const points = [];
DATA.sources.forEach(s => s.points.forEach(p => { p.src = s.prefix; points.push(p); }));
let state = {};
try { state = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { state = {}; }
points.forEach(p => { if (!LABEL[state[p.id]]) state[p.id] = p.default; });
function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text != null) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
const $ = id => document.getElementById(id);
document.querySelectorAll("[data-mode]").forEach(e => { if (e.dataset.mode !== DATA.mode) e.remove(); });
$("title").textContent = DATA.title;
$("f-src").append(new Option("Alla källor", ""));
DATA.sources.forEach(s => $("f-src").append(new Option(s.label, s.prefix)));
$("f-tag").append(new Option("Alla taggar", ""));
[...new Set(points.map(p => p.tag))].sort().forEach(t => $("f-tag").append(new Option(t, t)));
$("f-choice").append(new Option("Alla val", ""));
CHOICES.forEach(c => $("f-choice").append(new Option("Bara " + c[1], c[0])));
CHOICES.forEach(c => { const s = el("span", "", "count " + c[2]); s.id = "c-" + c[0]; $("counts").append(s); });

function visible(p) {
  const q = $("f-q").value.trim().toLowerCase();
  const use = $("f-use") ? $("f-use").value : "";
  return (!$("f-src").value || p.src === $("f-src").value)
    && (!$("f-tag").value || p.tag === $("f-tag").value)
    && (!$("f-choice").value || state[p.id] === $("f-choice").value)
    && (!use || (use === "never" && !p.used.length) || (use === "used" && p.used.length) || (use === "star" && p.suggest))
    && (!q || (p.claim + " " + p.source + " " + p.flag).toLowerCase().includes(q));
}
function counts() {
  const n = {};
  CHOICES.forEach(c => n[c[0]] = 0);
  points.forEach(p => n[state[p.id]]++);
  CHOICES.forEach(c => {
    const capped = !REVIEW && c[0] === "take" && DATA.cap;
    $("c-" + c[0]).textContent = c[1] + ": " + n[c[0]] + (capped ? " / tak " + DATA.cap : "");
    $("c-" + c[0]).classList.toggle("over", !!capped && n[c[0]] > DATA.cap);
  });
}
function setChoice(p, k, card) {
  state[p.id] = k; save();
  card.className = "card " + COLOR[k];
  card.querySelectorAll(".choice button").forEach(b => b.classList.toggle("on", b.dataset.k === k));
  counts();
}
function card(p) {
  const c = el("div", null, "card " + COLOR[state[p.id]]);
  const ch = el("div", null, "choice");
  CHOICES.forEach(([k, label, color]) => {
    const b = el("button", label, color + (state[p.id] === k ? " on" : ""));
    b.type = "button"; b.dataset.k = k;
    b.onclick = () => setChoice(p, k, c);
    ch.append(b);
  });
  const body = el("div");
  const head = el("div");
  head.append(el("span", p.num, "num"), el("span", p.tag, "tag"));
  if (!REVIEW && p.suggest) head.append(el("span", "★ förslag", "star"));
  if (p.used.length) head.append(el("span", "använd i: " + p.used.join(", "), "used"));
  else if (!REVIEW) head.append(el("span", "ej använd ännu", "used"));
  body.append(head, el("div", p.claim, "claim"));
  if (p.source) body.append(el("div", "Källa: " + p.source, "quote"));
  if (p.book) body.append(el("div", "Bok: " + p.book, "quote"));
  if (p.flag) body.append(el("div", "⚠ " + p.flag, "flag"));
  c.append(ch, body);
  return c;
}
function render() {
  const list = $("list"); list.textContent = "";
  DATA.sources.forEach(s => {
    const pts = s.points.filter(visible);
    if (!pts.length) return;
    list.append(el("h2", s.label), el("div", s.file + " · " + s.points.length + " punkter", "file"));
    pts.forEach(p => list.append(card(p)));
  });
  if (!list.children.length) list.append(el("p", "Inga punkter matchar filtret.", "file"));
  counts();
}
["f-src", "f-tag", "f-choice", "f-use"].forEach(id => { if ($(id)) $(id).onchange = render; });
$("f-q").oninput = render;
if ($("b-proc")) $("b-proc").onclick = () => { points.forEach(p => { if (p.tag === "procedure") state[p.id] = "strike"; }); save(); render(); };
if ($("b-star")) $("b-star").onclick = () => { points.forEach(p => { if (p.suggest && state[p.id] !== "skip") state[p.id] = "take"; }); save(); render(); };
$("b-reset").onclick = () => { points.forEach(p => state[p.id] = p.default); save(); render(); };

function listed(k) {
  const chosen = points.filter(p => state[p.id] === k);
  const lines = [LABEL[k] + " (" + chosen.length + "):"];
  DATA.sources.forEach(s => {
    const nums = chosen.filter(p => p.src === s.prefix).map(p => p.num);
    if (nums.length) lines.push("  " + s.prefix + ": " + nums.join(", "));
  });
  return lines;
}
function choiceText() {
  if (REVIEW) {
    const keep = points.filter(p => state[p.id] === "keep").length;
    return ["Granskning av nyckelpunkter:", ...listed("strike"), "Behåll: alla övriga (" + keep + " st)"].join("\n");
  }
  const maybe = points.filter(p => state[p.id] === "maybe").length;
  return ["Urval till quiz: " + DATA.title, ...listed("take"), ...listed("skip"),
          "Valfria: alla övriga (" + maybe + " st)"].join("\n");
}
function showDialog(msg, text) {
  $("dlg-msg").textContent = msg; $("dlg-text").value = text;
  $("dlg").showModal(); $("dlg-text").select();
}
$("b-copy").onclick = () => {
  const text = choiceText();
  const done = () => showDialog("Kopierat! Klistra in texten i chatten med Claude (Ctrl+V).", text);
  const manual = () => showDialog("Markera texten nedan, kopiera (Ctrl+C) och klistra in i chatten med Claude.", text);
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, manual);
  else manual();
};
$("dlg-close").onclick = () => $("dlg").close();
render();
</script>
</body>
</html>
"""


def _sources(paths):
    """Key-point files with their prefix, a readable label and parsed points."""
    out = []
    for f in find_files(paths):
        meta = frontmatter(f)
        lines, pts = parse(f)
        prefix = meta.get("prefix") or (pts[0]["id"].rsplit("-", 1)[0] if pts else f.stem)
        label = " — ".join(x for x in (meta.get("date", ""), meta.get("headline", "")) if x) or f.name
        out.append({"path": f, "file": f.name, "prefix": prefix, "label": label,
                    "lines": lines, "points": pts})
    if not out:
        sys.exit("no key-point files found.")
    return out


def _point(p, prefix, default, suggest=False):
    num = p["id"][len(prefix) + 1:] if p["id"].startswith(prefix + "-") else p["id"]
    return {k: p[k] for k in ("id", "tag", "claim", "source", "book", "flag", "used")} | \
           {"num": num, "default": default, "suggest": suggest}


def _write_page(out, mode, title, cap, sources):
    import hashlib
    import html
    import json
    key = hashlib.sha1("|".join([mode, title] + [s["file"] for s in sources]).encode("utf-8")).hexdigest()[:12]
    data = {"mode": mode, "title": title, "cap": cap, "key": key, "sources": sources}
    payload = json.dumps(data, ensure_ascii=True).replace("</", "<\\/")
    page = PAGE_TEMPLATE.replace("__DATA__", payload).replace("__TITLE__", html.escape(title))
    Path(out).write_text(page, encoding="utf-8")


def cmd_review_page(args):
    strike_tags = {t.strip() for t in args.strike_tags.split(",") if t.strip()}
    srcs = _sources(args.paths)
    sources = []
    for s in srcs:
        items = []
        for p in s["points"]:
            if p["status"] == "struck":
                default = "strike"
            elif p["status"] == "approved":
                default = "keep"
            else:
                default = "strike" if p["tag"] in strike_tags else "keep"
            items.append(_point(p, s["prefix"], default))
        sources.append({"file": s["file"], "prefix": s["prefix"], "label": s["label"], "points": items})
    _write_page(args.out, "review", args.title, 0, sources)
    n = sum(len(s["points"]) for s in sources)
    n_strike = sum(p["default"] == "strike" for s in sources for p in s["points"])
    print(f"wrote {args.out} (review page: {n} points from {len(sources)} file(s); {n_strike} pre-set to Stryk)")


def cmd_compose_page(args):
    suggest = {i.strip() for i in (args.suggest or "").split(",") if i.strip()}
    srcs = _sources(args.paths)
    pending = sum(p["status"] == "proposed" for s in srcs for p in s["points"])
    if pending:
        print(f"note: {pending} point(s) are still 'proposed' and are not shown - review the list first "
              f"(review-page).", file=sys.stderr)
    approved = {p["id"] for s in srcs for p in s["points"] if p["status"] == "approved"}
    bad = suggest - approved
    if bad:
        sys.exit(f"--suggest names ids that are not approved: {', '.join(sorted(bad))}")
    sources = []
    for s in srcs:
        items = [_point(p, s["prefix"], "maybe", p["id"] in suggest) for p in s["points"] if p["status"] == "approved"]
        if items:
            sources.append({"file": s["file"], "prefix": s["prefix"], "label": s["label"], "points": items})
    _write_page(args.out, "compose", args.title, args.cap, sources)
    n = sum(len(s["points"]) for s in sources)
    print(f"wrote {args.out} (compose page: {n} approved points from {len(sources)} file(s); "
          f"{len(suggest)} suggested)")


def cmd_apply(args):
    """Apply the text from either page's "Kopiera mina val" button."""
    text = sys.stdin.read() if args.choices == "-" else Path(args.choices).read_text(encoding="utf-8")
    srcs = {s["prefix"]: s for s in _sources(args.paths)}
    sections = {"stryk": "strike", "ta med": "take", "inte nu": "skip"}
    rest = ("behåll", "valfria", "valfri")
    chosen = {"strike": set(), "take": set(), "skip": set()}
    section, kind, errors = None, None, []
    for raw in text.splitlines():
        line = raw.strip()
        low = line.lower()
        head = next((v for k, v in sections.items() if low.startswith(k)), None)
        if low.startswith("granskning"):
            kind = "review"
        elif low.startswith("urval"):
            kind = "compose"
        elif head:
            section = head
        elif low.startswith(rest):
            section = None
        elif section and ":" in line:
            prefix, nums = (x.strip() for x in line.split(":", 1))
            if prefix not in srcs:
                errors.append(f"unknown source prefix {prefix!r}")
                continue
            for n in filter(None, (x.strip() for x in nums.split(","))):
                p = resolve(srcs[prefix]["points"], f"{prefix}-{n}") or resolve(srcs[prefix]["points"], n)
                if p:
                    chosen[section].add(p["id"])
                else:
                    errors.append(f"no point {n} in {prefix}")
    kind = kind or ("review" if chosen["strike"] else "compose")
    by_id = {p["id"]: p for s in srcs.values() for p in s["points"]}
    if kind == "compose":
        not_ok = sorted(i for i in chosen["take"] | chosen["skip"] if by_id[i]["status"] != "approved")
        if not_ok:
            errors.append(f"not approved (review the list first): {', '.join(not_ok)}")
        both = chosen["take"] & chosen["skip"]
        if both:
            errors.append(f"marked both Ta med and Inte nu: {', '.join(sorted(both))}")
    if errors:
        sys.exit("nothing applied: " + "; ".join(errors))
    order = list(by_id)
    if kind == "review":
        for s in srcs.values():
            for p in s["points"]:
                p["status"] = "struck" if p["id"] in chosen["strike"] else "approved"
                s["lines"][p["line"]] = f"### {p['id']} · {p['status']} · {p['tag']}"
            write(s["path"], s["lines"])
            print(f"{s['file']}: {sum(p['status'] == 'struck' for p in s['points'])} struck, "
                  f"{sum(p['status'] == 'approved' for p in s['points'])} approved")
        return
    take = [i for i in order if i in chosen["take"]]
    skip = [i for i in order if i in chosen["skip"]]
    maybe = [i for i in order if by_id[i]["status"] == "approved" and i not in chosen["take"] | chosen["skip"]]
    print(f"Ta med ({len(take)}): " + (", ".join(take) or "-"))
    print(f"Inte nu ({len(skip)}): " + (", ".join(skip) or "-"))
    print(f"Valfria ({len(maybe)}): " + (", ".join(maybe) or "-"))
    print("(nothing written - the choice only steers this quiz; record usage with 'use' once it is accepted)")


def write(path, lines):
    path.write_text("\n".join(lines), encoding="utf-8")


def cmd_set(args):
    path = Path(args.file)
    lines, pts = parse(path)
    changes, missing = [], []

    def apply(refs, status):
        for ref in filter(None, (refs or "").split(",")):
            p = resolve(pts, ref)
            if not p:
                missing.append(ref)
                continue
            if p["status"] != status:
                p["status"] = status
                changes.append((p["id"], status))

    apply(args.strike, "struck")
    apply(args.approve, "approved")
    apply(args.propose, "proposed")
    if args.approve_rest:
        for p in pts:
            if p["status"] == "proposed":
                p["status"] = "approved"
                changes.append((p["id"], "approved"))
    if missing:
        sys.exit(f"no such point(s) in {path.name}: {', '.join(missing)} - nothing written")
    for p in pts:
        lines[p["line"]] = f"### {p['id']} · {p['status']} · {p['tag']}"
    write(path, lines)
    struck = sum(1 for _, s in changes if s == "struck")
    approved = sum(1 for _, s in changes if s == "approved")
    print(f"{path.name}: {struck} struck, {approved} approved, "
          f"{len(changes) - struck - approved} other change(s).")


def cmd_use(args):
    path = Path(args.file)
    lines, pts = parse(path)
    pairs = args.pairs
    if len(pairs) % 2:
        sys.exit("use needs ID and DELIVERABLE#QUESTION in pairs.")
    for ref, where in zip(pairs[::2], pairs[1::2]):
        p = resolve(pts, ref)
        if not p:
            sys.exit(f"no point {ref!r} in {path.name} - nothing written")
        if p["status"] != "approved":
            print(f"note: {p['id']} is {p['status']}, not approved", file=sys.stderr)
        if where not in p["used"]:
            p["used"].append(where)
        text = ", ".join(p["used"])
        if p["used_line"] is None:
            sys.exit(f"{p['id']} has no '- used:' line - add one first")
        lines[p["used_line"]] = USED.sub(lambda m: m.group(1) + text, lines[p["used_line"]])
    write(path, lines)
    print(f"{path.name}: recorded {len(pairs) // 2} use(s).")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("summary")
    s.add_argument("paths", nargs="+")
    s.set_defaults(fn=cmd_summary)
    s = sub.add_parser("list")
    s.add_argument("paths", nargs="+")
    s.add_argument("--status", choices=STATUSES)
    s.add_argument("--tag")
    s.add_argument("--unused", action="store_true")
    s.add_argument("--not-used-in")
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("set")
    s.add_argument("file")
    s.add_argument("--strike")
    s.add_argument("--approve")
    s.add_argument("--propose")
    s.add_argument("--approve-rest", action="store_true")
    s.set_defaults(fn=cmd_set)
    s = sub.add_parser("use")
    s.add_argument("file")
    s.add_argument("pairs", nargs="+")
    s.set_defaults(fn=cmd_use)
    s = sub.add_parser("draw")
    s.add_argument("paths", nargs="+")
    s.add_argument("--n", type=int, required=True)
    s.add_argument("--seed", type=int)
    s.add_argument("--exclude-used-in")
    s.add_argument("--ids", action="store_true", help="print only the drawn ids, comma-separated")
    s.set_defaults(fn=cmd_draw)
    s = sub.add_parser("review-page")
    s.add_argument("paths", nargs="+")
    s.add_argument("--out", required=True)
    s.add_argument("--title", default="Granska nyckelpunkter")
    s.add_argument("--strike-tags", default="procedure")
    s.set_defaults(fn=cmd_review_page)
    s = sub.add_parser("compose-page")
    s.add_argument("paths", nargs="+")
    s.add_argument("--out", required=True)
    s.add_argument("--title", default="Välj nyckelpunkter till quizet")
    s.add_argument("--suggest", help="comma-separated full ids to mark with a star")
    s.add_argument("--cap", type=int, default=20)
    s.set_defaults(fn=cmd_compose_page)
    s = sub.add_parser("apply")
    s.add_argument("paths", nargs="+")
    s.add_argument("--choices", required=True, help="file with the pasted text, or - for stdin")
    s.set_defaults(fn=cmd_apply)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
