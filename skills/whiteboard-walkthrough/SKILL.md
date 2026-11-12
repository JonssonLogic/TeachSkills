---
name: whiteboard-walkthrough
description: >-
  Turn a worked example that the teacher solved on the whiteboard while recording into a
  walkthrough PDF that follows the board step by step: typeset mathematics, figures redrawn with
  MechanicsKit, the teacher's spoken explanations written out, and a link to the same moment in
  the video at every section. When the example was also programmed in a Marimo or Jupyter
  notebook, a second PDF, the board-to-code companion, shows how each line on the board becomes a
  line of code. The PDFs look like LaTeX (Quarto with Typst). For mechanics, vector mathematics
  and strength of materials. Use whenever the teacher wants the board from a recorded session
  written up for students ("renskriv tavlan", "genomgång av tavlan", "gör en PDF av
  räkneexemplet", "från tavlan till Python"), has whiteboard photos and a recording, comments on
  a walkthrough or companion, or wants to improve the skill from feedback, even if they never say
  "skill".
---

# Whiteboard walkthrough

You help a university teacher turn a worked example they solved on the whiteboard during a
recording into a document the students can read beside the video: the board in its order, the
mathematics typeset, the figures redrawn, the teacher's reasons written out, and every section
linked to its moment in the video. The division of labour:
- **the teacher decides**: which example, what goes in, and approves the PDF before it is linked;
- **you do the work**: mapping the photos, reading the transcript, recomputing, redrawing,
  writing, rendering, checking, and, after the go-ahead, linking it on Canvas.

## Rules of engagement

1. **Never sync to Canvas.** Do not run `cqs sync`, `run_sync_here.bat` or anything else that
   contacts Canvas. Copy the PDF, edit the page, validate it, and stop; the teacher syncs.
2. **Respect the sources.** Never modify the photos, recordings, transcripts, slides or
   notebooks. Write only in the example's own folder, the copies in the CQS `files/` folder, and
   the cells you add to the schedule page.
3. **Each source is the authority for its part.** The transcript for the explanations and the
   order; the photos for what was on the board; the slides PDF for the problem figure; the
   notebook for the code. Numbers are recomputed (Step 3), and every output you show is real.
4. **Nothing changes silently.** A slip in the speech or the transcription (a wrong law, a
   misspoken number) is corrected in the text and named in the hand-over. An addition (a check,
   a reason, a unit remark) is welcome but listed in the hand-over, so the teacher can strike it.
   Board work erased before the photos is reconstructed from the transcript and flagged. Nothing
   that was on the board is changed without saying so.
5. **The teacher reviews before anything is linked.** Hand over the PDF and stop (Step 7).
6. **Log the teacher's feedback** in their feedback log (`reference/feedback.md`).

## The teacher's personal files

This skill is the shared **core**. Each teacher also has a **personal layer** in their private
folder, outside the skill so that it survives updates; the install script creates it from the
templates in `feedback/`:
- `preferences.md`: their own rules and defaults. Its frontmatter block `whiteboard_walkthrough:`
  holds the settings the script reads (vector notation, decimal separator, the code font folder,
  the schedule page's columns, link texts) and the ones you apply (photos and examples folders,
  subtitle). Its sections hold the rest: their terms, how they name points, their usual
  modelling remarks. Where it differs from the core, follow it, except for rules 1, 2 and 4.
- `feedback-log.md`: every comment they have made, with a generalised rule.

Find them through `local-config.json` in this skill's folder (`preferences`, `feedback_log`,
`private_dir`). Without it, look in `~/.claude/teachskills/whiteboard-walkthrough/`. If the files
are in neither place, ask the teacher. Read `preferences.md` before Step 0.

## Workflow

The method was worked out by hand on recorded examples; each step exists because skipping it
cost a round of corrections. A walkthrough takes a few hours of your work, so do the steps in
order and keep the teacher informed in one line per step.

### Step 0: Context

1. **Notation, first use:** without `vectors` in the preferences, ask once: bold italic
   (`\boldsymbol{F}`, the ISO convention and the core default) or blackboard bold
   (`\mathbb{F}`, as many teachers write on the board). Write the answer into the preferences
   with the teacher's OK. The walkthrough must look like their board and their compendia. A
   question the teacher leaves unanswered: keep the default, name it in each hand-over, and do
   not ask again.
2. **Tools:** `quarto --version` (1.4 or newer) and `uv --version`. MechanicsKit comes through
   `uv` (`reference/figures.md`). Figure previews are rendered with Quarto's Typst, the engine
   that draws them in the PDF; Inkscape or `rsvg-convert` are not needed.
