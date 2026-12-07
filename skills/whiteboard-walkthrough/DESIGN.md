# whiteboard-walkthrough: design

Why [whiteboard-walkthrough](README.md) works the way it does: what it makes, the decisions, how
it was verified, the invented material, and the checks to run after a change. This file is for
developers; the installers leave it out.

**Goal:** a teacher solves worked examples on a whiteboard while recording. Afterwards the
students have the video and, at best, photos of a crowded board. The skill turns each recorded
example into a **walkthrough**: a PDF that follows the board step by step, with the mathematics
typeset, the figures redrawn, and the teacher's spoken explanations and motivations written out,
each section linked to the same moment in the video. When the example was also programmed (a
Marimo or Jupyter notebook, in its own video), a second PDF, the **board-to-code companion**,
shows how each line on the board becomes a line of code.

**Status (2026-11-12):** version 0.2.0. The method was worked out by hand, with Claude, on two
recorded worked examples and one board-to-code companion in a first-year mechanics course; the
teacher reviewed every draft, and the rules generalise their comments (the comments themselves
are in their private feedback log). The skill was then built from this file's specification in a
session of its own. The script, the shared module and the invented example are tested, and the
evals were run once with the skill and their findings built in (see Verification); the skill has
not yet made a walkthrough for a live course.

**Status (2026-12-07):** in use since November 2026, writing the walkthroughs and companions for
a live course. What that use taught is in the developer's private feedback log; some of it is
already in "Open questions" below.

## Scope

| Subject | What is on the board | Figures | Companion |
|---|---|---|---|
| Mechanics: statics, dynamics | free body diagrams, vectors to points, equilibrium, kinematics | redrawn with MechanicsKit | board to code (a Marimo or Jupyter notebook) |
| Vector mathematics | vectors, components, unit vectors, dot and cross products, angles | redrawn with MechanicsKit (`sk.arrow`, `sk.unit_vectors`, `sk.angle`, `plane_axes`, `grid`, `region`) | board to code, if programmed |
| Strength of materials | beams, supports, distributed loads, sections, stress distributions, hand formulas | redrawn with MechanicsKit (`support_pin`, `support_roller`, `line_load`, `face_stress`, `sk.dimension`, `stepped_shaft`) | board to code, if programmed |

Worked out by hand so far: mechanics (statics) with board-to-code. **FEM is out of scope**
(the teacher, 2026-11-11): FEM sessions in simulation software will be handled in some other
way, perhaps by a skill of their own.

## What it makes

- **The walkthrough**, one PDF per recorded worked example, named after the video's topic: a
  title block, an introduction with the links to the video and the coding video, the problem with
  its modelling assumptions, one section per board step in the board's order (each opening with
  its video link, then the teacher's explanation as prose, then the board's content), the free
  body diagrams one body at a time with the reasoning for each joint, the count of the unknowns,
  the equilibrium equations per body with their moment points, the solution with the teacher's
  checks, and boxes (`note`, `important`, `warning`, `tip`). Details: `reference/walkthrough.md`.
- **The board-to-code companion**, one PDF per coding video, linked next to the notebook: a rules
  table (board notation to code), the notebook's cells in the video's order, vectors as
  two-column tables with one row per vector, each equation followed by its line of code on one
  unbroken line, the real displayed output, the usual mistakes and the take-away. Details:
  `reference/companion.md`.

The workflow is in `SKILL.md`; the figures in `reference/figures.md`; Quarto, Typst and the
LaTeX look in `reference/typst.md`; publishing in `reference/canvas.md`.

## Decisions

