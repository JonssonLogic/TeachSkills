#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6", "pymupdf>=1.24"]
# ///
"""The helpers of the compendium-companion skill: the compendium's structure, the rules a script
can check, rendering, the line breaks in the PDF, and non-breaking spaces.

    python compendium.py status PATH [--outline]
    python compendium.py check PATH [--chapter NAME] [--uncited] [--final]
    python compendium.py render PATH [--pdf] [--chapter TITLE ...] [--keep]
    python compendium.py lines PDF [--lang sv]
    python compendium.py nbsp FILE.qmd [FILE.qmd ...] [--dry-run]

PATH is the compendium's main .qmd (the file whose front matter has the compendium: block and
which includes the chapters), its folder, or one of its chapters.

status  the compendium's files in the order the main file includes them, the project files the
        compendium: block names, and per file its sections, figures, placeholders and skeleton
        notes; --outline adds every heading, figure and table with its id.
check   citations and cross-references that resolve, ids defined once, figures and tables
        referred to, placeholders with an id and a caption, images that exist and go in at their
        natural size, phrases that assume the reading order or point at the sources, the
        glossary's words to avoid, a plain space between a number and its unit, decimals, table
        captions, and the teacher's conventions (one line per paragraph, prose only, no arrows,
        quotation marks). --final also reports what must be gone when the compendium is finished:
        placeholders, skeleton notes and TODO marks. --uncited lists the sentences with a number
        and no citation.
render  quarto render to HTML (with --pdf: the PDF), the citations and cross-references that did
        not resolve, the PDF saved in the review folder (with --chapter: chapters on their own),
        and the line check of the PDF. HTML output is deleted unless it was there before.
lines   in a rendered PDF: a number and its unit, a word such as "figur" and its number, or a
        number at its thousands space, split over two lines (also across a page break).
nbsp    writes a non-breaking space (backslash space) between a number and its unit, in a number's
        thousands space and after the designations in nbsp_words, in the prose.

Settings: the core defaults, then the teacher's preferences.md (its compendium_companion: block,
found through local-config.json), then the compendium: block in the main file's front matter.
--no-preferences leaves out the teacher's preferences.

Exit code 1 if a check finds an ERROR or a render fails, otherwise 0.
"""
from __future__ import annotations

import argparse
import importlib
import json
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, namedtuple
from pathlib import Path

SKILL = "compendium-companion"
BLOCK = "compendium_companion"          # the settings block in the teacher's preferences.md
PROJECT = "compendium"                  # the block in the main file's front matter
SKILL_DIR = Path(__file__).resolve().parents[1]

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

CORE_SETTINGS = {
    "decimal": None,               # comma or point; from the language when unset
    "one_line_paragraphs": False,  # each paragraph on one line in the source
    "prose_only": False,           # no lists, bold or italics in the body text
    "no_arrows": False,            # no arrows in the prose
    "range_break": True,           # a range such as 3–5 mm may break after its dash
    "quote_marks": None,           # the quotation marks the prose uses, e.g. "”…”"
    "text_width": None,            # the text width, e.g. "15.9cm": for the figure-width check
    "nbsp_words": [],              # designations bound to the number after them, e.g. ["DN"]
}
FILE_KEYS = ("rules", "progress", "glossary", "overview", "figures", "photos")
FOLDER_KEYS = ("sources", "originals", "graphics", "review")
COMMA_LANGUAGES = {"sv", "da", "nb", "nn", "no", "fi", "de", "fr", "nl", "es", "it", "pt", "pl", "cs"}
CROSSREF_PREFIXES = {"sec", "fig", "tbl", "eq", "lst", "thm", "lem", "cor", "prp", "cnj", "def",
                     "exm", "exr", "apx"}

# Phrases per language, as warnings to look at. A compendium is a reference work that is not read
# from the start, and the citation, not the sentence, does the referring.
READING_ORDER = {
    "sv": [r"längre fram", r"längre (?:ned|ner|bak)", r"(?:föregående|förra|nästa) (?:kapitel|avsnitt)(?:et)?",
           r"som vi (?:har )?(?:såg|sett)", r"så här långt", r"hittills i (?:kompendiet|boken|kapitlet)",
           r"härnäst", r"beskrevs (?:i|ovan|tidigare)", r"som (?:har )?nämnts", r"nämndes tidigare",
           r"tidigare i (?:kompendiet|boken|kapitlet|texten)", r"vi återkommer"],
    "en": [r"later (?:in|on)", r"(?:the )?previous (?:chapter|section)", r"(?:the )?next (?:chapter|section)",
           r"as we (?:have )?(?:saw|seen)", r"so far", r"(?:as )?(?:described|mentioned) (?:earlier|above|before)",
           r"earlier in (?:this|the) (?:compendium|book|chapter|text)", r"we will (?:return|come back)"],
}
SOURCE_PHRASES = {
    "sv": [r"(?:enligt|som) käll(?:an|orna)",
           r"käll(?:an|orna) (?:kallar|anger|säger|skriver|rekommenderar|nämner|beskriver|menar|föreslår)"],
    "en": [r"according to the sources?",
           r"the sources? (?:call|calls|say|says|state|states|recommend|recommends|give|gives|suggest|suggests)"],
}
PLACEHOLDER_WORDS = {"sv": "Figurplats", "en": "Figure placeholder"}
REF_WORDS = {"sv": ["figur", "tabell", "avsnitt", "kapitel", "ekvation", "bilaga"],
             "en": ["figure", "table", "section", "chapter", "equation", "appendix"]}
REVIEW_DEFAULT = {"sv": "granskning"}

UNIT_WORDS = ["varv/min", "r/min", "rpm", "°C", "HRC", "HV", "HB", "dB", "SEK", "EUR", "kWh", "Wh",
              "kr", "st", "min", "rad", "bar", "%", "‰", "€"]
UNIT = (r"(?:" + "|".join(re.escape(u) for u in sorted(UNIT_WORDS, key=len, reverse=True))
        + r"|[kMGmµμcdn]?(?:Nmm|Nm|Pa|Hz|m|g|s|N|J|W|V|A|t|l|L)(?:/(?:s|min|h|m)²?|[²³])?)(?![\w])")
UNIT_START = re.compile(r"^" + UNIT)
PROTECTED = re.compile(r"\$\$.*?\$\$|\$(?=\S)(?:\\.|[^$\\\n])+?(?<=\S)\$(?!\d)|`[^`\n]*`"
                       r"|\]\([^)\n]*\)|\{\{<.*?>\}\}|\{[^}\n]*\}|<!--.*?-->|<[^>\n]+>|https?://\S+")
INLINE_MATH = re.compile(r"\$(?=\S)(?:\\.|[^$\\\n])+?(?<=\S)\$(?!\d)")
CITE = re.compile(r"(?<![\w@.\\])-?@([A-Za-z0-9_][\w:.#$%&\-+?<>~/]*)")
ID_ATTR = re.compile(r"\{[^}\n]*?#([A-Za-z][\w:.-]*)[^}\n]*\}")
CHUNK_LABEL = re.compile(r"^\s*#\|\s*label:\s*['\"]?([\w:.-]+)")
IMAGE = re.compile(r"!\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)(\{[^}\n]*\})?")
INCLUDE = re.compile(r"\{\{<\s*include\s+(\"[^\"]+\"|'[^']+'|\S+)\s*>\}\}")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*(\{[^}]*\})?\s*$")
ATTR_KV = re.compile(r"([A-Za-z][\w-]*)=(\"[^\"]*\"|'[^']*'|[^\s}]+)")
ARROWS = re.compile(r"→|⇒|⟶|⟹|←|⇐|↔|⇔|(?<![-<!])->|=>")
BOLD = re.compile(r"\*\*[^*\n]+\*\*|__[^_\n]+__")
ITALIC = re.compile(r"(?<![*\w\\])\*(?![\s*])[^*\n]+?(?<![\s\\])\*(?![*\w])"
                    r"|(?<![_\w\\])_(?![\s_])[^_\n]+?(?<![\s\\])_(?![_\w])")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
