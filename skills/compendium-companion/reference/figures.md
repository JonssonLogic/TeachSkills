# Figures

Figures make a compendium easier to read, so the text gets placeholders while it is written,
and the figures are made in one pass when the text is done ("the figure pass", `SKILL.md` E).
How the figures are drawn is the project's choice, recorded in its figure file; this file says
what every figure must satisfy.

## The author's own figures

- No image is taken from a source and used as it is. A technical drawing can be protected as a
  work, and a photograph is usually protected even when it is plain.
- A source figure may show what a figure should contain. The figure is then drawn from the text
  and its values, with its own geometry, proportions and layout. Tracing a source figure and
  translating its labels gives an adaptation of that figure, not a new one.
- Photographs are the author's own, or come from an openly licensed collection, with the licence
  checked and the creator named.
- Facts and values are free: a figure may show a source's numbers, with the source cited.
- A figure the author drew needs no credit. A source image that is still in use keeps its credit
  until it is replaced, and a credit is not a permission: permission to use an image elsewhere
  does not cover the compendium.

## Placeholders, while the text is written

Until the figure pass, each figure is a placeholder with an id and a short caption, and the text
refers to it (`reference/quarto.md` has the form):

```
:::: {#fig-horn-frigang}
::: {.callout-note appearance="simple" title="Figurplats"}
Vad figuren ska visa, tänkt filnamn, källkandidater med den bästa markerad.
:::

Kort bildtext.
::::
```

- Say what the figure must show, preferably the mechanism or the application and not only the
  geometry; its intended file name (it follows the id); and every source figure that shows the
  content, with the best one marked, as a reference for what to draw. Check that a candidate
  really shows what the placeholder says.
- Make the id describe the content; the figures of one section may share a prefix
  (`fig-horn-radie`, `fig-horn-frigang`). When the image replaces the placeholder, keep the id:
  the numbering and every reference then update themselves.
- Place a figure after the paragraph that first refers to it, so that the figure numbers follow
  the order of the text, and between the paragraphs it explains, not as one collected figure at
  the end of a section.
- Draw a process as the compendium's default case does it, not as a textbook's principle figure
  does: when the text assumes one way of manufacturing, a figure of a generic alternative
  misleads. Say so in the placeholder when the sources only show the generic case.
- Keep a list, in the progress file, of everything to settle in the figure pass, and add to it as
  questions come up.
- Write every note about later work so that a new session can carry it out without asking: what to
  do, where (file and section), why (the teacher's own words), which sources and where they are,
  and what is decided or still to ask.

## The figure file

The figure pass starts by writing the project's figure file (`figures:` in the `compendium:`
block; for Swedish `FIGURER.md`), with these sections:

```
# Figurer – <kompendiet>

## Läget (datum)            klart hittills, det som väntar på läraren, nästa figur
## Metoder och stil         verktyg per slag av figur; stilen när piloten är godkänd
## Beslut                   vad läraren har bestämt, daterat
## Att fråga läraren        beslut som behövs innan figurerna görs
## Förteckning              per kapitel: id, vad figuren visar, slag, förlagor (bästa
                            markerad), metod, status (platshållare, utkast, godkänd, införd)
## Logg                     omgång för omgång: vad som ritades och vad läraren sa
```

## Sorting and tools

- Sort the figures by kind before choosing tools: principle sketches in 2D, parts in 3D, diagrams,
  and photographs each have their own tools.
- A figure drawn by a script can be redrawn when a value or a term changes; a figure drawn by hand
  cannot. Prefer scripts, and keep each figure's script with the project.
- A part that needs a CAD program's own features (bends, formed features, a tool library) can be
  built by a script through the program's API and exported to a neutral format, which keeps it
  reproducible. Read the template's axes from the program instead of assuming them, and check
  after every transform that the drawn part lies where the model the annotations are computed
  from lies.
- When a 3D renderer has its own label sizes, let it draw only the part, and draw the annotations
  with the 2D style on the projected points, so that the same style and checks apply.
