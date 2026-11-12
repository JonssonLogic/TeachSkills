"""Shared helpers for CanvasQuartoSync (CQS) course folders: files, and schedule pages.

    safe_name(name)                          a link-safe file name, as CQS's import names files
    copy_into_files(source, page, ...)       copy a file into the course's files/ folder
    check_schedule_page(page, ...)           day rows against their dates; local links
    load_page(path) / save_page(...)         a page's lines, keeping its line endings
    add_column(lines, name, after, ...)      a column in every week table of a page
    put_link(lines, day, column, ...)        a bullet with a link in a day row's cell

A schedule page holds pipe tables whose rows are days ("Tisdag 8/9:") under weeks: either one
table per week with the week in the header row (| Vecka 37 | Ämne | Bilder | ... |), or one table
with week rows (| **Vecka 37** | | ... |) and the column names in its header row or first row.
Tables in the front matter and in code blocks are ignored.

Standard library only, Python 3.9 or newer. A skill lists this file in its shared.txt; the
installers copy it into the installed skill's shared/ folder (see shared/README.md). Nothing
here contacts Canvas: the skills edit the files, the teacher checks them and runs the sync.
"""
import datetime as dt
import hashlib
import os
import re
import shutil
import tempfile
import time
import unicodedata
from collections import Counter, namedtuple
from pathlib import Path
from urllib.parse import unquote

WEEKDAYS = {
    "sv": ["måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag"],
    "en": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
}
WEEK_LABEL = re.compile(r"^\W*(?:vecka|week)\s+(\d{1,2})\W*$", re.I)
DAY_LABEL = re.compile(r"^\W*([^\W\d_]+)\.?\s+(\d{1,2})/(\d{1,2})\W*$")
MD_LINK = re.compile(r"\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
SEPARATOR_CELL = re.compile(r"^\s*:?-{3,}:?\s*$")
COLWIDTHS = re.compile(r"""tbl-colwidths\s*=\s*(["']?)\[([\d.,\s]*)\]\1""")
BREAK = re.compile(r"\s*<br\s*/?>\s*", re.I)
BULLETS = ("• ", "* ", "- ")

Copy = namedtuple("Copy", "state target link")
Copy.__doc__ = """What copy_into_files did. state: "copied", "identical" (the same file was
already there), "replaced", or "different" (another file of that name is there; nothing was
written). link: the target relative to the page, with forward slashes."""
Style = namedtuple("Style", "newline bom final_newline")


# ---------------------------------------------------------------------------
# Files

def safe_name(name):
    """A link-safe file name: '3. Kontakt och värme.pdf' -> '3_kontakt_och_värme.pdf'.

    Lowercase, with each run of spaces and punctuation as one underscore: the names CQS's
    import gave the files it downloaded. Letters such as å, ä and ö stay."""
    stem, suffix = os.path.splitext(unicodedata.normalize("NFC", name))
    stem = re.sub(r"^(\d+)\.\s*", r"\1_", stem.strip())
    stem = re.sub(r"[^\w.-]+", "_", stem)
    stem = re.sub(r"_{2,}", "_", stem).strip("_.")
    return ((stem or "file") + suffix).lower()


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canvas_root(page, explicit=None):
    """The CQS course folder: `explicit`, else the nearest folder above the page that holds a
    config.toml. Raises LookupError if there is none."""
    if explicit:
        return Path(explicit)
    for parent in Path(page).resolve().parents:
        if (parent / "config.toml").is_file():
            return parent
    raise LookupError(f"no CQS course folder (config.toml) above {page}")


def copy_into_files(source, page, canvas_dir=None, replace=False, name=None):
    """Copy `source` into the course's files/ folder under a link-safe name (from `name` if
    given) and return a Copy with the link to use from `page`.

    An identical file already there is left alone ("identical"). Another file of that name
    (compared without case) is overwritten only with replace=True; otherwise nothing is
    written ("different"). A copy is compared with the source byte for byte afterwards."""
    source, page = Path(source), Path(page)
    if not source.is_file():
        raise FileNotFoundError(f"no such file: {source}")
    files_dir = canvas_root(page, canvas_dir) / "files"
    wanted = safe_name(name or source.name)
    existing = {}
    if files_dir.is_dir():
        existing = {unicodedata.normalize("NFC", p.name).lower(): p for p in files_dir.iterdir()}
    target = existing.get(wanted, files_dir / wanted)
    if not target.exists():
        state = "copied"
    elif target.stat().st_size == source.stat().st_size and digest(target) == digest(source):
        state = "identical"
    else:
        state = "replaced" if replace else "different"
    if state in ("copied", "replaced"):
        files_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if digest(target) != digest(source):
            raise OSError(f"the copy {target} differs from {source}; copy it again")
    link = Path(os.path.relpath(target.resolve(), page.resolve().parent)).as_posix()
    return Copy(state, target, link)


# ---------------------------------------------------------------------------
# Reading and writing a page

def load_page(path):
    """The page's lines (without line endings) and its Style, so that save_page writes it
    back the way it was: the same line endings, byte-order mark and final newline."""
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    final = text.endswith(("\n", "\r"))
    lines = text.replace("\r\n", "\n").split("\n")
    if final:
        lines.pop()
    return lines, Style(newline, raw.startswith(b"\xef\xbb\xbf"), final)


def save_page(path, lines, style):
    """Write the page in one step, waiting briefly if a sync client (Dropbox) holds it."""
    path = Path(path)
    text = style.newline.join(lines) + (style.newline if style.final_newline else "")
    data = (b"\xef\xbb\xbf" if style.bom else b"") + text.encode("utf-8")
    fd, tmp = tempfile.mkstemp(prefix=".cqs-page-", suffix=".tmp", dir=str(path.parent))
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    for _ in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.5)
    raise OSError(f"cannot write {path} (locked by Dropbox or an editor?). "
                  f"The new content is in {tmp}: copy it over {path.name} by hand.")


