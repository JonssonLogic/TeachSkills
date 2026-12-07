# compendium-companion: design

Why [compendium-companion](README.md) works the way it does: the decisions, where the lessons
went, how it was verified, the invented material, and the checks to run after a change. This file
is for developers; the installers leave it out.

**Goal:** help a teacher write and develop their own course compendia, section by section. The
teacher decides what the text says and approves every section; the skill drafts, checks the
sources, keeps terminology, cross-references and figures consistent, and keeps the working files
up to date.

**Status (2026-11-23):** version 0.1.0. The lessons come from writing a compendium together with
a teacher during 2026, one section at a time: a design-rules compendium in Swedish for an
engineering course, with chapters of background, rules, design solutions, tolerances, and tooling
and cost, built on English design guides, a textbook, a manufacturer's handbook and standards. They
were collected here as notes from 2026-11-13, and the skill was built from them on 2026-11-21. None
of that material is in this repository; the examples are invented. The script and the invented
example are tested, the script was run read-only on the real compendium, and the five evals were
run once with the skill, with their findings built in (see Verification); the skill itself has not
yet written a section of a live compendium.

**Status (2026-12-07):** in use since November 2026, writing a live compendium. What that use
taught is in the developer's private feedback log, waiting for the next improvement pass.

## Decisions

