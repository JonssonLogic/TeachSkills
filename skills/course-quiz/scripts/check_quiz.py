#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""Check New Quizzes .qmd files (CanvasQuartoSync format) against the course-quiz standards.

    python check_quiz.py QUIZ.qmd [MORE.qmd ...]
           [--role auto|practice|exam] [--against PATH ...]
           [--cap 20] [--decimal comma|point|off] [--division frac|off] [--options 4]
           [--preferences PREFERENCES.md | --no-preferences]

Each quiz is read the way CanvasQuartoSync's parser reads it, then reported as:

    ERROR  will not sync or grade as intended - fix before handing over
    WARN   a quality rule is broken - fix it, or tell the teacher why it stays
    INFO   numbers worth knowing (length balance for the whole quiz)

--role      practice: hidden from the gradebook, feedback pointers expected.
            exam: graded, one attempt, no feedback. auto (default) decides from
            hide_in_gradebook / allowed_attempts.
--against   earlier quizzes (files or folders, .qmd or Classic .json) whose question
            stems must not be reused. Use it for practice exams and re-exams.
--cap       warn when a practice quiz has more questions than this.
--decimal   comma: flag 0.05 / $0,05$ and ask for $0{,}05$ (Swedish courses).
            point / off: no decimal check.
--division  frac: flag division written with a slash in math ($F/A$), ask for \\frac.

Settings come from the teacher's preferences.md (the personal layer): its frontmatter
block `check_quiz:` with decimal, division, practice_hidden and cap. The file is found
through local-config.json in the skill folder (written by the install script), else in
~/.claude/teachskills/<skill>/. Options given on the command line win; --no-preferences
uses the core defaults (decimal off, division off, practice_hidden true, cap 20).