MATERIAL_NUMBER = re.compile(r"[0-3]\.\d{4}")      # EN 10027-2 material numbers such as 1.0038
TODO = re.compile(r"\bTODO\b|\bFIXME\b|\bXXX\b|\?\?\?")

Line = namedtuple("Line", "path n kind text ctx")
Issue = namedtuple("Issue", "level path n message")


def note(message):
    print(f"note: {message}", file=sys.stderr)


def need(module, package):
    """Import a package the command needs, with a hint when it is missing."""
    try:
        return importlib.import_module(module)
    except ImportError:
        sys.exit(f"This command needs {package}. Run the script with 'uv run compendium.py ...', "
                 f"which provides it, or install it for this Python: python -m pip install {package}")


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except OSError as e:
        sys.exit(f"cannot read {path}: {e}")
    except UnicodeDecodeError:
        sys.exit(f"{path} is not UTF-8 text")


# ---------------------------------------------------------------------------
# Settings: the core defaults, the teacher's preferences.md, the project's compendium: block

def local_config():
    """local-config.json in the skill folder (written by the install script), or {}."""
    path = SKILL_DIR / "local-config.json"
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {path}: {e}")


def find_preferences():
    config = local_config()
    path = config.get("preferences")
    if path:
        if Path(path).is_file():
            return Path(path)
        note(f"local-config.json names {path}, which does not exist; using the core defaults.")
        return None
    private = config.get("private_dir")
    base = Path(private) if private else Path.home() / ".claude" / "teachskills"
    path = base / SKILL / "preferences.md"
    return path if path.is_file() else None


def front_matter(text):
    """(front matter text, body text, the body's first line number)."""
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if not m:
        return "", text, 1
    return m.group(1), text[m.end():], text[:m.end()].count("\n") + 1


def read_yaml(front, where):
    if not front.strip():
        return {}
    yaml = need("yaml", "pyyaml")
    try:
        data = yaml.safe_load(front) or {}
    except yaml.YAMLError as e:
        sys.exit(f"cannot read the front matter of {where}: {e}")
    if not isinstance(data, dict):
        sys.exit(f"the front matter of {where} must be a mapping of settings")
    return data