| Topic | Decision |
|---|---|
| Unit of work | **One section at a time:** draft, check, render, report, stop. Continue only on the teacher's explicit go-ahead. Approving a detail or answering a side question is not one. |
| Format | **Quarto:** a main `.qmd` that includes one `.qmd` per chapter (the teacher's own structure), or a single `.qmd`. PDF through LaTeX or Typst, HTML for quick checks. Quarto book projects are left for later (Open questions). |
| Working files | Beside the compendium, read at the start of every session: a **rules file** (how this compendium is written), a **progress file** (where the work stands) and a **glossary**, plus a research overview (step 1) and, in the figure pass, a figure file and a photo list. A new session must be able to take over from them alone. |
| Their names | **Named in the main file's front matter, in a `compendium:` block** (the teacher, 2026-11-21). A new project gets names in the course language (Swedish: `SKRIVREGLER.md`, `ARBETSLÄGE.md`, `BEGREPP.md`, `KÄLLÖVERSIKT.md`, `FIGURER.md`, `FOTOLISTA.md`); an existing project keeps its own names, and the block points at them. Rejected: fixed names for every project, which would mean renaming the files of a compendium already under way. Quarto passes the block on as metadata and renders nothing from it (tested in HTML and through LaTeX). |
| The rules file | **The project's own rules only** (the teacher, 2026-11-21): the readers, the default case, language and form where they differ, which sources for what, how quantities are measured, section patterns, chapter guidance, figure style. The core stays in the skill so that it keeps improving; a copy in every project would freeze it and drift. Rejected: a full copy of the core and the preferences, tailored per project. |
| Three layers | The core (this skill), the teacher's `preferences.md`, the project's rules file; the later wins, except for the rules of engagement. The project layer is new compared with the other skills: a compendium's own conventions are too specific even for the teacher's preferences. |
| Setting up | **Decided 2026-11-21** (an idea from 2026-11-20): when a compendium starts, the skill asks about the project in one message (readers, language, units, default case, sources, terms, citation style, PDF engine) and writes the answers into the rules file and the progress file. A convention that turns out to be the teacher's own in every project is offered for their `preferences.md`. |
| Order of work | A research overview first (the rules, the values, where the sources disagree, figure candidates), then chapter skeletons, then prose section by section. **Text before figures:** the figures are made in one pass when the text is done. Then a final pass. |
| Approved text | Never changed without the teacher's go-ahead, since every change costs a new proofreading. Exception: changes the reader cannot see, such as adding a cross-reference id. Non-breaking spaces look the same but are shown as a list first. |
| Feedback | A general remark on how to write applies to the coming sections. It goes into the project's rules file, as a dated rule, not back into approved sections; every comment is also logged in the private feedback log. |
| Figures | **The author's own** (2026-11-14). No image is taken directly from a source, since source images may be protected by copyright. A source figure shows what to draw, never what to copy. |
| Figures in 0.1.0 | **The process and the text checks** (the teacher, 2026-11-21): placeholders with ids, the figure file, style first on a pilot, one figure at a time with the source figures beside it, the photo list; `check` covers ids, references, missing images and figure widths. How figures are drawn is the project's choice, recorded in its figure file. Rejected for now: a drawing style module with label checks, which belongs to the planned figure library (the README's roadmap) and would be generalised from one project's scripts. |
| Corrections | A list from course-quiz ("Att rätta i kompendiet": place, quote, problem, suggestion), a colleague or the teacher, pasted or pointed at. One numbered point per item after checking the text and the sources; a suggestion in the list is a proposal; nothing changes before the teacher answers. course-quiz's files are never edited. |
| Reports | In the chat, numbered through the whole message, one matter per point, no bullet lists under a point, the text pointed at by section number and title, and in a PDF by page and figure number (the teacher, 2026-11-21, from rules worked out 2026-11-13 and 2026-11-20). No review page: a section is reviewed as a whole. |
| Placeholders and skeleton notes | Placeholders: a callout with the title "Figurplats" inside a `#fig-` div with a caption. Without a title, Quarto 1.7 prints the English "Note" above a simple callout in the PDF whatever the language (tested), so the skill gives the title; `check` also recognises the teacher's untitled form. Skeleton notes: a callout with the class `.skeleton`, which renders like any callout (tested) and which the script can count and, in the final check, report. |
| Non-breaking space | Written as `\ ` (backslash space), as the teacher's compendium does: visible in the source and understood by Pandoc. whiteboard-walkthrough writes U+00A0 instead; `check` accepts both. |
| Cross-reference words | A language file with lower-case words (`figur`, `tabell`, `avsnitt`, `kapitel`): Quarto 1.7's Swedish file has "Figur" and "Avsnitt", which read wrong in the middle of a sentence (tested). |
| Sources as text | The skill reads sources converted to Markdown, one folder per source with its images. It does not ship a converter: the teacher's own tools, or the pdf skill, do that, and a converter with its own models is software for a repository of its own. |
| Script output | `check` gives one warning per file for plain spaces between numbers and units, with a count, and points at `nbsp --dry-run` for the list: on the real compendium they were 181 single lines that drowned everything else. EN 10027-2 material numbers (such as 1.0038) are not decimal points. |
| Setting up stops | While a setup question is open, the skill hands over the files, its proposals (marked "Förslag:" in the rules file) and the questions, and stops; the research overview comes after the answers (2026-11-23, after an eval run went on into step 1 while a source's citability was open). |
| Waiting work | While a draft, a proposal or a list waits for the teacher, the progress file says so on its line for what waits; the section's entry still waits for the approval (2026-11-23: three eval runs found the file describing a waiting draft as unwritten). |
| Sources, after the evals | A source whose citability the teacher has not stated is treated as not citable until they say; a source found by a search enters the project only after the teacher's OK; from a lecture, the teacher's framing, advice and what follows from geometry may go in, while values, definitions and claims about practice need a written source; an objection about what a source says is settled by quoting the source, whichever reading is wrong (2026-11-23). |
| Corrections, after the evals | A fourth verdict, "a decision the teacher made" (a term in the glossary), named with its date and left to the teacher; the report follows the list's order; the skill renders first if the teacher reads PDFs; the open list goes on the progress file's waiting line (2026-11-23). |

## Where the lessons live

The notes in this file until 2026-11-20 are now the skill's rules. Each group went to one place,
generalised and with invented examples:

| Notes | Now in |
|---|---|
| Workflow | `SKILL.md`: rules of engagement, sections A–F, "Reporting" |
| Sources and citations | `reference/sources.md` |
| Writing for the reader, Language, Terminology | `reference/writing.md` |
| Typesetting | `reference/quarto.md` ("Non-breaking spaces"), `SKILL.md` F, the script's `nbsp` and `lines` |
| Figures and cross-references | `reference/figures.md`, and the Quarto forms in `reference/quarto.md` |
| The teacher's conventions | `feedback/preferences.template.md` (settings and sections) |
| Setting up the rules per project | `SKILL.md` A, `reference/project-files.md` |
| Checkable rules | `scripts/compendium.py check`, `render` and `lines` |

Four rules came in with the build, generalised from the teacher's rules for their compendium with
the teacher's OK (2026-11-21): one matter per numbered point, with no bullet lists under it and the
PDF's page and figure numbers; section patterns per kind of chapter, whose points are what a
section covers, not one paragraph each; one way of measuring a recurring quantity, with source
values converted to it; and own explanations checked before they are written. Two operational
lessons: a long edit script sent through a shell here-document failed once on Windows, so long
scripts are written to a scratch file first (in `SKILL.md`, "Scripts"); and the PDF must be read to
judge a layout, which `render --pdf` serves.

## The personal layer

The settings in the teacher's `preferences.md` (`feedback/preferences.template.md`, in a
`compendium_companion:` block). A project's `compendium:` block can override each one.

