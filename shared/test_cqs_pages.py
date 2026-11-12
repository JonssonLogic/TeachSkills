#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Checks for cqs_pages.py, on invented pages in a temporary folder.

    uv run shared/test_cqs_pages.py        (or: python shared/test_cqs_pages.py, or pytest)

Prints one line per check and exits with 1 if any fails. Not installed with the skills.
"""
import datetime as dt
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cqs_pages as cp  # noqa: E402

# An invented schedule page in the style of one table per week, the week in the header row.
WEEK_TABLES = """\
---
title: "Räkneövningar"
# Varje vecka är en egen tabell: | Vecka 37 | Ämne | Bilder | Video | Kod |
canvas:
  type: page
---

Inspelningar och material från räkneövningarna.

::: {.cqs-table}

| Vecka 37 | Ämne | Bilder | Video | Kod |
|:---|:---|:---|:---|:---|
| Tisdag 8/9: | • Krafter i planet |  | • [Krafter i planet](https://www.youtube.com/watch?v=EXAMPLE0021){.inline_disabled} |  |
| Torsdag 10/9: | • Moment |  |  |  |

: {.striped tbl-colwidths="[16,30,16,22,16]"}

:::

::: {.cqs-table}

| Vecka 38 | Ämne | Bilder | Video | Kod |
|:---|:---|:---|:---|:---|
| Tisdag 15/9: | • Jämvikt: vägglyft med block | • [Jämvikt.pdf](../files/jämvikt.pdf) | • [Jämvikt: vägglyft med block](https://www.youtube.com/watch?v=EXAMPLE0011){.inline_disabled} | • [vagglyft.py](../files/vagglyft.py) |
| Torsdag 17/9: |  |  |  |  |

: {.striped tbl-colwidths="[16,30,16,22,16]"}

:::

```markdown
| Vecka 99 | Ämne | Bilder | Video | Kod |
|:---|:---|:---|:---|:---|
```
"""

# An invented video page in the style of lecture-videos' example: an empty header, the names
# in the first row, week rows, '*' bullets.
WEEK_ROWS = """\
---
title: "Videor"
---

|  |  |  |  |
| --- | --- | --- | --- |
|  | Ämne | Bilder | Video |
| **Vecka 38** |  |  |  |
| Tisdag 15/9: | Jämvikt | [Jämvikt.pdf](../files/jämvikt.pdf) | [Vägglyft](https://www.youtube.com/watch?v=EXAMPLE0011) |
| Onsdag 17/9: |  |  |  |

: {.striped .hover}
"""

results = []


def check(name, condition, detail=""):
    results.append(bool(condition))
    print(f"{'ok  ' if condition else 'FAIL'}  {name}" + (f": {detail}" if detail and not condition else ""))


def course(root):
    """A scratch CQS course: config.toml, a module page, a files folder."""
    (root / "config.toml").write_text('course_id = 0\n', encoding="utf-8")
    module = root / "Statik"
    module.mkdir()
    page = module / "räkneövningar.qmd"
    page.write_text(WEEK_TABLES, encoding="utf-8")
    return page


def test_safe_name():
    check("safe_name: a numbered deck", cp.safe_name("3. Jämvikt.pdf") == "3_jämvikt.pdf")
    check("safe_name: a title with ' - '",
          cp.safe_name("Jämvikt - vägglyft med block.pdf") == "jämvikt_-_vägglyft_med_block.pdf")
    nfd = unicodedata.normalize("NFD", "Jämvikt.pdf")
    check("safe_name: NFD (macOS) gives the NFC name", cp.safe_name(nfd) == "jämvikt.pdf")


def test_copy(root):
    page = course(root)
    pdf = root / "Jämvikt - vägglyft med block.pdf"
    pdf.write_bytes(b"%PDF-1.7 first")
    first = cp.copy_into_files(pdf, page)
    check("copy: copied", first.state == "copied", first.state)
    check("copy: the link is relative to the page",
          first.link == "../files/jämvikt_-_vägglyft_med_block.pdf", first.link)
    again = cp.copy_into_files(pdf, page)
    check("copy: an identical copy is reported", again.state == "identical", again.state)
    pdf.write_bytes(b"%PDF-1.7 second, re-rendered")
    refused = cp.copy_into_files(pdf, page)
    check("copy: a different file is not overwritten",
          refused.state == "different" and first.target.read_bytes() == b"%PDF-1.7 first")
    replaced = cp.copy_into_files(pdf, page, replace=True)
    check("copy: replace=True overwrites",
          replaced.state == "replaced" and first.target.read_bytes() == pdf.read_bytes())


def test_add_column():
    lines = WEEK_TABLES.split("\n")
    report = cp.add_column(lines, "Tavlan", after="Bilder", width=14)
    check("add_column: both week tables changed, the one in a code block ignored",
          report["tables"] == 2 and not report["missing"], report)
    text = "\n".join(lines)
    check("add_column: the header", "| Vecka 38 | Ämne | Bilder | Tavlan | Video | Kod |" in text)
    check("add_column: the separator copies the column before",
          "|:---|:---|:---|:---|:---|:---|" in text)
    check("add_column: an empty cell in the day rows",
          "| Torsdag 17/9: |  |  |  |  |  |" in text)
    check("add_column: the widths", text.count('tbl-colwidths="[14,26,14,14,19,13]"') == 2,
          [line for line in lines if "colwidths" in line])
    check("add_column: the header comment",
          "# Varje vecka är en egen tabell: | Vecka 37 | Ämne | Bilder | Tavlan | Video | Kod |"
          in text)
    before = list(lines)
    again = cp.add_column(lines, "Tavlan", after="Bilder", width=14)
    check("add_column: a second time changes nothing",
          lines == before and again["tables"] == 0 and again["already"] == 2, again)
    rows = WEEK_ROWS.split("\n")
    report = cp.add_column(rows, "Tavlan", after="Bilder")
    text = "\n".join(rows)
    check("add_column: names in the first row (lecture-videos' style)",
          report["tables"] == 1 and "|  | Ämne | Bilder | Tavlan | Video |" in text
          and "| **Vecka 38** |  |  |  |  |" in text, report)


def test_put_link():
    lines = WEEK_TABLES.split("\n")
    cp.add_column(lines, "Tavlan", after="Bilder")
    day = dt.date(2026, 9, 15)
    done = cp.put_link(lines, day, "Tavlan", "Vägglyft med block.pdf",
                       "../files/jämvikt_-_vägglyft_med_block.pdf")
    row = lines[done["line"] - 1]
    check("put_link: added in the Tavlan cell of the day's row, with the page's bullet",
          done["state"] == "added" and cp.split_row(row)[3].strip()
          == "• [Vägglyft med block.pdf](../files/jämvikt_-_vägglyft_med_block.pdf)", row)
    check("put_link: the other cells unchanged",
          cp.split_row(row)[2].strip() == "• [Jämvikt.pdf](../files/jämvikt.pdf)")
    before = list(lines)
    again = cp.put_link(lines, day, "Tavlan", "Vägglyft med block.pdf",
                        "../files/jämvikt_-_vägglyft_med_block.pdf")
    check("put_link: the same link again changes nothing",
          again["state"] == "already there" and lines == before)
    cp.put_link(lines, day, "Kod", "Från tavlan till Python.pdf",
                "../files/från_tavlan_till_python_-_vägglyft_med_block.pdf")
    row = lines[done["line"] - 1]
    check("put_link: a second item joins with <br>",
          cp.split_row(row)[5].strip() == "• [vagglyft.py](../files/vagglyft.py) <br> "
          "• [Från tavlan till Python.pdf](../files/från_tavlan_till_python_-_vägglyft_med_block.pdf)",
          row)
    rows = WEEK_ROWS.split("\n")
    cp.put_link(rows, day, "Video", "Vägglyft i Python",
                "https://www.youtube.com/watch?v=EXAMPLE0012")
    row = [r for r in rows if r.startswith("| Tisdag 15/9:")][0]
    check("put_link: a single item without a bullet gets one when another joins",
          cp.split_row(row)[3].strip() == "* [Vägglyft](https://www.youtube.com/watch?v=EXAMPLE0011)"
          " <br> * [Vägglyft i Python](https://www.youtube.com/watch?v=EXAMPLE0012)", row)
    wrong = cp.put_link(rows, dt.date(2026, 9, 17), "Video", "x", "../files/x.pdf")
    check("put_link: a weekday that does not match the date is reported", not wrong["weekday"])
    try:
        cp.put_link(rows, dt.date(2026, 9, 16), "Video", "x", "../files/x.pdf")
        check("put_link: no row for the day raises", False)
    except LookupError:
        check("put_link: no row for the day raises", True)
    try:
        cp.put_link(lines, day, "Tavlan", "a | b", "../files/x.pdf")
        check("put_link: a pipe in the link text raises", False)
    except ValueError:
        check("put_link: a pipe in the link text raises", True)


def test_check_page(root):
    page = course(root)
    (root / "files").mkdir(exist_ok=True)
    for name in ("jämvikt.pdf", "vagglyft.py"):
        (root / "files" / name).write_bytes(b"x")
    reference = dt.date(2026, 9, 15)
    issues = cp.check_schedule_page(page, reference)
    check("check_schedule_page: a correct page", issues == [], issues)
    lines, style = cp.load_page(page)
    lines = [line.replace("Torsdag 17/9:", "Onsdag 17/9:").replace("vagglyft.py)", "saknas.py)")
             for line in lines]
    cp.save_page(page, lines, style)
    issues = cp.check_schedule_page(page, reference)
    messages = " / ".join(m for _, _, m in issues)
    check("check_schedule_page: a wrong weekday", "17/9 2026 is a torsdag" in messages, messages)
    check("check_schedule_page: a missing link target", "saknas.py" in messages, messages)
    check("check_schedule_page: the table in a code block is ignored", "99" not in messages)


def test_round_trip(root):
    path = root / "crlf.qmd"
    path.write_bytes(b"\xef\xbb\xbf| A | B |\r\n|---|---|\r\n| x | y |\r\n")
    lines, style = cp.load_page(path)
    cp.save_page(path, lines, style)
    check("load_page/save_page: CRLF, BOM and final newline kept",
          path.read_bytes() == b"\xef\xbb\xbf| A | B |\r\n|---|---|\r\n| x | y |\r\n")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    test_safe_name()
    test_add_column()
    test_put_link()
    for test in (test_copy, test_check_page, test_round_trip):
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp))
    failed = results.count(False)
    print(f"{len(results) - failed} of {len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