def front_matter_end(lines):
    """The index of the line that closes the YAML front matter, or -1 without one."""
    if not lines or lines[0].strip() != "---":
        return -1
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            return i
    return -1


def content_lines(lines):
    """The indexes of the lines outside the front matter and fenced code blocks."""
    fence = None
    for i in range(front_matter_end(lines) + 1, len(lines)):
        stripped = lines[i].lstrip()
        m = re.match(r"`{3,}|~{3,}", stripped)
        if m and fence is None:
            fence = m.group(0)
            continue
        if fence is not None:
            if stripped.startswith(fence) and not stripped.strip(fence[0]).strip():
                fence = None
            continue
        yield i


# ---------------------------------------------------------------------------
# Pipe tables

def split_row(line):
    """The cells of a pipe-table row, without the outer pipes, or None if the line is not a
    row. A pipe in a code span or after a backslash belongs to its cell."""
    s = line.strip()
    if not s.startswith("|"):
        return None
    cells, cell, code, i = [], "", False, 1
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            cell += s[i:i + 2]
            i += 2
            continue
        if c == "`":
            code = not code
        if c == "|" and not code:
            cells.append(cell)
            cell = ""
        else:
            cell += c
        i += 1
    if cell.strip():
        cells.append(cell)
    return cells


def join_row(cells, indent=""):
    return indent + "|" + "|".join(cells) + "|"


def column_key(text):
    return re.sub(r"[*_]", "", text).strip().casefold()


class Table:
    """A pipe table of a page: the indexes of its rows in the page's lines, its separator
    row, the row that names the columns, its body rows, and its caption line."""

    def __init__(self, lines, rows):
        self.rows = rows
        self.indent = re.match(r"\s*", lines[rows[0]]).group(0)
        cells = [split_row(lines[i]) for i in rows]
        sep = [k for k, c in enumerate(cells) if c and all(SEPARATOR_CELL.match(x) for x in c)]
        self.separator = rows[sep[0]] if sep else None
        self.names_row = None
        if sep and sep[0] == 1 and any(c.strip() for c in cells[0][1:]):
            self.names_row = rows[0]                       # the header names the columns
        elif sep and sep[0] + 1 < len(rows):
            self.names_row = rows[sep[0] + 1]              # an empty header: the first row does
        names = cells[rows.index(self.names_row)] if self.names_row is not None else []
        self.names = [column_key(c) for c in names]
        self.body = [i for i in rows if self.separator is not None and i > self.separator
                     and i != self.names_row]
        self.caption = None
        after = rows[-1] + 1
        while after < len(lines) and not lines[after].strip():
            after += 1
        if after < len(lines) and lines[after].lstrip().startswith(":"):
            self.caption = after

    def column(self, name):
        """The index of the named column (case and bold ignored), or None."""
        key = column_key(name)
        return self.names.index(key) if key in self.names else None


def tables(lines):
    """The page's pipe tables, outside the front matter and code blocks."""
    found, run = [], []
    for i in content_lines(lines):
        is_row = split_row(lines[i]) is not None
        if is_row and run and i == run[-1] + 1:
            run.append(i)
            continue
        if run:
            found.append(run)
        run = [i] if is_row else []
    if run:
        found.append(run)
    return [Table(lines, rows) for rows in found if len(rows) >= 2]


