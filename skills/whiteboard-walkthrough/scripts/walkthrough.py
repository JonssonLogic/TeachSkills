#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6", "pillow>=10", "pymupdf>=1.24"]
# ///
"""The helpers of the whiteboard-walkthrough skill: photos, figures, the LaTeX look, checks,
rendering, and publishing on Canvas.

    python walkthrough.py photos DIR [--out SHEET.png] [--cols N]
    python walkthrough.py slide SLIDES.pdf TEXT [--page N] [--clip L,T,R,B] [--svg] [--out FILE]
    python walkthrough.py preview SVG [SVG ...] [--photo IMAGE] [--height PX] [--out PNG]
    python walkthrough.py look QMD [--companion] [--font-dir DIR]
    python walkthrough.py nbsp QMD [--dry-run]
    python walkthrough.py outputs RUN.ipynb
    python walkthrough.py check QMD [--course-file JSON]
    python walkthrough.py render QMD [--sheet PNG] [--pages N,M] [--page-dpi DPI]
    python walkthrough.py publish PDF --page PAGE.qmd --date YYYY-MM-DD [--companion]
                                     [--column NAME] [--after NAME] [--width N] [--text TEXT]
                                     [--replace] [--canvas-dir DIR]

photos   a numbered contact sheet of the board photos, and a list (size, orientation, time).
slide    the pages of a slides PDF that contain the text; renders one (PNG, or SVG).
preview  renders figure SVGs to PNG side by side, after a photo if one is given.
look     gives a walkthrough or companion the LaTeX look: its front matter and Typst header.
nbsp     non-breaking spaces between numbers and units (and around "= 12") in prose and tables.
outputs  each cell's output in a notebook run with its outputs, as text (Marimo's HTML unwrapped).
check    the rules a script can check: video links and times, notation, decimals, symbols
         outside the text font, figures and the size their labels print at, and for a
         companion its code against the notebook.
render   quarto render, a thumbnail sheet of all pages, and a report: fonts outside the LaTeX
         look, headings at a page bottom, large empty areas, code wider than the page.
publish  copies the PDF into the CQS files/ folder, adds the column to every week table if
         missing, puts the link in the day's row, checks the page. Never syncs.

Settings come from the teacher's preferences.md, the frontmatter block whiteboard_walkthrough:,
found through local-config.json in the skill folder (written by the install script), else in
~/.claude/teachskills/whiteboard-walkthrough/. --no-preferences uses the core defaults.

Exit code 1 if a check finds an ERROR, otherwise 0.
"""
import argparse
import datetime as dt
import glob
import hashlib
import html
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve()
for _candidate in (HERE.parents[1] / "shared", HERE.parents[3] / "shared"):
    if (_candidate / "cqs_pages.py").is_file():
        sys.path.insert(0, str(_candidate))
        break
try:
    import cqs_pages  # noqa: E402
except ImportError:
    sys.exit("The shared module cqs_pages.py is missing: install the skill with the TeachSkills "
             "installer (it copies it into the skill's shared/ folder), or run the script from "
             "the repository.")

SKILL = "whiteboard-walkthrough"
BLOCK = "whiteboard_walkthrough"
SKILL_FONTS = HERE.parents[1] / "fonts"
MONO_FILE = "lmmono10-regular.otf"
TEX_FONT_DIRS = [                                  # where TeX distributions keep Latin Modern
    "~/AppData/Local/Programs/MiKTeX/fonts/opentype/public/lm",
    "C:/Program Files/MiKTeX/fonts/opentype/public/lm",
    "~/Library/texlive/*/texmf-dist/fonts/opentype/public/lm",
    "/usr/local/texlive/*/texmf-dist/fonts/opentype/public/lm",
    "/Library/TeX/Root/texmf-dist/fonts/opentype/public/lm",
    "/usr/share/texlive/texmf-dist/fonts/opentype/public/lm",
    "/usr/share/texmf/fonts/opentype/public/lm",
    "/usr/share/fonts/opentype/lmodern",
]
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp", ".heic", ".heif"}

CORE_SETTINGS = {
    "vectors": "bold-italic",       # bold-italic (\boldsymbol) or blackboard (\mathbb)
    "language": None,               # None: the document's (lang:)
    "decimal": None,                # comma or point; None: from the language
    "mono_font_dir": None,          # None: the skill's fonts/ folder
    "photos_dir": None,
    "examples_dir": None,
    "subtitle": None,               # None: SUBTITLE for the language
    "link_column": None,            # {name: Tavlan, after: Bilder}
    "companion_column": None,       # {name: Kod}
    "link_text": "{exercise}.pdf",
    "companion_link_text": "{title}.pdf",
    "companion": "ask",             # ask, always or never
}
SUBTITLE = {"sv": "Genomgång av tavlan · räkneövning {date}",
            "en": "Whiteboard walkthrough · worked example {date}"}
CROSSREF = {"sv": {"fig-prefix": "figur", "sec-prefix": "avsnitt"}}
COMMA_LANGUAGES = {"sv", "da", "nb", "nn", "no", "fi", "de", "fr", "nl", "es", "it", "pt", "pl"}

# The Typst header of the LaTeX look. The first line marks it, so that look can replace it.
MARK = "// whiteboard-walkthrough: the LaTeX look"
HEADER = MARK + """ (walkthrough.py look writes this; change it there)
#show link: set text(fill: rgb("#1f5aa6"))
// code in Latin Modern Mono; DejaVu Sans Mono (bundled with Typst) if it is missing
#show raw: set text(font: ("Latin Modern Mono", "DejaVu Sans Mono"))
// a video link under a heading, kept on the same page as what follows
#let video(url, time, label: "Video") = block(sticky: true, below: 0.8em)[
  #text(style: "italic")[#label: #link(url)[#time]]
]
"""
COMPANION_HEADER = """\
// the companion: code small enough that the longest equation fits on one line
#show raw.where(block: true): set text(size: 9pt)
// one row per vector: the board and the code side by side, centred on each other
#set table.cell(align: left + horizon)
#set table(inset: (x: 5pt, y: 8pt))
// math in a table cell in display style, full size as on the board
#show table.cell: cell => {
  show math.equation.where(block: false): it => {
    if it.has("label") and it.label == <cell-display> { it }
    else { [#math.equation(block: false, math.display(it.body)) <cell-display>] }
  }
  cell
}
// an equation from the board stays on the same page as its line of code
#show math.equation.where(block: true): it => block(sticky: true, it)
"""
LOOK = {"mainfont": "New Computer Modern", "papersize": "a4", "margin": {"x": "2.2cm", "y": "2.2cm"},
        "fontsize": "11pt", "number-sections": True}
CODE_PT = {"walkthrough": 8.8, "companion": 9.0}     # Typst's raw text: 0.8 em; the companion's
MONO_ADVANCE = 0.525                                 # Latin Modern Mono: 0.525 em per character

# Fonts the LaTeX look may use in a PDF: New Computer Modern (text, headings, maths), Latin
# Modern Mono (code), and Font Awesome (Quarto's callout icons).
LOOK_FONTS = ("NewCM", "LMMono", "FontAwesome", "Font Awesome")
# Characters New Computer Modern's text font lacks (they fall back to Libertinus): math only.
NOT_IN_TEXT_FONT = "≈⇒⇔⟹≤≥≪≫∂∇∈∉∑∏∫∮∠∥⊥⁻∓≡∝∼≅⊂⊃∪∩∀∃"
UNITS = (r"(?:[kMGmµμcd]?(?:m|g|s|N|Pa|J|W|V|A|Hz|t|Nm|Nmm|l)|min|h|rad|rpm|°C|K|%|‰)"
         r"(?![\w²³])")
UNITS_POWER = r"(?:[kMGmµμcd]?m[²³]|m/s²?|km/h)"
NBSP = "\u00a0"

# A minus that is a sign, right before \text{<digit>}: Typst sets it apart like a subtraction
# ("≈ − 459,7"). After an operand (a letter, a digit, a closing bracket or brace) it subtracts.
SIGN_BEFORE_TEXT = re.compile(
    r"(?:^|[(\[{,;:=<>&+\-−]|\\\\|\\(?:approx|simeq|sim|equiv|le|ge|leq|geq|neq|ne|ll|gg|propto"
    r"|Rightarrow|Leftarrow|Leftrightarrow|rightarrow|leftarrow|to|mapsto|iff|implies|cdot|times"
    r"|div|pm|mp|quad|qquad|left[(\[.]|left\\\{|begin\{\w+\})|\\[,;:! ])\s*[-−]\s*\\text\{\s*\d")
VIDEO_CALL = re.compile(r'#video\(\s*"([^"]+)"\s*,\s*"([^"]+)"')
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*(\{[^}]*\})?\s*$")
INLINE_MATH = re.compile(r"\$(?=\S)(?:\\.|[^$\\\n])+?(?<=\S)\$(?!\d)")
PROTECTED = re.compile(r"\$\$.*?\$\$|\$(?=\S)(?:\\.|[^$\\\n])+?(?<=\S)\$(?!\d)|`[^`\n]*`"
                       r"|\]\([^)\n]*\)|\{[^}\n]*\}|<!--.*?-->|<[^>\n]+>|https?://\S+")