- A principle sketch in 2D often gains from the same cases shown in 3D as well, not instead: put a
  row of 3D parts under the 2D panels in the same figure, one per panel, at the same scale and
  lined up with them, so that one caption and one reference cover both. Don't simplify the 3D
  shapes so far that features the text discusses, such as radii, disappear.

## Style first, then one figure at a time

- Work out the house style on a pilot figure and have the teacher approve it before producing the
  rest. Record the style in the figure file.
- Every figure is reviewed as a draft before it goes in. Show the source figures it was drawn from
  beside the draft, so that the teacher can judge whether it is different enough.
- Once the teacher approves a figure's image, insert it into the document at once, with a proposed
  caption and reference, and give them the rendered PDF to read. The layout of several figures in
  a row, and how a paragraph is best split round them, can only be judged in the document, not in
  a preview of one figure.
- The figure pass also asks, section by section, whether a figure is missing.

## Labels and sizes

- A symbol in a figure is written as the text defines it, and words follow the ordinary writing
  rules.
- A dimension's value lies on its dimension line. No arrow or line crosses a label, and dimensions
  and leaders do not cross each other, which happens most easily in 3D. A script check catches
  crossings and overlaps that the eye misses, but it cannot see whether a figure is cluttered or
  wrong.
- A box that breaks a dimension line takes the colour of what lies behind the value: a white box
  on a coloured face looks like a patch. The box must then not lie over an edge or over two
  colours, which a check can read from the rendered figure.
- Write a limit in words ("djupare än $4D$", "minst 1,3 gånger verktygets radie"), not as an
  inequality such as "$h > 4D$", which readers find unclear. A dimension that only shows what is
  measured carries the measure's name as its value ("Fickdjup").
- Catch logical errors, where a label says one thing and its arrow or dimension shows another (an
  arrow labelled "inre radie" that points at the outer radius). Derive every position from the
  same named geometry as the drawing. In 3D, let each arrow name the kind of face it must land on
  and find the point from that; check that a dimension's ends lie on the part and that it measures
  its value; and list, in the check's report, what every arrow points at and every dimension
  measures.
- Text in a figure is never larger than the body text. Draw each figure at the width it prints at
  and include it at its natural size, so that the labels are the same size in every figure. The
  white margins added when a figure is saved count toward that width: a saved file wider than the
  text width is shrunk to fit, and its labels with it, so the width must be measured on the saved
  file, not the drawing area. `check` flags a drawn figure with a `width=`, and, with `text_width`
  set, a saved file wider than the text. Preview a draft on a page of the document's own layout.
- When one figure shows part of another enlarged, mark it as a detail view does on a drawing: a
  thin ring with a letter in the overview, and "Detalj A" in the enlarged figure's title. The
  letter links them without a figure number in the image, and the captions refer to each other by
  id.

## Captions

- A figure's caption is short and says what the figure shows.
- A table's caption says what the table shows and which sources it comes from, nothing more. The
  conditions the values hold under, definitions of the quantities and other explanations go into
  the paragraph that refers to the table. Not "Tabell 2: Elasticitetsmodul för fyra polymerer,
  efter @x. Värdena gäller vid 23 °C och för torrt material.", but "Tabell 2: Elasticitetsmodul
  för fyra polymerer, efter @x.", with the rest in the text. `check` warns about a table caption
  of more than one sentence.

## Photographs

Photographs come last. Until then a photograph gets a placeholder image and a detailed
description of what it must show.
- Draw the placeholder image at the photograph's printed size and aspect ratio, marked as a
  placeholder, with the photograph's final title and caption, and insert it with its id and
  reference like any other figure, so that only the image changes when the photograph comes.
- Keep the descriptions in one photo list (`photos:` in the `compendium:` block; for Swedish
  `FOTOLISTA.md`). For each photograph: what it must show and why; where the object can be found;
  what to avoid (logos, markings, objects under confidentiality); a ready prompt for an image
  generator; and what to check in a generated image (invented text and logos, impossible
  geometry, features that break the compendium's own design rules).
- Check that an image service's terms allow publication before a generated image goes in.

## When a figure changes

When a figure is removed, or comes to show something else, search for every reference to its id
(`status --outline`, and a search of the chapters) and look at each one.