| Setting | Meaning | Core default | Checked by |
|---|---|---|---|
| `decimal` | `comma` or `point` | from the compendium's `lang` | `check` |
| `one_line_paragraphs` | each paragraph on one line in the source | false | `check` |
| `prose_only` | no lists, bold or italics in the body text (callouts excepted) | false | `check` (warnings: the rules file may name exceptions) |
| `no_arrows` | no arrows in the prose | false | `check` |
| `range_break` | a range such as 3–5 mm may break after its dash | true | `lines` |
| `quote_marks` | the quotation marks the prose uses, e.g. `”…”` | not checked | `check` |
| `text_width` | the PDF's text width | not checked | `check` (figure widths) |
| `nbsp_words` | designations bound to the number after them | none | `check`, `nbsp`, `lines` |

Free-text sections hold the rest: language and form, sources and citations, subject conventions,
figures, tools, working-file names. **Feedback categories** for the log: `prose`, `language`,
`terms`, `sources`, `structure`, `figures`, `layout`, `process`; **layers**: `core`, `personal`,
`project`.

## The project layer

The `compendium:` block in the main file's front matter: `rules`, `progress`, `glossary`,
`overview`, `figures`, `photos` (files), `sources`, `originals`, `graphics`, `review` (folders; the
review folder defaults to `granskning` for Swedish, `review` otherwise), and any setting above.
`reference/project-files.md` describes each file's sections.

## Verification (2026-11-21)

- **Quarto 1.7.32, measured in scratch documents:** the `compendium:` block passes through HTML and
  LaTeX untouched; an unresolved cross-reference logs `Unable to resolve crossref @sec-x` and a
  missing citation `Citeproc: citation x not found` (what `render` parses); `\ ` becomes a
  non-breaking space in HTML and LaTeX; a language file with only the cross-reference prefixes
  gives "figur 1.1" and keeps the other Swedish words; a simple callout without a title prints
  "Note" in the PDF; a callout with an extra class `.skeleton` renders as a callout.
- **`check`** on the invented example: 0 errors, 0 warnings; `--uncited` lists exactly the worked
  example's three sentences with invented numbers. On a scratch document: a missing citation, a
  reference to a missing id and a missing glossary each reported.
- **`check`, read-only on the real compendium** (outside the repository, eight chapters, about 26
  000 words, 108 figures): 0 errors, so its citations, cross-references and ids all resolve. With
  the core defaults: 187 warnings, of which 181 were single plain spaces between numbers and units,
  real by the rule (the compendium had fixed only the places where the PDF broke); since then one
  warning per file. One decimal-point warning was a steel material number in a table, now exempt.
  With the teacher's conventions on (decimal comma, one line per paragraph, prose only, no arrows,
  ”…”): 11 warnings, seven of them the per-file space counts and four bold names that the teacher's
  rules file allows as an exception, which the message allows for. No false alarm for
  one line per paragraph, arrows or quotation marks.
- **`status`** on the example and the real compendium: the files in include order, sections,
  words, figures, placeholders, skeleton notes, the bibliography (37 entries, 30 cited in the real
  one), `--outline` with every id.
- **`render`** on a scratch copy of the example: HTML in 2 s with the output removed afterwards;
  PDF in 8 s into `granskning/`, with `--chapter Konstruktionsregler` saved on its own from the
  PDF's outline; the pages looked at: placeholders titled "Figurplats", the skeleton notes as
  callouts, "avsnitt 2.1.1" and "figur 1" in lower case, the equations numbered.