FIGURE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)(\{[^}]*\})?")
# The figure template's _save writes the label size into the SVG; check compares the printed sizes.
LABEL_MARK = re.compile(r"<!--\s*labels:\s*([\d.]+)\s*pt\s*-->")
LABEL_SPREAD = 0.10                                 # labels that differ more look different
LABEL_MIN_PT = 10.0                                 # smaller than the 11 pt text: hard to read
PAPER_PT = {"a4": 595.28, "a5": 419.53, "us-letter": 612.0, "letter": 612.0}
# Quarto 1.7 writes a layout as a grid of fr columns with a 1em gutter, each cell a rect with
# Typst's default inset of 5 pt per side (measured: a cell's content width matches to 0.1 pt).
CELL_INSET_PT = 10.0


def note(message):
    print(f"note: {message}", file=sys.stderr)


def need(module, package):
    """Import a package the command needs, with a hint when it is missing."""
    try:
        return importlib.import_module(module)
    except ImportError:
        sys.exit(f"This command needs {package}. Run the script with 'uv run walkthrough.py ...', "
                 f"which provides it, or install it for this Python: python -m pip install {package}")


def scratch(name, source):
    """A path for a picture meant to be looked at: in the temporary folder, in a subfolder per
    source file, so that two sessions with files of the same name never share pictures."""
    tag = hashlib.sha1(str(Path(source).resolve()).encode("utf-8")).hexdigest()[:8]
    folder = Path(tempfile.gettempdir()) / SKILL / tag
    folder.mkdir(parents=True, exist_ok=True)
    return folder / name


# ---------------------------------------------------------------------------
# Settings: the core defaults, then the teacher's preferences.md

def local_config():
    """local-config.json in the skill folder (written by the install script), or {}."""
    path = HERE.parents[1] / "local-config.json"
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {path}: {e}")


def find_preferences():
    path = local_config().get("preferences")
    if path:
        if Path(path).is_file():
            return Path(path)
        note(f"local-config.json names {path}, which does not exist; using the core defaults.")
        return None
    private = local_config().get("private_dir")
    base = Path(private) if private else Path.home() / ".claude" / "teachskills"
    path = base / SKILL / "preferences.md"
    return path if path.is_file() else None


def column_setting(value):
    """A column setting as {"name": ..., "after": ...}: from a mapping, or from a string
    "Tavlan" or "Tavlan after Bilder"."""
    if value is None:
        return None
    if isinstance(value, str):
        name, _, after = value.partition(" after ")
        return {"name": name.strip(), "after": after.strip() or None}
    if isinstance(value, dict) and isinstance(value.get("name"), str):
        return {"name": value["name"], "after": value.get("after")}
    raise ValueError("must be a column name, or {name: Tavlan, after: Bilder}")


def settings_problem(s):
    """The first invalid setting as 'key: why', or None."""
    if s["vectors"] not in ("bold-italic", "blackboard"):
        return f"vectors: {s['vectors']!r} is not bold-italic or blackboard"
    if s["decimal"] not in (None, "comma", "point"):
        return f"decimal: {s['decimal']!r} is not comma or point"
    if s["companion"] not in ("ask", "always", "never"):
        return f"companion: {s['companion']!r} is not ask, always or never"
    for key in ("link_column", "companion_column"):
        try:
            s[key] = column_setting(s[key])
        except ValueError as e:
            return f"{key}: {e}"
    for key in ("link_text", "companion_link_text"):
        if not isinstance(s[key], str):
            return f"{key}: must be text in quotes"
        unknown = set(re.findall(r"{(\w*)}", s[key])) - {"exercise", "title"}
        if unknown:
            return f"{key}: unknown placeholder {{{sorted(unknown)[0]}}}; use {{exercise}}, {{title}}"
    for key in ("language", "mono_font_dir", "photos_dir", "examples_dir", "subtitle"):
        if s[key] is not None and not isinstance(s[key], str):
            return f"{key}: must be text in quotes"
    return None


def load_settings(args):
    """Core defaults, then the whiteboard_walkthrough: block of preferences.md: (settings,
    source)."""
    yaml = need("yaml", "pyyaml")
    settings, source = dict(CORE_SETTINGS), "core defaults"
    path = None
    if not getattr(args, "no_preferences", False):
        path = Path(args.preferences) if getattr(args, "preferences", None) else find_preferences()
    if path:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except OSError as e:
            sys.exit(f"cannot read {path}: {e}")
        m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
        try:
            front = (yaml.safe_load(m.group(1)) or {}) if m else {}
        except yaml.YAMLError as e:
            sys.exit(f"cannot read the settings in {path}: {e}")
        block = front.get(BLOCK) or {}
        if not isinstance(block, dict):
            sys.exit(f"{BLOCK}: in {path} must be a block of settings.")
        for key, value in block.items():
            if key not in settings:
                note(f"unknown setting {BLOCK}.{key} in {path.name}")
                continue
            settings[key] = value
        source = str(path)
    problem = settings_problem(settings)
    if problem:
        sys.exit(f"{BLOCK}.{problem} (in {source})")
    return settings, source


def decimal_of(settings, language):
    if settings["decimal"]:
        return settings["decimal"]
    return "comma" if (language or "en").split("-")[0] in COMMA_LANGUAGES else "point"


def font_dir(settings, explicit=None):
    """The folder with Latin Modern Mono: --font-dir, the preferences, the skill's fonts/,
    else a TeX distribution's; or None."""
    candidates = [explicit, settings.get("mono_font_dir"), str(SKILL_FONTS)] + TEX_FONT_DIRS
    for value in candidates:
        if not value:
            continue
        pattern = os.path.expanduser(value)
        for folder in [Path(f) for f in sorted(glob.glob(pattern))] if "*" in pattern else [Path(pattern)]:
            if (folder / MONO_FILE).is_file():
                return folder.resolve()
            if value in (explicit, settings.get("mono_font_dir")):
                note(f"no {MONO_FILE} in {folder}")
    return None


# ---------------------------------------------------------------------------
# Documents: the front matter and the body

def split_document(text):
    """(front matter text, body text, the body's first line number)."""
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    if not m:
        return "", text, 1
    return m.group(1), text[m.end():], text[:m.end()].count("\n") + 1


def read_meta(front):
    yaml = need("yaml", "pyyaml")
    try:
        meta = yaml.safe_load(front) or {}
    except yaml.YAMLError as e:
        sys.exit(f"cannot read the front matter: {e}")
    if not isinstance(meta, dict):
        sys.exit("the front matter must be a mapping of settings")
    return meta


def typst_format(meta):
    fmt = meta.get("format")
    if isinstance(fmt, dict) and isinstance(fmt.get("typst"), dict):
        return fmt["typst"]
    return {}


def kind_of(meta):
    info = meta.get("walkthrough") if isinstance(meta.get("walkthrough"), dict) else {}
    return info.get("kind") if info.get("kind") in ("walkthrough", "companion") else None


def header_for(kind):
    return HEADER + (COMPANION_HEADER if kind == "companion" else "")


def pdf_name(title):
    """The PDF's name for a title: a colon becomes ' - ', characters Windows forbids go."""
    name = re.sub(r"\s*:\s*", " - ", str(title).strip())
    return re.sub(r'[<>"/\\|?*]', "", name) + ".pdf"


def blocks(body, first_line):
    """The body as (kind, line number, payload): ("code", n, (info, lines)) for a fenced
    block, ("math", n, text) for display math, ("text", n, line) for any other line."""
    lines = body.split("\n")
    i = 0
    while i < len(lines):
        line, n = lines[i], first_line + i
        stripped = line.strip()
        m = re.match(r"(`{3,}|~{3,})\s*(.*)$", stripped)
        if m:
            fence, info, content = m.group(1), m.group(2), []
            i += 1
            while i < len(lines) and not (lines[i].strip().startswith(fence)
                                          and not lines[i].strip().strip(fence[0]).strip()):
                content.append(lines[i])
                i += 1
            yield "code", n, (info, content)
            i += 1
            continue
        if stripped.startswith("$$"):
            content = [line]
            closed = len(stripped) > 2 and stripped.endswith("$$")
            while not closed and i + 1 < len(lines):
                i += 1
                content.append(lines[i])
                closed = lines[i].strip().endswith("$$")
            yield "math", n, "\n".join(content)
            i += 1
            continue
        yield "text", n, line
        i += 1


def prose_parts(line):
    """The parts of a text line outside inline math, code, links' targets, attributes, HTML
    and URLs."""
    return PROTECTED.split(line)


# ---------------------------------------------------------------------------
# photos, slide, preview