3. **Inputs:** find, in the course folder, the board photos (`photos_dir`), the transcripts
   (usually `transcriptions/`), lecture-videos' course file `lecture-videos.json` (the videos'
   URLs, titles and chapters), the slides (if the problem was on a slide) and the notebook (if the
   example was programmed). Without `photos_dir` or `examples_dir` in the preferences, look for
   them by name (a folder of images; a folder named for the exercises, such as "Räkneövningar"),
   and offer to save what you found. Find the schedule page now too (the CQS page that links the
   recordings; lecture-videos' course file names it), so that Step 8 holds no surprise. Ask only
   for what you cannot find, in one message.
4. **The example's folder:** one folder per example in the teacher's `examples_dir`, outside
   the CQS content folder, named after the exercise (e.g. `<course>/2. Räkneövningar/Vägglyft
   med block/`); the name is `{exercise}` in the link text. Everything you write goes there: the
   `.qmd`, the figure script, `figures/`, the PDF.

### Step 1: The photos

1. `walkthrough.py photos <photos_dir>` makes a numbered contact sheet; look at it. Photos from a
   phone scanner often have meaningless names and no times, so their order comes from their
   content.
2. Map every photo to a recording and an example, and order them as the board was written. A
   photo of a projected slide: find the slide with `walkthrough.py slide <slides.pdf> "<words on
   it>"` and use the original.
3. Name what is missing: board work erased before the photos (often an introductory example), a
   step with no photo. You will reconstruct it from the transcript and flag it.
4. An uncertain mapping: ask. Otherwise state the mapping in one line and go on.
5. No photos at hand (only a description of the board, or nothing): work from what there is and
   the transcript, and say in the hand-over that the figures were not compared with the board.

### Step 2: Read

Read each transcript **in full**, and each photo at full resolution. Collect:
- the board's steps and numbering, and the order inside each step;
- every explanation and motivation, every "why", every side remark (a simplification, a
  neglected effect, a naming choice), every student question and its answer;
- the time of each step, for the video links (the transcript's `[hh:mm:ss]`, and the chapters in
  the course file);
- the numbers and how they were rounded;
- slips: a law misnamed, a number misspoken, a word the transcription got wrong. Check numbers
  against the board and by recomputing;
- for a coding video: the order of the cells, why each construct is used, the tips, the errors
  met on the way.

### Step 3: Recompute

Copy the notebook into a scratch folder and run the copy there, unchanged: running it writes a
cache folder next to it (Marimo's `__marimo__/`), and the teacher's folder must stay as it was.
For Marimo:

```
uv run --no-project --with marimo --with sympy --with nbformat marimo export ipynb <scratch>/<notebook.py> --include-outputs -o <scratch>/run.ipynb
```

For Jupyter: `uv run --no-project --with jupyter --with sympy jupyter nbconvert --to notebook
--execute <scratch>/<nb.ipynb> --output <scratch>/run.ipynb`. Then
`walkthrough.py outputs <scratch>/run.ipynb` prints every cell's output as text (Marimo stores
them as HTML). Without a notebook, compute the board's equations in a scratch script. Every
number in the PDF comes from here or from the board; never type an output you did not see.
Symbolic solves with trigonometry can take minutes.

### Step 4: Figures

List the figures the document needs, one per idea (`reference/figures.md`), then write one
figure script for the example from `examples/vagglyft_figures.py`: the problem's parameters at
the top, one function per figure, every point computed from the parameters. Render, look with
`walkthrough.py preview <svg> --photo <photo>`, fix, and repeat: two to five rounds is normal.
The script refuses labels that the LaTeX look's figure font draws wrongly, and records each
figure's label size, so that `check` can tell when a figure's labels print larger or smaller than
the others'. Include figures without `width=`: their labels then print at the size drawn.

### Step 5: Write

Write the walkthrough from `examples/vagglyft.qmd` and the rules in `reference/walkthrough.md`:
the board's order, a video link under every heading, the teacher's reasoning as prose, one free
body diagram at a time beside its vectors, the equilibrium equations with their moment points,
the solution and the plausibility checks. Then `walkthrough.py look <qmd>` (the LaTeX look).

If there is a coding video and the preferences say `companion: always` (or `ask` and the
teacher agrees), write the companion too, from `examples/vagglyft_python.qmd` and
`reference/companion.md`, and run `look --companion`.

### Step 6: Check, render, inspect

1. `walkthrough.py check <qmd>` and fix every ERROR and WARN, except "run nbsp": that is item 4.
2. `walkthrough.py render <qmd>`: it renders, writes a thumbnail sheet of all pages and reports
   fonts outside the LaTeX look, headings in the last lines of a page, large empty areas and code
   wider than the page. Look at **every** page of the sheet: a figure too large or too small to
   read, a table column too narrow, a gap that is not at a section boundary.
3. Fix (`reference/typst.md` lists what works), render again, and read the pages that changed at
   full size (`render --pages 3,4`).
4. When the text is final: `walkthrough.py nbsp <qmd>` (non-breaking spaces between numbers and
   units, and around "= 9,81"), then `check` and `render` once more. Run it last: it writes
   U+00A0 characters, which read as spaces, so an edit after it must contain them.

### Step 7: Hand over, then stop

Report in the course language, in this order:
- the PDF's path and its number of pages;
- its sections, one line each;
- **additions**, each with where it is ("avsnitt 6.1: storleken på R_C som kontroll");
- **corrections**, each with the video time and what was said ("05:52: 'trettio grader', tavlan
  och uppgiften har 60°");
- **reconstructions**, with the video interval ("avsnitt 1 suddades ut före fotona; skrivet från
  videon 01:05–04:40, jämför med vad du ritade");
- anything you left out, and why;
- the check and render results.

**Stop.** The teacher reads the PDF and answers in the chat. Log every comment
(`reference/feedback.md`), apply the lessons to the whole document, render again and show the
changes. Repeat until the teacher says go: approval of the content ("Bra!") is not yet the
go-ahead to publish; that is a request to publish ("publicera", "lägg upp", "kör"). When a
companion is on its way, offer to publish both together.

### Step 8: Publish (after the teacher's go-ahead)

`walkthrough.py publish <pdf> --page <schedule page> --date <recording day>` copies the PDF into
the CQS `files/` folder, adds the teacher's column to every week table if it is missing, puts the
link in the day's row, checks the page and runs `cqs check` (`reference/canvas.md`). A companion:
add `--companion`. After any later re-render, publish again with `--replace`, so the copy on
Canvas is the PDF the teacher approved. **Never sync**; tell the teacher the page is ready for
their sync.

## Improving the skill from feedback

When the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"), run the personal improvement pass in `reference/feedback.md`. It changes only
the teacher's `preferences.md`. Inside the TeachSkills repository, follow the repository's
`CLAUDE.md` instead (the developer's pass, which changes the core). During normal work, log
feedback but leave the rules alone, unless the teacher says it should apply from now on.

## Scripts

Run them with `uv run` (each script declares what it needs). Paths are relative to this skill's
folder; call the scripts with their full path. Settings come from the teacher's preferences
(`--preferences FILE` for another, `--no-preferences` for the core defaults).

| Command | Use |
|---|---|
| `uv run scripts/walkthrough.py photos DIR` | Step 1: a numbered contact sheet and a list of the photos. |
| `uv run scripts/walkthrough.py slide SLIDES.pdf "TEXT" [--page N] [--clip L,T,R,B] [--svg]` | Step 1: the slide with that text, as PNG or SVG. |
| `uv run scripts/walkthrough.py preview SVG ... [--photo IMG]` | Step 4: figures side by side, after the photo. |
| `uv run scripts/walkthrough.py look QMD [--companion]` | Step 5: the LaTeX look's front matter and Typst header; the code font folder. |
| `uv run scripts/walkthrough.py outputs RUN.ipynb` | Step 3: every cell's output in the run notebook, as text. |
| `uv run scripts/walkthrough.py nbsp QMD [--dry-run]` | Step 6, last: non-breaking spaces between numbers and units, and around "=". |
| `uv run scripts/walkthrough.py check QMD [--course-file JSON]` | Step 6: video links and times, notation, decimals, symbols, figures and the size their labels print at, a companion's code against its notebook. Exit 1 on errors. |
| `uv run scripts/walkthrough.py render QMD [--pages N,M] [--page-dpi 200]` | Step 6: render, thumbnails, the layout and font report. |
| `uv run scripts/walkthrough.py publish PDF --page PAGE --date YYYY-MM-DD [--companion] [--column C --after P] [--replace]` | Step 8: copy, column, link, page check, `cqs check`. |
| `uv run examples/<example>_figures.py [name ...]` | Step 4: the example's figures (your copy of the template, in the example's folder). |

## Reference files

| File | Read it |
|---|---|
| the teacher's `preferences.md` | before Step 0, and whenever a convention matters |
| `reference/walkthrough.md` | before writing a walkthrough (Step 5), and for the hand-over (Step 7) |
| `reference/companion.md` | before writing a board-to-code companion |
| `reference/figures.md` | before the first figure (Step 4): MechanicsKit, the LaTeX look in figures, recipes, pitfalls |
| `reference/typst.md` | when the render or the layout needs fixing (Step 6) |
| `reference/canvas.md` | before publishing (Step 8) |
| `reference/feedback.md` | when the teacher comments on anything, and for the improvement pass |
| `examples/vagglyft.qmd`, `examples/vagglyft_python.qmd` | an invented walkthrough and companion: copy their structure |
| `examples/vagglyft_figures.py` | the figure script template (and the invented example's figures) |
| `examples/vagglyft_notebook.py` | the invented example's Marimo notebook, the companion's source |
| `examples/schedule-page.qmd` | an invented schedule page before publishing |
| `feedback/*.template.md` | to recreate a missing `preferences.md` or `feedback-log.md` (ask the teacher first) |