Exit code 1 if any file has an ERROR, otherwise 0.
"""
import argparse
import difflib
import json
import re
import statistics
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("check_quiz.py needs PyYAML. Run it with 'uv run check_quiz.py ...', which provides "
             "it, or install it for this Python: python -m pip install pyyaml")

QUESTION_OPEN = re.compile(r"^::::+\s*\{\.question(.*?)\}\s*$")
CHECK_ITEM = re.compile(r"^(\s*)-\s*\[([ xX])\]\s*(.*)$")
SUB_ITEM = re.compile(r"^\s+-\s+(.*)$")
COMMENT_OPEN = re.compile(r"^:::+\s*\{?\.?(correct-comment|incorrect-comment)\}?\s*$")
DIV_CLOSE = re.compile(r"^:::+\s*$")
DIV_ANSWER = re.compile(r"^:::+\s*\{\.answer", re.M)
ATTR = re.compile(r'(\w+)\s*=\s*(?:"([^"]*?)"|(\S+))')

# Stems that point at a specific lecture or exercise instead of posing the situation.
LECTURE_REFS = [
    r"\bi föreläsningen\b", r"\bföreläsningens\b", r"\bi exemplet\b", r"\bexemplet med\b",
    r"\bi övningen\b", r"\bi genomgången\b", r"\bsom vi (såg|gjorde|visade|räknade)\b",
    r"\bin the lecture\b", r"\bin the example\b", r"\bas we saw\b", r"\bin the exercise\b",
]
# Stems that ask how to operate a tool rather than what a concept means.
TOOL_OPERATION = [
    r"\bklicka\b", r"\bvilken inställning\b", r"\bvilket alternativ i\b", r"\bi menyn\b",
    r"\bvar hittar (du|man)\b", r"\bvilken knapp\b", r"\bbocka(r)? (i|för)\b",
    r"\bwhich setting\b", r"\bwhere do you click\b", r"\bwhich button\b", r"\bin the menu\b",
    # choosing a software function, even inside a scenario (teacher verdict 2026-10-11)
    r"\b(bör|ska) du välja\b", r"\bväljer du\b", r"\bvilket kontaktvillkor\b", r"\bvilken funktion\b",
]
# A software feature name (written in italics) standing alone, outside parentheses.
ITALIC = re.compile(r"(?<!\*)\*(?!\*)([^*\n]+?)(?<!\*)\*(?!\*)")
ANSWER_LEAK = [r"\brätt svar\b", r"\bkorrekt svar\b", r"\bcorrect answer\b", r"\bdet rätta\b"]
# Division in math must be a \frac; units inside \text{} / \mathrm{} keep their slash.
UNIT_TEXT = re.compile(r"\\(?:text|mathrm|operatorname)\{[^}]*\}")

# The core defaults; the teacher's preferences.md can change them (check_quiz: block).
CORE_SETTINGS = {"decimal": "off", "division": "off", "practice_hidden": True, "cap": 20}
CHOICES = {"decimal": ("comma", "point", "off"), "division": ("frac", "off")}


# ---------------------------------------------------------------------------
# Parsing (mirrors handlers/qmd_quiz_parser.py in CanvasQuartoSync)

def split_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    fm = yaml.safe_load(m.group(1)) or {}
    return fm, text[m.end():]


def parse_attrs(s):
    attrs = {}
    for m in ATTR.finditer(s):
        val = m.group(2) if m.group(2) is not None else m.group(3)
        try:
            val = int(val)
        except ValueError:
            try:
                val = float(val)
            except ValueError:
                pass
        attrs[m.group(1)] = val
    return attrs


def extract_blocks(body):
    """Return (blocks, outside_lines). blocks: list of (attrs_str, lines, start_lineno)."""
    lines = body.split("\n")
    blocks, outside = [], []
    i = 0
    while i < len(lines):
        m = QUESTION_OPEN.match(lines[i].strip())
        if not m:
            if lines[i].strip() and not lines[i].strip().startswith("<!--"):
                outside.append(lines[i].strip())
            i += 1
            continue
        start, depth, block = i + 1, 1, []
        i += 1
        while i < len(lines) and depth > 0:
            s = lines[i].strip()
            cm = re.match(r"^(::::+)(.*)$", s)
            if cm:
                rest = cm.group(2).strip()
                if rest == "":
                    depth -= 1
                    if depth == 0:
                        break
                elif rest.startswith("{") or rest.startswith("#"):
                    depth += 1
            block.append(lines[i])
            i += 1
        blocks.append((m.group(1).strip(), dedent(block), start))
        i += 1
    return blocks, outside


def dedent(lines):
    indents = [len(l) - len(l.lstrip()) for l in lines if l.strip()]
    n = min(indents) if indents else 0
    return [l[n:] if l.strip() else "" for l in lines]


def parse_question(attrs_str, lines, index):
    attrs = parse_attrs(attrs_str)
    q = {
        "name": attrs.get("name"),
        "index": index,
        "type": attrs.get("type", "multiple_choice_question"),
        "points": attrs.get("points_possible", attrs.get("points", 1)),
        "stem": "",
        "answers": [],          # dicts: text, correct, comments (list)
        "continuations": [],    # answer lines CQS would drop
        "comments": {},         # correct-comment / incorrect-comment text
        "div_answers": bool(DIV_ANSWER.search("\n".join(lines))),
    }
    # Pull out comment divs first, as CQS does.
    kept, i = [], 0
    while i < len(lines):
        m = COMMENT_OPEN.match(lines[i].strip())
        if m:
            kind, buf = m.group(1), []
            i += 1
            while i < len(lines) and not DIV_CLOSE.match(lines[i].strip()):
                buf.append(lines[i])
                i += 1
            q["comments"][kind] = "\n".join(buf).strip()
            i += 1
            continue
        kept.append(lines[i])
        i += 1

    first = next((k for k, l in enumerate(kept) if CHECK_ITEM.match(l)), None)
    if first is None:
        q["stem"] = "\n".join(kept).strip()
        return q
    q["stem"] = "\n".join(kept[:first]).strip()
    current = None
    for line in kept[first:]:
        cm = CHECK_ITEM.match(line)
        if cm:
            current = {"text": cm.group(3).strip(), "correct": cm.group(2).lower() == "x",
                       "comments": []}
            q["answers"].append(current)
            continue
        if not line.strip() or current is None:
            continue
        if line.strip().startswith(":::"):
            current = None
            continue
        sm = SUB_ITEM.match(line)
        if sm:
            current["comments"].append(sm.group(1).strip())
        else:
            q["continuations"].append(line.strip())
    return q


def load_quiz(path):
    text = Path(path).read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    blocks, outside = extract_blocks(body)
    questions = [parse_question(a, l, i) for i, (a, l, _) in enumerate(blocks)]
    return fm, questions, outside


def stems_from(path):
    """Question stems from a .qmd quiz or a Classic .json quiz (for --against)."""
    try:
        if path.suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
            return [(q.get("question_name", "?"), q.get("question_text", ""))
                    for q in data.get("questions", [])]
        if path.suffix == ".qmd":
            _, qs, _ = load_quiz(path)
            return [(q["name"] or "?", q["stem"]) for q in qs]
    except Exception:
        pass
    return []


# ---------------------------------------------------------------------------
# Helpers

def visible_len(s):
    return len(re.sub(r"\*\*|\*|\$|\\,|\\;", "", s).strip())


def norm(s):
    s = re.sub(r"[*$\\{}_^]", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def show(pattern):
    """A regex from the lists above, readable in a message."""
    return pattern.replace(r"\b", "")


def frac_hint(m):
    r"""Suggest a \frac for the first slash in a math span: 'M c / I' -> '\frac{M c}{I}'."""
    if UNIT_TEXT.search(m):
        return r"\frac{...}{...}"
    left, right = m.split("/", 1)
    cut = max(left.rfind(ch) for ch in "=(+-,")
    num = left[cut + 1:].strip()
    den_m = re.match(r"\s*([\w\\{}^]+)", right)
    den = den_m.group(1) if den_m else right.strip()
    rest = right[den_m.end():] if den_m else ""
    return (left[:cut + 1] + r" \frac{" + num + "}{" + den + "}" + rest).strip()


def math_spans(s):
    return re.findall(r"\$([^$]+)\$", s)


def outside_math(s):
    return re.sub(r"\$[^$]+\$", " ", s)


def detect_role(canvas, forced):
    if forced != "auto":
        return forced
    if canvas.get("hide_in_gradebook") or canvas.get("allowed_attempts") == -1:
        return "practice"
    if canvas.get("allowed_attempts") == 1:
        return "exam"
    return "unknown"


# ---------------------------------------------------------------------------
# Settings (the teacher's preferences.md, the personal layer)

def find_preferences():
    """The teacher's preferences.md, or None: the path in local-config.json in this skill's
    folder (written by the install script), else ~/.claude/teachskills/<skill>/preferences.md."""
    skill = Path(__file__).resolve().parents[1]
    config = skill / "local-config.json"
    if config.is_file():
        try:
            path = json.loads(config.read_text(encoding="utf-8-sig")).get("preferences")
        except (OSError, ValueError) as e:
            sys.exit(f"cannot read {config}: {e}")
        if path:
            if not Path(path).is_file():
                print(f"note: {config.name} names {path}, which does not exist; "
                      f"using the core defaults.", file=sys.stderr)
                return None
            return Path(path)
    path = Path.home() / ".claude" / "teachskills" / skill.name / "preferences.md"
    return path if path.is_file() else None


def load_settings(args):
    """Core defaults, then the preferences' check_quiz block, then the command line."""
    settings, source = dict(CORE_SETTINGS), "core defaults"
    path = None if args.no_preferences else (Path(args.preferences) if args.preferences
                                             else find_preferences())
    if path:
        try:
            fm, _ = split_frontmatter(path.read_text(encoding="utf-8-sig"))
        except (OSError, yaml.YAMLError) as e:
            sys.exit(f"cannot read the settings in {path}: {e}")
        block = fm.get("check_quiz") or {}
        for key, val in block.items():
            if key not in settings:
                print(f"note: unknown setting check_quiz.{key} in {path.name}", file=sys.stderr)
                continue
            if key in CHOICES and val is False:  # YAML reads a bare `off` as False
                val = "off"
            if key == "division" and val is True:
                val = "frac"
            if key in CHOICES and val not in CHOICES[key] or \
                    key == "practice_hidden" and not isinstance(val, bool) or \
                    key == "cap" and not isinstance(val, int):
                sys.exit(f"check_quiz.{key}: {val!r} in {path} is not a valid value.")
            settings[key] = val
        source = str(path)
    for key in ("decimal", "division", "cap"):
        if getattr(args, key) is not None:
            settings[key] = getattr(args, key)
    return settings, source


