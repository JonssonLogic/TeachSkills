# Writing the walkthrough

A walkthrough is the board, typeset, in the board's order, with the teacher's spoken reasons
written out and every section linked to the same moment in the video. Students read a step and
watch the same step. `examples/vagglyft.qmd` is an invented one: copy its structure.

## The file

| What | Rule |
|---|---|
| Folder | the example's own folder in the teacher's `examples_dir`, outside the CQS content folder |
| Name | a short `.qmd` name for the example (`vagglyft.qmd`); the figure script beside it (`vagglyft_figures.py`), its SVGs in `figures/` |
| Title | the video's **topic**: its title without the course and the kind (`Statik - Räkneexempel - Jämvikt: vägglyft med block` → `Jämvikt: vägglyft med block`) |
| PDF | the title with `:` as ` - ` (`Jämvikt - vägglyft med block.pdf`); `look` sets `output-file` |
| Subtitle | the `subtitle` preference, core default `Genomgång av tavlan · räkneövning {date}` (the recording's date) |
| Front matter | `title`, `subtitle`, `lang`, and a `walkthrough:` block; `look` writes the rest (`reference/typst.md`) |

```yaml
walkthrough:
  kind: walkthrough          # or companion
  video: "https://www.youtube.com/watch?v=..."    # the board video
  notebook: notebook.py      # a companion only: the notebook, relative to this file
```

## The parts

| Part | Content |
|---|---|
| Introduction | One paragraph before the first heading: what the document is, the video (linked), the order ("i tavlans ordning"), the coding video and the notebook if there are any. |
| Introductory board work | When the teacher began with a short example or a repetition (often erased before the photos), it is a section of its own, first. |
| The problem | The problem figure (redrawn, or the original slide) beside the problem text, then the modelling assumptions the teacher said (2D, what is neglected, how points are named, a sign convention), each as a short paragraph with a bold lead-in, and the method's steps. The givens with their units. |
| One section per board step | In the board's order and numbering, each opening with its video link, then the teacher's explanation as prose, then the board's content: typeset equations, figures. |
| Free body diagrams | One body per section ("Kropp 1: lasten"). For each support or joint, first why it gives the forces it gives (prose, a bold lead-in per joint), then the diagram beside its force vectors. Then the count of the unknowns with an overview of all bodies. |
| Equilibrium | Per body: the force equation, the moment equation with its point named `(M_A)` before it as on the board, a sentence on what drops out of the moment equation and why; then the components and the results. |
| The solution | A table of the results as the components were defined (a negative value points against the drawn arrow), then the teacher's checks (direction, plausibility), each with its reason. |
| Boxes | `callout-note` for a "why?" the teacher answered, `callout-important` for a rule, `callout-warning` for the classic mistake, `callout-tip` "Att ta med sig" for the take-away at the end. Short: three to five lines. |

## Video links

Every section opens with a link to its moment, right under the heading, as a Typst raw block
(the `video` function from the header keeps it on the same page as what follows):

````markdown
## Kropp 2: balken

```{=typst}
#video("https://www.youtube.com/watch?v=EXAMPLE0011&t=760s", "12:40")
```
````

- The time is the step's start in the transcript (`[00:12:40]`), or the course file's chapter
  for it. The seconds in the URL and the `mm:ss` label must agree; `check` compares them.
- Link into another video (the coding video) with `label: "Python-videon"` in the call.
- A heading whose subsections all have links needs none of its own. A subsection that starts
  inside its parent's stretch of the video shares the parent's link and needs none (`check`
  accepts it). A section that is not from
  the video (a rules table, a summary you added) gets `{.no-video}` after its heading.
- Times increase through the document, video by video: the board's order is the video's order.

## Prose

- Write the teacher's reasoning in **written** language, one short paragraph per idea, in the
  board's order. Not a transcript: no fillers, no "som ni ser", no repetitions. The amount that
  worked: a short paragraph per step, with the reasons.
- Keep the teacher's own memorable phrasings when they carry the method ("ett rep kan bara
  dra", "samma kraft i hela repet").
- Answer every "why" the teacher answered: why this moment point, why a component is zero, why a
  force has a minus sign, why a support gives the forces it gives.
- Student questions and their answers become a `callout-note` or a sentence in the step where
  they were asked.
- Name points, bodies and forces exactly as on the board. Cross-reference figures (`@fig-...`)
  and sections (`@sec-...`).

## Mathematics and numbers

- Vectors in the notation of the preferences: `\boldsymbol{F}` (core default) or `\mathbb{F}`;
  lengths and components in plain italics (`r_{AB}`, `R_{Ax}`). The figures' labels follow the
  same preference.
- Column vectors with `\begin{bmatrix}...\end{bmatrix}`, always three components.
- The course's decimal separator in prose and tables (`decimal`, from the language). In math, a
  decimal comma is `\text{9,81}`: `9{,}81` renders as "9, 81". A negative one is
  `\text{−459,7}`, with the minus sign (U+2212) inside: `-\text{459,7}` sets the sign apart.
- A unit after a number: `\ \text{N}` in math; in prose and tables, a non-breaking space, which
  `walkthrough.py nbsp` puts in.
- Symbols such as ≈, ⇒, ≤ and √ go in math, never in prose: the text font lacks most of them and
  the PDF would mix fonts. `check` finds them.
- Display equations that belong together (a vector and its components) can share one display
  with `\qquad` between them, two per row at most.

## Corrections, additions and reconstructions

| Kind | In the text | In the hand-over |
|---|---|---|
| A slip in the speech: a law misnamed, a number misspoken | corrected, without comment | the video time, what was said, what the text says, and why (the board, the recomputation) |
| A transcription error that changes the content (a number, a term) | corrected | named like a slip |
| Transcription noise that changes nothing ("bloggen" for "blocket") | (you write prose, so it does not appear) | not named |
| An addition: a check of a result, why a component is zero, a unit remark, the exact value where the teacher rounded | written in, short | listed with its section, so the teacher can strike it |
| A reconstruction: board work erased before the photos | written from the transcript | the section and the video interval, for the teacher to compare with what they drew |
| Something left out (an aside, a digression) | left out | named, with the reason |

## Free body diagrams in the text

- One body per section, in the board's order. For each joint or support, a bold lead-in and its
  reason: a hinge gives x and y but no moment; a smooth support only a normal force; a rope only
  pulls, along itself; a joint cut for the second time gives the same forces with opposite signs.
- The diagram beside its vectors: `:::: {layout="[36,64]"}` with two `::: {}` divs, the figure in
  the first. A wide body (a long beam) gets the figure above, at its natural width, and its
  vectors below.
- An external load belongs to one body only; say so when the teacher did ("lastens tyngd ritas
  bara på lasten").

## The hand-over

In the course language, after `check` and `render` pass. For the invented example:

> **PDF:** `2. Räkneövningar/Vägglyft med block/Jämvikt - vägglyft med block.pdf` (7 sidor).
>
> **Avsnitt:** 1 Samma kraft på båda sidor om ett block · 2 Uppgiften · 3 Riktningar från
> enhetscirkeln · 4 Frilägg (lasten, balken, blocket, sex obekanta) · 5 Jämvikt (lasten, balken
> med moment kring A, blocket) · 6 Lösningen (tabell, kontroll av riktningen, rimlighet).
>
> **Tillägg** (stryk det du inte vill ha): 6.1, storleken på R_C som kontroll,
> 2T cos 37,5° ≈ 3522 N.
>
> **Rättat:** 05:52, "trettio grader" om repet till vinschen: tavlan och uppgiften har 60°, och
> det ger lösningen; texten har 60°.
>
> **Rekonstruerat:** avsnitt 1, repetitionen om blocket, suddades ut innan fotona togs. Den är
> skriven från videon 01:05–04:40, med en ny figur: jämför gärna med det du ritade.
>
> **Kontroller:** `check` 0 fel, 0 varningar; `render` 7 sidor, bara LaTeX-utseendets typsnitt,
> en lucka vid avsnittsgränsen på sida 1.

Then stop and wait for the teacher's comments.

After a round of comments, report in this order: per comment, what changed and where else the
same lesson was applied; the log line ("Loggade 2 kommentarer …"); a changed preference, if
any; the checks of the last `check` and `render` (after `nbsp`); the questions still open, in one
line, with the defaults that stand meanwhile. Then stop again.
