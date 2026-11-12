# Publishing on Canvas

Only after the teacher's go-ahead (Step 8). The PDF is linked from the course's schedule page,
the CanvasQuartoSync (CQS) page with one row per teaching day, in a column of the teacher's
choice. The course folder also ships CQS's own `canvas-content` skill (in
`<canvas folder>/.claude/skills/`); follow it for anything about the CQS format that this file
does not cover. **Never sync**: the teacher reviews the page and runs the sync.

## The command

```
uv run scripts/walkthrough.py publish "<example folder>/<title>.pdf" --page "<canvas>/<module>/<page>.qmd" --date 2026-09-15
```

It does, through `shared/cqs_pages.py`:
1. copies the PDF into the CQS `files/` folder (the one next to `config.toml`) under a link-safe
   name (lowercase, underscores: `Jämvikt - vägglyft med block.pdf` →
   `jämvikt_-_vägglyft_med_block.pdf`), the names CQS's import gave; an identical copy is
   reported and left alone, a **different** file of that name is refused;
2. adds the column to **every** week table that lacks it, after the column named by `--after`,
   so the columns still line up; sets the tables' `tbl-colwidths` (the new column gets
   `--width`, the others shrink in proportion) and a comment line at the top that shows the
   header;
3. puts `• [link text](../files/<name>.pdf)` in the day's row and the column, mirroring the
   page's bullets and `<br>` between items; a link that is already there is left alone;
4. checks the page (every day row's weekday and week against its date, every local link's
   target) and runs `cqs check` on it.

Run it again whenever you like: the second run changes nothing. That includes the link text: a
link to the same file counts as already there, so to change its text, edit the cell by hand and
run `publish` again to check the page.

| Option | Default | Use |
|---|---|---|
| `--date` | (required) | the recording's day: the row it goes in. Take it from the course file's `recorded`, never work it out yourself; for a companion, the coding video's day (the row that links the notebook). |
| `--column`, `--after` | `link_column` in the preferences (`{name: Tavlan, after: Bilder}`) | the column, and the column a new one goes after |
| `--companion` | | use `companion_column` (`{name: Kod}`, the notebook's column) and `companion_link_text` |
| `--text` | `link_text`, core default `{exercise}.pdf` | the link text; `{exercise}` is the example's folder name, `{title}` the PDF's name |
| `--width` | an average column | the new column's share in `tbl-colwidths` |
| `--replace` | | overwrite an older copy in `files/`: after a re-render the teacher has approved |

Without a column in the preferences, read the page's header row and ask the teacher which
column, from the columns it really has, and whether it is new (and then after which column it
goes), before the first publish; offer to save the answer in their preferences. Column names
match ignoring case and bold, so a header written `**Tavlan**` works; `--column` writes a new
column's name as given. Name the link text in the question too: the default is the example's
folder name.

## When it stops

| Message | What to do |
|---|---|
| `exists with other content` | An older render is on Canvas. If the teacher approved this version, run again with `--replace`; otherwise ask. |
| `no row for 15/9` | The page has no row for that day. Add the day row by hand, under its week and written like the other day rows, then run again. |
| `the table ... has no column 'Tavlan'` | Pass `--after` with the column the new one follows. |
| `the table at line N has no column "Bilder"` | That week's table has other columns: add the new column there by hand, so the columns line up. |
| `tbl-colwidths does not match` | The table's widths list has another length than its columns: set it by hand. |
| a weekday that does not match its date | A row the page had before: report it to the teacher ("Raden 'Onsdag 17/9' stämmer inte: 17/9 2026 är en torsdag") and fix it only if they ask. |
| `cqs check` errors | Fix every error in what you wrote; report the others. |

Without `cqs` on the PATH, run `check_content.bat <page>` in the Canvas folder (Windows) or
`./check_content.sh <page>` (macOS, Linux). If neither works, say so rather than skipping it.

## After publishing

Tell the teacher, in the course language: the page and the row, the copy's name in `files/`,
that the copy is identical to the approved PDF, the check results, and that the page is ready
for their sync. CQS uploads the file at the next sync and removes files no page links to.

After any later change to the walkthrough, render, hand over again, and after the go-ahead
publish with `--replace`, so Canvas never shows a PDF the teacher has not seen.