def length_pt(value):
    """A length such as "15.9cm", "160mm", "6.3in" or "453pt" in points, or None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    m = re.fullmatch(r"\s*([\d.]+)\s*(pt|cm|mm|in|px)?\s*", str(value))
    if not m:
        return None
    factor = {"pt": 1.0, None: 1.0, "cm": 72 / 2.54, "mm": 72 / 25.4, "in": 72.0, "px": 0.75}
    return float(m.group(1)) * factor[m.group(2)]


def settings_problem(s):
    """The first invalid setting as 'key: why', or None."""
    if s["decimal"] not in (None, "comma", "point"):
        return f"decimal: {s['decimal']!r} is not comma or point"
    for key in ("one_line_paragraphs", "prose_only", "no_arrows", "range_break"):
        if not isinstance(s[key], bool):
            return f"{key}: {s[key]!r} is not true or false"
    q = s["quote_marks"]
    if q is not None and not (isinstance(q, str) and (len(q) == 2 or (len(q) == 3 and q[1] == "…"))):
        return f"quote_marks: {q!r} must be the two marks, such as \"”…”\" or \"“…”\""
    if s["text_width"] is not None and length_pt(s["text_width"]) is None:
        return f"text_width: {s['text_width']!r} is not a length such as 15.9cm"
    if not isinstance(s["nbsp_words"], list) or not all(isinstance(w, str) for w in s["nbsp_words"]):
        return "nbsp_words: must be a list of words, such as [DN, EN]"
    return None


def load_settings(args, block):
    """Core defaults < the teacher's preferences < the project's compendium: block.
    Returns (settings, the list of what was used)."""
    settings, used = dict(CORE_SETTINGS), ["core defaults"]
    path = None
    if not getattr(args, "no_preferences", False):
        path = Path(args.preferences) if getattr(args, "preferences", None) else find_preferences()
    if path:
        front, _, _ = front_matter(read_text(path))
        prefs = read_yaml(front, path).get(BLOCK) or {}
        if not isinstance(prefs, dict):
            sys.exit(f"{BLOCK}: in {path} must be a block of settings.")
        for key, value in prefs.items():
            if key not in settings:
                note(f"unknown setting {BLOCK}.{key} in {path.name}")
                continue
            settings[key] = value
        used.append(f"preferences ({path})")
        problem = settings_problem(settings)
        if problem:
            sys.exit(f"{BLOCK}.{problem} (in {path})")
    for key in block:
        if key not in CORE_SETTINGS and key not in FILE_KEYS and key not in FOLDER_KEYS:
            note(f"unknown key {PROJECT}.{key} in the main file's front matter")
    overrides = {k: v for k, v in block.items() if k in CORE_SETTINGS}
    if overrides:
        settings.update(overrides)
        used.append("the compendium: block")
        problem = settings_problem(settings)
        if problem:
            sys.exit(f"{PROJECT}.{problem} (in the main file's front matter)")
    return settings, used


# ---------------------------------------------------------------------------
# The compendium: the main file, its chapters, the project files

def has_block(path):
    front, _, _ = front_matter(read_text(path))
    return bool(re.search(r"^" + PROJECT + r"\s*:", front, re.M))


def includes_of(text):
    """The files a .qmd includes, in order, outside code blocks."""
    out, fence = [], None
    for line in text.split("\n"):
        s = line.strip()
        if fence:
            if s.startswith(fence) and not s.lstrip(fence[0]).strip():
                fence = None
            continue
        m = re.match(r"^(`{3,}|~{3,})", s)
        if m:
            fence = m.group(1)
            continue
        out.extend(inc.strip("\"'") for inc in INCLUDE.findall(line))
    return out


def find_main(path):
    """(the main file, the chapter that was named or None)."""
    p = Path(path)
    if not p.exists():
        sys.exit(f"No such file or folder: {p}")
    if p.is_file():
        if p.suffix != ".qmd":
            sys.exit(f"{p.name} is not a .qmd file")
        if has_block(p) or includes_of(read_text(p)):
            return p.resolve(), None
        for candidate in sorted(p.resolve().parent.glob("*.qmd")):
            if candidate.resolve() != p.resolve() and \
                    p.name in [Path(i).name for i in includes_of(read_text(candidate))]:
                return candidate.resolve(), p.resolve()
        return p.resolve(), None
    qmds = sorted(p.glob("*.qmd"))
    if not qmds:
        sys.exit(f"No .qmd in {p}: a new compendium? Set it up first (SKILL.md, A); status works once the "
                 f"main file exists.")
    with_block = [q for q in qmds if has_block(q)]
    if len(with_block) == 1:
        return with_block[0].resolve(), None
    if len(with_block) > 1:
        sys.exit("More than one .qmd has a compendium: block: " + ", ".join(q.name for q in with_block)
                 + ". Name the main file.")
    including = [q for q in qmds if includes_of(read_text(q))]
    if len(including) == 1:
        return including[0].resolve(), None
    if len(qmds) == 1:
        return qmds[0].resolve(), None
    sys.exit(f"Cannot tell which .qmd in {p} is the main file (none has a compendium: block). Name it.")


class Compendium:
    def __init__(self, main, args):
        self.main = main
        self.dir = main.parent
        front, _, _ = front_matter(read_text(main))
        self.meta = read_yaml(front, main.name)
        block = self.meta.get(PROJECT) or {}
        if not isinstance(block, dict):
            sys.exit(f"{PROJECT}: in {main.name} must be a block of settings")
        self.block = block
        self.lang = str(self.meta.get("lang") or "en").split("-")[0].lower()
        if self.lang not in READING_ORDER:
            note(f"no phrase lists for lang {self.lang!r}; using the English ones")
        self.words = self.lang if self.lang in READING_ORDER else "en"
        self.settings, self.settings_used = load_settings(args, block)
        self.decimal = self.settings["decimal"] or ("comma" if self.lang in COMMA_LANGUAGES else "point")
        self.formats = self._formats()
        self.typst = any(f.startswith("typst") for f in self.formats) and "pdf" not in self.formats
        self.files, self.missing_includes = [], []
        self._collect(main, set())

    def _formats(self):
        fmt = self.meta.get("format")
        if isinstance(fmt, str):
            return {fmt: {}}
        if isinstance(fmt, dict):
            return {k: (v if isinstance(v, dict) else {}) for k, v in fmt.items()}
        return {"html": {}}

    def _collect(self, path, seen):
        if path in seen:
            return
        seen.add(path)
        text = read_text(path)
        self.files.append((path, text))
        for inc in includes_of(text):
            target = (path.parent / inc).resolve()
            if target.is_file():
                self._collect(target, seen)
            else:
                self.missing_includes.append((path, inc))

    def project_path(self, key):
        value = self.block.get(key)
        if not value and key == "review":
            value = REVIEW_DEFAULT.get(self.lang, "review")
        return (self.dir / str(value)) if value else None

    def bibliography(self):
        """(set of keys, or None when they cannot be read; the files; problems)."""
        bib = self.meta.get("bibliography")
        files = [bib] if isinstance(bib, str) else [str(b) for b in (bib or [])]
        keys, problems = set(), []
        for f in files:
            path = self.dir / f
            if not path.is_file():
                problems.append(f"the bibliography {f} does not exist")
                continue
            if path.suffix.lower() != ".bib":
                problems.append(f"{f}: only .bib files are read, so the citations are not checked")
                return None, files, problems
            keys.update(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", read_text(path)))
        return keys, files, problems

    def glossary_avoid(self):
        """([(word to avoid, the term to use)], a problem or None) from the glossary's tables."""
        path = self.project_path("glossary")
        if not path:
            return [], None
        if not path.is_file():
            return [], f"the glossary {path.name} does not exist"
        out, column, rows, has_column = [], None, 0, False
        for line in read_text(path).split("\n"):
            s = line.strip()
            if not s.startswith("|"):
                column = None
                continue
            cells = [c.strip() for c in s.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if column is None:
                heads = [re.sub(r"[*_`]", "", c).strip().lower() for c in cells]
                column = next((k for k, h in enumerate(heads) if h.startswith(("undvik", "avoid"))), -1)
                has_column = has_column or column >= 0
                continue
            rows += 1
            if column < 0 or column >= len(cells):
                continue
            term = re.sub(r"[*_`]", "", cells[0]).strip()
            for word in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", cells[column])):
                word = re.sub(r"[*_`\"”“'’]", "", word).strip()
                if word and word not in ("-", "–", "—"):
                    out.append((word, term))
        if rows and not has_column:
            return [], f"{path.name} has no column of words to avoid (headed \"Undvik\" or \"Avoid\")"
        return out, None

    def image_extensions(self):
        exts = []
        for name, opts in self.formats.items():
            ext = opts.get("default-image-extension")
            if not ext:
                ext = "pdf" if name in ("pdf", "beamer") else ("svg" if name.startswith("typst") else "png")
            exts.append((name, str(ext).lstrip(".")))
        return exts


# ---------------------------------------------------------------------------
# Reading a .qmd: one Line per line, with its kind and the divs around it

def parse_attrs(attr):
    """(id, classes, key-values) of an attribute block such as {#fig-x .callout-note k="v"}."""
    inner = attr.strip()
    if inner.startswith("{"):
        inner = inner[1:inner.rfind("}")] if "}" in inner else inner[1:]
    kv = {k: v.strip("\"'") for k, v in ATTR_KV.findall(inner)}
    rest = ATTR_KV.sub(" ", inner)
    ids = re.findall(r"(?:^|\s)#([A-Za-z][\w:.-]*)", rest)
    classes = set(re.findall(r"(?:^|\s)\.([A-Za-z][\w-]*)", rest))
    return (ids[0] if ids else None), classes, kv


def is_callout(div):
    return bool(div) and any(c.startswith("callout") for c in div["classes"])


def walk(path, text, words="en"):
    """Every line of a .qmd's body as Line(path, n, kind, text, ctx). Kinds: blank, code, fence,
    math, comment, div, divend, include, heading, table, caption, list, quote, image, text.
    ctx: callout, skeleton, placeholder (bool); fig, tbl (the id of a figure or table div around
    the line, or None); div (the innermost open div, or None); closed (for divend: the div)."""
    _, body, first = front_matter(text)
    stack, fence, math, comment, block = [], None, False, False, None
    title_word = PLACEHOLDER_WORDS.get(words, PLACEHOLDER_WORDS["en"]).lower()

    def ctx(closed=None):
        fig = next((d["id"] for d in reversed(stack) if (d["id"] or "").startswith("fig-")), None)
        tbl = next((d["id"] for d in reversed(stack) if (d["id"] or "").startswith("tbl-")), None)
        callouts = [d for d in stack if is_callout(d)]
        placeholder = bool(callouts) and (bool(fig) or any(
            d["kv"].get("title", "").strip().lower().startswith(title_word) for d in callouts))
        return {"callout": bool(callouts), "skeleton": any("skeleton" in d["classes"] for d in stack),
                "placeholder": placeholder, "fig": fig, "tbl": tbl,
                "div": stack[-1] if stack else None, "closed": closed}

    for k, line in enumerate(body.split("\n")):
        n, s = first + k, line.strip()
        if fence:
            if s.startswith(fence) and not s.lstrip(fence[0]).strip():
                fence = None
                yield Line(path, n, "fence", line, ctx())
            else:
                yield Line(path, n, "code", line, ctx())
            continue
        if comment:
            comment = "-->" not in line
            yield Line(path, n, "comment", line, ctx())
            continue
        if math:
            math = "$$" not in line
            yield Line(path, n, "math", line, ctx())
            continue
        m = re.match(r"^(`{3,}|~{3,})", s)
        if m:
            fence, block = m.group(1), None
            yield Line(path, n, "fence", line, ctx())
            continue
        if s.startswith("<!--"):
            comment = "-->" not in s[4:]
            yield Line(path, n, "comment", line, ctx())
            continue
        if s.startswith("$$"):
            math, block = s.count("$$") == 1, None
            yield Line(path, n, "math", line, ctx())
            continue
        if re.fullmatch(r":{3,}", s):
            closed = stack.pop() if stack else None
            block = None
            yield Line(path, n, "divend", line, ctx(closed))
            continue
        m = re.match(r"^:{3,}\s*(\S.*)$", s)
        if m:
            rest = m.group(1).strip()
            if rest.startswith("{"):
                did, classes, kv = parse_attrs(rest)
            else:
                did, classes, kv = None, {rest.split()[0]}, {}
            stack.append({"id": did, "classes": classes, "kv": kv, "path": path, "line": n, "texts": []})
            block = None
            yield Line(path, n, "div", line, ctx())
            continue
        if not s:
            kind, block = "blank", None
        elif block == "list" and not s.startswith("|"):
            kind = "list"
        elif block == "table" and s.startswith(("|", "+")):
            kind = "table"
        elif block == "caption":
            kind = "caption"
        elif INCLUDE.search(s):
            kind = "include"
        elif re.match(r"^#{1,6}\s", s):
            kind = "heading"
        elif s.startswith("|") or re.fullmatch(r"\+[-=:+]+\+", s):
            kind = "table"
        elif re.match(r"^:\s", s) or s.startswith("Table:"):
            kind = "caption"
        elif LIST_ITEM.match(line):
            kind = "list"
        elif s.startswith(">"):
            kind = "quote"
        elif s.startswith("!["):
            kind = "image"
        else:
            kind = "text"
        if kind != "blank" and block is None:
            block = kind
        if stack and kind in ("text", "image", "list", "quote"):
            stack[-1]["texts"].append((n, line))
        yield Line(path, n, kind, line, ctx())


def prose(line):
    """The line outside math, code, link targets, attributes, shortcodes, HTML and URLs."""
    return " ".join(PROTECTED.split(line))


def ids_on(line):
    return [i for i in ID_ATTR.findall(line) if "-" in i and i.split("-", 1)[0] in CROSSREF_PREFIXES]


def refs_and_cites(line):
    """([cross-referenced id], [citation key]) in the prose of a line."""
    refs, cites = [], []
    for raw in CITE.findall(prose(line)):
        key = raw.rstrip(".:#$%&-+?<>~/,;")
        prefix = key.split("-", 1)[0]
        if "-" in key and prefix.lower() in CROSSREF_PREFIXES:
            refs.append(key[0].lower() + key[1:])
        elif key:
            cites.append(key)
    return refs, cites


def sentences(text):
    return [t for t in re.split(r"(?<=[.!?])\s+(?=[A-ZÅÄÖÆØÜ0-9@$\"”(\[])", text) if t.strip()]


def cites_in_parentheses(text):
    """Citation keys written as @key (not [@key]) inside round parentheses: "(@key)" renders as
    "(Author (year))". Cross-references in parentheses, "(@fig-x)", are fine."""
    out, depth, bracket, i = [], 0, 0, 0
    while i < len(text):
        c = text[i]
        if c in "([)]":
            depth += {"(": 1, ")": -1}.get(c, 0)
            bracket += {"[": 1, "]": -1}.get(c, 0)
            depth, bracket = max(depth, 0), max(bracket, 0)
        elif c == "@" and depth and not bracket and not (i and (text[i - 1].isalnum() or text[i - 1] in "@.\\")):
            m = re.match(r"@([A-Za-z0-9_][\w:.#$%&\-+?<>~/]*)", text[i:])
            if m:
                key = m.group(1).rstrip(".:#$%&-+?<>~/,;")
                if not ("-" in key and key.split("-", 1)[0].lower() in CROSSREF_PREFIXES):
                    out.append(key)
                i += m.end()
                continue
        i += 1
    return out


# ---------------------------------------------------------------------------
# status

def plural(count, word):
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def cmd_status(args):
    main, _ = find_main(args.path)
    comp = Compendium(main, args)
    s = comp.settings
    engine = "Typst" if comp.typst else ("LaTeX" if "pdf" in comp.formats else "no PDF format")
    print(f"Compendium: {main.name} ({plural(len(comp.files), 'file')}, lang {comp.lang}, "
          f"decimal {comp.decimal}, PDF via {engine})")
    print("Settings: " + " < ".join(comp.settings_used))
    on = [k for k in ("one_line_paragraphs", "prose_only", "no_arrows") if s[k]]
    if not s["range_break"]:
        on.append("no break in a range")
    if s["quote_marks"]:
        on.append(f"quotation marks {s['quote_marks']}")
    if on:
        print("  conventions checked: " + ", ".join(on))
    if not comp.block:
        print(f"  The main file has no {PROJECT}: block, so the project files are not named "
              f"(reference/project-files.md).")
    print("Project files:")
    for key in FILE_KEYS:
        path = comp.project_path(key)
        if not path:
            print(f"  {key:<9} -")
            continue
        state = "" if path.is_file() else ": missing"
        if key == "glossary" and path.is_file():
            avoid, problem = comp.glossary_avoid()
            state = f": {plural(len(avoid), 'word')} to avoid" + (f" ({problem})" if problem else "")
        print(f"  {key:<9} {path.name}{state}")
    for key in FOLDER_KEYS:
        path = comp.project_path(key)
        if not path:
            print(f"  {key:<9} -")
        elif path.is_dir():
            count = len([p for p in path.iterdir() if not p.name.startswith(".")])
            print(f"  {key:<9} {path.name}/: {plural(count, 'item')}")
        else:
            print(f"  {key:<9} {path.name}/: not there yet")
    keys, bibs, problems = comp.bibliography()
    cited, totals, rows = set(), Counter(), []
    for path, text in comp.files:
        c, title, outline = Counter(), None, []
        section, prev = None, None          # [outline line, words, paragraphs] under the last heading

        def close():
            if section and (section[1] or section[2]):
                outline[section[0]] += f"  ({plural(section[1], 'word')}, {plural(section[2], 'paragraph')})"

        for ln in walk(path, text, comp.words):
            ctx = ln.ctx
            if ln.kind == "heading":
                m = HEADING.match(ln.text.strip())
                level, head = len(m.group(1)), m.group(2)
                hid = parse_attrs(m.group(3))[0] if m.group(3) else None
                c["chapter" if level == 1 else "section"] += 1
                if title is None and level == 1:
                    title = head + (f" {{#{hid}}}" if hid else "")
                close()
                outline.append(f"    {'  ' * (level - 1)}{'#' * level} {head}" + (f"  {{#{hid}}}" if hid else ""))
                section = [len(outline) - 1, 0, 0]
            elif ln.kind == "div":
                d = ctx["div"]
                if "skeleton" in d["classes"]:
                    c["skeleton note"] += 1
                    outline.append(f"      skeleton note (line {ln.n})")
                elif is_callout(d) and ctx["fig"]:
                    c["placeholder"] += 1
                    outline.append(f"      figure placeholder {{#{ctx['fig']}}}")
                elif is_callout(d) and ctx["placeholder"]:
                    c["placeholder"] += 1
                    outline.append(f"      figure placeholder without an id (line {ln.n})")
                elif (d["id"] or "").startswith("tbl-"):
                    c["table"] += 1
                    outline.append(f"      table {{#{d['id']}}}")
            if ln.kind in ("text", "image", "list", "quote", "heading", "caption", "table"):
                for m in IMAGE.finditer(ln.text):
                    did = parse_attrs(m.group(3))[0] if m.group(3) else None
                    c["figure"] += 1
                    outline.append(f"      figure {m.group(2)}" + (f"  {{#{did}}}" if did else ""))
                if ln.kind == "caption":
                    for tid in ids_on(ln.text):
                        if tid.startswith("tbl-"):
                            c["table"] += 1
                            outline.append(f"      table {{#{tid}}}")
                if not ctx["placeholder"] and not ctx["skeleton"]:
                    words = len(re.findall(r"[^\W\d_][\w'’-]*", prose(ln.text)))
                    c["word"] += words
                    if section is not None and ln.kind != "heading" and not ctx["fig"] and not ctx["tbl"]:
                        section[1] += words
                        if ln.kind == "text" and prev != "text":
                            section[2] += 1
                cited.update(refs_and_cites(ln.text)[1])
            prev = ln.kind
        close()
        totals.update(c)
        name = path.name
        title = title and f"# {title}"
        if path == main:
            name += " (the main file)"
            title = f"\"{comp.meta['title']}\"" if comp.meta.get("title") else title
        parts = [plural(c[k], k) for k in ("section", "word", "figure", "placeholder", "table", "skeleton note")
                 if c[k] or k in ("section", "word")]
        rows.append((name, title, parts, outline))
    if bibs:
        state = "; ".join(problems) if problems else \
            f"{plural(len(keys), 'entry').replace('entrys', 'entries')}, {len(cited & keys)} cited"
        print(f"Bibliography: {', '.join(bibs)}: {state}")
    else:
        print("Bibliography: none in the front matter")
    for path, inc in comp.missing_includes:
        print(f"  MISSING: {path.name} includes {inc}, which does not exist")
    print("Files, in the order the main file includes them:")
    for name, title, parts, outline in rows:
        print(f"  {name}" + (f": {title}" if title else "") + (" — " + ", ".join(parts) if parts else ""))
        if args.outline:
            for line in outline:
                print(line)
    print(f"In all: {plural(totals['chapter'], 'chapter heading')}, {plural(totals['section'], 'section heading')}, "
          f"{plural(totals['word'], 'word')}, {plural(totals['figure'], 'figure')}, "
          f"{plural(totals['placeholder'], 'placeholder')}, {plural(totals['skeleton note'], 'skeleton note')}")
    return 0


# ---------------------------------------------------------------------------
# check

def svg_width_pt(path):
    m = re.search(r"<svg\b[^>]*>", read_text(path)[:6000], re.S)
    if not m:
        return None
    w = re.search(r"\bwidth=\"([\d.]+)\s*(pt|px|in|cm|mm)?\"", m.group(0))
    if w:
        return length_pt(w.group(1) + (w.group(2) or "px"))
    vb = re.search(r"viewBox=\"\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)", m.group(0))
    return float(vb.group(1)) * 0.75 if vb else None


def natural_width(path):
    """The width in points of a drawn figure (SVG or PDF), or None."""
    if path.suffix.lower() == ".svg":
        return svg_width_pt(path)
    if path.suffix.lower() == ".pdf":
        pymupdf = need("pymupdf", "pymupdf")
        try:
            with pymupdf.open(str(path)) as doc:
                return doc[0].rect.width
        except Exception:
            return None
    return None


def check_compendium(comp, final=False):
    """The compendium's problems as Issue(level, path, line, message), and the sentences with a
    number and no citation as (path, line, sentence)."""
    issues, uncited = [], []
    s = comp.settings

    def add(level, path, n, message):
        issues.append(Issue(level, path, n, message))

    for path, inc in comp.missing_includes:
        add("ERROR", path, 0, f"includes {inc}, which does not exist")
    keys, bib_files, bib_problems = comp.bibliography()
    for problem in bib_problems:
        add("ERROR" if "does not exist" in problem else "WARN", comp.main, 0, problem)
    avoid, avoid_problem = comp.glossary_avoid()
    if avoid_problem:
        add("WARN", comp.main, 0, avoid_problem)
    suffixes = r"(?:s|n|en|et|er|erna|na|ar|arna|or|orna|ns|ens|ets)?"
    avoid_res = [(re.compile(r"(?<![\w-])" + re.escape(w) + suffixes + r"(?![\w-])", re.I), t) for w, t in avoid]
    order_res = [re.compile(r"(?<!\w)" + p + r"(?!\w)", re.I) for p in READING_ORDER[comp.words]]
    source_res = [re.compile(r"(?<!\w)" + p + r"(?!\w)", re.I) for p in SOURCE_PHRASES[comp.words]]
    placeholder_word = PLACEHOLDER_WORDS[comp.words].lower()
    quote_ok = {s["quote_marks"][0], s["quote_marks"][-1]} if s["quote_marks"] else None
    unit_space = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)? (?=" + UNIT + r")")
    thousands = re.compile(r"(?<![\w.,])\d{1,3}(?: \d{3})+(?!\d)")
    math_unit = re.compile(r"\$[^$\n]*?\d\s*\$ (?=" + UNIT + r")")
    word_space = [re.compile(r"(?<![\w-])" + re.escape(w) + r" (?=\d)") for w in s["nbsp_words"]]
    defined, refs = {}, []
    exts = comp.image_extensions()
    text_width = length_pt(s["text_width"])

    for path, text in comp.files:
        paragraph, para_start, list_warned = [], None, False
        plain_spaces = [0, None]                       # how many, and the first line

        def flush():
            nonlocal paragraph
            if paragraph:
                finish_paragraph(paragraph, para_start, path, comp, add, uncited)
            paragraph = []

        for ln in walk(path, text, comp.words):
            n, line, kind, ctx = ln.n, ln.text, ln.kind, ln.ctx
            if kind == "code":
                m = CHUNK_LABEL.match(line)
                if m:
                    defined.setdefault(m.group(1), []).append((path, n))
                continue
            if kind not in ("comment", "fence"):
                for did in ids_on(line):
                    defined.setdefault(did, []).append((path, n))
            if kind == "divend":
                flush()
                d = ctx["closed"]
                if d and (d["id"] or "").startswith("fig-") and not d["texts"]:
                    add("WARN", d["path"], d["line"], f"{{#{d['id']}}} has no caption: write a short one as the "
                                                      f"last paragraph in the div")
                if d and (d["id"] or "").startswith("tbl-") and d["texts"]:
                    k, caption = d["texts"][-1]
                    if len(sentences(prose(caption).strip())) > 1:
                        add("WARN", d["path"], k, "the table caption says more than what the table shows and its "
                                                  "sources: move the rest into the paragraph that refers to it")
                continue
            if kind == "div":
                flush()
                d = ctx["div"]
                if final and "skeleton" in d["classes"]:
                    add("ERROR", path, n, "a skeleton note is still here: move its guidance into the rules file "
                                          "and delete it")
                if is_callout(d) and ctx["placeholder"]:
                    if final:
                        add("ERROR", path, n, "a figure placeholder: the figure is still missing")
                    if not ctx["fig"]:
                        add("WARN", path, n, "a figure placeholder without an id: put it in a :::: {#fig-…} div "
                                             "with a short caption, so that the text can refer to it")
                continue
            if kind in ("blank", "comment", "fence", "math", "include"):
                flush()
                if kind == "math":
                    check_math(line, path, n, comp, add)
                if kind == "blank":
                    list_warned = False
                continue
            if ctx["skeleton"]:
                continue
            refs_here, cites_here = refs_and_cites(line)
            refs.extend((r, path, n) for r in refs_here)
            if keys is not None:
                for key in cites_here:
                    if key not in keys:
                        add("ERROR", path, n, f"@{key} is not in the bibliography" if bib_files
                            else f"@{key}: the front matter names no bibliography")
            if ctx["placeholder"]:
                continue
            for key in cites_in_parentheses(prose(line)):
                add("WARN", path, n, f"(@{key}) inside parentheses renders as \"(Author (year))\": write "
                                     f"[@{key}], or [se @{key}]")
            if kind == "text":
                if not paragraph:
                    para_start = n
                paragraph.append(line)
            else:
                flush()
            text_parts = prose(line)
            if ctx["callout"] and not ctx["fig"] and kind == "text" and \
                    text_parts.strip().lower().startswith(placeholder_word):
                add("WARN", path, n, "a figure placeholder without an id: put it in a :::: {#fig-…} div with a "
                                     "short caption, so that the text can refer to it")
                if final:
                    add("ERROR", path, n, "a figure placeholder: the figure is still missing")
                continue
            for m in IMAGE.finditer(line):
                check_image(m, path, n, comp, exts, text_width, add)
            for rx in order_res:
                for m in rx.finditer(text_parts):
                    add("WARN", path, n, f"\"{m.group(0)}\" assumes the reading order: say where it is, with a "
                                         f"cross-reference")
            for rx in source_res:
                for m in rx.finditer(text_parts):
                    add("WARN", path, n, f"\"{m.group(0)}\" points at the sources: let the citation do it")
            for rx, term in avoid_res:
                for m in rx.finditer(text_parts):
                    add("WARN", path, n, f"\"{m.group(0)}\": the glossary says \"{term}\"")
            spaces = (len(unit_space.findall(text_parts)) + len(thousands.findall(text_parts))
                      + len(math_unit.findall(line)) + sum(len(rx.findall(text_parts)) for rx in word_space))
            if spaces:
                plain_spaces[0] += spaces
                plain_spaces[1] = plain_spaces[1] or n
            if comp.decimal == "comma":
                for m in re.finditer(r"(?<![\w.,/])\d+\.\d+(?![\w.])", text_parts):
                    if not MATERIAL_NUMBER.fullmatch(m.group(0)):
                        add("WARN", path, n, f"\"{m.group(0)}\": a decimal point; the compendium uses the decimal comma")
            for m in INLINE_MATH.finditer(line):
                check_math(m.group(0), path, n, comp, add)
            if kind == "caption":
                caption = prose(re.sub(r"^\s*(?::|Table:)\s*", "", line)).strip()
                if len(sentences(caption)) > 1:
                    add("WARN", path, n, "the table caption says more than what the table shows and its sources: "
                                         "move the rest into the paragraph that refers to it")
            if s["no_arrows"]:
                for m in ARROWS.finditer(text_parts):
                    add("WARN", path, n, f"\"{m.group(0)}\": an arrow in the prose; say it in words")
            if quote_ok is not None:
                for m in re.finditer(r"[\"“”„«»]", text_parts):
                    if m.group(0) not in quote_ok:
                        add("WARN", path, n, f"{m.group(0)}: the compendium's quotation marks are {s['quote_marks']}")
            if s["prose_only"] and not ctx["callout"] and kind in ("text", "list", "quote"):
                if kind == "list" and not list_warned and LIST_ITEM.match(line):
                    add("WARN", path, n, "a list in the body text (prose only, unless the rules file names an "
                                         "exception)")
                    list_warned = True
                if BOLD.search(text_parts):
                    add("WARN", path, n, "bold in the body text (prose only, unless the rules file names an "
                                         "exception)")
                elif ITALIC.search(text_parts):
                    add("WARN", path, n, "italics in the body text (prose only, unless the rules file names an "
                                         "exception)")
            if final:
                for m in TODO.finditer(text_parts):
                    add("ERROR", path, n, f"\"{m.group(0)}\" is still in the text")
        flush()
        if plain_spaces[0]:
            add("WARN", path, plain_spaces[1], f"{plural(plain_spaces[0], 'plain space')} between a number and its "
                                               f"unit, in a number or after a designation (the first here): "
                                               f"nbsp --dry-run lists them")

    for did, places in defined.items():
        for path, n in places[1:]:
            first = places[0]
            add("ERROR", path, n, f"{{#{did}}} is defined twice (first in {first[0].name}, line {first[1]}): "
                                  f"ids must be unique in the whole compendium")
    referred = {r for r, _, _ in refs}
    for r, path, n in refs:
        if r not in defined:
            add("ERROR", path, n, f"@{r} refers to an id that is not defined")
    for did, places in defined.items():
        if did.startswith(("fig-", "tbl-")) and did not in referred:
            path, n = places[0]
            add("WARN", path, n, f"{{#{did}}} is never referred to: refer to it from the text (@{did})")
    return issues, uncited


