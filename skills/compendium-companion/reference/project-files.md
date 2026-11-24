# The project's files

A compendium is written over many sessions, and a new session must be able to take over from the
project's files alone: what the text should be like (the rules file), where the work stands (the
progress file), which words to use (the glossary), and what the sources say (the overview). This
file says what each one holds and when it changes. The invented project `examples/frasning/`
shows them all; copy its structure.

The working files are written in the course language, like the compendium.

## The compendium: block

The main file's front matter names the files and folders, and may override the teacher's
settings for this project. Quarto ignores the block; `compendium.py` and you read it.

```yaml
compendium:
  rules: SKRIVREGLER.md          # this project's rules
  progress: ARBETSLÄGE.md        # where the work stands
  glossary: BEGREPP.md           # the terms, with a column of words to avoid
  overview: KÄLLÖVERSIKT.md      # step 1: what the sources say
  figures: FIGURER.md            # the figure pass (added when it starts)
  photos: FOTOLISTA.md           # the photographs (added when they are planned)
  sources: källor                # the sources as text, one folder per source
  originals: källor/original     # the original files, if they are kept with the project
  graphics: graphics             # the finished figures
  review: granskning             # rendered PDFs for the teacher; not in git
  # settings that override the teacher's preferences for this project:
  one_line_paragraphs: true
  quote_marks: "”…”"
  text_width: 15.9cm             # for the figure-width check
  nbsp_words: [DN]               # designations bound to the number after them
```

The settings are those of the teacher's `preferences.md` (`decimal`, `one_line_paragraphs`,
`prose_only`, `no_arrows`, `range_break`, `quote_marks`, `text_width`, `nbsp_words`; the template
in `feedback/` explains each). A setting in the block wins over the preferences for this project.

**Names.** A new project gets the names in the course language: for Swedish the ones above, for
English `RULES.md`, `PROGRESS.md`, `GLOSSARY.md`, `SOURCES-OVERVIEW.md`, `FIGURES.md`,
`PHOTOS.md`, `sources/`, `review/`. The teacher's preferences may name others. A project that
already has its own files keeps their names: the block points at them.

## The rules file

This project's own rules, nothing copied from the core: the core stays in the skill, so that it
can improve, and the teacher's general conventions stay in their preferences. The rules file wins
over both where they differ. Sections (`examples/frasning/SKRIVREGLER.md`):

| Section | What it holds |
|---|---|
| Läsarna | who reads the compendium, their level, and which decisions the text should help them make |
| Utgångsfallet | the default case: the method, material, setting the text assumes; how to treat values from sources written for another case |
| Språk och form | the project's language and form, where it differs from or adds to the preferences |
| Källor | which source for what (theory, values, data); the sources that may not be cited and how they are used; the teacher's lectures |
| Mätsätt | how recurring quantities are measured, so that source values can be converted (`reference/sources.md`) |
| Avsnittsmönster | a section pattern for each kind of chapter (`reference/writing.md`) |
| Kapitelanvisningar | the guidance from each finished chapter's skeleton note |
| Figurer | the figure style, once the pilot is approved; where figures may float |

It changes when the teacher makes a general remark on how to write (a dated rule, applying to
the sections still to come), when a chapter is finished (its skeleton note moves here), and when
the teacher decides something that holds for the whole compendium. At setup, an answer you only
proposed is marked "Förslag:" ("Proposal:" in English) until the teacher confirms or strikes it.

## The progress file

Where the work stands and what has been decided, so that the next session starts in the right
place (`examples/frasning/ARBETSLÄGE.md`):

| Section | What it holds |
|---|---|
| Vad vi gör | the compendium in two sentences, and the five steps: (1) research overview, (2) chapter skeletons, (3) prose section by section, (4) figure pass, (5) final pass |
| Var vi är (date) | the current step, the next section (file and id), what is waiting for the teacher |
| Kapitel | per chapter its status, and per approved section what it says, which source carries each claim, term decisions, what the teacher changed or cut, ids added, and boundaries with other chapters |
| Till figurgenomgången | everything to settle in the figure pass, until the figure file exists |
| Källor | every source: its key, what it is, whether it may be cited (and why not), the method or setting it was written for, where its text is |
| Viktiga filer | the files, one line each |
| Starta en ny session | what to say to take over |

Update it as soon as a section is approved, not later in a batch: otherwise it does not describe
the actual state, and the next session starts in the wrong place.

## The glossary

A table per group of terms, with the columns the script reads (`examples/frasning/BEGREPP.md`):

| Term | Källornas term | Undvik | Beslut och skäl |
|---|---|---|---|
| the term the text uses | the sources' terms | words not to use, separated by commas | the decision, its reason and date |

`check` warns when a word in the Undvik column (or in a column headed "Avoid") appears in the
compendium, also with common inflections. A term is recorded when it is first used in the text;
at setup, the glossary may already hold the terms the teacher's request fixes, such as the words
for the default case.

## The research overview

Step 1 (`examples/frasning/KÄLLÖVERSIKT.md`). Per rule or topic, with a label the skeletons can
refer to (A1, A2, …): what each source says, the values side by side and measured the same way,
which values may be cited, and the source figures that show the content (source, figure number
and page; the best one marked). A tag after the heading says how the sources relate:

| Tag | Meaning |
|---|---|
| [överens] | the sources give the same value |
| [överens efter omräkning] | they agree once measured the same way; say how |
| [spann] | they differ; say why, and when each value applies |
| [en källa] | only one source covers it |
| [referens] | reference data or a standard, not a rule |

It may be written in the sources' language if the teacher prefers. A new source is added to it,
and to the progress file's source list.

## The figure file and the photo list

Written when the figure pass starts (`reference/figures.md` has their sections). Name them in the
`compendium:` block then.

## Setting up: the questions

Ask in one message, with proposed answers from the sources and the preferences:
1. the course and the readers: their level, and the decisions the text should help them make;
2. the language, units and decimals;
3. the default case: the method, material or setting the text assumes;
4. the sources: where they are, which may be cited, which are for theory and which for values,
   and which suppliers and standards the readers will meet;
5. the terms the subject must keep apart, if the teacher already knows them;
6. LaTeX or Typst for the PDF, the citation style, and whether figures may float;
7. the chapters, if the teacher has a plan.

The answers go into the rules file and the progress file. A convention that would hold for every
compendium the teacher writes is offered for their `preferences.md`.

## Adopting an existing compendium

- Add the `compendium:` block to the main file, naming the files the teacher already has. Never
  rename, move or restructure them.
- Run `status` and `check`, and report what they find as a list for the teacher; fix nothing in
  the text without a go-ahead, since everything written so far is approved text.
- If the glossary has no column of words to avoid, offer to add one.
- If the project's rules file holds rules that the core also has, leave them: the rules file is
  the teacher's.