# ---------------------------------------------------------------------------
# Checks

class Report:
    def __init__(self):
        self.items = []

    def add(self, level, msg):
        self.items.append((level, msg))

    def count(self, level):
        return sum(1 for lv, _ in self.items if lv == level)


def check_file(path, args, against):
    rep = Report()
    try:
        fm, qs, outside = load_quiz(path)
    except yaml.YAMLError as e:
        rep.add("ERROR", f"frontmatter is not valid YAML: {e}")
        return rep, "?", 0
    canvas = fm.get("canvas", {}) or {}
    role = detect_role(canvas, args.role)

    # --- quiz level -------------------------------------------------------
    if canvas.get("type") != "new_quiz":
        rep.add("ERROR", f"canvas.type is {canvas.get('type')!r}; this skill writes 'new_quiz'.")
    if not canvas.get("title"):
        rep.add("WARN", "canvas.title is missing - Canvas would show the file name.")
    if role == "unknown":
        rep.add("WARN", "role unclear (no hide_in_gradebook, allowed_attempts not -1 or 1); "
                        "pass --role practice|exam to run the role checks.")
    if not qs:
        rep.add("ERROR", "no :::: {.question} blocks found.")
        return rep, role, 0
    stray = [l for l in outside if not l.startswith("#")]
    if stray:
        rep.add("WARN", f"text outside question blocks is ignored by CanvasQuartoSync "
                        f"(first: {stray[0][:60]!r}). Quiz-level text goes in canvas.instructions.")

    tl = canvas.get("time_limit")
    if isinstance(tl, (int, float)) and tl < 600:
        rep.add("WARN", f"time_limit {tl} is in SECONDS on New Quizzes ({tl / 60:g} min). "
                        f"60 minutes is 3600.")

    instr = canvas.get("instructions") or ""
    if instr:
        if "$" in instr:
            rep.add("WARN", "canvas.instructions contains '$' - instructions are not rendered by "
                            "Quarto, so LaTeX shows raw. Write plain numbers.")
        if re.search(r"\*\*[^*]+\*\*", instr):
            rep.add("WARN", "canvas.instructions contains markdown '**' - it is sent as HTML; "
                            "use <strong>.")
        for m in re.finditer(r"(\d+)\s*(minuter|minutes|min)\b", instr):
            stated = int(m.group(1))
            if isinstance(tl, (int, float)) and abs(stated * 60 - tl) > 1:
                rep.add("WARN", f"instructions say {stated} {m.group(2)} but time_limit is "
                                f"{tl} s ({tl / 60:g} min).")
            if tl is None and role == "practice":
                rep.add("WARN", f"instructions mention {stated} {m.group(2)} but no time_limit is set.")
        for m in re.finditer(r"(\d+)\s*(frågor|questions)\b", instr):
            if int(m.group(1)) != len(qs):
                rep.add("WARN", f"instructions say {m.group(1)} {m.group(2)} but the quiz has {len(qs)}.")

    rv = canvas.get("result_view") or {}
    has_feedback = any(q["comments"] or any(a["comments"] for a in q["answers"]) for q in qs)

    if role == "practice":
        if args.practice_hidden and not canvas.get("hide_in_gradebook"):
            rep.add("WARN", "practice quiz without hide_in_gradebook: true (the default keeps "
                            "practice quizzes out of the gradebook; set practice_hidden: false "
                            "in preferences.md if your courses grade them).")
        if canvas.get("hide_in_gradebook") and canvas.get("points"):
            rep.add("ERROR", "hide_in_gradebook needs canvas.points to be 0 or absent.")
        if canvas.get("allowed_attempts", 1) != 1 and "score_to_keep" not in canvas:
            rep.add("WARN", "multiple attempts without score_to_keep - Canvas requires it.")
        if has_feedback and rv and not rv.get("show_feedback"):
            rep.add("WARN", "the quiz has feedback but result_view.show_feedback is not true.")
        if rv.get("show_correct_answers"):
            rep.add("WARN", "result_view.show_correct_answers: true reveals the answers; with "
                            "unlimited attempts that empties the practice.")
        if len(qs) > args.cap:
            rep.add("WARN", f"{len(qs)} questions is above the cap of {args.cap}.")
    if role == "exam":
        item_sum = sum(float(q["points"] or 0) for q in qs)
        if "points" not in canvas:
            rep.add("WARN", f"exam without canvas.points - Canvas then stores no points total on "
                            f"the assignment (seen in a test course). Set points: {item_sum:g}.")
        elif float(canvas["points"]) != item_sum:
            rep.add("WARN", f"canvas.points is {canvas['points']} but the questions total {item_sum:g}.")
        if has_feedback:
            rep.add("WARN", "exam questions carry feedback comments; the exam gets none.")
        if canvas.get("allowed_attempts") != 1:
            rep.add("WARN", f"exam with allowed_attempts {canvas.get('allowed_attempts')!r} (expected 1).")
        if canvas.get("hide_in_gradebook"):
            rep.add("WARN", "exam has hide_in_gradebook: true - it would not be graded visibly.")
        if rv.get("show_correct_answers"):
            rep.add("WARN", "exam shows correct answers afterwards - consider the re-exam pool.")

    # --- per question -----------------------------------------------------
    names = [q["name"] for q in qs]
    for q in qs:
        if not q["name"]:
            rep.add("ERROR", f"question {q['index'] + 1} has no name= (CanvasQuartoSync matches "
                             f"questions across syncs by name).")
    dupes = {n for n in names if n and names.count(n) > 1}
    for n in sorted(dupes):
        rep.add("ERROR", f"question name {n!r} is used more than once.")
    nums = [re.search(r"(\d+)\s*$", n or "") for n in names]
    if all(nums) and [int(m.group(1)) for m in nums] != list(range(1, len(qs) + 1)):
        rep.add("WARN", "question names are not numbered 1..N in order.")

    longest = shortest = 0
    ratios = []
    seen_stems = {}
    for q in qs:
        label = q["name"] or f"question {q['index'] + 1}"
        if q["type"] != "multiple_choice_question":
            rep.add("WARN", f"{label}: type {q['type']} - the standards assume single-answer "
                            f"multiple choice.")
        if not q["stem"]:
            rep.add("ERROR", f"{label}: empty question text.")
        if q["div_answers"]:
            if q["answers"]:
                rep.add("ERROR", f"{label}: mixes ::: {{.answer}} divs and checklist answers - "
                                 f"CanvasQuartoSync drops the checklist ones.")
            else:
                rep.add("WARN", f"{label}: uses ::: {{.answer}} divs; this checker only "
                                f"inspects checklist answers.")
            continue
        for c in q["continuations"]:
            rep.add("ERROR", f"{label}: answer text continues on a new line ({c[:50]!r}) - "
                             f"CanvasQuartoSync keeps only the first line. Keep each answer on one line.")
        ans = q["answers"]
        if len(ans) != args.options:
            rep.add("WARN", f"{label}: {len(ans)} options (standard is {args.options}).")
        n_correct = sum(a["correct"] for a in ans)
        if n_correct != 1:
            rep.add("ERROR", f"{label}: {n_correct} options marked [x]; exactly one is needed.")
        texts = [a["text"] for a in ans]
        if any(not t for t in texts):
            rep.add("ERROR", f"{label}: an option is empty.")
        if len(set(texts)) != len(texts):
            rep.add("ERROR", f"{label}: two options have identical text.")
        for a in ans:
            if len(a["comments"]) > 1:
                rep.add("WARN", f"{label}: an option has {len(a['comments'])} feedback sub-items; "
                                f"only the last is kept.")

        if role == "practice":
            distractors = [a for a in ans if not a["correct"]]
            if distractors and not q["comments"].get("incorrect-comment") and \
                    not all(a["comments"] for a in distractors):
                rep.add("WARN", f"{label}: no source pointer for wrong answers (per-option "
                                f"feedback on every distractor, or an incorrect-comment).")
            fb = " ".join(c for a in ans for c in a["comments"]) + " " + \
                 " ".join(q["comments"].values())
            if any(re.search(p, fb, re.I) for p in ANSWER_LEAK):
                rep.add("WARN", f"{label}: feedback seems to state the right answer; a pointer "
                                f"should say where to look, not what is right.")
        if role == "exam" and not q["points"]:
            rep.add("WARN", f"{label}: 0 points on an exam question.")
        if role == "practice" and canvas.get("hide_in_gradebook") and q["points"]:
            rep.add("ERROR", f"{label}: worth {q['points']} points - a hidden quiz needs "
                             f"points_possible=\"0\" on every question.")

        stem_l = q["stem"].lower()
        for p in LECTURE_REFS:
            if re.search(p, stem_l):
                rep.add("WARN", f"{label}: stem refers to a lecture/exercise ({show(p)}) - "
                                f"pose the situation generically.")
                break
        for p in TOOL_OPERATION:
            if re.search(p, stem_l):
                rep.add("WARN", f"{label}: stem may ask how to operate a tool or which software "
                                f"function to pick ({show(p)}) - ask about the concept behind it.")
                break

        lone = []
        for part in [q["stem"]] + texts:
            plain = outside_math(part)
            for m in ITALIC.finditer(plain):
                before = plain[:m.start()]
                if before.count("(") <= before.count(")"):
                    lone.append(m.group(1))
        if lone:
            rep.add("WARN", f"{label}: software name *{lone[0]}* stands alone - write the general term "
                            f"first and the software name in parentheses, e.g. 'adiabatisk rand "
                            f"(Perfectly Insulated)'. A term used across programs (e.g. bonded) needs no italics.")

        if args.decimal == "comma":
            for part in [q["stem"]] + texts:
                bad = [m for m in math_spans(part) if re.search(r"\d\.\d", m)]
                bad += [m for m in math_spans(part) if re.search(r"\d,\d", m)]
                if bad:
                    fixed = re.sub(r"(\d)[.,](\d)", r"\1{,}\2", bad[0])
                    rep.add("WARN", f"{label}: decimal in math written ${bad[0]}$ - write "
                                    f"${fixed}$ (decimal comma in braces, so LaTeX adds no space).")
                    break
                plain = re.findall(r"(?<![\w.])\d+\.\d+(?![\w.])", outside_math(part))
                if plain:
                    rep.add("WARN", f"{label}: decimal point in {plain[0]!r} - Swedish uses a "
                                    f"decimal comma.")
                    break

        comments = [c for a in ans for c in a["comments"]] + list(q["comments"].values())
        slashed = [m for part in [q["stem"]] + texts + comments for m in math_spans(part)
                   if "/" in UNIT_TEXT.sub("", m)] if args.division == "frac" else []
        if slashed:
            hint = frac_hint(slashed[0])
            rep.add("WARN", f"{label}: division written with a slash in ${slashed[0]}$ - write it as "
                            f"a fraction, also inline, e.g. ${hint}$.")

        key = norm(q["stem"])
        if key in seen_stems:
            rep.add("WARN", f"{label}: same stem as {seen_stems[key]}.")
        seen_stems[key] = label

        if n_correct == 1 and len(ans) >= 2:
            lens = [visible_len(t) for t in texts]
            c = lens[[a["correct"] for a in ans].index(True)]
            d = [l for l, a in zip(lens, ans) if not a["correct"]]
            mean_d = statistics.mean(d)
            ratio = c / mean_d if mean_d else 1.0
            ratios.append(ratio)
            # Lengths may differ; what must not exist is a pattern across the quiz.
            if c > max(d):
                longest += 1
            elif c < min(d):
                shortest += 1
            if min(lens) < 0.4 * max(lens):
                rep.add("WARN", f"{label}: one option is far shorter than another ({min(lens)} vs "
                                f"{max(lens)} chars) - check that it is not a throwaway.")

    if ratios:
        n = len(ratios)
        mean_r = statistics.mean(ratios)
        middle = n - longest - shortest
        rep.add("INFO", f"length pattern: correct option longest in {longest}/{n}, shortest in "
                        f"{shortest}/{n}, in between in {middle}/{n}; mean length ratio "
                        f"correct/distractors {mean_r:.2f}.")
        problems = []
        if longest / n > 0.40:
            problems.append(f"longest in {longest}/{n}")
        if shortest / n > 0.40:
            problems.append(f"shortest in {shortest}/{n}")
        if n >= 8 and longest == 0:
            problems.append("never the longest")
        if n >= 8 and shortest == 0:
            problems.append("never the shortest")
        if n >= 8 and middle / n > 0.65:
            problems.append(f"in between in {middle}/{n} (chance is about half)")
        if not 0.85 <= mean_r <= 1.15:
            problems.append(f"mean ratio {mean_r:.2f}")
        if n >= 5 and problems:
            rep.add("WARN", "quiz-level length pattern (" + ", ".join(problems) + "): vary it so "
                            "the correct option is sometimes the longest, sometimes the shortest "
                            "and sometimes in between.")

    # --- reuse against earlier quizzes -----------------------------------
    if against:
        for q in qs:
            a = norm(q["stem"])
            best = (0.0, None)
            for src, qname, stem in against:
                if src == Path(path).resolve():
                    continue
                b = norm(stem)
                sm = difflib.SequenceMatcher(None, a, b)
                if sm.real_quick_ratio() < 0.70 or sm.quick_ratio() < 0.70:
                    continue
                r = sm.ratio()
                if r > best[0]:
                    best = (r, f"{src.name} / {qname}")
            if best[0] >= 0.70:
                rep.add("WARN", f"{q['name']}: stem {best[0]:.0%} similar to {best[1]} - "
                                f"a new deliverable needs new questions.")
    return rep, role, len(qs)