def check_math(tex, path, n, comp, add):
    if comp.decimal != "comma":
        return
    plain = re.sub(r"[_^]\{[^}]*\}", " ", tex)              # indices such as x_{1,2}
    if re.search(r"(?<![\w.])\d+\.\d+(?![\w.])", plain):
        add("WARN", path, n, f"a decimal point in math ({tex.strip()[:40]}): the compendium uses the decimal comma")
    if comp.typst:
        if "{,}" in tex:
            add("WARN", path, n, "{,} in math: Typst sets it as \"2, 5\"; write \\text{2,5}")
    elif re.search(r"\d,\d", re.sub(r"\\text\{[^}]*\}", " ", plain)):
        add("WARN", path, n, f"a decimal comma in math without braces ({tex.strip()[:40]}): write 2{{,}}5, or "
                             f"a space follows the comma")


def check_image(m, path, n, comp, exts, text_width, add):
    target, attrs = m.group(2), m.group(3) or ""
    if re.match(r"https?://", target):
        return
    file = comp.dir / target
    kv = parse_attrs(attrs)[2] if attrs else {}
    if file.suffix:
        if not file.is_file():
            add("ERROR", path, n, f"the image {target} does not exist")
            return
        found = [file]
    else:
        found, missing = [], []
        for fmt, ext in exts:
            f = file.with_name(f"{file.name}.{ext}")
            if f.is_file():
                found.append(f)
            else:
                missing.append(f"{f.name} (for {fmt})")
        if not found:
            add("ERROR", path, n, f"the image {target} does not exist: " + ", ".join(missing))
            return
        if missing:
            add("WARN", path, n, f"the image {target}: no " + ", ".join(missing))
    drawn = [f for f in found if f.suffix.lower() in (".svg", ".pdf")]
    if not drawn:
        return                                          # a photograph may be scaled
    natural = natural_width(drawn[0])
    width = str(kv.get("width") or "")
    if width or kv.get("height"):
        printed = None
        if width.endswith("%") and text_width:
            printed = float(width[:-1]) / 100 * text_width
        elif width and not width.endswith("%"):
            printed = length_pt(width)
        if printed and natural:
            scale = printed / natural
            if abs(scale - 1) > 0.10:
                bigger = scale > 1
                add("WARN", path, n, f"{target} is {'enlarged' if bigger else 'shrunk'} to {scale:.0%} by its "
                                     f"width, so its labels print {'larger' if bigger else 'smaller'} than in the "
                                     f"other figures: draw it at the width it prints at and leave out width=")
        else:
            add("WARN", path, n, f"{target} has a width: a drawn figure goes in at its natural size, so that its "
                                 f"labels print at the size they were drawn at")
    elif natural and text_width and natural > text_width * 1.005:
        add("WARN", path, n, f"{target} is {natural / text_width:.0%} of the text width: it is shrunk to fit and its "
                             f"labels with it (the white margins of the saved file count)")