| Topic | Decision |
|---|---|
| A skill of its own | **Its own skill**, not a part of lecture-videos. lecture-videos publishes recordings: titles, descriptions, uploads, Canvas rows. This makes a new document from the board, the transcript and figures, with its own review loop and its own tools. The two connect through file formats: the walkthrough reads the video URLs and chapter times from lecture-videos' course file, and both read the same transcripts. The companion is a mode of this skill, because it starts from the same board and transcript. compendium-companion is a different job (long-lived chapters), though walkthroughs can later become its worked examples. |
| Name | **`whiteboard-walkthrough`** (the teacher's choice, 2026-11-11; "board" alone is ambiguous). Triggers in the teacher's words: "renskriv tavlan", "genomgång av tavlan", "från tavlan till Python". |
| Subjects | **Mechanics, vector mathematics, strength of materials** (the teacher, 2026-11-11). FEM is left out. The method (board order, video links, spoken explanations as prose) is general; the figure recipes are for these subjects. |
| Output format | **PDF from Quarto.** Compared with the alternatives: a Canvas page cannot show lowercase blackboard-bold vectors without tricks (Canvas renders formulas with MathJax 2.7, which lacks them), cannot put code beside an equation, and adds a page per example to the module. A notebook must be downloaded and run to be read, and hand-only examples have none. Cleaned-up photos are quick but not readable enough. A PDF typesets properly, prints, opens in Canvas's viewer and the app, and sits in the same table row as the slides and the video. |
| The look: LaTeX | **The PDFs must look like LaTeX documents** (the teacher, 2026-11-11, who leaves the engine to us): Computer Modern for the title, headings, text and mathematics, Latin Modern Mono for code, and Computer Modern for the text in the figures. `look` writes the settings; `render` reads the fonts out of the PDF. |
| Engine: Typst | **Quarto's built-in Typst**, kept because the look is reachable with it (the teacher only asked for the look). The reasons: (1) the figures are SVG, and Quarto's LaTeX route needs `rsvg-convert` (often missing on Windows) or a conversion step to include SVG, while Typst embeds SVG as it is; (2) no TeX distribution is needed to render; (3) a render takes seconds, which suits the render-and-inspect loop; (4) small Typst rules in the header solve the layout problems met (keeping a heading with what follows, an equation with its line of code, full-size math in table cells). The cost: Pandoc converts the `.qmd`'s LaTeX math to Typst, and the conversion has gaps (`reference/typst.md`). The `.qmd` source is the same for both engines (LaTeX math), so a later switch means changing the format in the YAML and redoing the header rules in LaTeX. |
| Code font | **Latin Modern Mono ships with the skill** (the teacher, 2026-11-11): `fonts/lmmono10-regular.otf`, unmodified, with the GUST Font License and a README. The LPPL, which the licence builds on, counts distributing one file of the family as a derived work; that is allowed for an unmodified file whose README says what it is, that nothing changed, that no support is implied, and where the whole package is. `look` writes the first folder that has the file: `mono_font_dir` from the preferences, the skill's `fonts/`, then a TeX distribution's. The rejected alternative: falling back to DejaVu Sans Mono for teachers without TeX, which does not look like LaTeX. |
| Structure | **The board's order, one free body diagram at a time, with the spoken explanations.** The teacher asked for exactly this and confirmed the amount of text: a short paragraph per step, written as text, not as a transcript. |
| Video links | Every section opens with a link to its moment in the video (`…&t=<seconds>s`), the chapter times from lecture-videos' course file where they exist. Students read a step and watch the same step. A section that is not from the video is marked `{.no-video}`; a heading whose subsections all have links needs none. |
| Notation | A **preference**. The core default is ISO's bold italic (`\boldsymbol{F}`, which Pandoc turns into Typst's `bold(F)`); many teachers write blackboard bold on the board (`\mathbb{F}`, `\mathbb{r}`), and the walkthrough must look like their board and their own compendia. Typst renders lowercase blackboard bold upright; MechanicsKit labels render it slightly slanted. The figure template's `VEC` follows the same preference; `check` warns about the other notation in the text and the figure script. |
| Figures | **Redrawn with [MechanicsKit](https://github.com/cenmir/MechanicsKit)**, an external Python package with its own figure-redraw method. One script per example draws every figure from the problem's parameters, never from pixels; SVG out; each figure is compared side by side with the photo or slide. The script composes library calls; a missing part is proposed to the library, not written into the script beyond small scene functions. A problem shown on a slide uses the original slide. The script declares MechanicsKit (from GitHub) in its PEP 723 block, so `uv run` sets it up. |
| Figure previews | **Quarto's Typst** renders the previews, so they show the figure as the PDF will; Inkscape and `rsvg-convert` are fallbacks. PyMuPDF's SVG renderer was tried and rejected: it draws MechanicsKit's gradients (the wall, a shaded bar) as solid black. |
| Sources | The **transcript** is the authority for explanations and order; the **photos** for what was on the board; the **slides PDF** for the problem figure (prefer the original slide to a photo of the projection); the **notebook** for the code. Numbers are **recomputed** by running the notebook or the same equations; outputs shown are real. |
| Recomputing | The notebook is run unchanged with `marimo export ipynb --include-outputs` (Marimo) or `jupyter nbconvert --execute` (Jupyter), which keep what the notebook itself displays. The hand-made method copied the cells into a script, which showed sympy's text form instead of Marimo's display. |
| Corrections | A slip in the speech (a wrong law named, a misspoken number, an error in automatic transcription that changes the content) is corrected in the text and **named in the hand-over**. Transcription noise that changes nothing does not reach the prose and is not named. Nothing on the board is silently changed. |
| Additions | Short additions that help (a check of a result, why a component is zero, a unit remark) are welcome, but each is **listed in the hand-over** so the teacher can strike it. |
| Reconstructions | Board work that was erased before the photos (often the introductory examples) is reconstructed from the transcript and **flagged** for the teacher to compare with what they drew. |
| Files | One folder per example **outside the CQS content folder**, next to the course's lecture folders (e.g. `<course>/<worked examples>/<example>/`): the `.qmd`, the figure script, `figures/`, the PDF. Only a copy of the PDF goes into the CQS `files/` folder. |
| Document metadata | A `walkthrough:` block in the front matter (`kind`, `video`, `notebook`) tells the script what to check: a companion's header and code rules, the main video, the notebook to compare the code with. Quarto ignores it. |
| The look's front matter | `look` rewrites the front matter in one fixed form (parsed and written with PyYAML) rather than patching text: the document's own keys kept, the look's set, comments moved to the end. Its Typst header is found by its first line and replaced, so a skill update reaches old documents with one command. |
| Canvas | The PDF is linked from the course's schedule page in a column the teacher chooses (e.g. "Tavlan"); adding a column means adding it to every week table, so the columns still line up. A companion is linked next to its notebook. The skill validates with `cqs check` and never syncs. |
| Copying and linking code | **In `shared/`** (the teacher chose option C, 2026-11-11): one module, `shared/cqs_pages.py`, with the helpers both skills need (copy into `files/`, check a schedule page, add a column, put a link), standard library only, with its own checks in `shared/test_cqs_pages.py`. whiteboard-walkthrough uses it from the start; lecture-videos switches to it the next time it changes, the rule `shared/README.md` already sets for the review pages. Rejected: calling lecture-videos' script (the skill would need lecture-videos installed and break when its commands change) and a private copy (the same code twice, drifting apart). |
| Companion notebooks | **Marimo and Jupyter** (the teacher, 2026-11-11): the Python rules are the same; `reference/companion.md` has the differences (cell order, the one-definition rule, recomputing). MATLAB live scripts are left open. |
| Review | The PDF itself is the review: the skill hands it over with a list of what to look at (additions, corrections, reconstructions), and the teacher answers in the chat. No HTML review page in 0.1.0; a walkthrough is reviewed as a whole, not item by item. |
| Two layers | Core rules here; the teacher's notation, language, folders, columns and link texts in their `preferences.md`; every comment in their feedback log. |
| The example's figures | Generated, not committed: the checks run the figure script in a scratch copy. The `.qmd` examples carry `font-paths: ../fonts`, which Quarto resolves against the document's folder, so a copy of the skill folder renders them as they are. |

## The personal layer

The settings in the teacher's `preferences.md` (`feedback/preferences.template.md`, in a
`whiteboard_walkthrough:` block):

