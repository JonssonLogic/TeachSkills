# compendium-companion

Helps a teacher write and develop their own course compendium in Quarto, **one section at a
time, with the teacher approving every section**. The skill reads the sources in full, drafts,
checks that each claim says what its source says, keeps the terms, cross-references and figures
consistent, and keeps the project's working files current, so that any session can take over
where the last one stopped. One of the [TeachSkills](../../README.md) skills, written with AI
([how](../../README.md#made-with-ai)).

**Status:** 0.1.0 ([CHANGELOG.md](CHANGELOG.md)). The method was worked out while writing a
compendium with a teacher during 2026; the script and the invented example are tested, and five
evals passed 39 of their 40 expectations. In use since November 2026, writing a live compendium.

## What it does

```
sources (guides, handbooks, textbooks, standards, the teacher's lectures)
            │  converted to text, never changed
            ▼
   compendium-companion
     A. set up: the main file, the rules file, the progress file, the glossary
        step 1: the research overview (what each source says, where they disagree)
        step 2: the chapter skeletons
     B. one section: read, write, check, render, report ◄── the teacher approves,
     C. the teacher's answer: approval, a change, a question, a remark  asks or remarks
     D. corrections from a list (course-quiz's "Att rätta i kompendiet")
     E. the figure pass: the author's own figures, the photo list
     F. the final pass: non-breaking spaces, line breaks, a final check
            │
            ▼
   the compendium (.qmd, rendered to PDF) ──► course-quiz reads its chapters
```

- **One section at a time.** The skill drafts, checks, renders, reports and stops; it goes on only
  when the teacher says so. Approved text is changed only with the teacher's go-ahead.
- **Every claim traceable.** Citations on the sentence that carries the claim; values from
  different sources compared the same way; the skill's own explanations, content from sources
  that may not be cited, and values from sources written for another setting are named in the
  chat, never hidden in the text.
- **Working files** beside the compendium: a rules file with the project's own rules, a progress
  file that says where the work stands, a glossary with the words to avoid, a research overview,
  and for the figure pass a figure file and a photo list. The main file's `compendium:` block
  names them.
- **The author's own figures**: a source figure shows what to draw, never what to copy;
  placeholders while the text is written, a pilot figure for the style, then one figure at a time.
- **Numbered reports** in the chat, one matter per point, so that the teacher can answer by number.
- **Checks** in a script: citations and cross-references that resolve, unique ids, figures that
  are referred to and go in at their natural size, phrases that assume the reading order or point
  at the sources, the glossary's words to avoid, number and unit kept together, decimals, table
  captions, the teacher's conventions; after rendering, a number and its unit split over two lines
  in the PDF.

## Using it

1. Install TeachSkills (see the [main README](../../README.md#installing)). The installer creates
   your private `preferences.md` and feedback log.
2. Open Claude Code in the compendium's folder and say, for example, "Jag vill börja skriva ett
   kompendium om svetsade konstruktioner, källorna ligger i källor/" or, in a compendium that is
   under way, "Skriv nästa avsnitt".
3. Read the draft (in the `.qmd`, or the PDF in the review folder) and answer the report by its
   numbers. Say "godkänt" when a section is done, and "skriv nästa" to go on.

Needs [Quarto](https://quarto.org/) 1.4 or newer, with a TeX installation for PDFs through LaTeX
(`quarto install tinytex`) or Quarto's bundled Typst, and [uv](https://docs.astral.sh/uv/), which
installs the script's packages. A compendium is a main `.qmd` that includes its chapters, or a
single `.qmd`; Quarto book projects are not read by the script yet. Transcripts of the teacher's
lectures come from [pytranscribe](../../README.md#the-tools-around-the-skills).

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | the instructions Claude follows |
| `reference/` | the project's files, sources and citations, writing, figures, Quarto, feedback |
| `examples/frasning/` | an invented compendium in mid-course ("Konstruktion för fräsning"): the main file, three chapters, the working files and invented sources; also the template for a new project |
| `examples/report-example.md` | a report after a draft, the teacher's answer, and what follows |
| `scripts/compendium.py` | status, checks, rendering, the PDF's line check, non-breaking spaces |
| `feedback/` | templates for the teacher's private `preferences.md` and feedback log |
| `CHANGELOG.md` | the versions |
| `DESIGN.md` | why the skill works the way it does, and the checks (for developers; not installed) |
| `evals/` | trial requests with invented files (for developers; not installed) |
