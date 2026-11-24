---
# Settings for compendium-companion. Uncomment a line to use it; a missing line means the core
# default. The script checks them; a compendium's compendium: block can override any of them for
# that project.
compendium_companion:
  # decimal: comma                 # comma or point (core default: from the compendium's lang)
  # one_line_paragraphs: true      # each paragraph on one line in the source (core default: false)
  # prose_only: true               # no lists, bold or italics in the body text (core default: false)
  # no_arrows: true                # no arrows (→, ⇒, ->) in the prose (core default: false)
  # range_break: true              # a range such as 3–5 mm may break after its dash (core default: true)
  # quote_marks: "”…”"             # the quotation marks the prose uses (core default: not checked)
  # text_width: 15.9cm             # the PDF's text width, for the figure-width check (core default: not checked)
  # nbsp_words: [DN]               # designations bound to the number after them (core default: none)
---

# My preferences: compendium-companion

Your own conventions for every compendium you write, which the skill applies on top of its core
rules. A compendium's own rules file (`SKRIVREGLER.md`) wins over this file for that compendium,
and this file wins over the core, except for the rules of engagement (one section at a time,
approved text changed only with your go-ahead, the sources never changed, the figures your own).
The improvement pass ("förbättra skillen utifrån feedbackloggen") adds to this file, and you can
edit it by hand.

**Private.** Keep it outside any repository, next to your `feedback-log.md`.

## My compendia

<!-- For example: which courses you write compendia for, and their readers. -->

## Language and form

<!-- For example: the course language and the decimal comma; units and the number of decimals
     in tables; prose only, and the exceptions you allow (such as bold where a named type is
     introduced); one paragraph per line in the source; no arrows in the prose; values typeset
     in LaTeX; the quotation marks; whether a range such as 3–5 mm may break after its dash;
     whether figures may float away from their text or stay put at the cost of white space. -->

## Sources and citations

<!-- For example: your citation style; how a standard, a company or a source without a year
     appears in the text and in the reference list; which textbooks you cite for theory. -->

## Subject conventions

<!-- Rules that belong to a subject rather than to compendia in general: the distinctions a
     subject must always make, the terms you always or never use in it. For example: which
     quantities must always be stated with the condition they were measured under. -->

## Figures

<!-- For example: your figure style, colours and fonts; your tools for 2D sketches, 3D parts and
     diagrams; how photographs are made. -->

## My tools

<!-- For example: the command that converts a PDF or a web page to Markdown; your figure
     scripts or library; your CAD program. -->

## Working files

<!-- Only if you want other names than the defaults (SKRIVREGLER.md, ARBETSLÄGE.md, BEGREPP.md,
     KÄLLÖVERSIKT.md, FIGURER.md, FOTOLISTA.md for Swedish). -->