def weekday_of(word):
    """(weekday index, language) for a weekday name or its first three or more letters."""
    w = word.lower()
    if len(w) < 3:
        return None
    for language, names in WEEKDAYS.items():
        for index, name in enumerate(names):
            if name.startswith(w):
                return index, language
    return None


def nearest_date(day, month, reference):
    """The date with this day and month nearest to `reference` (a d/m label has no year)."""
    best = None
    for year in (reference.year - 1, reference.year, reference.year + 1):
        try:
            d = dt.date(year, month, day)
        except ValueError:
            continue
        if best is None or abs((d - reference).days) < abs((best - reference).days):
            best = d
    return best


def day_label(cell):
    """(weekday index, language, day, month) for a day cell such as 'Tisdag 8/9:', with
    None for the weekday and language when the word is not a weekday; or None."""
    m = DAY_LABEL.match(cell.strip())
    if not m:
        return None
    index, language = weekday_of(m.group(1)) or (None, None)
    return index, language, int(m.group(2)), int(m.group(3))


# ---------------------------------------------------------------------------
# Checking a schedule page

def check_schedule_page(page, reference=None, files=True):
    """The page's problems as (level, where, message), level ERROR or WARN: a day label whose
    weekday or week does not match its date, a day listed twice, a link to a local file that
    does not exist (files=False skips that). A d/m date is read in the year that puts it
    nearest `reference` (default: today)."""
    page = Path(page)
    lines, _ = load_page(page)
    reference = reference or dt.date.today()
    issues = []

    def add(level, where, message):
        issues.append((level, where, message))

    days = {}
    for table in tables(lines):
        week = None
        for i in table.rows:
            first = (split_row(lines[i]) or [""])[0].strip()
            m = WEEK_LABEL.match(first)
            if m:
                week = (int(m.group(1)), i + 1)
                continue
            label = day_label(first)
            if not label or label[0] is None:
                continue
            index, language, day, month = label
            where = f"line {i + 1}"
            date = nearest_date(day, month, reference)
            if not date:
                add("ERROR", where, f"\"{first}\": {day}/{month} is not a date")
                continue
            if date.weekday() != index:
                add("ERROR", where, f"\"{first}\": {day}/{month} {date.year} is a "
                                    f"{WEEKDAYS[language][date.weekday()]}")
            if week and date.isocalendar()[1] != week[0]:
                add("ERROR", where, f"\"{first}\": {day}/{month} {date.year} is in week "
                                    f"{date.isocalendar()[1]}, but the row is under week "
                                    f"{week[0]} (line {week[1]})")
            if date in days:
                add("WARN", where, f"\"{first}\": the same day as line {days[date]}")
            days[date] = i + 1
    if files:
        for i in content_lines(lines):
            for m in MD_LINK.finditer(lines[i]):
                target = m.group(1).strip("<>")
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                    continue
                target = unquote(target.split("#")[0])
                if target and not (page.parent / target).exists():
                    add("ERROR", f"line {i + 1}", f"link target not found: {target}")
    return issues


# ---------------------------------------------------------------------------
# Editing a schedule page

def spread(widths, k, width=None):
    """The column widths with a new column at index k: `width` (default: an average column),
    the others shrunk in proportion, rounded so that the sum stays the same."""
    total = sum(widths)
    new = total / (len(widths) + 1) if width is None else width
    if not 0 < new < total:
        raise ValueError(f"a column of {new} does not fit in widths that sum to {total}")
    values = [w * (total - new) / total for w in widths]
    values.insert(k, new)
    rounded = [int(v) for v in values]
    order = sorted(range(len(values)), key=lambda j: (-(values[j] - rounded[j]), j))
    for j in order[:int(round(total)) - sum(rounded)]:
        rounded[j] += 1
    return rounded