def finish_paragraph(paragraph, start, path, comp, add, uncited):
    if comp.settings["one_line_paragraphs"] and len(paragraph) > 1:
        add("WARN", path, start, f"a paragraph over {len(paragraph)} lines: write each paragraph on one line")
    ref_words = "|".join(REF_WORDS[comp.words])
    for sentence in sentences(" ".join(p.strip() for p in paragraph)):
        if refs_and_cites(sentence)[1]:
            continue
        bare = re.sub(r"\{[^}]*\}|\]\([^)]*\)|@[\w:.-]+", " ", sentence)
        bare = re.sub(r"(?i)\b(?:" + ref_words + r")\s+\d[\d.]*", " ", bare)
        if re.search(r"\d", bare):
            uncited.append((path, start, sentence.strip()))


def print_issues(issues, label, only=None):
    shown = [i for i in issues if only is None or i.path == only]
    for level, path, n, message in sorted(shown, key=lambda i: (str(i.path), i.n, i.level)):
        where = f"{path.name}:{n}" if n else path.name
        print(f"{level:<5}  {where}: {message}")
    errors = sum(1 for i in shown if i.level == "ERROR")
    warnings = sum(1 for i in shown if i.level == "WARN")
    print(f"{label}: {errors} error(s), {warnings} warning(s)")
    return errors


