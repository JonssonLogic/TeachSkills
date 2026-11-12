# Changelog: whiteboard-walkthrough

Releases are tagged `whiteboard-walkthrough-vX.Y.Z` in the TeachSkills repository.

## 0.2.0 — 2026-11-12

- `check` compares the size the figures' labels print at: the label size the figure script drew
  them at, times the figure's scale on the page (from its `width=`, or its natural size shrunk to
  the text width or its layout column, as Quarto 1.7 and Typst place it). A figure whose labels
  print more than 10 % from the other figures', or below 10 pt, gets a warning with the cause: a
  `width=` that enlarges it, a column that shrinks it, or another label size in the script.
- The figure template's `_save` records each figure's label size in its SVG
  (`<!-- labels: 13 pt -->`). A figure script made from the 0.1.0 template has no such record and
  its figures are not compared: copy the new `_save` into it.

## 0.1.0 — 2026-11-12

The first version, built from the method worked out by hand on recorded worked examples.

- Workflow: map the board photos to the recordings in the board's order; read the transcripts in
  full; recompute by running a copy of the notebook unchanged in a scratch folder (`marimo export
  ipynb --include-outputs`, or `nbconvert --execute`) and read its outputs with
  `walkthrough.py outputs`; redraw the figures with MechanicsKit; write the walkthrough in the
  board's order with a video link at every section; for a programmed example, the board-to-code
  companion; check and render; hand over with the additions, corrections and reconstructions;
  stop; after the go-ahead, copy and link on the CQS schedule page. The skill never syncs.
- The LaTeX look: New Computer Modern for text, headings and mathematics, Latin Modern Mono for
  code, `cmr10` for the figures' plain text. `fonts/lmmono10-regular.otf` ships with the skill
  (GUST Font License), so no TeX installation is needed.
- `scripts/walkthrough.py`: `photos` (contact sheet), `slide` (find and render a slide), `preview`
  (figures through Quarto's Typst, as in the PDF), `look` (the front matter and Typst header),
  `nbsp` (between a number and its unit, and around "="), `outputs` (a run notebook's outputs as
  text, Marimo's HTML unwrapped), `check` (video links and times against the videos' lengths
  from lecture-videos' course file and the transcripts; sections without a link; the vector
  notation, in the text and in the figure script; the subtitle pattern; decimal commas and `{,}`
  in math; a minus sign set apart from its number (`-\text{459,7}`); symbols the text font lacks;
  figures; one-line paragraphs before tables; unnumbered headings; for a companion, its code
  against the notebook, one vector per row, broken equations, code wider than the page),
  `render` (thumbnails, fonts outside the look, headings in the last lines of a page, empty
  areas, a nearly empty last page, code in the margin) and `publish`. Pictures for looking at go to a temporary subfolder
  per source file.
- Publishing through the shared `shared/cqs_pages.py`: the copy into `files/` (an identical copy
  reported, a different one refused without `--replace`), the column added to every week table
  with its widths and the header comment, the link in the day's row, the page check, `cqs check`.
- The figure template refuses plain-text characters that `cmr10` draws wrongly, and makes
  matplotlib's "Glyph missing" warning an error.
- The companion covers Marimo and Jupyter notebooks.
- Two layers: the teacher's `preferences.md` (settings in its `whiteboard_walkthrough:` block)
  and `feedback-log.md`, created by the installer and found through `local-config.json`.
- All examples are invented ("Vägglyft med block" in an invented course "Statik").
