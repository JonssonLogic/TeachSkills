# Quarto: the compendium's source

The compendium is Quarto Markdown, rendered to PDF (through LaTeX or Typst) for the students and
to HTML for quick checks. This file covers what the skill's rules need from Quarto; the example
project `examples/frasning/` shows all of it in use.

## The files

- A **main file** holds the front matter (title, `lang`, the language file, the bibliography, the
  formats, the `compendium:` block) and includes the chapters in order:
  `{{< include Frasning_ch_Regler.qmd >}}`. One `.qmd` per chapter keeps the files short enough to
  read whole. A compendium in a single `.qmd` works too.
- The **`compendium:` block** names the project's working files and may override the teacher's
  settings (`reference/project-files.md`). Quarto ignores it.
- Quarto **book projects** (`_quarto.yml` with `book:`) are not read by `compendium.py` yet; the
  writing rules still apply.

## Language and cross-references

- `lang: sv` gives Swedish words for captions and the reference list. Quarto's Swedish file
  capitalises the cross-reference words ("se Figur 2.1"), so a small language file sets them in
  lower case for the middle of a sentence (`examples/frasning/sv-etiketter.yml`, named with
  `language:` in the front matter). Write `@Fig-…` at the start of a sentence for a capital.
- Give sections ids and refer to them: `## Fickdjup {#sec-fickdjup}`, then "står i @sec-fickdjup"
  (renders "står i avsnitt 2.1.2"). Every id must be unique in the whole compendium, or the
  numbering and the references break; `check` reports an id defined twice and a reference to an
  id that does not exist.
- Adding an id to approved text needs no go-ahead: the reader does not see it.
- Numbering: with `crossref: chapters: true`, the HTML numbers figures per chapter ("figur 2.1"),
  while the PDF through LaTeX numbers them through the document ("figur 1, 2") unless its header
  sets per-section counters (`\counterwithin{figure}{section}`). Reports to the teacher take the
  numbers from the PDF.
- Ids: `sec-` sections, `fig-` figures, `tbl-` tables, `eq-` equations. Make an id describe its
  content.

## Callouts: placeholders and skeleton notes

- A **figure placeholder** is a callout inside a figure div, so that it gets a number and a caption
  and the text can refer to it:

  ```
  :::: {#fig-pinnfras-horn}
  ::: {.callout-note appearance="simple" title="Figurplats"}
  Vad figuren ska visa, tänkt filnamn, förlagor med den bästa markerad.
  :::

  Kort bildtext.
  ::::
  ```

  Give the callout its title ("Figurplats", or "Figure placeholder" in English): without one,
  Quarto's PDF prints the English word "Note" above a simple callout. When the figure exists, the
  whole block becomes `![Kort bildtext.](graphics/fig-pinnfras-horn){#fig-pinnfras-horn}`, with the
  same id. `check` recognises a placeholder also without the title, by the callout inside a
  `#fig-` div, or by a callout that starts with "Figurplats".
- A **skeleton note** says how a chapter, or a section still to write, is to be written. It is a
  callout with the class `.skeleton`:

  ```
  ::: {.callout-note .skeleton title="Skrivanvisning"}
  Vad avsnittet ska ta upp, vilket underlag, vilken figur.
  :::
  ```

  It renders, which helps while the teacher reviews skeletons, and is why it must go when the
  section or chapter is finished. `status` counts them; `check --final` reports any that are left.

## Figures and tables

- Include a drawn figure without its extension when it exists as both SVG and PDF, and let each
  format pick its own with `default-image-extension` (`svg` for HTML, `pdf` for the LaTeX PDF):
  `![Kort bildtext.](graphics/fig-id){#fig-id}`. A photograph keeps its extension (`.jpg`).
  `check` reports an image that does not exist for one of the formats.
- Include a drawn figure without `width=`, at its natural size (`reference/figures.md`).
- Whether figures may float away from their text is the teacher's choice: `fig-pos: 'H'` in the
  PDF format keeps each figure where it stands, at the cost of white space at a page bottom.
- A table's caption follows the table: `: Elasticitetsmodul för fyra polymerer, efter @x. {#tbl-e}`.

## Mathematics

- Values and formulas in LaTeX math: `$4\,D$`, `$k = K/n + k_\mathrm{r}$`, and display equations
  with an id when the text refers to them: `$$ … $$ {#eq-kostnad}`.
- The decimal comma in math: through LaTeX (and in HTML), write `2{,}5`; a bare `2,5` gets a space
  after the comma. Through Typst, `{,}` renders as "2, 5": write `\text{2,5}`. `check` reads the
  formats in the front matter and warns accordingly.

## Citations and the bibliography

- `[@exempelguide]` after the claim, `@exempelguide` in running text ("som @exempelguide visar");
  several in one bracket: `[@a; @b]`. `check` reports a key that is not in the bibliography.
- A company as author: `author = {{Sample Machining}}` (double braces keep the name whole), with the
  full name in `publisher`.
- A standard by number and year: in an author–year style, put the number into the year field,
  `year = {2768-1:1989}`, so that the citation renders "(ISO 2768-1:1989)". Check the reference list
  after the change.
- A source without a year: some citation styles print "n.d." (Swedish "u.å."). If the teacher
  does not want it, the style can be changed (a copy of the CSL file in the project); note the
  choice in the rules file.

## Non-breaking spaces

- Keep a number and its unit on the same line with a non-breaking space in the source. In Quarto
  Markdown that is a backslash before the space: `5\ mm`, `12\ %`, and after inline math
  `$40$\ kN`. The same goes for the thousands space in a number (`4\ 800`) and for a designation
  whose parts belong together (`DN\ 50`; list such words in `nbsp_words`).
- The space looks the same to the reader, so adding it to approved text needs no new proofreading;
  still, show the teacher the list of places first (`nbsp --dry-run`).
- An ordinary space lets the line break between the number and its unit, and where it breaks only
  shows in the PDF. `render --pdf` runs the line check, which reads the PDF's lines in order (also
  across page breaks) and reports a line that ends with a number when the next starts with its
  unit, and a "figur" or "avsnitt" at a line end before its number. Fix them, render again and look
  again: a non-breaking space can move the break somewhere else, for example into a range
  ("3– / 5 mm"). Whether a range may break after its dash is the teacher's choice
  (`range_break`).
- A cross-reference (`@fig-…`) keeps its word and number together by itself; a hand-written
  "figur 3" does not, which is one more reason to use cross-references.

## Rendering

- `compendium.py render <main>` renders HTML, the quick way to find citations and cross-references
  that do not resolve, and removes the output again.
- `render <main> --pdf` renders the PDF into the review folder (`review:` in the `compendium:`
  block; `granskning/` for Swedish), and `--chapter <title>` also saves chapters on their own for
  the teacher to read. The review folder stays out of git; the script says so when a repository
  does not ignore it.
- HTML or PDF output that was there before the render (a deliverable the teacher keeps) is left in
  place.