def cmd_photos(args):
    Image = need("PIL.Image", "pillow")
    from PIL import ImageDraw, ImageOps
    folder = Path(args.dir)
    if not folder.is_dir():
        sys.exit(f"No such folder: {folder}")
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
    if not files:
        sys.exit(f"No photos in {folder} ({', '.join(sorted(IMAGE_SUFFIXES))}).")
    tile_w, tile_h, cols = 640, 480, args.cols
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + 44)), "white")
    draw = ImageDraw.Draw(sheet)
    font = label_font(28)
    print(f"Photos in {folder}, in name order (order them by their content):")
    print(f"  {'#':>3}  {'file':<44} {'size':>11}  {'shape':<9}  taken")
    for k, path in enumerate(files, 1):
        x, y = ((k - 1) % cols) * tile_w, ((k - 1) // cols) * (tile_h + 44)
        try:
            with Image.open(path) as im:
                exif = im.getexif()
                taken = exif.get_ifd(0x8769).get(36867) or exif.get(306) or "-"
                w, h = im.size
                if exif.get(274) in (5, 6, 7, 8):          # turned a quarter: as shown
                    w, h = h, w
                size = f"{w}x{h}"
                im.draft("RGB", (tile_w, tile_h))           # decode a JPEG at a smaller size
                tile = ImageOps.exif_transpose(im).convert("RGB")
                tile.thumbnail((tile_w - 10, tile_h - 10))
                sheet.paste(tile, (x + 5, y + 44))
        except Exception as e:  # noqa: BLE001 - HEIC without a plugin, a broken file
            hint = "convert it to JPEG" if path.suffix.lower() in (".heic", ".heif") else "look at it"
            size, taken = "unreadable", f"{type(e).__name__}: {hint}"
            w = h = 0
        shape = "landscape" if w > h else "portrait" if h > w else "square" if w else "-"
        draw.text((x + 8, y + 6), f"{k}: {path.name[:34]}", fill=(200, 0, 0), font=font)
        print(f"  {k:>3}  {path.name[:44]:<44} {size:>11}  {shape:<9}  {taken}")
    out = Path(args.out) if args.out else scratch(f"{folder.name}-photos.png", folder)
    sheet.save(out)
    print(f"contact sheet: {out}")
    return 0


def label_font(size):
    from PIL import ImageFont
    for name in ("arial.ttf", "Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def cmd_slide(args):
    pymupdf = need("pymupdf", "pymupdf")
    if not Path(args.pdf).is_file():
        sys.exit(f"No such file: {args.pdf}")
    doc = pymupdf.open(args.pdf)
    phrase = " ".join(args.text.split()).casefold()
    texts = [" ".join(page.get_text().split()).casefold() for page in doc]
    hits = [k + 1 for k, text in enumerate(texts) if phrase in text]
    how = "the phrase"
    if not hits:
        words = phrase.split()
        hits = [k + 1 for k, text in enumerate(texts) if all(w in text for w in words)]
        how = "all the words, though not as a phrase,"
    if not hits and not args.page:
        print(f"No page of {Path(args.pdf).name} has \"{args.text}\" or all of its words.")
        return 1
    print(f"Pages with {how} \"{args.text}\": {', '.join(map(str, hits)) or 'none'}")
    number = args.page or hits[0]
    if not 1 <= number <= len(doc):
        sys.exit(f"{Path(args.pdf).name} has {len(doc)} pages.")
    page = doc[number - 1]
    clip = None
    if args.clip:
        left, top, right, bottom = (float(v) for v in args.clip.split(","))
        r = page.rect
        clip = pymupdf.Rect(r.x0 + left * r.width, r.y0 + top * r.height,
                            r.x0 + right * r.width, r.y0 + bottom * r.height)
    suffix = ".svg" if args.svg else ".png"
    out = Path(args.out) if args.out else scratch(f"{Path(args.pdf).stem}-p{number}{suffix}",
                                                  args.pdf)
    if args.svg:
        if clip:
            page.set_cropbox(clip)
        out.write_text(page.get_svg_image(text_as_path=True), encoding="utf-8")
    else:
        page.get_pixmap(dpi=args.dpi, clip=clip).save(str(out))
    print(f"page {number}: {out}")
    return 0


TYPST_PREVIEW = '#set page(width: auto, height: auto, margin: 0pt, fill: white)\n#image("figure.svg")\n'


def svg_to_png(svg, png, dpi=150):
    """Render an SVG to PNG: with Quarto's Typst, which draws it as the PDF will, else with
    Inkscape or rsvg-convert. Returns the tool used."""
    quarto = shutil.which("quarto")
    if quarto:
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copyfile(svg, Path(tmp) / "figure.svg")
            (Path(tmp) / "preview.typ").write_text(TYPST_PREVIEW, encoding="utf-8")
            result = subprocess.run([quarto, "typst", "compile", "preview.typ",
                                     str(Path(png).resolve()), "--ppi", str(dpi)],
                                    cwd=tmp, capture_output=True)
            if result.returncode == 0:
                return "Typst"
    for exe in (shutil.which("inkscape"), "C:/Program Files/Inkscape/bin/inkscape.exe",
                "/Applications/Inkscape.app/Contents/MacOS/inkscape"):
        if exe and Path(exe).is_file():
            subprocess.run([exe, str(svg), "--export-type=png", f"--export-dpi={dpi}",
                            "--export-background=white", f"--export-filename={png}"],
                           check=True, capture_output=True)
            return "Inkscape"
    exe = shutil.which("rsvg-convert")
    if exe:
        subprocess.run([exe, "-z", str(dpi / 96), "-b", "white", str(svg), "-o", str(png)],
                       check=True, capture_output=True)
        return "rsvg-convert"
    sys.exit("Cannot render SVG: install Quarto (its Typst renders the figures), or Inkscape, "
             "or rsvg-convert.")


def cmd_preview(args):
    Image = need("PIL.Image", "pillow")
    from PIL import ImageOps
    images, tool = [], None
    if args.photo:
        if not Path(args.photo).is_file():
            sys.exit(f"No such file: {args.photo}")
        with Image.open(args.photo) as im:
            images.append(ImageOps.exif_transpose(im).convert("RGB"))
    with tempfile.TemporaryDirectory() as tmp:
        for k, svg in enumerate(args.svgs):
            if not Path(svg).is_file():
                sys.exit(f"No such file: {svg}")
            png = Path(tmp) / f"{k}.png"
            tool = svg_to_png(svg, png)
            with Image.open(png) as im:
                images.append(im.convert("RGB"))
    h = args.height
    scaled = [im.resize((max(1, round(im.width * h / im.height)), h)) for im in images]
    sheet = Image.new("RGB", (sum(im.width for im in scaled) + 24 * (len(scaled) - 1), h), "white")
    x = 0
    for im in scaled:
        sheet.paste(im, (x, 0))
        x += im.width + 24
    out = Path(args.out) if args.out else scratch(f"{Path(args.svgs[0]).stem}-preview.png",
                                                  args.svgs[0])
    sheet.save(out)
    print(f"{out} ({len(args.svgs)} figure(s) rendered with {tool}"
          + (", after the photo)" if args.photo else ")"))
    return 0


# ---------------------------------------------------------------------------
# look

def yaml_dump(data):
    yaml = need("yaml", "pyyaml")

    class Dumper(yaml.SafeDumper):
        pass

    def text(dumper, value):
        return dumper.represent_scalar("tag:yaml.org,2002:str", value,
                                       style="|" if "\n" in value else None)

    Dumper.add_representer(str, text)
    return yaml.dump(data, Dumper=Dumper, sort_keys=False, allow_unicode=True,
                     default_flow_style=False, width=4096)


def apply_look(meta, kind, fonts, language):
    """The front matter with the LaTeX look: the document's own keys kept, the look's set."""
    out = {}
    for key in ("title", "subtitle", "author", "date"):
        if key in meta:
            out[key] = meta[key]
    out["lang"] = meta.get("lang") or language or "sv"
    if not meta.get("lang") and not language:
        note("the document has no lang and the preferences no language: lang set to sv")
    out["mainfont"] = LOOK["mainfont"]
    brand = meta.get("brand") if isinstance(meta.get("brand"), dict) else {}
    brand.setdefault("typography", {}).setdefault("headings", {})["family"] = LOOK["mainfont"]
    out["brand"] = brand
    if fonts:
        out["font-paths"] = [fonts.as_posix()]
    elif meta.get("font-paths"):
        out["font-paths"] = meta["font-paths"]
    crossref = meta.get("crossref") if isinstance(meta.get("crossref"), dict) else {}
    crossref.update(CROSSREF.get(str(out["lang"]).split("-")[0], {}))
    if crossref:
        out["crossref"] = crossref
    info = meta.get("walkthrough") if isinstance(meta.get("walkthrough"), dict) else {}
    out["walkthrough"] = dict({"kind": kind}, **{k: v for k, v in info.items() if k != "kind"})
    for key, value in meta.items():
        if key not in out and key not in ("format", "font-paths"):
            out[key] = value
    fmt = meta.get("format") if isinstance(meta.get("format"), dict) else {}
    typst = fmt.get("typst") if isinstance(fmt.get("typst"), dict) else {}
    new = {k: LOOK[k] for k in ("papersize", "margin", "fontsize", "number-sections")}
    if meta.get("title") and "output-file" not in typst:
        new["output-file"] = pdf_name(meta["title"])
    for key, value in typst.items():
        if key not in new and key != "include-in-header":
            new[key] = value
    includes = typst.get("include-in-header") or []
    includes = includes if isinstance(includes, list) else [includes]
    others = [x for x in includes if not (isinstance(x, dict) and str(x.get("text", "")).startswith(MARK))]
    new["include-in-header"] = [{"text": header_for(kind)}] + others
    out["format"] = dict(fmt, typst=new)
    return out


def cmd_look(args):
    settings, _ = load_settings(args)
    path = Path(args.qmd)
    text = path.read_text(encoding="utf-8-sig")
    front, body, _ = split_document(text)
    meta = read_meta(front)
    kind = "companion" if args.companion else kind_of(meta) or "walkthrough"
    fonts = font_dir(settings, args.font_dir)
    if not fonts:
        note(f"Latin Modern Mono ({MONO_FILE}) not found: code falls back to DejaVu Sans Mono. "
             f"Set mono_font_dir in the preferences, or pass --font-dir.")
    new = apply_look(meta, kind, fonts, settings["language"])
    comments = [line for line in front.splitlines() if line.startswith("#")]
    out = "---\n" + yaml_dump(new) + "".join(c + "\n" for c in comments) + "---\n\n" \
        + body.lstrip("\r\n")
    newline = "\r\n" if "\r\n" in text else "\n"
    path.write_bytes(out.replace("\r\n", "\n").replace("\n", newline).encode("utf-8"))
    print(f"{path.name}: the LaTeX look for a {kind}"
          + (f", code font from {fonts}" if fonts else ", code font missing (DejaVu Sans Mono)"))
    return 0


# ---------------------------------------------------------------------------
# nbsp

def nbsp_line(line):
    """The line with non-breaking spaces in its prose: between a number and its unit, around
    a multiplication dot between numbers, and around '=' when a number follows."""
    parts = prose_parts(line)
    found = PROTECTED.findall(line)
    count = 0
    for k in range(len(parts)):
        part = parts[k]
        part, n1 = re.subn(r"(?<=\d) (?=" + UNITS_POWER + r"|" + UNITS + r")", NBSP, part)
        part, n2 = re.subn(r"(?<=\d) · (?=\d)", NBSP + "·" + NBSP, part)
        part, n3 = re.subn(r" =(?=[  ][−\-]?\d)", NBSP + "=", part)
        part, n4 = re.subn(r"(?<=[  ]=) (?=[−\-]?\d)", NBSP, part)
        parts[k] = part
        count += n1 + n2 + n3 + n4
    out = parts[0]
    for k, protected in enumerate(found):
        out += protected + parts[k + 1]
    return out, count


def cmd_nbsp(args):
    path = Path(args.qmd)
    text = path.read_text(encoding="utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    front, body, first = split_document(text.replace("\r\n", "\n"))
    lines = body.split("\n")
    skip = set()
    for kind, n, payload in blocks(body, 0):
        if kind == "code":
            skip.update(range(n, n + len(payload[1]) + 2))
        elif kind == "math":
            skip.update(range(n, n + payload.count("\n") + 1))
    total = 0
    for i, line in enumerate(lines):
        if i in skip or line.lstrip().startswith((":::", "<!--")) or re.match(r"\s*\|[\s:|-]+\|\s*$", line):
            continue
        new, count = nbsp_line(line)
        if count:
            total += count
            if args.dry_run:
                print(f"  line {first + i}: {new.replace(NBSP, '~')}")
            lines[i] = new
    if total and not args.dry_run:
        head = text.replace("\r\n", "\n")[:len(text.replace("\r\n", "\n")) - len(body)]
        out = head + "\n".join(lines)
        path.write_bytes(out.replace("\n", newline).encode("utf-8"))
    print(f"{path.name}: {total} space(s) made non-breaking" + (" (dry run)" if args.dry_run else ""))
    return 0


# ---------------------------------------------------------------------------
# outputs

MARIMO_TEX = re.compile(r"<marimo-tex[^>]*>\|\|[\[(]\s*(.*?)\s*\|\|[\])]</marimo-tex>", re.S)


def output_text(value):
    """An output as text. Marimo writes HTML: its LaTeX (<marimo-tex>) and <pre> are unwrapped;
    a value inside a dictionary starts with "text/html:"."""
    if isinstance(value, list):
        value = "".join(value)
    if not isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if value.startswith("text/html:"):
        value = value[len("text/html:"):]
    value = MARIMO_TEX.sub(lambda m: m.group(1), value)
    return html.unescape(re.sub(r"<[^>]+>", "", value)).strip()


def cmd_outputs(args):
    path = Path(args.ipynb)
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {path}: {e}")
    shown = 0
    for number, cell in enumerate(nb.get("cells", []), 1):
        if cell.get("cell_type") != "code" or not cell.get("outputs"):
            continue
        source = "".join(cell.get("source", "")).strip().splitlines()
        print(f"--- cell {number}, last line: {source[-1] if source else ''}")
        for out in cell["outputs"]:
            if out.get("output_type") == "error":
                print(f"ERROR {out.get('ename')}: {out.get('evalue')}")
            if "text" in out:
                print(output_text(out["text"]))
            data = out.get("data", {})
            if "text/plain" in data:
                print(output_text(data["text/plain"]))
            elif "application/json" in data:
                value = data["application/json"]
                if isinstance(value, str):
                    try:
                        value = json.loads(value)
                    except ValueError:
                        pass
                if isinstance(value, dict):
                    for key, item in value.items():
                        print(f"{key}: {output_text(item)}")
                else:
                    print(output_text(value))
            elif "text/html" in data:
                print(output_text(data["text/html"]))
            elif "text/markdown" in data or "text/latex" in data:
                print(output_text(data.get("text/markdown") or data["text/latex"]))
        shown += 1
    print(f"{path.name}: {shown} cell(s) with output")
    return 0


# ---------------------------------------------------------------------------
# check

def seconds_of(stamp):
    parts = [int(p) for p in stamp.split(":")]
    total = 0
    for p in parts:
        total = total * 60 + p
    return total


def clock(seconds):
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def video_link(url):
    """(video id, seconds or None) of a YouTube link."""
    u = urlparse(url)
    q = parse_qs(u.query)
    vid = (q.get("v") or [None])[0]
    if not vid and u.netloc.endswith("youtu.be"):
        vid = u.path.strip("/") or None
    t = (q.get("t") or [None])[0]
    seconds = None
    if t:
        m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", t)
        if m and any(m.groups()):
            h, mi, s = (int(x or 0) for x in m.groups())
            seconds = h * 3600 + mi * 60 + s
    return vid, seconds


def find_course_file(start, explicit=None):
    if explicit:
        return Path(explicit) if Path(explicit).is_file() else None
    for folder in [start] + list(start.parents):
        candidate = folder / "lecture-videos.json"
        if candidate.is_file():
            return candidate
    return None


def video_lengths(course_file):
    """{video id: (length in seconds or None, where it came from)} from lecture-videos'
    course file: the transcript's duration, else ffprobe on the recording."""
    try:
        data = json.loads(course_file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        note(f"cannot read {course_file}: {e}")
        return {}
    base = course_file.parent
    lengths = {}
    for v in data.get("videos") or []:
        if not isinstance(v, dict) or not v.get("video_id"):
            continue
        stem = Path(str(v.get("recording") or "")).stem
        length, source = None, "unknown"
        candidates = [base / "transcriptions" / f"{stem}.transcript.md"] if stem else []
        transcript = next((p for p in candidates if p.is_file()), None)
        if stem and not transcript:
            transcript = next(base.rglob(f"{stem}.transcript.md"), None)
        if transcript:
            head = transcript.read_text(encoding="utf-8-sig", errors="replace")[:2000]
            m = re.search(r'^duration:\s*"?(\d+:\d{2}(?::\d{2})?)"?', head, re.M)
            if m:
                length, source = seconds_of(m.group(1)), f"the transcript {transcript.name}"
        if length is None and shutil.which("ffprobe") and v.get("recording"):
            recording = Path(v["recording"])
            recording = recording if recording.is_absolute() else base / recording
            if recording.is_file():
                out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "default=noprint_wrappers=1:nokey=1", str(recording)],
                                     capture_output=True, text=True)
                try:
                    length, source = float(out.stdout.strip()), f"the recording {recording.name}"
                except ValueError:
                    pass
        lengths[v["video_id"]] = (length, source)
    return lengths


def notebook_code(path):
    """The code of a notebook as a list of stripped lines: a Marimo .py (cell bodies) or a
    Jupyter .ipynb (code cells)."""
    if path.suffix == ".ipynb":
        nb = json.loads(path.read_text(encoding="utf-8"))
        lines = []
        for cell in nb.get("cells", []):
            if cell.get("cell_type") == "code":
                source = cell.get("source", "")
                lines += ("".join(source) if isinstance(source, list) else source).splitlines()
        return [line.strip() for line in lines if line.strip()]
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def statements(code_lines):
    """[(statement, number of lines)]: the code lines joined where a statement continues
    inside brackets."""
    out, current, count, depth = [], "", 0, 0
    for line in code_lines:
        if not line.strip():
            continue
        current = (current + " " + line.strip()) if current else line.strip()
        count += 1
        depth += sum(line.count(c) for c in "([{") - sum(line.count(c) for c in ")]}")
        if depth <= 0:
            out.append((current, count))
            current, count, depth = "", 0, 0
    if current:
        out.append((current, count))
    return out


def squash(code):
    return re.sub(r"\s+", "", code)


def math_spans(line):
    return [m.group(0) for m in INLINE_MATH.finditer(line)]


def top_level_equals(tex):
    """The number of '=' in a formula outside braces and \\begin...\\end blocks."""
    depth, count = 0, 0
    tex = re.sub(r"\\begin\{(\w+\*?)\}.*?\\end\{\1\}", "", tex)
    for c in tex:
        depth += c == "{"
        depth -= c == "}"
        count += c == "=" and depth == 0
    return count


def check_document(path, settings, course_file=None):
    """The document's problems as (level, where, message), level ERROR or WARN."""
    issues = []

    def add(level, where, message):
        issues.append((level, where if isinstance(where, str) else f"line {where}", message))

    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    front, body, first = split_document(text)
    if not front:
        add("ERROR", "front matter", "missing: write it from the example, then run look")
        return issues
    meta = read_meta(front)
    kind = kind_of(meta)
    if not kind:
        add("WARN", "front matter", "walkthrough.kind is missing (walkthrough or companion); "
                                    "checked as a walkthrough")
        kind = "walkthrough"
    typst = typst_format(meta)
    language = str(meta.get("lang") or settings["language"] or "sv").split("-")[0]
    title = meta.get("title")
    if not title:
        add("ERROR", "front matter", "title is missing")
    elif typst.get("output-file") and typst["output-file"] != pdf_name(title):
        add("WARN", "front matter", f"output-file is \"{typst['output-file']}\"; the title gives "
                                    f"\"{pdf_name(title)}\"")
    elif not typst.get("output-file"):
        add("WARN", "front matter", f"format.typst.output-file is missing: \"{pdf_name(title)}\"")
    pattern = settings["subtitle"] or SUBTITLE.get(language)
    if kind == "walkthrough" and pattern:
        regex = re.escape(pattern).replace(re.escape("{date}"), r"\d{4}-\d{2}-\d{2}")
        if not re.fullmatch(regex, str(meta.get("subtitle") or "")):
            add("WARN", "front matter", f"the subtitle does not follow \"{pattern}\" (the "
                                        f"subtitle preference; {{date}} as YYYY-MM-DD)")
    includes = typst.get("include-in-header") or []
    texts = [str(x.get("text", "")) for x in (includes if isinstance(includes, list) else [includes])
             if isinstance(x, dict)]
    ours = [t for t in texts if t.startswith(MARK)]
    family = (((meta.get("brand") or {}).get("typography") or {}).get("headings") or {}).get("family") \
        if isinstance(meta.get("brand"), dict) else None
    if meta.get("mainfont") != LOOK["mainfont"] or family != LOOK["mainfont"] or not ours:
        add("ERROR", "front matter", "the LaTeX look is missing or incomplete: run look")
    elif ours[0] != header_for(kind):
        add("WARN", "front matter", f"the Typst header is not the current one for a {kind}: run look")
    paths = meta.get("font-paths") or []
    paths = paths if isinstance(paths, list) else [paths]
    if not any((path.parent / Path(str(p)).expanduser() / MONO_FILE).is_file() for p in paths):
        add("WARN", "front matter", f"no font-paths folder with {MONO_FILE} on this computer: code "
                                    f"would fall back to DejaVu Sans Mono (run look)")

    info = meta.get("walkthrough") if isinstance(meta.get("walkthrough"), dict) else {}
    vectors = settings["vectors"]
    decimal = decimal_of(settings, language)
    width_pt = 595.28 - 2 * 62.36
    max_chars = int(width_pt / (MONO_ADVANCE * CODE_PT[kind]))

    # the structure: headings, video links, figures, prose
    headings, links, code_blocks, lead_ins = [], [], [], []
    current = None
    for block_kind, n, payload in blocks(body, first):
        if block_kind == "code":
            info_string, content = payload
            if info_string.replace(" ", "") == "{=typst}":
                for m in VIDEO_CALL.finditer("\n".join(content)):
                    links.append((n, m.group(1), m.group(2), current))
                    if current is not None:
                        current["links"].append(n)
                        if not current["content"]:
                            current["first_is_link"] = True
                continue
            if current is not None:
                current["content"].append(n)
            code_blocks.append((n, info_string, content))
            continue
        if block_kind == "math":
            if current is not None:
                current["content"].append(n)
            check_math(payload, n, vectors, decimal, kind, add)
            continue
        line = payload
        m = HEADING.match(line)
        if m:
            attrs = m.group(3) or ""
            current = {"level": len(m.group(1)), "title": m.group(2), "line": n, "links": [],
                       "content": [], "no_video": ".no-video" in attrs, "first_is_link": False}
            headings.append(current)
            if ".unnumbered" in attrs:
                add("WARN", n, f"\"{m.group(2)}\" is unnumbered: such a heading loses its "
                               f"stickiness and can end up alone at a page bottom; number it")
        elif line.strip() and current is not None:
            current["content"].append(n)
        if not line.strip().startswith(":::"):
            check_line(line, n, path, vectors, decimal, kind, add)
        if not m and re.match(r"[^|#:!<\s-].{0,98}$", line.strip()):
            lead_ins.append(n)
    body_lines = body.split("\n")
    for n in lead_ins:
        k = n - first
        later = [x for x in body_lines[k + 1:] if x.strip()]
        alone = (k == 0 or not body_lines[k - 1].strip()) and k + 1 < len(body_lines) \
            and not body_lines[k + 1].strip()
        if alone and later and later[0].lstrip().startswith("|"):
            add("WARN", n, "a one-line paragraph right before a table stays behind at a page "
                           "bottom when the table moves on: put it after the table, or make it a "
                           "heading")

    check_coverage(headings, add)
    check_links(links, info, path, course_file, add)
    check_code(code_blocks, body, first, info, path, kind, max_chars, add)
    check_figure_scripts(path, vectors, add)
    check_figure_sizes(body, first, path, typst, add)
    return issues


def check_math(tex, n, vectors, decimal, kind, add):
    if "{,}" in tex:
        add("ERROR", n, "{,} in math renders as \"9, 81\": write \\text{9,81}")
    if SIGN_BEFORE_TEXT.search(tex):
        add("WARN", n, "a minus sign right before \\text{...} prints apart from the number "
                       "(\"≈ − 459,7\"): put the sign inside, \\text{−459,7}, as U+2212")
    if re.search(r"\\text\{\s*-\s*\d", tex):
        add("WARN", n, "a hyphen inside \\text{...} is not a minus sign: write \\text{−459,7} "
                       "(U+2212)")
    if vectors == "blackboard" and re.search(r"\\(boldsymbol|bm|vec)\b", tex):
        add("WARN", n, "a vector in bold italic or with an arrow; the preference is blackboard bold "
                       "(\\mathbb)")
    if vectors == "bold-italic" and re.search(r"\\(mathbb|vec)\b", tex):
        add("WARN", n, "a vector in blackboard bold or with an arrow; the preference is bold italic "
                       "(\\boldsymbol)")
    if re.search(r"\\mathbf\{[A-Za-z]", tex):
        add("WARN", n, "\\mathbf makes an upright vector; write \\boldsymbol (bold italic) or "
                       "\\mathbb, as the preference says")
    if kind == "walkthrough" and decimal == "comma" and re.search(r"(?<![\\\w])\d+\.\d+", tex):
        add("WARN", n, "a decimal point in math; the course writes a decimal comma: \\text{9,81}")
    if re.search(r"\d,\d", re.sub(r"\\text\{[^}]*\}", "", tex)):
        add("WARN", n, "a decimal comma in math gets a space after it (\"9, 81\"): write \\text{9,81}")


def check_line(line, n, path, vectors, decimal, kind, add):
    for tex in math_spans(line):
        check_math(tex, n, vectors, decimal, kind, add)
    for m in FIGURE.finditer(line):
        target = m.group(1)
        if not re.match(r"^[a-z]+:", target) and not (path.parent / target).is_file():
            add("ERROR", n, f"figure not found: {target}")
        if not m.group(2) or "#fig-" not in m.group(2):
            add("WARN", n, f"the figure {target} has no #fig- label to cite it by")
    if line.lstrip().startswith("|") and re.match(r"\s*\|[\s:|-]+\|\s*$", line):
        return
    prose = "".join(prose_parts(line))
    bad = sorted(set(c for c in prose if c in NOT_IN_TEXT_FONT))
    if bad:
        add("ERROR", n, f"{' '.join(bad)} in the text: the text font lacks it, so it is drawn in "
                        f"another font; write it in math")
    if "√" in prose:
        add("WARN", n, "√ in the text has no bar over its argument; write the root in math")
    unit = r"\s?(?:" + UNITS_POWER + "|" + UNITS + ")"
    if decimal == "comma" and re.search(r"(?<![\w.])\d+\.\d+" + unit, prose):
        add("WARN", n, "a decimal point in a number with a unit; the course writes a decimal comma")
    if decimal == "point" and re.search(r"(?<![\w,])\d+,\d+" + unit, prose):
        add("WARN", n, "a decimal comma in a number with a unit; the course writes a decimal point")
    if re.search(r"\d (?:" + UNITS_POWER + "|" + UNITS + r")| =[  ][−\-]?\d|=[ ][−\-]?\d", prose):
        add("WARN", n, "a number can be split from its unit or its '=' over two lines: run nbsp "
                       "when the text is final")


def check_coverage(headings, add):
    """Every section opens with a video link, or one of its parents has one, or all of its
    subsections are covered; a section marked {.no-video} is not from the video."""
    def covered(k):
        h = headings[k]
        if h["links"] or h["no_video"]:
            return True
        children = []
        for j in range(k + 1, len(headings)):
            if headings[j]["level"] <= h["level"]:
                break
            if headings[j]["level"] == h["level"] + 1 or not children:
                children.append(j)
        return bool(children) and all(covered(j) for j in children)

    for k, h in enumerate(headings):
        parents = [headings[j] for j in range(k) if headings[j]["level"] < h["level"]]
        chain, level = [], h["level"]
        for p in reversed(parents):
            if p["level"] < level:
                chain.append(p)
                level = p["level"]
        if any(p["links"] for p in chain):
            continue
        if not covered(k):
            add("WARN", h["line"], f"\"{h['title']}\" has no video link (mark a section that is "
                                   f"not from the video with {{.no-video}})")
        elif h["links"] and not h["first_is_link"]:
            add("WARN", h["line"], f"in \"{h['title']}\" the video link is not right under the "
                                   f"heading, where it keeps the heading with its text")


def check_links(links, info, path, course_file, add):
    course = find_course_file(path.parent.resolve(), course_file)
    lengths = video_lengths(course) if course else {}
    last = {}
    for n, url, stamp, _ in links:
        vid, t = video_link(url)
        if not vid:
            add("ERROR", n, f"not a YouTube video link: {url}")
            continue
        if t is None:
            add("ERROR", n, f"the link has no time (&t=<seconds>s): {url}")
            continue
        if not re.fullmatch(r"\d{1,2}:\d{2}(?::\d{2})?", stamp) or seconds_of(stamp) != t:
            add("ERROR", n, f"the link says \"{stamp}\" but goes to {clock(t)} (t={t}s)")
        if vid in last and t < last[vid][1]:
            add("WARN", n, f"{clock(t)} comes before the previous link into the same video "
                           f"({clock(last[vid][1])}, line {last[vid][0]}): the sections should "
                           f"follow the video")
        last[vid] = (n, t)
        if course:
            if vid not in lengths:
                add("WARN", n, f"the video {vid} is not in {course.name}")
            elif lengths[vid][0] is not None and t >= lengths[vid][0]:
                add("ERROR", n, f"{clock(t)} is after the end of the video ({clock(lengths[vid][0])},"
                                f" from {lengths[vid][1]})")
    main = info.get("video")
    if main:
        vid, _ = video_link(str(main))
        if vid and not any(video_link(url)[0] == vid for _, url, _, _ in links):
            add("WARN", "front matter", f"walkthrough.video ({vid}) is never linked")
    if not links:
        add("WARN", "document", "no video links (#video(...)) at all")
    if not course:
        note("no lecture-videos.json found: the link times are not checked against the videos' "
             "lengths (pass --course-file)")


def check_code(code_blocks, body, first, info, path, kind, max_chars, add):
    notebook, broken = None, set()
    if kind == "companion":
        if info.get("notebook"):
            nb = (path.parent / str(info["notebook"])).resolve()
            if nb.is_file():
                code = notebook_code(nb)
                notebook = {squash(s) for s, _ in statements(code)} | {squash(x) for x in code}
                broken = {squash(s) for s, count in statements(code) if count > 1}
            else:
                add("ERROR", "front matter", f"walkthrough.notebook not found: {info['notebook']}")
        else:
            add("WARN", "front matter", "walkthrough.notebook is missing: the code is not checked "
                                        "against the notebook")
    for n, info_string, content in code_blocks:
        language = info_string.strip("{}. ").split()[0].lower() if info_string.strip() else ""
        for k, line in enumerate(content):
            if len(line) > max_chars:
                add("WARN", n + 1 + k, f"a code line of {len(line)} characters wraps (about "
                                       f"{max_chars} fit across the page)")
        if language not in ("python", "py"):
            continue
        for stmt, count in statements(content):
            if notebook is not None and squash(stmt) not in notebook and not stmt.startswith("#"):
                add("ERROR", n, f"not in the notebook as written: {stmt[:70]}")
            if count > 1 and len(stmt) <= max_chars and squash(stmt) not in broken:
                add("WARN", n, f"a statement broken over {count} lines fits on one "
                               f"({len(stmt)} characters): {stmt[:60]}")
    if kind != "companion":
        return
    for k, line in enumerate(body.split("\n")):
        cells = cqs_pages.split_row(line)
        if not cells or len(cells) != 2 or re.match(r"\s*\|[\s:|-]+\|\s*$", line):
            continue
        board, code = cells
        if sum(top_level_equals(t) for t in math_spans(board)) > 1:
            add("WARN", first + k, "several equations in one row: one vector or quantity per row")
        snippets = re.findall(r"`([^`]+)`", code)
        assignments = [s for s in snippets if re.match(r"\s*[\w, ]+=[^=]", s)]
        if len(assignments) > 1 or any(";" in s for s in snippets):
            add("WARN", first + k, "several lines of code in one row: one line of code per row")
        if notebook is not None:
            for s in assignments:
                if squash(s) not in notebook:
                    add("ERROR", first + k, f"not in the notebook as written: {s[:70]}")


def check_figure_scripts(path, vectors, add):
    for script in sorted(path.parent.glob("*.py")):
        try:
            text = script.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if "mechanicskit" not in text:
            continue
        wanted = r"\mathbb" if vectors == "blackboard" else r"\boldsymbol"
        for k, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            m = re.match(r"\s*VEC\s*=\s*r?['\"](\\\w+)['\"]", line)
            if m and m.group(1) != wanted:
                add("WARN", f"{script.name}:{k}", f"VEC is {m.group(1)}; the preference "
                                                  f"({vectors}) needs {wanted}")
            if vectors == "blackboard" and re.search(r"\\(boldsymbol|mathbf)\{", line):
                add("WARN", f"{script.name}:{k}", "a vector label in bold; the preference is "
                                                  "blackboard bold (\\mathbb)")
            if vectors == "bold-italic" and re.search(r"\\mathbb\{", line):
                add("WARN", f"{script.name}:{k}", "a vector label in blackboard bold; the "
                                                  "preference is bold italic (\\boldsymbol)")


def length_pt(value, default="px", em=11.0):
    """A length such as "2.2cm", "300pt", "1em" or "300" (in the default unit) in points."""
    m = re.fullmatch(r"\s*([\d.]+)\s*(pt|cm|mm|in|px|em)?\s*", str(value))
    if not m:
        return None
    factor = {"pt": 1.0, "cm": 72 / 2.54, "mm": 72 / 25.4, "in": 72.0, "px": 0.75, "em": em}
    return float(m.group(1)) * factor[m.group(2) or default]


def svg_size(svg):
    """(width, height) in points of an SVG, and the label size the figure template recorded in
    it (None without the mark), or None if the file has no size."""
    try:
        head = svg.read_text(encoding="utf-8", errors="replace")[:4000]
    except OSError:
        return None
    root = re.search(r"<svg\b[^>]*>", head)
    if not root:
        return None
    size = []
    for attr in ("width", "height"):
        m = re.search(rf'(?<![\w-]){attr}="([^"]+)"', root.group(0))
        size.append(length_pt(m.group(1)) if m else None)
    if not size[0]:
        return None
    mark = LABEL_MARK.search(head)
    return size[0], size[1], float(mark.group(1)) if mark else None


def layout_fractions(attrs):
    """The column fractions of a div's layout attribute: a list, [] for a layout this check
    cannot read (several rows), None for a div without a layout."""
    m = re.search(r'layout="\[([\d.,\s]+)\]"', attrs)
    if m:
        return [float(x) for x in m.group(1).split(",") if x.strip()]
    m = re.search(r'layout-ncol="?(\d+)', attrs)
    if m:
        return [1.0] * int(m.group(1))
    return [] if "layout" in attrs else None


def figure_scale(attrs, natural, natural_h, container):
    """The scale a figure prints at: its width= (of the container), else its height=, else its
    natural size, shrunk to fit the container."""
    w = re.search(r'(?<![\w-])width="?([\d.]+)(%|cm|mm|in|pt|px)?', attrs)
    h = re.search(r'(?<![\w-])height="?([\d.]+)(cm|mm|in|pt|px)?', attrs)
    if w and w.group(2) == "%":
        return float(w.group(1)) / 100 * container / natural
    if w:
        return length_pt(w.group(1) + (w.group(2) or "px")) / natural
    if h and natural_h:
        return length_pt(h.group(1) + (h.group(2) or "px")) / natural_h
    return min(natural, container) / natural


def check_figure_sizes(body, first, path, typst, add):
    """The figures' labels print at the size the figure script drew them at times the figure's
    scale on the page. Warn about a figure whose labels print more than LABEL_SPREAD from the
    others' (the median), or below LABEL_MIN_PT. Figures without the template's mark are
    skipped."""
    em = length_pt(typst.get("fontsize", "11pt"), default="pt") or 11.0
    margin = typst.get("margin", "2.5cm")
    margin = margin.get("x", "2.5cm") if isinstance(margin, dict) else margin
    text_w = PAPER_PT.get(str(typst.get("papersize", "a4")).lower(), 595.28) \
        - 2 * (length_pt(margin, default="pt") or 70.87)
    stack, figures = [], []                 # the open divs: fractions, cells seen, width inside

    def cell_width(div):
        """The width of the next cell of a layout div, or None if it cannot be computed."""
        fr, width = div["fractions"], div["width"]
        div["cell"] += 1
        if not fr or width is None:
            return None
        f = fr[div["cell"] % len(fr)]
        return (width - (len(fr) - 1) * em) * f / sum(fr) - CELL_INSET_PT

    for kind, n, line in blocks(body, first):
        if kind != "text":
            continue
        fence = re.match(r"\s*:{3,}\s*(.*?)\s*$", line)
        if fence:
            if fence.group(1):
                parent = stack[-1] if stack else None
                if parent is None:
                    width = text_w
                elif parent["fractions"] is not None:
                    width = cell_width(parent)
                else:
                    width = parent["width"]
                stack.append({"fractions": layout_fractions(fence.group(1)), "cell": -1,
                              "width": width})
            elif stack:
                stack.pop()
            continue
        for m in FIGURE.finditer(line):
            target, attrs = m.group(1), m.group(2) or ""
            if not target.lower().endswith(".svg"):
                continue
            size = svg_size(path.parent / target)
            if not size or size[2] is None:
                continue
            if not stack:
                container = text_w
            elif stack[-1]["fractions"] is not None:       # a figure as a cell of the layout
                container = cell_width(stack[-1])
            else:
                container = stack[-1]["width"]
            if container is None:
                continue
            natural, natural_h, labels = size
            scale = figure_scale(attrs, natural, natural_h, container)
            name = re.search(r"#(fig-[\w-]+)", attrs)
            figures.append((n, name.group(1) if name else target, labels, scale, labels * scale))
    if not figures:
        return
    printed = sorted(f[4] for f in figures)
    k = len(printed) // 2
    median = printed[k] if len(printed) % 2 else (printed[k - 1] + printed[k]) / 2
    for n, name, labels, scale, size in figures:
        if scale > 1.02:
            why = f"width= enlarges it to {scale:.0%} of its size: remove width="
        elif scale < 0.98:
            why = (f"it is shrunk to {scale:.0%} to fit: give it a wider column, put it above "
                   f"the text, or draw its labels larger")
        else:
            why = f"its script draws them at {labels:g} pt"
        if size < LABEL_MIN_PT:
            add("WARN", n, f"{name}: its labels print at {size:.1f} pt, smaller than the text; {why}")
        elif abs(size - median) > LABEL_SPREAD * median:
            add("WARN", n, f"{name}: its labels print at {size:.1f} pt, the other figures' at "
                           f"about {median:.1f} pt; {why}")


def print_issues(issues, label):
    for level, where, message in issues:
        print(f"{level:<5}  {where}: {message}")
    errors = sum(1 for level, _, _ in issues if level == "ERROR")
    warnings = sum(1 for level, _, _ in issues if level == "WARN")
    print(f"{label}: {errors} error(s), {warnings} warning(s)")
    return errors


def cmd_check(args):
    settings, source = load_settings(args)
    path = Path(args.qmd)
    if not path.is_file():
        sys.exit(f"No such file: {path}")
    print(f"Settings: {source}")
    issues = check_document(path, settings, args.course_file)
    return 1 if print_issues(issues, path.name) else 0


# ---------------------------------------------------------------------------
# render

def run_quarto(qmd):
    """quarto render; again once if it failed removing <name>_files (a sync client can hold
    that folder). Returns (ok, output)."""
    quarto = shutil.which("quarto")
    if not quarto:
        sys.exit("Quarto is not on the PATH: install Quarto 1.4 or newer (https://quarto.org).")
    output = ""
    for attempt in (1, 2):
        result = subprocess.run([quarto, "render", qmd.name], cwd=str(qmd.parent),
                                capture_output=True)
        output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
        if result.returncode == 0:
            return True, output
        if attempt == 1 and "_files" in output:
            time.sleep(2)
            continue
        break
    return False, output


def text_area(page, margin=62.36):
    r = page.rect
    return r.x0 + margin, r.y0 + margin, r.x1 - margin, r.y1 - margin


def page_lines(page, bottom):
    """[(y0, y1, x1 of its code, text, fonts, sizes, bold)] for the text lines above the
    footer. A justified line's punctuation may hang a little into the margin; code may not."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for line in b.get("lines", []):
            spans = [s for s in line["spans"] if s["text"].strip()]
            if not spans:
                continue
            y0, y1 = line["bbox"][1], line["bbox"][3]
            if y0 > bottom + 4:
                continue
            fonts = [s["font"] for s in spans]
            code = [s["bbox"][2] for s in spans if s["font"].startswith(("LMMono", "DejaVuSansMono"))]
            out.append((y0, y1, max(code) if code else 0, "".join(s["text"] for s in spans), fonts,
                        [s["size"] for s in spans], all("Bold" in f for f in fonts)))
    return sorted(out)


def heading_texts(qmd):
    text = qmd.read_text(encoding="utf-8-sig")
    _, body, _ = split_document(text)
    out = []
    for kind, _, payload in blocks(body, 1):
        if kind == "text":
            m = HEADING.match(payload)
            if m:
                out.append(re.sub(r"[\s$*`\\{}_^]", "", m.group(2)).casefold())
    return out


def layout_report(pdf_path, qmd):
    pymupdf = need("pymupdf", "pymupdf")
    doc = pymupdf.open(str(pdf_path))
    titles = heading_texts(qmd)
    issues, fonts, chars = [], {}, {}
    for page in doc:
        for f in page.get_fonts():
            name = re.sub(r"^[A-Z]{6}\+", "", f[3]).replace("-Identity-H", "")
            fonts.setdefault(name, set()).add(page.number + 1)
        for b in page.get_text("rawdict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    if not s["font"].startswith(LOOK_FONTS):
                        chars.setdefault(s["font"], set()).update(c["c"] for c in s["chars"])
    for name, pages in sorted(fonts.items()):
        if name.startswith(LOOK_FONTS):
            continue
        used = "".join(sorted(chars.get(name, set()) - {" "}))
        level = "WARN" if "DejaVuSansMono" in name else "ERROR"
        hint = (f" for: {used}" if used else "") + (
            " (Latin Modern Mono not found: run look)" if "DejaVuSansMono" in name
            else "; write such characters in math" if used else "")
        issues.append((level, f"pages {', '.join(map(str, sorted(pages)))}",
                       f"font {name} outside the LaTeX look{hint}"))
    for page in doc:
        left, top, right, bottom = text_area(page)
        lines = page_lines(page, bottom)
        body_lines = [ln for ln in lines if ln[0] < bottom - 2]
        graphics = []                       # figures, tables' rules, code and callout boxes
        for d in page.get_drawings():
            r = d["rect"]
            if r.y1 <= bottom + 2 and r.height < page.rect.height * 0.9:
                graphics.append((r.y0, r.y1))
        for img in page.get_image_info():
            graphics.append((img["bbox"][1], img["bbox"][3]))
        boxes = [ln[:2] for ln in body_lines] + graphics
        for y0, y1, x1, text, fonts_used, sizes, bold in body_lines:
            if x1 > right + 1:
                issues.append(("WARN", f"page {page.number + 1}", f"code wider than the page: "
                                                                  f"\"{text[:50]}\""))
            key = re.sub(r"^[\d.]+", "", re.sub(r"\s", "", text)).casefold()
            any_bold = any("Bold" in f for f in fonts_used)
            is_heading = (bold and max(sizes) > 11.5) or (any_bold and key in titles)
            if is_heading and page.number + 1 < len(doc):
                after = [ln for ln in body_lines if ln[0] > y1 + 1]
                if len(after) <= 2 and not any(g[0] > y1 + 1 for g in graphics):
                    issues.append(("WARN", f"page {page.number + 1}", f"the heading \"{text}\" is in "
                                   f"the last lines of the page, followed by {len(after)} line(s): "
                                   f"keep it with what follows"))
        inside = [b[1] for b in boxes if b[1] <= bottom + 2]
        if page.number + 1 < len(doc) and inside:
            lowest = max(inside)
            empty = (bottom - lowest) / (bottom - top)
            if empty > 1 / 3:
                nxt = page_lines(doc[page.number + 1], bottom)
                start = nxt[0][3] if nxt else ""
                issues.append(("NOTE", f"page {page.number + 1}", f"{empty:.0%} empty at the bottom; "
                               f"page {page.number + 2} starts with \"{start[:50]}\" (fine at a "
                               f"section boundary)"))
        elif len(doc) > 1 and inside:
            full = (max(inside) - top) / (bottom - top)
            if full < 1 / 6:
                issues.append(("NOTE", f"page {page.number + 1}", f"the last page is {full:.0%} "
                               f"full: if it holds only a box or a paragraph, tighten the pages "
                               f"before it"))
    return doc, issues


def cmd_render(args):
    qmd = Path(args.qmd).resolve()
    if not qmd.is_file():
        sys.exit(f"No such file: {qmd}")
    meta = read_meta(split_document(qmd.read_text(encoding="utf-8-sig"))[0])
    output = typst_format(meta).get("output-file") or (qmd.stem + ".pdf")
    pdf = qmd.parent / output
    started = time.time()
    ok, log = run_quarto(qmd)
    if not ok:
        if pdf.is_file() and pdf.stat().st_mtime >= started - 1:
            print("WARN   quarto reported an error after writing the PDF:")
        else:
            print(log[-3000:])
            print(f"ERROR  quarto render failed; no new {output}")
            return 1
        print("\n".join(log.strip().splitlines()[-6:]))
    warnings = [line.strip() for line in log.splitlines()
                if re.search(r"\bwarning\b|unknown font", line, re.I)]
    doc, issues = layout_report(pdf, qmd)
    for w in warnings:
        issues.append(("WARN", "quarto", w[:160]))
    Image = need("PIL.Image", "pillow")
    tiles = []
    for page in doc:
        pix = page.get_pixmap(dpi=args.dpi)
        tiles.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    cols = min(5, len(tiles))
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 12), rows * (h + 12)), (120, 120, 120))
    for k, im in enumerate(tiles):
        sheet.paste(im, ((k % cols) * (w + 12) + 6, (k // cols) * (h + 12) + 6))
    out = Path(args.sheet) if args.sheet else scratch(f"{pdf.stem}-pages.png", qmd)
    sheet.save(out)
    print(f"{pdf.name}: {len(doc)} page(s); thumbnails: {out}")
    for number in [int(x) for x in (args.pages or "").split(",") if x.strip()]:
        if 1 <= number <= len(doc):
            page_png = out.with_name(f"{pdf.stem}-p{number}.png")
            doc[number - 1].get_pixmap(dpi=args.page_dpi).save(str(page_png))
            print(f"page {number}: {page_png}")
    errors = print_issues([i for i in issues if i[0] != "NOTE"], "render")
    for level, where, message in issues:
        if level == "NOTE":
            print(f"NOTE   {where}: {message}")
    return 1 if errors else 0


# ---------------------------------------------------------------------------
# publish

def cmd_publish(args):
    settings, _ = load_settings(args)
    pdf, page = Path(args.pdf), Path(args.page)
    for p in (pdf, page):
        if not p.is_file():
            sys.exit(f"No such file: {p}")
    try:
        day = dt.date.fromisoformat(args.date)
    except ValueError:
        sys.exit(f"--date {args.date}: write the day as YYYY-MM-DD")
    column = settings["companion_column" if args.companion else "link_column"] or {}
    name = args.column or column.get("name")
    after = args.after or column.get("after")
    if not name:
        key = "companion_column" if args.companion else "link_column"
        sys.exit(f"Which column? Pass --column (and --after for a new one), or set {key} in "
                 f"the preferences.")
    pattern = settings["companion_link_text" if args.companion else "link_text"]
    text = args.text or pattern.format(exercise=pdf.resolve().parent.name, title=pdf.stem)
    try:
        copy = cqs_pages.copy_into_files(pdf, page, args.canvas_dir, args.replace)
    except LookupError as e:
        sys.exit(f"{e}; pass --canvas-dir")
    if copy.state == "different":
        print(f"ERROR  {copy.target} exists with other content (an older render?). Ask the teacher, "
              f"then run again with --replace to overwrite it.")
        return 1
    print(f"{copy.state}: {copy.target} (identical to {pdf.name})")
    lines, style = cqs_pages.load_page(page)
    before = list(lines)
    has_column = [t.column(name) is not None for t in cqs_pages.tables(lines)]
    if after:
        report = cqs_pages.add_column(lines, name, after, args.width)
        if report["tables"]:
            print(f"column \"{name}\" added after \"{after}\" in {report['tables']} table(s); widths "
                  f"set in {report['widths']}, header comments in {report['comments']}")
        for line in report["missing"]:
            print(f"WARN   the table at line {line} has no column \"{after}\": add \"{name}\" there "
                  f"by hand, so the columns line up")
        for line in report["unmatched"]:
            print(f"WARN   line {line}: tbl-colwidths does not match the table's columns; set it by hand")
    elif not all(has_column):
        sys.exit(f"Not every table has a column \"{name}\": pass --after with the column it follows.")
    try:
        result = cqs_pages.put_link(lines, day, name, text, copy.link)
    except (LookupError, ValueError) as e:
        sys.exit(f"ERROR  {e}")
    print(f"{result['state']}: line {result['line']} ({result['label']}), {name}: {result['cell']}")
    if not result["weekday"]:
        print(f"WARN   the row's weekday does not match {day.isoformat()} ({day:%A}): check the row")
    if result["rows"] > 1:
        print(f"WARN   {result['rows']} rows for {day.day}/{day.month}; the link went into the first")
    if lines != before:
        cqs_pages.save_page(page, lines, style)
    issues = cqs_pages.check_schedule_page(page, day)
    errors = print_issues(issues, page.name)
    cqs = shutil.which("cqs")
    if cqs:
        root = cqs_pages.canvas_root(page, args.canvas_dir).resolve()
        result = subprocess.run([cqs, "check", os.path.relpath(page.resolve(), root)],
                                cwd=str(root), capture_output=True,
                                env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        out = (result.stdout + result.stderr).decode("utf-8", errors="replace").strip()
        print(out[-2000:])
        print(f"cqs check: exit code {result.returncode}")
        errors += result.returncode != 0
    else:
        print("cqs is not on the PATH: run check_content.bat <page> in the Canvas folder "
              "(./check_content.sh on macOS and Linux). Never sync.")
    return 1 if errors else 0


# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, func, help_text, preferences=False):
        p = sub.add_parser(name, help=help_text, description=help_text)
        if preferences:
            p.add_argument("--preferences", help="this preferences.md instead of the teacher's")
            p.add_argument("--no-preferences", action="store_true", help="use the core defaults")
        p.set_defaults(func=func)
        return p

    p = command("photos", cmd_photos, "a numbered contact sheet of the board photos")
    p.add_argument("dir", help="the folder with the photos")
    p.add_argument("--out", help="the sheet (default: in the temporary folder)")
    p.add_argument("--cols", type=int, default=3, help="tiles per row (default 3)")

    p = command("slide", cmd_slide, "find the slide that has a text, and render it")
    p.add_argument("pdf", help="the slides PDF")
    p.add_argument("text", help="words on the slide (all must be there, in any order)")
    p.add_argument("--page", type=int, help="render this page instead of the first hit")
    p.add_argument("--clip", help="a part of the page: left,top,right,bottom as fractions 0-1")
    p.add_argument("--svg", action="store_true", help="write SVG (vector) instead of PNG")
    p.add_argument("--dpi", type=int, default=150, help="PNG resolution (default 150)")
    p.add_argument("--out", help="the file (default: in the temporary folder)")

    p = command("preview", cmd_preview, "render figure SVGs to PNG side by side")
    p.add_argument("svgs", nargs="+", metavar="SVG", help="the figures")
    p.add_argument("--photo", help="a photo or slide to put first, for comparison")
    p.add_argument("--height", type=int, default=420, help="height in pixels (default 420)")
    p.add_argument("--out", help="the picture (default: in the temporary folder)")

    p = command("look", cmd_look, "give a document the LaTeX look", True)
    p.add_argument("qmd", help="the walkthrough or companion")
    p.add_argument("--companion", action="store_true", help="it is a board-to-code companion")
    p.add_argument("--font-dir", help="the folder with lmmono10-regular.otf")

    p = command("nbsp", cmd_nbsp, "non-breaking spaces between numbers and units")
    p.add_argument("qmd", help="the document")
    p.add_argument("--dry-run", action="store_true", help="show the changes, write nothing")

    p = command("outputs", cmd_outputs, "the outputs of a run notebook (.ipynb), as text")
    p.add_argument("ipynb", help="the notebook run with its outputs (Step 3)")

    p = command("check", cmd_check, "check a walkthrough or companion", True)
    p.add_argument("qmd", help="the document")
    p.add_argument("--course-file", help="lecture-videos.json (default: searched upward)")

    p = command("render", cmd_render, "render, make thumbnails, report the layout")
    p.add_argument("qmd", help="the document")
    p.add_argument("--sheet", help="the thumbnail sheet (default: in the temporary folder)")
    p.add_argument("--pages", help="also write these pages at full size, e.g. 3,4")
    p.add_argument("--page-dpi", type=int, default=110,
                   help="their resolution (default 110; 200 shows labels as printed)")
    p.add_argument("--dpi", type=int, default=50, help="thumbnail resolution (default 50)")

    p = command("publish", cmd_publish, "copy the PDF into files/ and link it on the schedule page",
                True)
    p.add_argument("pdf", help="the rendered PDF")
    p.add_argument("--page", required=True, help="the CQS schedule page")
    p.add_argument("--date", required=True, help="the day of the recording, YYYY-MM-DD")
    p.add_argument("--companion", action="store_true", help="a companion: companion_column, "
                                                            "companion_link_text")
    p.add_argument("--column", help="the column (default: from the preferences)")
    p.add_argument("--after", help="the column a new column goes after")
    p.add_argument("--width", type=float, help="the new column's width in tbl-colwidths")
    p.add_argument("--text", help="the link text (default: from the preferences)")
    p.add_argument("--replace", action="store_true", help="overwrite an older copy in files/")
    p.add_argument("--canvas-dir", help="the CQS course folder (default: found above the page)")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