| Setting | Meaning | Core default | Read by |
|---|---|---|---|
| `vectors` | `bold-italic` (`\boldsymbol`) or `blackboard` (`\mathbb`) | `bold-italic` | `check`, you |
| `language` | the documents' language | the document's `lang` | `look`, `check` |
| `decimal` | `comma` or `point` | from the language | `check` |
| `mono_font_dir` | a folder with Latin Modern Mono (`lmmono10-regular.otf`) | the skill's `fonts/` | `look` |
| `photos_dir`, `examples_dir` | the photos, and the examples' folders, relative to the course folder | ask | you |
| `subtitle` | the walkthrough's subtitle pattern | `Genomgång av tavlan · räkneövning {date}` (sv) | `check`, you |
| `link_column` | the schedule page's column for walkthroughs, and the column it follows: `{name: Tavlan, after: Bilder}` | ask | `publish` |
| `companion_column` | the column for the companion, next to the notebook | ask | `publish --companion` |
| `link_text`, `companion_link_text` | how a link reads; `{exercise}` the example's folder name, `{title}` the PDF's name | `{exercise}.pdf`, `{title}.pdf` | `publish` |
| `companion` | make the companion when there is a coding video: `ask`, `always`, `never` | `ask` | you |

Free-text sections hold the rest: the teacher's terms, their way of naming points, their usual
modelling remarks. **Feedback categories** for the log: `structure`, `prose`, `notation`,
`figures`, `layout`, `code` (the companion), `linking`, `process`.

## Verification (2026-11-11)

- **`shared/cqs_pages.py`**: `shared/test_cqs_pages.py`, 29 checks on invented pages in both
  table styles (the week in the header row, as on real schedule pages; week rows and the column
  names in the first row, as on lecture-videos' video pages): link-safe names (also from NFD
  names); a copy, an identical copy reported, a different file refused, `replace`; a column
  added to every week table but not to a table in a code block, with the separator, the widths
  (`[16,30,16,22,16]` → `[14,26,14,14,19,13]` with a width of 14) and the header comment, and not
  added twice; a link in the right cell with the page's bullet, not added twice, joined with
  `<br>`, a bullet added to a single unbulleted item; a weekday that does not match, a missing
  day, a pipe in a link text; the page check (a wrong weekday, a missing link target); CRLF, a
  byte-order mark and the final newline kept. Also a read-only dry run on a real schedule page
  outside the repository: nine week tables, no issues, the column already in all nine (nothing
  added), the page's bullet found.