def collect_against(paths):
    out = []
    for p in paths:
        p = Path(p)
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in (".qmd", ".json")]
        for f in files:
            for name, stem in stems_from(f):
                out.append((f.resolve(), name, stem))
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--role", choices=["auto", "practice", "exam"], default="auto")
    ap.add_argument("--against", nargs="*", default=[])
    ap.add_argument("--cap", type=int)
    ap.add_argument("--decimal", choices=CHOICES["decimal"])
    ap.add_argument("--division", choices=CHOICES["division"])
    ap.add_argument("--options", type=int, default=4)
    prefs = ap.add_mutually_exclusive_group()
    prefs.add_argument("--preferences", metavar="PREFERENCES.md",
                       help="read the settings from this file instead of finding it")
    prefs.add_argument("--no-preferences", action="store_true",
                       help="ignore preferences.md and use the core defaults")
    args = ap.parse_args()

    settings, source = load_settings(args)
    vars(args).update(settings)
    print(f"settings: decimal {settings['decimal']}, division {settings['division']}, "
          f"practice_hidden {str(settings['practice_hidden']).lower()}, cap {settings['cap']}"
          f"  (from {source}; command-line options win)\n")

    against = collect_against(args.against)
    errors = 0
    for f in args.files:
        rep, role, n = check_file(f, args, against)
        print(f"== {Path(f).name}  (role: {role}, {n} questions)")
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        for level, msg in sorted(rep.items, key=lambda x: order[x[0]]):
            print(f"{level:5}  {msg}")
        print(f"-- {rep.count('ERROR')} error(s), {rep.count('WARN')} warning(s)\n")
        errors += rep.count("ERROR")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
