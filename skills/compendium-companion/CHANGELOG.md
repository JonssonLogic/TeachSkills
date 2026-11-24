# Changelog: compendium-companion

Releases are tagged `compendium-companion-vX.Y.Z` in the TeachSkills repository.

## 0.1.0 — 2026-11-24

The first version, built from the method worked out while writing a compendium with a teacher.

- Workflow: set up a compendium (the questions in one message, the sources converted to text, the
  main file with its `compendium:` block, the working files), the research overview (step 1), the
  chapter skeletons (step 2), one section at a time (read, write, check, render, report, stop),
  the teacher's answer (approval, change, question, general remark), corrections from a list such
  as course-quiz's "Att rätta i kompendiet", the figure pass, and the final pass. Adopting a
  compendium that already has working files of its own.
- The project's files, named in the main file's `compendium:` block, with names in the course
  language by default: a rules file with only the project's own rules, a progress file, a
  glossary with a column of words to avoid, a research overview, and for the figure pass a figure
  file and a photo list.
- Three layers: the core, the teacher's `preferences.md` (settings in its `compendium_companion:`
  block), and the project's rules file, which wins where they differ.
- Rules in `reference/`: sources and citations (including one way of measuring, uncitable
  sources, own explanations checked before they are written, the teacher's lectures checked
  against references), writing for the reader (section patterns, the language patterns of
  translation, terms), figures (the author's own, placeholders, style first, labels and sizes,
  photographs, captions), Quarto, and feedback.
- Reports in the chat: numbered through the whole message, one matter per point, no bullet lists
  under a point, the text pointed at by section, page and figure number.
- `scripts/compendium.py`: `status` (the files, the chapters, placeholders, skeleton notes; the
  outline with ids, and words and paragraphs per section), `check` (citations, cross-references,
  unique ids, figures and tables referred to, placeholders with ids and captions, images that
  exist, drawn figures at their natural size, reading-order and source phrases in Swedish and
  English, the glossary's words to avoid, plain spaces between a number and its unit, decimals in
  prose and math for LaTeX or Typst, table captions of one sentence, a citation `(@key)` inside
  parentheses, one line per paragraph, prose only, no arrows, quotation marks; `--uncited`,
  `--final`), `render` (HTML or PDF, unresolved citations and cross-references, the review folder,
  chapters on their own, the line check), `lines`, and `nbsp`.
- Tested in five evals, run once with the skill before the release (39 of 40 expectations); their
  findings are built in.
- All examples are invented ("Konstruktion för fräsning", with invented sources).