- **`lines`:** on a scratch document with many plain spaces, three splits found ("se figur / 8",
  a thousands split "2 / 775 kr"); after `nbsp`, the thousands split was gone and the hand-written
  "figur 8" stayed (it should be a cross-reference). A denser document gave five number–unit splits,
  and after `nbsp` (350 spaces) none. Read-only on the teacher's last review PDF of the real
  compendium: 0 splits, as expected after their own fixes.
- **`nbsp`:** idempotent; `--dry-run` lists each place with its context; inline math followed by a
  unit and thousands spaces handled.
- **Evals** (2026-11-23), each run once with the skill, by a subagent in a scratch copy, with the
  skill installed into scratch folders by `install.ps1`; evals 2 and 5 started from eval 1's
  result: eval 1 14 of 14 expectations, eval 2 8 of 8, eval 3 6 of 6, eval 4 7 of 8, eval 5 4 of 4
  (39 of 40; on average 13 minutes and 187 000 tokens a run). The failure: eval 4 went on from the
  setup into the research overview, which section A allowed; A now stops while questions are open.
  Each run also listed what in the skill cost it a detour, about 30 points in all; what was built
  in is in the change history. Some expectations did not discriminate (a figure reference that the
  draft did not put at risk, formatting with no decimals to get wrong) and were reworded. Not run
  without the skill: the teacher chose runs with the skill only.
- **After the evals:** `check` reports a citation written `(@key)` inside parentheses, now 19
  planted errors, each reported; `render --chapter` keeps the page a chapter shares with the next
  one (tested on eval 1's result, where the next chapter starts mid-page, and on the example,
  where it does not); `status --outline` gives words and paragraphs per section, captions left out,
  which matched an eval run's own count (171 against 169 words); `status` on a folder without a
  `.qmd` points to section A.
- **Verified in use (from 2026-11-25):** the skill writing a live compendium, section by section.
- **Not yet verified:** a second eval run after the changes, a Typst compendium, a compendium in
  English, and macOS.

## Invented material

The example is a compendium under way, **"Konstruktion för fräsning"** (design for milling), by an
invented author for an invented course, in Swedish: three-axis milling in aluminium, small series.
It is a different subject from the compendium the lessons came from, and its prose was written for
this repository.