- **`walkthrough.py check`**: 0 errors and 0 warnings on both invented documents; then one planted
  error per rule in copies of them, each reported and nothing else: `{,}` in math, ≈ in prose, a
  missing figure, a link whose label and time disagree, a time after the video's end (the length
  from the transcript's front matter, found through the course file), a time going back,
  blackboard bold under a bold-italic preference, a section without a link, an unnumbered
  heading, a number and unit without a non-breaking space, a decimal point with a unit, a
  subtitle off the pattern; in the companion, code not in the notebook, a broken equation, two
  lines of code in one row, a one-line paragraph before a table. A two-line paragraph before a
  table is not reported. Under a blackboard preference, the figure script's `VEC =
  r'\boldsymbol'` is reported. Run
  read-only on three walkthroughs from the hand-made method (outside the repository), it found
  what they lacked (the look's marker, an unnumbered heading, a rules section without a link, a
  unit without a non-breaking space) and no false alarm about notation or video times.
- **The settings**: the template parses as it is (all lines commented: the core defaults) and
  with every line uncommented; `vectors: bold`, `companion: maybe` and an unknown placeholder in a
  link text are refused with the setting named.
- **`look` and `nbsp`**: both idempotent; `look` on an example changes only `font-paths`. The
  examples' non-breaking spaces come from `nbsp`.
- **`render`**: the walkthrough 7 pages, the companion 5, each 0 errors and 0 warnings; the fonts
  only New Computer Modern, Latin Modern Mono (from the skill's `fonts/`) and Font Awesome; the
  one note a gap at a section boundary. The first companion render had a heading, its video link
  and a one-line paragraph at a page bottom with the table on the next page; neither check saw
  it, so `check` now reports one-line paragraphs before tables and `render` a heading followed by
  at most two lines. Read-only on the hand-made PDFs, the margin rule first reported justified
  lines whose final hyphen hangs 2.5 pt into the margin; it now measures code spans only.
- **Figures**: the invented figure script, eight figures in four rounds of render, look and fix
  (a dimension's text offset is measured from the dimension line; a pulley too small for its
  labels; `$60^\circ$` renders with a gap in mathtext, `$60\degree$` does not). It runs without
  warnings. The text check refused `45°` and `golvet är hårt` in plain text and passed
  `$45\degree$` and `$\mathrm{golvet\ är}$`.
- **Printed label sizes** (0.2.0): how Quarto 1.7 and Typst place an SVG, measured with frames of
  known size: natural size, shrunk to the text width (470.6 pt) if wider; `width=X%` of the
  container, enlarging too; a unitless SVG width in px; in a layout, columns of `(text width −
  1em) × fraction` less 10 pt (each cell is a `rect` with Typst's 5 pt inset), the same rules
  inside it. `check`'s printed label sizes for the example's eight figures match the PDF to 0.05
  pt (12.4–13.3 pt, the overview drawn at 15 pt and shrunk to 0.89); planted, `width=74%` (15.3
  pt), a `[30,70]` column (9.0 pt, shrunk to 69 %) and a figure drawn at 11 pt were each reported
  with their cause, a figure without the mark was skipped, and `render` saw none of them.
- **Previews**: Typst (through `quarto typst compile`) renders the SVGs as the PDF shows them,
  gradients included.
- **`publish`** in a throwaway CQS course (`cqs init`, CanvasQuartoSync 0.16.0) with the invented
  schedule page: the walkthrough copied as `jämvikt_-_vägglyft_med_block.pdf`, the Tavlan column
  added after Bilder in all three week tables, the link in the Tisdag 15/9 row; the companion
  linked next to the notebook with `<br>`; the page check and `cqs check` 0 errors and 0
  warnings. A second run: the copy identical, the links already there, the page unchanged. A
  changed PDF refused; `--replace` replaced it.
- **`photos` and `slide`**: a contact sheet with an unreadable file reported; a slide found by a
  phrase written with other spacing and case, a part of it clipped, a page as SVG; words found
  only separately are reported as such; a missing PDF stops with its name.
- **Evals** (2026-11-11/12), each run once with the skill, by a subagent in scratch folders with
  the skill installed by `install.ps1`; evals 2 and 4 on eval 1's result, eval 3 on eval 2's: eval
  1 14 of 14 expectations, eval 2 10 of 10, eval 3 7 of 7, eval 4 5 of 6 (it wrote an unclear
  "from now on" comment into the preferences before asking what it meant). Each run also listed
  what in the skill cost it a detour; what was built in from those lists is in the change history.
  Not run without the skill: the expectations name the skill's own checks.
- **Verified in use (2026-11 to 2026-12)**: walkthroughs and companions made by the skill for a
  live course, from real board photos.
- **Not yet verified**: a Jupyter notebook in `check` and in Step 3, and macOS.

## Invented material

Every example and eval file is invented: a course "Statik" with the worked example **"Vägglyft
med block"**, recorded on Tuesday 2026-09-15 (week 38). A beam AB, 2,0 m and 20 kg, hinged to a
wall at A; a load of 150 kg hanging from B; a rope from B at 45° to the beam, over a pulley C on
a bracket on the wall, and down at 60° below the horizontal to a winch D on the wall. Three
bodies (the load, the beam, the pulley), so it exercises hinge reactions, a rope force the same
everywhere, a force cut a second time (`-S`), a pulley cut free, a direction check (the reaction
opposite the bisector) and two plausibility checks (the hinge carries half the beam; the beam is
in compression). Results with g = 9,81 m/s²: S = 1471,5 N, T = 2219,7 N, R_Ax = 1569,6 N,
R_Ay = 98,1 N, R_Cx = −459,7 N, R_Cy = 3492,0 N.

| File | What it is |
|---|---|
| `examples/vagglyft.qmd`, `vagglyft_python.qmd` | the finished walkthrough and companion |
| `examples/vagglyft_figures.py` | the figure script, also the template |
| `examples/vagglyft_notebook.py` | the Marimo notebook the companion is built from |
| `examples/schedule-page.qmd` | a schedule page before publishing (weeks 37–39) |
| `evals/files/lecture-videos.json` | lecture-videos' course file: the board video `EXAMPLE0011` and the coding video `EXAMPLE0012`, with chapters |
| `evals/files/transcriptions/` | excerpts of both transcripts (38:42 and 23:50), with one planted slip (05:52: "trettio grader" for the 60° on the board) and one harmless transcription error ("bloggen") |
| `evals/files/tavlan.md` | a description of five board photos in place of the photos, with the introductory repetition erased before they were taken |

When adding examples, extend this example or invent another; never adapt a real course's
example, photos, dates or file names. Write the prose and the transcripts in your own words:
before committing a change to them, compare them with the real documents and transcripts you
had read (shared runs of six words or more), and rewrite every shared sentence, explanation or
tip. The look's front matter and header, the callout titles and code idioms may be shared.

## Checks

Run these from the repository root after any change to this skill. `<scratch>` is a folder
outside the repository; the checks copy the skill there with the shared module, as the
installers do, because the figures are generated:

```
uv run shared/test_cqs_pages.py
S=<scratch>/ww; rm -rf "$S"; cp -r skills/whiteboard-walkthrough "$S"; mkdir -p "$S/shared"; cp shared/cqs_pages.py "$S/shared/"
(cd "$S/examples" && uv run vagglyft_figures.py)
uv run "$S/scripts/walkthrough.py" check "$S/examples/vagglyft.qmd" --no-preferences --course-file skills/whiteboard-walkthrough/evals/files/lecture-videos.json
uv run "$S/scripts/walkthrough.py" check "$S/examples/vagglyft_python.qmd" --no-preferences --course-file skills/whiteboard-walkthrough/evals/files/lecture-videos.json
uv run "$S/scripts/walkthrough.py" render "$S/examples/vagglyft.qmd"
uv run "$S/scripts/walkthrough.py" render "$S/examples/vagglyft_python.qmd"
uv run skills/lecture-videos/scripts/videos.py check --course-file skills/whiteboard-walkthrough/evals/files/lecture-videos.json --no-files --no-preferences
```

- `test_cqs_pages.py` must pass every check. The figure script must write eight figures and print
  nothing but its "wrote" lines. Both `check`s and both `render`s must show 0 errors and 0
  warnings, with no heading in the last lines of a page (a note about a gap at a section boundary
  is fine), and only the LaTeX look's fonts; look at the thumbnail sheets. lecture-videos'
  checker must accept the invented course file (0 errors, 0 warnings).
- The figure template's text check: in `<scratch>/ww/examples`,
  `uv run --no-project --with "mechanicskit @ git+https://github.com/cenmir/mechanicskit.git" --with ipython python -c "import vagglyft_figures as f; fig, ax = f._canvas((0, 2), (0, 1)); f.sk.label(ax, (1, 0.5), '45°'); f._save(fig, 'planted.svg')"`
  must stop with "cmr10 draws these wrongly".
- After a change to a rule in `walkthrough.py check` or `render`: test it on a copy of an example
  that breaks the rule and on one that follows it, in the scratch copy.
- After a change to `publish` or `shared/cqs_pages.py`: a throwaway CQS course (`cqs init
  <scratch>/course`), `examples/schedule-page.qmd` copied into a module folder there and listed in
  `_modules.yml` (`- Statik`), `examples/vagglyft_notebook.py` in its `files/`; publish the
  rendered walkthrough (`--date 2026-09-15 --column Tavlan --after Bilder`) and companion
  (`--companion --column Kod`), then again (nothing changes), then a changed PDF (refused) and
  `--replace`. `cqs check` must show 0 errors.
- After a change to the installers or `shared.txt`: run the installer into scratch folders and
  check that `<skills>/whiteboard-walkthrough/shared/cqs_pages.py` is there and that
  `walkthrough.py --help` runs from the installed copy.

## Layout

```
skills/whiteboard-walkthrough/
├── README.md                    what the skill does, for people
├── SKILL.md                     the workflow, the rules, the stop, the hand-over
├── CHANGELOG.md
├── DESIGN.md                    this file (not installed)
├── shared.txt                   cqs_pages.py
├── reference/
│   ├── walkthrough.md           the file, the parts, video links, prose, numbers, the hand-over
│   ├── companion.md             the board-to-code companion; Marimo and Jupyter
│   ├── figures.md               MechanicsKit setup, the LaTeX look in figures, recipes, pitfalls
│   ├── typst.md                 the front matter, the header, the code font, pitfalls, the report
│   ├── canvas.md                publishing: copying, the column, the link, checking
│   └── feedback.md              the two layers; logging; the improvement passes
├── feedback/
│   ├── preferences.template.md
│   └── feedback-log.template.md
├── examples/
│   ├── vagglyft.qmd             the invented walkthrough
│   ├── vagglyft_python.qmd      the invented companion
│   ├── vagglyft_figures.py      the invented figure script, and the template
│   ├── vagglyft_notebook.py     the invented Marimo notebook
│   └── schedule-page.qmd        an invented schedule page
├── scripts/
│   └── walkthrough.py           photos / slide / preview / look / nbsp / check / render / publish
├── fonts/                       lmmono10-regular.otf, its licence, a README
└── evals/                       trial requests and their invented files (not installed)

