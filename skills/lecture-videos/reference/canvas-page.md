# The Canvas video page

The teacher keeps one video page per module in the CanvasQuartoSync course folder (the course
file's `canvas_dir`), for example `03_<module>/06_videos_från_föreläsningar_om_<ämne>.qmd`. The
pages are the teacher's: you add rows to their table and change nothing else. The course folder
also ships CanvasQuartoSync's own `canvas-content` skill (in `<canvas_dir>/.claude/skills/`);
follow it for anything about the CQS format that this file doesn't cover.

## Choosing the page

- Choose the page whose module and title fit the recording's topic. Record it in the entry's
  `page` (Step 3), so the teacher sees and approves it.
- None fits, or two do: ask. Never create a page unless the teacher asks.

## The table

**Mirror the rows that are already there**: column order, labels, bullets, `<br>`, link texts,
spacing. The page decides; this file only describes the common pattern. An invented page after
two uploads, with the teacher's placeholder for the next day: `examples/videos-page.qmd`.

```markdown
|  |  |  |  |
| --- | --- | --- | --- |
|  | Ämne | PPT | Video |
| **Vecka 37** |  |  |  |
| Tisdag 8/9: | * Första termiska studien på en kylfläns <br> * Räkneexempel: kontaktresistans i en skruvad fog | * [2. Första termiska studien på en kylfläns.pdf](../files/2_första_termiska_studien_på_en_kylfläns.pdf) | * [Första termiska studien på en kylfläns](https://www.youtube.com/watch?v=…) <br> * [Kontaktresistans i en skruvad fog](https://www.youtube.com/watch?v=…) |
| Fredag 11/9: |  |  |  |
```

| Part | What to do |
|---|---|
| **Week row** (`**Vecka 37**`) | The recording's ISO week, as `videos.py recordings` prints it. If the row exists, use it. Otherwise insert it in date order: after the last row of the previous week, before the next week's row. |
| **Day row** (`Tisdag 8/9:`) | The weekday and date as `videos.py recordings` prints them, written like the page's other day rows (capital letter, colon). If the row exists, add to its cells. If the teacher left an empty row for that day under the week, fill it. Otherwise insert the row under its week, in date order. |
| **Topic cell** | The title's topic, or the page's own wording for that kind of row. A worked example or tutorial gets its kind in the cell when the page does so elsewhere ("Räkneexempel: …"). |
| **Slides cell** | One link per deck. The link text as on the page's other rows (usually the PDF's own name); the target from `videos.py pdf`. No slides: leave the cell empty. |
| **Video cell** | Link text: the topic, or what the page uses ("Video"). Target: the entry's `url` from the course file. |
| **Several items in a cell** | Bullets separated by `<br>`: `* a <br> * b`. When a second item joins a single one, make both bullets. Keep the items of one day in the same order in every cell. |

Never change the header, other rows, the text above the table or the caption line under it
(`: {.striped .hover}`), and never put HTML other than `<br>` in a cell. Weekdays and weeks come
from the script, because a slip is easy to make and hard to see: a weekday that doesn't match its
date is the most common error on these pages, and `check-page` reports it.

## The slides

`videos.py pdf "<slides.pdf>" --page "<page.qmd>"`:
- copies the PDF into `<canvas_dir>/files/` under a link-safe name (`3. Kontakt och fogar.pdf` →
  `3_kontakt_och_fogar.pdf`), unless the same file is already there;
- prints the link to use from the page (`../files/3_kontakt_och_fogar.pdf`) and the PDF's own name
  for the link text;
- refuses to overwrite a different file of the same name: the slides have probably been updated.
  Ask the teacher, then run it again with `--replace`.

CQS uploads the file to the course's `synced-files` folder at the next sync, and removes files no
page links to any more.

## Checking the page

1. `videos.py check-page "<page.qmd>"`: day labels against their dates (weekday and ISO week),
   links to local files, and uploaded videos (per the course file) that are not on the page yet.
2. The CQS checker, offline: `check_content.bat <page>` in the Canvas folder on Windows,
   `./check_content.sh <page>` on macOS and Linux, or `cqs check <page>`. If neither works, say so
   rather than skipping it.

Fix every ERROR in what you wrote. An error in a row you didn't touch was there before: report it
to the teacher ("Raden 'Torsdag 11/9' stämmer inte: 11/9 2026 är en fredag"), and fix it only if
they ask. Then stop: the teacher reviews the page and runs `cqs sync`.