| File | What it is |
|---|---|
| `examples/frasning/Frasning_main.qmd` | the main file with its `compendium:` block |
| `examples/frasning/Frasning_ch_Inledning.qmd` | a finished chapter: why the form sets the cost (one-off, variable and total cost per unit, a worked example with invented numbers: 4 800 kr, 85 kr, 40 and 400 parts give 205 kr and 97 kr), three-axis milling, a placeholder |
| `examples/frasning/Frasning_ch_Regler.qmd` | a chapter under way: its skeleton note, the approved rule "Inre hörnradier" (1,3 × the tool radius from the guide, 1,5 × uncited from the course material, a third of the pocket depth from the steel guide; a corner relief named once as "dog-bone"), the skeleton of "Fickdjup" (the next section) and "Tunna väggar" |
| `examples/frasning/Frasning_ch_Toleranser.qmd` | a chapter skeleton |
| `examples/frasning/SKRIVREGLER.md`, `ARBETSLÄGE.md`, `BEGREPP.md`, `KÄLLÖVERSIKT.md` | the working files, also the templates for a new project |
| `examples/frasning/sv-etiketter.yml`, `referenser.bib` | the cross-reference words; three invented sources and the real ISO 2768-1:1989 (cited by number and year) |
| `examples/frasning/källor/` | invented sources as converted text: a Swedish guide written for aluminium, an American guide written for steel that gives the pocket depth in tool radii (6 × R, which is 3 × D: the measuring trap, which the overview converts since an eval run found the unconverted value against the example's own rule), a textbook excerpt on tool deflection (∝ L³/D⁴), and a supplier's internal course handout that may not be cited |
| `examples/report-example.md` | the report after drafting "Inre hörnradier", the teacher's answer, and what followed |
| `evals/files/` | a lecture transcript excerpt with an unsupported claim ("tio gånger diametern") and an avoided word; course-quiz's correction list; two sources for a new compendium on welding (a throat measure against a leg length, and a robot handbook) |

When adding examples, extend this one or invent another; never adapt a real compendium's text,
sources, figures or file names. Write in your own words: before committing a change to the
invented material, compare it with the real compendium files you read (shared runs of six words or
more), and rewrite every shared sentence. Quarto syntax, front-matter keys and the working files'
section names may be shared.

## Checks

Run these from the repository root after any change to this skill. `<scratch>` is a folder outside
the repository.

```
uv run skills/compendium-companion/scripts/compendium.py status skills/compendium-companion/examples/frasning --outline --no-preferences
uv run skills/compendium-companion/scripts/compendium.py check skills/compendium-companion/examples/frasning --no-preferences --uncited
S=<scratch>/cc; rm -rf "$S"; mkdir -p "$S"; cp -r skills/compendium-companion/examples/frasning "$S/"
uv run skills/compendium-companion/scripts/compendium.py render "$S/frasning" --no-preferences
uv run skills/compendium-companion/scripts/compendium.py render "$S/frasning" --pdf --chapter Konstruktionsregler --no-preferences
uv run skills/compendium-companion/scripts/compendium.py nbsp "$S"/frasning/*.qmd --dry-run --no-preferences
```

- `status` must list the four files, the working files (no "missing"), 9 words to avoid, the
  bibliography with 4 entries, 2 placeholders and 6 skeleton notes, and in the outline "Inre
  hörnradier" with 200 words and 3 paragraphs. `check` must show 0 errors and
  0 warnings, and `--uncited` only the worked example's three sentences. Both renders must show 0
  unresolved cross-references and 0 missing citations; the HTML output must be gone afterwards, and
  `granskning/` must hold the PDF and the chapter, with a line check of 0 splits. `nbsp --dry-run`
  must find nothing to write.
- After a change to a rule in `check`: test it on a copy of the example that breaks the rule and
  on one that follows it, in the scratch copy. The planted errors used so far: a citation key not
  in the bibliography, a reference to a missing id, an id defined twice, a placeholder callout
  outside a figure div, a figure div without a caption, a table caption of two sentences, a word
  from the glossary's Undvik column, "enligt källorna", "längre fram", a decimal point in prose and
  in math, `2,5` in math without braces, a paragraph over two lines, an arrow, straight quotation
  marks, a missing image, a drawn figure with `width=`, a citation `(@key)` inside parentheses.
- After a change to `render --chapter`: test a compendium whose next chapter starts mid-page (add a
  paragraph or two to the example's "Fickdjup") and the example as it is; the chapter's PDF must
  end with its own last paragraph.
- After a change to `lines`: render a scratch document with many plain spaces between numbers and
  units (a positive control) and check that splits are found, then run `nbsp` and check that they
  are gone.
- The preferences template must parse as it is (all settings commented: the core defaults) and
  with every setting uncommented: `check --preferences <copy>` on the example.
- After a change to the installers: run the installer into scratch folders and check that
  `<skills>/compendium-companion/` has no `DESIGN.md` or `evals/`, that the private folder has
  `compendium-companion/preferences.md` and `feedback-log.md`, and that `compendium.py --help`
  runs from the installed copy.

## Layout

```
skills/compendium-companion/
├── README.md                    what the skill does, for people
├── SKILL.md                     the rules of engagement, the files, sections A–F, reporting
├── CHANGELOG.md
├── DESIGN.md                    this file (not installed)
├── reference/
│   ├── project-files.md         the compendium: block, each working file, setting up, adopting
│   ├── sources.md               citations, measuring, disagreement, uncitable sources, own explanations
│   ├── writing.md               the reader, section patterns, precision, numbers, language, terms
│   ├── figures.md               own figures, placeholders, the figure file, style, labels, photos, captions
│   ├── quarto.md                the files, cross-references, callouts, math, citations, spacing, rendering
│   └── feedback.md              the three layers; logging; the improvement passes
├── feedback/
│   ├── preferences.template.md
│   └── feedback-log.template.md
├── examples/
│   ├── frasning/                the invented compendium under way, with its working files and sources
│   └── report-example.md        a report, the teacher's answer, what follows
├── scripts/
│   └── compendium.py            status / check / render / lines / nbsp
└── evals/                       trial requests and their invented files (not installed)
```

## Open questions

- Quarto book projects (`_quarto.yml` with `book: chapters:`): the script reads a main file with
  includes or a single file. A book project needs the chapter list from `_quarto.yml` and a render
  that does not remove the book's output.
- Phrase lists for languages other than Swedish and English.
- The figure library (the README's roadmap): when it exists, its label checks (crossings, sizes, the
  logical checks in `reference/figures.md`) can run in the figure pass.
- Vector colours by kind (noted 2026-11-25): a teacher's hard colour code for vectors (the first
  one: forces red, vectors with a length unit green, unit vectors blue) should hold in the figure
  pass too. The design note is in whiteboard-walkthrough's `DESIGN.md`, "Open questions"; both
  skills should read one setting.
- Reading course-quiz's review sheets directly, instead of a pasted or named list.
- A review page, if a teacher wants to comment point by point outside the chat.
- A second run of the evals after the changes they led to, and a run without the skill for
  comparison.
- A length setting for `check` (for example `max_section_words`), proposed by an eval run; for now
  `status --outline` gives the lengths to compare.

## Change history

- 2026-10-11: planned, a README only.
- 2026-11-13: this file started, with the decisions and lessons so far from writing a compendium
  with a teacher, section by section: the workflow and its three working files, sources and
  citations, writing for the reader, language, terminology, figures and cross-references, the
  teacher's own conventions, and candidate checks for a script.
- 2026-11-14 to 2026-11-20: added as the work went on: the figures are the author's own; style
  first on a pilot; placeholders for photographs and the photo list; notes about later work written
  so that another session can carry them out; figures inserted as soon as they are approved;
  processes drawn as the default case does them; limits in words; 2D and 3D in one figure;
  standards cited by number and year; the teacher's lectures checked against references;
  non-breaking spaces and the line check of the PDF; short table captions; and the idea of setting
  up the rules per project.
- 2026-11-21 (0.1.0): built with the skill-creator from this file. The teacher decided the open
  questions: the working files named in a `compendium:` block in the main file, with names in the
  course language by default; the rules file holds the project's own rules only; the figure pass in
  0.1.0 is the process and the text checks; and four further rules from their compendium go into
  the core (one matter per numbered point; section patterns; one way of measuring; own
  explanations checked first). The lessons moved into `SKILL.md` and `reference/`, and this file
  keeps the decisions. Found while building: Quarto's untitled simple callout prints "Note" in the
  PDF; Quarto's Swedish cross-reference words are capitalised; per-place warnings for plain spaces
  drowned the rest on a real compendium; a steel material number looked like a decimal point.
- 2026-11-23 (still 0.1.0, before its release), after the five evals (39 of 40 expectations):
  - `SKILL.md`: setting up stops while questions are open, with proposed answers marked
    "Förslag:"; one list of setup questions (in `reference/project-files.md`); a supplied
    conversion checked for missing pages and images; the full script path in "Every session"; the
    draft replaces the section's skeleton note, and its length is compared with approved sections;
    a waiting draft, proposal or list goes on the progress file's waiting line; an unclear approval
    states its reading of the open points; a general remark tightens an existing rule in place and
    leaves the draft under review alone; an objection about what a source says is settled by the
    source; corrections get a fourth verdict, the list's order, a render first and a waiting line;
    page and figure numbers from the PDF; every hand-over follows the reporting rules.
  - `reference/`: untold citability means not citable; a source found by a search needs an OK;
    what of a lecture may go in; translating a value when there is no factor; overview tags; where
    to search for a term; the numbering of HTML and PDF; logging a question that carries an
    objection; re-reading the log before appending; the layer of a remark about length.
  - `compendium.py`: the `(@key)` check, `render --chapter` keeping a shared page, words and
    paragraphs per section in `status --outline`, a message for a folder without a `.qmd`.
  - The example: the overview converts the steel guide's radii, the rules file says how values are
    written, the feedback example gives each value its condition, a skeleton note's citation in
    brackets. `evals.json`: expectations reworded where they did not discriminate, and two added.
