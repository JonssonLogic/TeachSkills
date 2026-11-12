# Quarto, Typst and the LaTeX look

The PDFs must look like LaTeX documents: Computer Modern for the title, headings, text and
mathematics, Latin Modern Mono for code, Computer Modern in the figures. They are rendered by
Quarto's built-in Typst (no TeX installation needed; SVG figures embed as they are; a render
takes seconds). The `.qmd` source writes its mathematics in LaTeX, as for any Quarto engine.

## What `look` writes

`walkthrough.py look <qmd>` (with `--companion` for a companion) rewrites the front matter in a
fixed form: the document's own keys (`title`, `subtitle`, `lang`, the `walkthrough:` block, any
others) are kept, the look's keys are set, top-level comment lines move to the end. Run it after
writing a document, and again after a skill update or on another computer.

```yaml
title: 'Jämvikt: vägglyft med block'
subtitle: Genomgång av tavlan · räkneövning 2026-09-15
lang: sv
mainfont: New Computer Modern            # LaTeX's text font, bundled with Typst
brand:
  typography:
    headings:
      family: New Computer Modern        # the title and subtitle too
font-paths:
- <folder with lmmono10-regular.otf>     # Latin Modern Mono, for code
crossref:
  fig-prefix: figur                      # cross-references in the course language
  sec-prefix: avsnitt
walkthrough:
  kind: walkthrough
  video: https://www.youtube.com/watch?v=...
format:
  typst:
    papersize: a4
    margin: {x: 2.2cm, y: 2.2cm}
    fontsize: 11pt
    number-sections: true
    output-file: Jämvikt - vägglyft med block.pdf
    include-in-header:
    - text: |
        // whiteboard-walkthrough: the LaTeX look ...
```

The Typst header (`include-in-header`), for every document:

```typst
#show link: set text(fill: rgb("#1f5aa6"))
#show raw: set text(font: ("Latin Modern Mono", "DejaVu Sans Mono"))
#let video(url, time, label: "Video") = block(sticky: true, below: 0.8em)[
  #text(style: "italic")[#label: #link(url)[#time]]
]
```

and for a companion also:

```typst
#show raw.where(block: true): set text(size: 9pt)          // the longest equation fits
#set table.cell(align: left + horizon)                     // board and code centred per row
#set table(inset: (x: 5pt, y: 8pt))
#show table.cell: cell => { ... math.display ... }        // full-size math in table cells
#show math.equation.where(block: true): it => block(sticky: true, it)   // equation + its code
```

`check` reports a document whose header is not the current one; `look` replaces it (it finds its
own header by its first line and leaves other `include-in-header` entries alone).

## The code font

Latin Modern Mono is not bundled with Typst (nor is New Computer Modern Mono). `look` writes the
first folder that has `lmmono10-regular.otf`: the `mono_font_dir` preference, else this skill's
`fonts/` folder (the font ships with the skill, under the GUST Font License), else a TeX
distribution's `fonts/opentype/public/lm`. A TeX folder also has the bold weight; with the
skill's file alone, bold code (inline code inside bold text) comes out in the regular weight.
Typst knows the font as "Latin Modern Mono" (`quarto typst fonts --font-path <folder>` lists it).

Set the font folder with `font-paths`, not with the environment variable `TYPST_FONT_PATHS`:
with the variable alone, Quarto 1.7 leaves out its own font folder, and the callout icons
(Font Awesome) disappear. A relative `font-paths` is resolved against the document's folder.

## Techniques and pitfalls (Quarto 1.7, Typst 0.13)

