---
# Settings for whiteboard-walkthrough. Uncomment a line to use it; a missing line means the core
# default. The script reads them; the skill applies the rest of this file.
whiteboard_walkthrough:
  # vectors: bold-italic                  # bold-italic (\boldsymbol{F}, core default) or blackboard (\mathbb{F})
  # language: sv                          # the documents' language (core default: the document's lang)
  # decimal: comma                        # comma or point (core default: from the language)
  # mono_font_dir: "C:/path/to/fonts/lm"  # a folder with lmmono10-regular.otf (core default: the skill's fonts/)
  # photos_dir: "photos"                  # the board photos, relative to the course folder
  # examples_dir: "2. Räkneövningar"      # the examples' folders, relative to the course folder
  # subtitle: "Genomgång av tavlan · räkneövning {date}"   # (core default, for sv)
  # link_column: {name: Tavlan, after: Bilder}     # the schedule page's column for walkthroughs, and the one it follows
  # companion_column: {name: Kod}       # the column for companions (next to the notebook)
  # link_text: "{exercise}.pdf"                # {exercise}: the example's folder; {title}: the PDF's name
  # companion_link_text: "{title}.pdf"
  # companion: ask                       # ask, always or never: make a companion when there is a coding video
---

# My preferences: whiteboard-walkthrough

Your own rules, which the skill applies on top of its core rules. Where this file and the core
disagree, this file wins, except for the rules of engagement (never sync to Canvas, never modify
the photos, recordings, transcripts, slides or notebooks, never change anything silently). The
improvement pass ("förbättra skillen utifrån feedbackloggen") adds to this file, and you can edit
it by hand.

**Private.** Keep it outside any repository, next to your `feedback-log.md`.

## My subjects

<!-- For example: mechanics, vector mathematics, strength of materials; what you teach in
     which course. -->

## Notation

<!-- For example: how you write vectors, lengths and components on the board; how you name
     points and bodies; your compendium's conventions; the names your notebooks use for vectors
     (rr_AB) and indices (R_Ax). -->

## The walkthrough

<!-- For example: how much text you want, which additions are welcome, the modelling remarks
     you usually make, words you always or never use. -->

## The board-to-code companion

<!-- For example: your notebook tool (Marimo, Jupyter), how the tables should look, what to
     show of the outputs. -->

## The Canvas pages

<!-- For example: which page links the walkthroughs, the column and the link text, where the
     companion goes. -->

## My courses

<!-- One section per course when something differs: the schedule page, the folders for photos,
     slides and notebooks. -->