def cmd_check(args):
    main, chapter = find_main(args.path)
    comp = Compendium(main, args)
    only = chapter
    if args.chapter:
        hits = [p for p, _ in comp.files if args.chapter.lower() in p.name.lower()]
        if not hits:
            sys.exit(f"No file of the compendium matches {args.chapter!r}")
        only = hits[0]
    print("Settings: " + " < ".join(comp.settings_used))
    issues, uncited = check_compendium(comp, final=args.final)
    if only:
        uncited = [u for u in uncited if u[0] == only]
    if args.uncited:
        print(f"Sentences with a number and no citation ({len(uncited)}): look at each; a worked example's "
              f"invented numbers need none")
        for path, n, sentence in uncited:
            print(f"  {path.name}:{n}: {sentence[:160]}")
    elif uncited:
        note(f"{plural(len(uncited), 'sentence')} with a number and no citation; list them with --uncited")
    label = (only.name if only else main.name) + (" (final)" if args.final else "")
    return 1 if print_issues(issues, label, only) else 0


# ---------------------------------------------------------------------------
# render and lines

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def run_quarto(main, to):
    quarto = shutil.which("quarto")
    if not quarto:
        sys.exit("Quarto is not on the PATH: install Quarto 1.4 or newer (https://quarto.org).")
    output = ""
    for attempt in (1, 2):
        result = subprocess.run([quarto, "render", main.name, "--to", to], cwd=str(main.parent), capture_output=True)
        output = ANSI.sub("", (result.stdout + result.stderr).decode("utf-8", errors="replace"))
        if result.returncode == 0:
            return True, output
        if attempt == 1 and "_files" in output:          # a sync client can hold the folder
            time.sleep(2)
            continue
        break
    return False, output