| Problem | What to do |
|---|---|
| The title in another font | The template takes the title's font from `heading-family`, which a top-level `heading-family:` (or one under `format: typst:`) does not reach; `brand: typography: headings: family:` does. |
| An unknown font name | Typst warns ("unknown font family") and falls back to its own text font, even for code; always give a list ending in a bundled font. |
| A symbol outside the text font | New Computer Modern's text font lacks ≈ ⇒ ≤ ≥ ∂ ∇ ∈ ∑ ∫ ∠ ∥ ⊥ and a superscript minus; in prose they fall back to Libertinus. Write them in math (`check` finds them, `render` lists the fonts). √, →, ±, ×, °, · and the minus sign − are in the text font. |
| Code too wide | Code blocks wrap at the column width. Latin Modern Mono at 9 pt fits about 99 characters across A4 with 2.2 cm margins (`check` warns above that); at Typst's default 8.8 pt about 101. |
| A figure beside text or equations | `:::: {layout="[36,64]"}` with two `::: {}` divs works; `.columns` does not (rendered one after the other). |
| A heading alone at a page bottom | Headings are sticky, so keep the next block sticky too: the `video` block, `block(sticky: true)` equations in a companion. A `{.unnumbered}` heading is wrapped in a plain block and loses its stickiness: number it. In a walkthrough only the video block is sticky: if a heading still ends at a page bottom, put the section's figure right under its video link, so that heading, link and figure move together. A fix moves the page breaks after it, so look at the whole sheet again. |
| A short paragraph before a table | A one-line paragraph between a heading and a table stays behind when the table moves to the next page. Put it after the table, or make it a heading (`check` warns). |
| A section not from the video | `{.no-video}` after its heading; Pandoc drops the class in Typst, and `check` stops asking for a link. |
| Small math in table cells | Pandoc drops `\displaystyle` and turns `\dfrac` into `frac` for Typst; the companion's `table.cell` show rule sets display style. |
| A decimal comma in math | `9{,}82` renders as "9, 82"; write `\text{9,82}`. A negative one is `\text{−459,7}`, with the minus sign U+2212 inside: `-\text{459,7}` prints the sign apart from the number ("≈ − 459,7"), and a hyphen inside `\text` is not a minus. `check` warns about both. |
| Bold italic vectors | `\boldsymbol{F}` becomes `bold(F)`, bold italic; `\mathbf{F}` becomes upright bold. `\mathbb{r}`: Typst renders lowercase blackboard bold upright. |
| Units breaking from numbers | A non-breaking space between a number and its unit in prose and tables: `walkthrough.py nbsp` puts them in, skipping math and code. |
| Table column widths | When any row is wider than 72 characters (always, with math in cells), Pandoc sets the columns from the dash counts in the separator row: `|:----|:--------|` is 1 : 2. Companion tables: 38 : 62. |
| LaTeX written through a shell | A heredoc in Git Bash turned `\\` into `\` and the matrices lost their rows. Write files that contain LaTeX with the editor, never through a shell. |
| A render that fails removing `<name>_files` | On Windows a sync client (Dropbox) can hold Quarto's temporary folder; the PDF is usually written already. `render` tries again once. |
| Large empty areas | An unbreakable figure or layout grid moves whole to the next page. Accept a gap at a section boundary; elsewhere, move a paragraph before the figure, shrink the figure a little, or as a last resort put `{{< pagebreak >}}` before the heading. |
| An inline equation broken over two lines | Inline math with a fraction, or longer than about 40 characters, can break at the line end. Make it display math; it can stay inside the paragraph. |
| A last page with only a box | Tighten the pages before it (a figure a little smaller, a sentence shorter) so the box moves up; `render` notes a last page that is less than a sixth full. |

## Reading the render report

`walkthrough.py render <qmd>` prints the PDF's pages and the path of a thumbnail sheet, then:

| Line | Means |
|---|---|
| `ERROR ... font X outside the LaTeX look for: ≈` | a character in prose that the text font lacks: write it in math |
| `WARN ... font DejaVuSansMono` | Latin Modern Mono was not found: run `look`, or set `mono_font_dir` |
| `WARN ... heading "..." is in the last lines of the page` | at most two lines follow it on that page: move content, see the table above |
| `WARN ... code wider than the page` | a line of code runs into the margin |
| `NOTE ... 39% empty at the bottom` | fine at a section boundary; elsewhere, rearrange |
| `NOTE ... the last page is 12% full` | the last page holds only a little: if it is a box or a single paragraph, tighten the pages before it |

Look at every page of the sheet anyway: the report does not see a figure that is too small to
read, a table column that wraps every word, or two figures that differ in label size.