shared/
├── cqs_pages.py                 copy into files/, check a schedule page, add a column, put a link
└── test_cqs_pages.py            its checks (not installed)
```

## Open questions

- Other notebooks and languages for the companion: MATLAB live scripts.
- A review page, if teachers want to comment section by section instead of in the chat.
- lecture-videos' switch to `shared/cqs_pages.py` (`pdf` and `check-page`), at its next change.
- From the evals, not built: evals whose notebook and transcript differ from the example's (other
  numbers, a renamed variable, a slip in the coding video), so that a run cannot copy the
  example; planned before the next version. A `check` warning when `font-paths` is not the folder
  `look` would choose now: not planned, since `render` already warns when the code font is
  missing.
- **Vector colours by kind** (noted 2026-11-25, to implement). A teacher can make a colour code
  for vectors a hard rule for a course, to hold in every figure even where the board or the
  source picture used other colours. The first such rule: forces red (applied forces, reactions,
  weights and resultant forces alike), vectors with a length unit green (lever arms, position
  vectors, vectors between points), unit vectors blue, each label in its arrow's colour. It is a
  teacher's convention, so it belongs in the personal layer, for example
  `vector_colors: {force: red, length: green, unit: blue}` (unset: today's recipes). What
  implementing it touches:
  - `reference/figures.md` conflicts with the rule in three recipes: a direction check draws the
    resultant in blue; directions from the unit circle draw the unit vectors black
    (`sk.unit_vectors` hardcodes black and has no colour argument); a moment point is a green
    `sk.rotation` arc. Under the rule the resultant is red, a unit vector is drawn with
    `sk.force(..., color=sk.BLUE, lw=1.4)` and a label of the same colour, and other arrow-like
    marks (the rotation arc) are black, so that the three colours keep one meaning each. A vector
    sum's result is told apart by a thicker line, not by its own colour.
  - The template `examples/vagglyft_figures.py`: named colours next to `RED` (for instance
    `LENGTH = sk.GREEN`, `UNIT = sk.BLUE`) and a `unit_vector()` helper, both following the
    setting; its `$M_C$` label in `sk.GREEN` would change.
  - MechanicsKit's own colours mean something else (its `BLUE` is for resultants and
    displacements, `GREEN` for internal forces and rotations), so the setting overrides the
    library's meaning, not only the recipes.
  - A possible check in the template's `_save`: an arrow whose label names a unit vector
    (`e`), a length vector (`r`) or a force (`F`, `R`, `W`, `T`, `S`) but whose colour is not
    that kind's.
  - Marks that are not vectors (a dashed outline of what is cut free, a circled body number,
    curves in a diagram) are outside the rule.
  - compendium-companion's figure pass draws vectors too and should read the same setting.
- **Canvas pages beside the PDF** (noted 2026-11-25, to implement). A teacher can want each
  walkthrough and companion on Canvas as a page, which reads more easily there than a PDF in
  Canvas's viewer, while the PDF stays for sharing outside Canvas. This revises the "Output
  format" decision: the PDF stays the source and what the teacher approves, and the page is
  generated from the same `.qmd` after the go-ahead. The reasons given against pages have
  answers: lowercase blackboard bold renders with a Unicode trick (below), a board line and its
  code stand under each other instead of side by side and still read well, and the pages sit
  outside the modules, linked from the schedule page, so no module grows.
  - **A setting, asked once** (the teacher, 2026-11-25): `publish_as: pdf` or `page` in the
    settings block, with a line in the template. Without it, ask at the first walkthrough, in
    Step 0 next to the notation question, since the answer changes what Step 5 may write and
    what Step 6 checks, and write the answer into the preferences with the teacher's OK. Left
    unanswered: link the PDF, as today, and do not ask again.
  - **`publish` in page mode**, after the go-ahead: copy the PDF into `files/` (as now), write
    the page into the Canvas root under the PDF's link-safe name, copy its figures into
    `graphics/<document>/`, and link the page (`../<page>.qmd`) in the schedule cell where the
    PDF link would go (`put_link`; `check_schedule_page` already accepts it). With order files
    the page is listed at the end of `_modules.yml`, so it syncs outside any module; a course
    still on `NN_` prefixes needs a prefix on the page instead, or the sync skips it without a
    word. The page says it is generated and is written again after every change to the source.
    Step 8 and `reference/canvas.md` then describe both modes.
  - **The conversion**, each rule found on a page that came out wrong:
    - a raw Typst `#video(...)` block becomes an italic link (`*Video: [01:05](url)*`); any
      other raw Typst stops the conversion, since Canvas cannot show it;
    - every YouTube link gets `{.inline_disabled}`, or Canvas replaces it with a video box and a
      play button;
    - `layout=` divs are unwrapped, since Canvas has no CSS that puts the cells side by side. An
      image in a cell gets the cell's width: an SVG as a percentage, a screenshot in pixels
      (about 1.5 times its share of a page some 860 px wide, never wider than the PNG itself).
      Every image gets `max-width: 100%; height: auto`;
    - a callout with `title="..."` becomes a plain callout whose first line is a `##` heading:
      CQS styles only callouts without extra attributes;
    - mathematics for Canvas's MathJax 2.7: a lowercase `\mathbb{r}` becomes
      `{\smash{\rlap{𝕣}}\vphantom{b}\mkern8mu}` (the Unicode double-struck letter at a letter's
      width); display math gets `\displaystyle`; `°` and `·` inside `\text{}` move out into the
      math (`{}^{\circ}`, `\cdot`), since the formula images draw them in a fallback font; other
      non-ASCII in a formula gets a warning;
    - the front matter: title, language, cross-reference prefixes, `number-sections: true` with
      `shift-heading-level-by: 1` (the sections sit under the page's title and keep the PDF's
      numbers), `canvas: {type: page, published: true}`. The first line is the subtitle and a
      link to the PDF, its text in the course language ("Ladda ner som PDF");
    - tables get the teacher's table look from the preferences (CQS's `.cqs-table` wrapper with
      header colours, and `.striped .bordered .sm`).
  - **Image names.** CQS uploads every image of a course into one Canvas folder, by file name,
    and overwrites, so two different `fbd.svg` would replace each other without a word. The
    prefix (`<document>_<name>`) keeps the skill's own figures apart. A check over the whole
    course belongs in `cqs check`, not here.
  - **Step 6 looks at the page too.** Most faults showed only there (unstyled callouts,
    oversized screenshots, a degree sign in a formula image). A faithful preview needs CQS's own
    render: the prototype calls CQS's internal page renderer and screenshots the result with a
    headless browser, which breaks when CQS changes. Better as a preview command in CQS, to
    propose there, than as a script that reaches into it.
  - **The hand-over** says to sync the page together with, or before, the schedule page: a
    one-file sync of the schedule page alone makes CQS create an empty, unpublished placeholder
    for every linked page that is not yet on Canvas.
  - **Code to bring.** A prototype script, written for one course while this was worked out, is
    kept outside the repository. Its conversion moves in two parts: the CQS-generic part
    (figures with unique names, a page outside the modules, the MathJax fixes, the YouTube
    class, the table wrapper) into `shared/cqs_pages.py`, with checks in
    `shared/test_cqs_pages.py`; what knows the walkthrough's own markup (`#video`, layout cells,
    callout titles, the front matter) into `walkthrough.py`. Checks: both invented examples
    converted in a throwaway `cqs init` course, and `cqs check` clean on the result. The
    prototype's two other parts stay out: a course-wide check of upload names (it copies how CQS
    uploads, which only CQS knows) and turning a hand-written page into a PDF (not a
    walkthrough's job).
- **Systems of equations in Typst** (noted 2026-12-04, to implement). Pandoc (3.6.3, in Quarto
  1.7.32) writes `\begin{cases}` for Typst as a bare `{` in front of the rows, joined by line
  breaks, instead of Typst's `cases(...)`. Typst draws a small brace that does not stretch over the
  rows, and when two systems share a display (a system, `\Rightarrow`, its solution) their rows
  interleave. On a Canvas page the same LaTeX is right (MathJax), so the fault shows only in the
  PDF. `aligned` is right in both: an `&` before each `=`, and `&\quad\Rightarrow\quad` between a
  system and its solution, so that both columns line up. What implementing it touches:
  - `reference/typst.md`: a row in "Techniques and pitfalls" with this rewrite.
  - `reference/walkthrough.md`, next to the rule on display equations that belong together: a
    system of equations is written with `aligned`.
  - `walkthrough.py check`: a warning for `\begin{cases}` in `check_math`, naming the rewrite.
  - Other environments may convert as badly (`array`, `gathered`, `alignat`): try each once in a
    test document, and give the ones that fail the same warning.
  - The checks: a planted `\begin{cases}` in a scratch copy of an example gives the warning.
- **Units after a number in math** (noted 2026-12-04, to implement). `nbsp` and the matching
  `check` warning look only at prose: `prose_parts` removes inline math and code before the unit
  pattern runs, and the pattern needs a digit right before the space. A number in math with its
  unit in the prose, as in `$\text{9,81}$ m/s²` (the form the decimal-comma rule asks for) or
  `$2 \cdot 10^3$ N`, keeps an ordinary space, in prose and in table cells alike, so the PDF can
  break the line between them. The same holds the other way round, a number in prose and its unit
  in math (`9,81 $\text{m/s}^2$`). `check` stays silent on all of them, so the fault shows only as
  a broken line in the PDF. What implementing it touches:
  - `nbsp_line`: also make the space non-breaking after an inline-math span that ends in a
    number (a digit, a `\text{...}` holding a number, a power such as `10^3`) when a unit follows,
    and between a number and an inline-math span that holds only a unit.
  - `check_line`: the "run nbsp" warning tests the same patterns on the line with its math in
    place, not on the prose alone.
  - `reference/typst.md`, the row "Units breaking from numbers": `nbsp` covers numbers in math
    too.
  - The checks: a scratch copy of an example with one line of each kind, in prose and in a table
    cell: `check` warns, `nbsp` fixes them, and `check` is then silent.

## Change history

- 2026-11-11: specification written after the method was worked out by hand on two recorded
  worked examples (a structure of hinged bodies; a pulley system) and one board-to-code
  companion. The teacher chose the PDF (over a Canvas page, a notebook and cleaned-up photos),
  asked for the board's order with the spoken explanations, blackboard-bold vectors like their
  board and compendia, a column of its own on the schedule page, and, for the companion, one
  row per vector and the equations unbroken at full width.
- 2026-11-11: renamed from `board-walkthrough` to `whiteboard-walkthrough` (the teacher).
- 2026-11-11, the teacher's decisions: the copying and linking helpers go into `shared/`
  (option C); FEM is left out of scope (with it the board-to-simulation companion and frames
  from recordings that an earlier draft had); the PDFs must look like LaTeX, the engine is free,
  so Typst stays with LaTeX's fonts (Computer Modern, Latin Modern Mono, `cmr10` in figures),
  worked out and applied to the real walkthroughs the same day. A test of `cmr10` in figure text
  showed which characters it draws wrongly, hence the template's text check.
- 2026-11-11 (0.1.0), built in its own session from the specification's "Building it": the
  shared module first (`shared/cqs_pages.py`, with its tests), then `SKILL.md` with the
  skill-creator, the reference files split from this specification, `walkthrough.py` from the
  prototypes, and the invented example as the first test. The teacher answered the open
  questions: Latin Modern Mono ships with the skill; the companion covers Marimo and Jupyter.
  Found while building: PyMuPDF's SVG renderer draws gradients black (previews use Typst);
  `$45^\circ$` gets a gap in mathtext (`\degree`); a relative `font-paths` works; the
  `TYPST_FONT_PATHS` variable drops Quarto's own fonts (the callout icons); running the notebook
  through `marimo export ipynb --include-outputs` gives the real displayed output. The
  specification's sections on the workflow, writing, the companion, figures, Typst and the
  scripts now live in `SKILL.md` and `reference/`, and this file keeps the decisions.
- 2026-11-12 (still 0.1.0, before its release), after the evals:
  - A comparison of the invented example and transcripts with the real walkthroughs and
    transcripts found shared sentences and tips; all prose was rewritten in its own words, and
    "Invented material" now asks for that comparison. The example's column names (PPT,
    Pythonfiler) became the invented page's (Bilder, Kod).
  - `walkthrough.py`: `outputs` (Marimo stores outputs as HTML); `check` warns about a minus
    sign before `\text{…}`, which Typst sets apart from the number (tested in a render: after
    =, ≈, a bracket, a comma, ⇒, at the start), and about a hyphen inside `\text`; code that is
    not in the notebook is an ERROR; `nbsp` binds the space after "=" too; `render` notes a
    nearly empty last page and takes `--page-dpi`; pictures go to a subfolder per source file.
  - The figure template: the pulley larger in its free body diagrams (`RF`), the repetition's
    pulley with the axle's force; the example's figures at natural size (a `width=` that
    enlarged one figure made its labels larger than the next one's).
  - `SKILL.md`: the notebook runs as a copy (running writes a cache next to it), the schedule
    page and the folders are found in Step 0, a "Bra!" is not a go-ahead to publish, an
    unanswered question is not asked again, `nbsp` runs last. The references: no photos, the
    recipes as defaults under the board, printed label size, a negative number in math, the
    companion's notebook path, subtitle, widths and hand-over, logging praise and requests, a
    comment with two meanings, changing a link text after publishing.
- 2026-11-12 (0.2.0), the teacher chose the first of the evals' open suggestions: a check of the
  size the figures' labels print at. It is a `check` rule, not a `render` measurement: the
  figures reach the PDF as outlines, so the size is computed before rendering, from the label
  size the template's `_save` records in each SVG and the scale Quarto and Typst give the
  figure (measured, see Verification). Tolerance 10 %: the eval's visible differences were 17–22
  %, and a figure drawn at `FS` − 1 stays within it. A stale `font-paths` check was declined
  (`render` covers it); evals with other material come before the next version. The skill is
  evaluated next after the teacher's next worked example.