def add_column(lines, name, after, width=None):
    """Add the column `name` after the column `after` in every table of the page that has
    `after` and not yet `name`. Edits `lines` in place.

    The cell that names the columns gets `name`, the separator copies `after`'s, the other
    rows get an empty cell. A caption's tbl-colwidths gets the new column (see spread). A
    comment line in the front matter, or an HTML comment, that shows the header
    (| ... | Bilder | Video |) gets the new cell too, so it keeps describing the tables.
    Returns a dict: tables (changed), already (had the column), missing (first lines of the
    tables without `after`), widths (captions changed), unmatched (captions whose widths do
    not match the columns, left alone), comments (comment lines changed)."""
    report = {"tables": 0, "already": 0, "missing": [], "widths": 0, "unmatched": [],
              "comments": 0}
    for table in tables(lines):
        k = table.column(after)
        if table.column(name) is not None:
            report["already"] += 1
            continue
        if k is None:
            report["missing"].append(table.rows[0] + 1)
            continue
        for i in table.rows:
            cells = split_row(lines[i])
            if len(cells) <= k:
                cells += ["  "] * (k + 1 - len(cells))
            if i == table.names_row:
                new = f" {name} "
            elif i == table.separator:
                new = cells[k]
            else:
                new = "  "
            cells.insert(k + 1, new)
            lines[i] = join_row(cells, table.indent)
        report["tables"] += 1
        m = COLWIDTHS.search(lines[table.caption]) if table.caption is not None else None
        if m:
            old = [float(x) for x in m.group(2).split(",") if x.strip()]
            if len(old) != len(table.names):
                report["unmatched"].append(table.caption + 1)
                continue
            sep = ", " if ", " in m.group(2) else ","
            text = sep.join(str(x) for x in spread(old, k + 1, width))
            caption = lines[table.caption]
            lines[table.caption] = caption[:m.start(2)] + text + caption[m.end(2):]
            report["widths"] += 1
    shows_after = re.compile(r"(\|\s*" + re.escape(after) + r"\s*\|)", re.I)
    shows_name = re.compile(r"\|\s*" + re.escape(name) + r"\s*\|", re.I)
    end = front_matter_end(lines)
    for i, line in enumerate(lines):
        comment = (0 < i < end and line.lstrip().startswith("#")) or line.lstrip().startswith("<!--")
        if comment and shows_after.search(line) and not shows_name.search(line):
            lines[i] = shows_after.sub(lambda m: m.group(1) + f" {name} |", line, count=1)
            report["comments"] += 1
    return report


def page_bullet(lines):
    """The bullet the page's table cells use most ('•', '*' or '-'), or None."""
    seen = Counter()
    for table in tables(lines):
        for i in table.body:
            for cell in split_row(lines[i])[1:]:
                for item in BREAK.split(cell.strip()):
                    if item[:2] in BULLETS:
                        seen[item[0]] += 1
    return seen.most_common(1)[0][0] if seen else None


def find_day_rows(lines, day):
    """[(table, line index)] for the rows whose day label has this date's day and month."""
    found = []
    for table in tables(lines):
        for i in table.body:
            cells = split_row(lines[i])
            label = day_label(cells[0]) if cells else None
            if label and (label[2], label[3]) == (day.day, day.month):
                found.append((table, i))
    return found


def put_link(lines, day, column, text, target, bullet=None):
    """Add "<bullet> [text](target)" to the cell of `day`'s row in `column`. Edits `lines`.

    The bullet and the <br> between items mirror the page (default '*'); when an item joins
    a cell whose items have no bullet, they all get one. A link to the same target already in
    the cell is left alone. Returns a dict: state ("added" or "already there"), line
    (1-based), label, cell (its new text), weekday (False when the label's weekday is not
    `day`'s). Raises LookupError when there is no row for the day or no such column, and
    ValueError for a link text that would break the table."""
    if re.search(r"[|\[\]\n\r]", text):
        raise ValueError(f"the link text {text!r} contains | [ ] or a line break")
    rows = find_day_rows(lines, day)
    if not rows:
        raise LookupError(f"no row for {day.day}/{day.month} on the page: add the day row first, "
                          f"written like the page's other day rows")
    table, i = rows[0]
    k = table.column(column)
    if k is None:
        raise LookupError(f"the table with the row for {day.day}/{day.month} has no column "
                          f"'{column}': add the column first")
    cells = split_row(lines[i])
    label = day_label(cells[0])
    cells += ["  "] * (k + 1 - len(cells))
    link = f"<{target}>" if re.search(r"[\s()<>]", target) else target
    items = [x for x in BREAK.split(cells[k].strip()) if x]
    if any(f"]({link})" in x for x in items):
        state = "already there"
    else:
        mark = bullet or page_bullet(lines) or "*"
        items = [x if x[:2] in BULLETS else f"{mark} {x}" for x in items]
        items.append(f"{mark} [{text}]({link})")
        cells[k] = " " + " <br> ".join(items) + " "
        lines[i] = join_row(cells, table.indent)
        state = "added"
    return {"state": state, "line": i + 1, "label": cells[0].strip(), "cell": cells[k].strip(),
            "weekday": label[0] is None or label[0] == day.weekday(), "rows": len(rows)}