def render_report(output):
    """(unresolved cross-references, missing citations, other warning lines) from Quarto's log."""
    crossrefs = sorted(set(re.findall(r"Unable to resolve crossref @([\w:.-]+)", output)))
    citations = sorted(set(re.findall(r"[Cc]itation ([^\s]+) not found", output)))
    other = [line.strip() for line in output.splitlines()
             if re.search(r"WARN|ERROR|Error", line) and "resolve crossref" not in line and "not found" not in line]
    return crossrefs, citations, other


def cmd_render(args):
    main, _ = find_main(args.path)
    comp = Compendium(main, args)
    to = ("typst" if comp.typst else "pdf") if args.pdf else "html"
    stem = main.with_suffix("")
    html, html_files, pdf = stem.with_suffix(".html"), main.parent / f"{stem.name}_files", stem.with_suffix(".pdf")
    before = {p: p.exists() for p in (html, html_files, pdf)}
    print(f"Rendering {main.name} to {to} …")
    started = time.time()
    ok, output = run_quarto(main, to)
    crossrefs, citations, other = render_report(output)
    for r in crossrefs:
        print(f"ERROR  @{r}: the cross-reference did not resolve")
    for c in citations:
        print(f"ERROR  @{c}: the citation is not in the bibliography")
    for line in other[:12]:
        print(f"WARN   {line}")
    if len(other) > 12:
        print(f"WARN   … and {len(other) - 12} more lines with a warning")
    if not ok:
        print(output[-3000:])
        print(f"The render failed after {time.time() - started:.0f} s.")
        return 1
    print(f"Rendered in {time.time() - started:.0f} s: {len(crossrefs)} unresolved cross-reference(s), "
          f"{len(citations)} missing citation(s), {len(other)} other warning line(s)")
    status = 1 if crossrefs or citations else 0
    if args.pdf:
        if not pdf.is_file():
            print(f"no {pdf.name} after the render")
            return 1
        review = comp.project_path("review")
        review.mkdir(parents=True, exist_ok=True)
        saved = review / pdf.name
        shutil.copy2(pdf, saved)
        if not before[pdf]:
            pdf.unlink()
        print(f"PDF: {saved}")
        if args.chapter:
            save_chapters(saved, args.chapter, review)
        gitignore_hint(comp, review)
        lines_report(saved, comp.settings, comp.words)
    for path in (html, html_files):
        if args.keep or before[path] or not path.exists():
            continue
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink()
    if args.keep and html.exists():
        print(f"HTML kept: {html}")
    return status


def gitignore_hint(comp, review):
    """A note when the review folder lies in a git repository that does not ignore it."""
    git = shutil.which("git")
    if not git:
        return
    inside = subprocess.run([git, "-C", str(comp.dir), "rev-parse", "--is-inside-work-tree"], capture_output=True)
    if inside.returncode != 0:
        return
    ignored = subprocess.run([git, "-C", str(comp.dir), "check-ignore", "-q", str(review / "x.pdf")],
                             capture_output=True)
    if ignored.returncode == 1:
        note(f"{review.name}/ is not in .gitignore: the review PDFs should stay out of the repository")


def shares_page(doc, index, title):
    """True when the page where a chapter starts also holds the end of the chapter before it:
    text above the chapter's heading, below the running head. True also when the heading cannot
    be found, so that no text is lost."""
    page = doc[index]
    h = page.rect.height
    hits = [r for r in page.search_for(title[:60]) if r.y0 > 0.09 * h] if title else []
    if not hits:
        return True
    top = hits[0].y0
    for x0, y0, x1, y1, text, *_ in page.get_text("blocks"):
        text = text.strip()
        if text and y1 < top - 2 and y0 > 0.09 * h and not re.fullmatch(r"[\divxlcIVXLC]+", text):
            return True
    return False


def save_chapters(pdf_path, wanted, review):
    """Save the chapters whose title contains a wanted word (or the n-th top-level bookmark) as
    PDFs of their own, found through the PDF's outline."""
    pymupdf = need("pymupdf", "pymupdf")
    with pymupdf.open(str(pdf_path)) as doc:
        top = [(t, p) for level, t, p in doc.get_toc() if level == 1]
        if not top:
            note("the PDF has no outline, so its chapters cannot be found")
            return
        for want in wanted:
            if want.isdigit() and 1 <= int(want) <= len(top):
                k = int(want) - 1
            else:
                k = next((i for i, (t, _) in enumerate(top) if want.lower() in t.lower()), None)
            if k is None:
                note(f"no chapter in the outline matches {want!r}: " + "; ".join(t for t, _ in top))
                continue
            first = top[k][1] - 1
            if k + 1 < len(top):
                nxt = top[k + 1][1] - 1                 # where the next chapter starts
                last = nxt if shares_page(doc, nxt, top[k + 1][0]) else nxt - 1
            else:
                last = doc.page_count - 1
            last = max(first, last)
            out = pymupdf.open()
            out.insert_pdf(doc, from_page=first, to_page=last)
            name = re.sub(r"[^\w-]+", "_", top[k][0]).strip("_") or f"kapitel_{k + 1}"
            target = review / f"{name}.pdf"
            out.save(str(target))
            out.close()
            print(f"Chapter: {target} (PDF pages {first + 1}–{last + 1})")


def body_lines(doc):
    """The text lines of a PDF in reading order, without page numbers and running heads:
    [(page label, text, x0, x1, left edge, right edge of the page's text)]."""
    pages, margin_texts = [], Counter()
    for page in doc:
        h = page.rect.height
        lines = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                text = "".join(span["text"] for span in line["spans"]).strip()
                if not text:
                    continue
                x0, y0, x1, y1 = line["bbox"]
                in_margin = y1 < 0.09 * h or y0 > 0.91 * h
                lines.append((text, x0, x1, in_margin))
                if in_margin:
                    margin_texts[re.sub(r"\d+", "#", text)] += 1
        pages.append(lines)
    out = []
    for k, (page, lines) in enumerate(zip(doc, pages)):
        label = page.get_label() or str(k + 1)
        body = [(t, x0, x1) for t, x0, x1, m in lines
                if not (m and (re.fullmatch(r"[\divxlcIVXLC]+", t) or margin_texts[re.sub(r"\d+", "#", t)] > 1))]
        if not body:
            continue
        xs0 = sorted(x0 for _, x0, _ in body)
        xs1 = sorted(x1 for _, _, x1 in body)
        left, right = xs0[len(xs0) // 10], xs1[-1 - len(xs1) // 20]
        out.extend((label, t, x0, x1, left, right) for t, x0, x1 in body)
    return out


def line_splits(lines, settings, words):
    """Where the text wraps between things that belong together: [(where, why, end, start)]."""
    found = []
    ref_words = "|".join(dict.fromkeys(REF_WORDS.get(words, []) + REF_WORDS["en"]))
    designations = "|".join(re.escape(w) for w in settings["nbsp_words"])
    for a, b in zip(lines, lines[1:]):
        label_a, ta, _, x1a, _, right_a = a
        label_b, tb, x0b, _, left_b, _ = b
        if x1a < right_a - 15 or x0b > left_b + 15:
            continue                                     # not a line that wraps into the next
        why = None
        if re.search(r"(?<![\w,.])\d+(?:[.,]\d+)?$", ta) and UNIT_START.match(tb):
            why = "a number and its unit"
        elif re.search(r"(?<![\d\w])\d{1,3}$", ta) and re.match(r"\d{3}(?!\d)", tb):
            why = "a number at its thousands space"
        elif re.search(r"(?i)\b(?:" + ref_words + r")$", ta) and re.match(r"\d", tb):
            why = "a word and its number"
        elif designations and re.search(r"\b(?:" + designations + r")$", ta) and re.match(r"\d", tb):
            why = "a designation and its number"
        elif not settings["range_break"] and re.search(r"\d\s*[–-]$", ta) and re.match(r"\d", tb):
            why = "a range at its dash"
        if why:
            where = f"p. {label_a}" if label_a == label_b else f"p. {label_a}–{label_b}"
            found.append((where, why, ta[-40:], tb[:40]))
    return found


def lines_report(pdf_path, settings, words):
    pymupdf = need("pymupdf", "pymupdf")
    with pymupdf.open(str(pdf_path)) as doc:
        found = line_splits(body_lines(doc), settings, words)
    for where, why, end, start in found:
        print(f"WARN   {where}: {why} split over two lines: \"…{end}\" / \"{start}…\"")
    print(f"Line check: {plural(len(found), 'split')}" + (
        " — fix them in the source (nbsp), render again and look again: a fix can move the break" if found else ""))
    return found


def cmd_lines(args):
    settings = load_settings(args, {})[0]
    lines_report(Path(args.pdf), settings, args.lang if args.lang in READING_ORDER else "en")
    return 0


# ---------------------------------------------------------------------------
# nbsp

MARK = "\x00"     # stands for a new non-breaking space until the snippets are made


def nbsp_line(line, words):
    """The line with a non-breaking space (backslash space) in its prose: between a number and its
    unit, in a number's thousands space, after a designation, and between inline math that ends
    in a digit and a unit. Returns (the new line, a snippet per new space)."""
    tokens = PROTECTED.findall(line)
    parts = PROTECTED.split(line)
    unit_after = re.compile(r"(?<=\d) (?=" + UNIT + r")")
    thousands = re.compile(r"(?<![\w.,])(\d{1,3})((?: \d{3})+)(?!\d)")
    designations = [re.compile(r"(?<![\w-])(" + re.escape(w) + r") (?=\d)") for w in words]
    for k, part in enumerate(parts):
        new = thousands.sub(lambda m: m.group(1) + m.group(2).replace(" ", MARK), part)
        new = unit_after.sub(MARK, new)
        for rx in designations:
            new = rx.sub(lambda m: m.group(1) + MARK, new)
        if k > 0 and new.startswith(" ") and UNIT_START.match(new[1:]) and \
                re.fullmatch(r"\$[^$]*\d\s*\$", tokens[k - 1]):
            new = MARK + new[1:]
        parts[k] = new
    marked = parts[0] + "".join(t + p for t, p in zip(tokens, parts[1:]))
    snippets = []
    for m in re.finditer(MARK, marked):
        window = marked[max(0, m.start() - 25):m.end() + 25]
        snippets.append("…" + window.replace(MARK, "\\ ") + "…")
    return marked.replace(MARK, "\\ "), snippets


def cmd_nbsp(args):
    words = list(load_settings(args, {})[0]["nbsp_words"])
    for name in args.files:
        path = Path(name)
        if not path.is_file():
            sys.exit(f"No such file: {path}")
        raw = path.read_text(encoding="utf-8-sig")
        newline = "\r\n" if "\r\n" in raw else "\n"
        lines = raw.replace("\r\n", "\n").split("\n")
        file_words = list(dict.fromkeys(words + nbsp_words_from_main(path)))
        count = 0
        for ln in walk(path, "\n".join(lines)):
            if ln.kind not in ("text", "list", "quote", "heading", "table", "caption", "image"):
                continue
            new, snippets = nbsp_line(lines[ln.n - 1], file_words)
            if snippets:
                count += len(snippets)
                if args.dry_run:
                    for snip in snippets:
                        print(f"  {path.name}:{ln.n}: {snip}")
                lines[ln.n - 1] = new
        if count and not args.dry_run:
            path.write_bytes("\n".join(lines).replace("\n", newline).encode("utf-8"))
        print(f"{path.name}: {count} non-breaking space(s)" + (" to write (dry run)" if args.dry_run else " written"))
    return 0


def nbsp_words_from_main(path):
    """nbsp_words from the compendium: block of the main file that includes this file, if any."""
    main, _ = find_main(path)
    front, _, _ = front_matter(read_text(main))
    block = read_yaml(front, main.name).get(PROJECT) or {}
    words = block.get("nbsp_words") if isinstance(block, dict) else None
    return [w for w in words if isinstance(w, str)] if isinstance(words, list) else []


# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(prog="compendium.py", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    def prefs(p):
        p.add_argument("--preferences", help="another preferences.md than the teacher's")
        p.add_argument("--no-preferences", action="store_true", help="leave out the teacher's preferences")

    p = sub.add_parser("status", help="the compendium's files, project files and chapters")
    p.add_argument("path")
    p.add_argument("--outline", action="store_true", help="every heading, figure and table with its id")
    prefs(p)
    p = sub.add_parser("check", help="the rules a script can check")
    p.add_argument("path")
    p.add_argument("--chapter", help="report only on the file whose name contains this")
    p.add_argument("--uncited", action="store_true", help="list the sentences with a number and no citation")
    p.add_argument("--final", action="store_true", help="also placeholders, skeleton notes and TODO marks")
    prefs(p)
    p = sub.add_parser("render", help="quarto render, its warnings, the review PDF, the line check")
    p.add_argument("path")
    p.add_argument("--pdf", action="store_true", help="render the PDF and save it in the review folder")
    p.add_argument("--chapter", nargs="+", help="also save these chapters as PDFs of their own (a word from "
                                                "the title, or the n-th top-level bookmark)")
    p.add_argument("--keep", action="store_true", help="keep the HTML output")
    prefs(p)
    p = sub.add_parser("lines", help="the line check of a rendered PDF")
    p.add_argument("pdf")
    p.add_argument("--lang", default="sv", help="the language of the reference words (sv, en)")
    prefs(p)
    p = sub.add_parser("nbsp", help="non-breaking spaces between numbers and units")
    p.add_argument("files", nargs="+")
    p.add_argument("--dry-run", action="store_true", help="list the places, change nothing")
    prefs(p)
    args = parser.parse_args(argv)
    return {"status": cmd_status, "check": cmd_check, "render": cmd_render, "lines": cmd_lines,
            "nbsp": cmd_nbsp}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
