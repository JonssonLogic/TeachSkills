# TeachSkills

Claude Code skills that take repetitive admin work out of university teaching. The aim is not to
replace the teacher's judgment, but to move the teacher's time from producing material to
reviewing it.

A skill is a folder of instructions, reference files and scripts that
[Claude Code](https://claude.com/claude-code) loads when a request matches it. These were built
for one engineering teacher's courses: Canvas run through CanvasQuartoSync, lectures recorded and
transcribed, Swedish as the course language. Their core rules are meant for any teacher; your own
conventions go in a private preferences file (see [Your private files](#your-private-files)).

## Made with AI

This repository is written with AI. Claude, Anthropic's AI model, wrote the skills, the scripts,
the documentation and the invented examples, working in Claude Code. The author, a university
teacher, directs the work: they decide what each skill should do, review and test what Claude
writes, use the skills in their own courses, and give the feedback that becomes the skills'
rules (principle 9 below). Most commits end with a `Co-Authored-By: Claude` line, and
[CLAUDE.md](CLAUDE.md) holds the instructions Claude follows when it works on the repository.

The skills are AI tools themselves: with them, Claude drafts quiz questions, video titles and
descriptions, walkthroughs and compendium text. Nothing reaches students before the teacher has
reviewed it, and no skill syncs anything to Canvas (principles 1 and 2 below). Check your
institution's rules on telling students about material drafted with AI.

## Skills

Each skill lives in its own folder under [skills/](skills/), with its own README, changelog and
version. The repository root holds only what all the skills share: the installers, the
principles, the toolkit's design docs and shared code.

| Skill | What it does | Status |
|---|---|---|
| [course-quiz](skills/course-quiz/) | Turns lecture transcripts and course compendia into Canvas quizzes: practice quizzes, exams, practice exams and re-exams. The teacher reviews each lecture's key points once and composes every quiz from them; the skill writes the questions, with distractors that are real misconceptions, and validates them. | 1.0.1: in use for a live course since October 2026 |
| [lecture-videos](skills/lecture-videos/) | Publishes recorded lectures: suggests each video's title, description and chapters from its transcript, uploads the recordings as unlisted videos into the course's YouTube playlist, and adds the video and slide links to the module's Canvas page. | 0.1.1: in use for a live course since November 2026 |
| [whiteboard-walkthrough](skills/whiteboard-walkthrough/) | Turns a worked example solved on the whiteboard during a recording into a PDF walkthrough that follows the board step by step: typeset mathematics, redrawn figures, the teacher's spoken explanations, and a video link at every section. When the example was also programmed in a notebook, a companion PDF maps the board to the code line by line. The PDFs look like LaTeX; the skill links them on the course's schedule page. | 0.2.0: in use for a live course since November 2026 |
| [compendium-companion](skills/compendium-companion/) | Helps write and develop the teacher's own course compendia in Quarto, one section at a time with the teacher approving each: a research overview of the sources, chapter skeletons, drafts that cite the sentence carrying each claim, terms kept to a glossary, corrections from course-quiz's list, the figure pass with the author's own figures, and a final typesetting pass. Working files beside the compendium let any session take over. | 0.1.0: in use for a live compendium since November 2026 |
| [screencast-chapter](skills/screencast-chapter/) | Turns a screen recording of software work (a SolidWorks or FEA study, a CAD model, a slicer setup) into a chapter of the teacher's Quarto book or course: the settings in the program's own words, every number read from the screen rather than the transcript, figures with each dialog cropped and zoomed beside the model, and the video link. Follows the teacher's model chapter and style guide. | 0.1.0: built from three hand-made chapters, December 2026 |
| [assignment-writer](skills/assignment-writer/) | Project descriptions and other assignments. | planned |
| [course-development](skills/course-development/) | The teacher's improvement ideas together with the students' course evaluation, turned into concrete changes for the next run. | planned |

## Installing

You need:
- [Claude Code](https://claude.com/claude-code);
- [uv](https://docs.astral.sh/uv/getting-started/installation/) to run the skills' Python
  scripts. Each script declares its own dependencies, and uv provides them on first use (and
  Python too, if you have none). Without uv, the scripts also run with Python 3.9 or newer, as
  long as their dependencies are installed;
- preferably [CanvasQuartoSync](https://github.com/JonssonLogic/CanvasQuartoSync), which turns
  the files the skills write into Canvas content.

A skill's own README lists anything more it needs.

Windows (PowerShell):

```powershell
git clone https://github.com/JonssonLogic/TeachSkills.git
cd TeachSkills
.\install.ps1
```

If PowerShell refuses to run scripts, use `powershell -ExecutionPolicy Bypass -File .\install.ps1`.

macOS and Linux:

```bash
git clone https://github.com/JonssonLogic/TeachSkills.git
cd TeachSkills
bash install.sh
```

The installer copies every finished skill folder to `~/.claude/skills/` (without the developer
files `DESIGN.md` and `evals/`), creates your private files (below) if they don't exist yet, and
records where everything is in a `local-config.json` in each installed skill. Last, it checks
that the scripts can run (uv, or else a Python with the packages they need) and says what is
missing; it installs no packages itself. Start a new Claude Code session afterwards.

**Updating:** `git pull`, then run the installer again. Your private files are never
overwritten.

Options: `-Skill course-quiz` / `bash install.sh course-quiz` installs one skill;
`-PrivateDir <folder>` / `--private-dir <folder>` puts your private files somewhere else;
`-Force` / `--force` replaces a same-named skill that was not installed from here.

## Your private files

Each skill is shared, but every teacher has their own conventions. So each skill has a
**personal layer** that lives outside the repository and outside the installed skill:

- `preferences.md`: your own rules and course defaults, which the skill applies on top of its
  core rules (for course-quiz, for example: decimal comma, how feedback pointers are worded,
  your courses' pass marks);
- `feedback-log.md`: your comments on what the skill produced, each turned into a rule.

They are in `~/.claude/teachskills/<skill>/` unless you choose another folder. Saying "förbättra
skillen utifrån feedbackloggen" turns your logged comments into new rules in your
`preferences.md`. They never go into the repository, because they quote your real quizzes and
exams. To back them up and use them on several computers, put the folder in Dropbox (or similar)
and run the installer with `-PrivateDir` / `--private-dir`.

## Using a skill

Open Claude Code in a course folder and ask in your own words, for example "Gör ett
övningsquiz från föreläsningarna 2026-09-08" or "Granska det här quizzet". The skill starts by
itself, asks for what it cannot infer, and stops for your decisions. It never syncs anything to
Canvas: you review the files and run `cqs sync` yourself.

## The tools around the skills

| Tool | What it does | Where it lives |
|---|---|---|
| **CanvasQuartoSync** (`cqs`) | Course content written locally as Quarto `.qmd` / `.json` files and synced to Canvas. Offline checker `cqs check`. Ships its own `canvas-content` skill into a course folder via `cqs init` / `cqs kit update`. | [its own repository](https://github.com/JonssonLogic/CanvasQuartoSync) |
| **pytranscribe** | Transcribes recorded lectures (Swedish with KB-Whisper, English with Whisper) into timestamped Markdown, fully offline. Ships its own skill. | [its own repository](https://github.com/JonssonLogic/PyTranscribe) |
| **TeachSkills** | The teaching skills. | this repository |

Together they form a pipeline:

```
recordings (.mp4) ──pytranscribe──► transcripts (.md, timestamped)
                                         │   + compendia, book chapters, earlier course material
                                         ▼
                     a TeachSkills skill (e.g. course-quiz)  ◄── the teacher decides at each judgment point
                                         │
                                         ▼
                     .qmd / .json files in the CQS course folder
                                         │
                                         ▼   the teacher reviews and runs the sync (never the AI)
                                       Canvas
```

Each skill's README shows its own steps. Software gets its own repository; skills live here. The
reasons, and how the repository is organised, are in
[docs/toolkit-design.md](docs/toolkit-design.md).

## Principles

Every skill follows these unless there is a reason not to. They come out of the decisions made
while designing course-quiz, plus the conventions CanvasQuartoSync already enforces.

1. **The teacher decides at the judgment points; the AI does the volume.** Tools present many
   granular options for the teacher to strike out, rather than pre-digested summaries that hide
   what was left out.
2. **AI never pushes to Canvas.** Tools write files and validate them; `cqs sync` is always the
   teacher's call.
3. **Generic across courses.** No course is hard-coded. A tool asks for the course context
   (subject, language, literature, Canvas settings) when it runs, and suggests defaults from the
   teacher's preferences.
4. **Output in CQS formats.** Anything bound for Canvas is a `.qmd` / `.json` file that CQS can
   sync and `cqs check` can validate.
5. **Every claim traceable to a source.** Generated material cites the recording (date plus
   timestamp) or the compendium section it came from.
6. **Checkable rules live in scripts, not just in prose.** Rules that a script can check
   (schema, length balance, decimal comma) get a validator, because prose rules drift over
   time. That happened with the rule that the correct answer must not be the longest.
7. **Course language for the output, English for the tool docs.** Skills are written in
   English; what they produce follows the course (often Swedish, with the decimal comma).
8. **Each tool prepares its own sources.** How a transcript should be cleaned depends on what it
   is for, so a tool carries its own reading spec. It does not rely on a shared "cleaned
   transcript", and it never rewrites the source files.
9. **The teacher's feedback becomes rules.** Each tool keeps a feedback log: the teacher's
   comments verbatim, each generalised into a rule, with a status. Rules change in a deliberate
   improvement pass, not silently during normal work. The log is private (see above).
10. **Fit to publish.** Everything in this repository could be made public: examples are
    invented, and course material, exam questions, student data and secrets never enter it.

## Roadmap

Ideas for further skills and tools, open-ended:

1. **Assignment writing**: how to write good project descriptions and other assignments.
2. **Course development**: the teacher's own improvement ideas together with the students'
   course evaluation, turned into concrete changes for the next run.
3. **Figures for mechanics, strength of materials and FEM**: Python with pre-made building
   blocks and colour schemes, for consistent, good-looking figures. (Software: its own
   repository.) A first customer: course-quiz's figure candidates.

Also possible, not yet discussed: **oral exam support** (a question bank or assessment support)
and **exam scheduling**.

Natural links between them: compendium-companion (a skill since 2026-11-24) helps write the
chapters that course-quiz reads, and works through the corrections course-quiz lists for them;
the figure tool serves both the compendia and the quizzes; lecture-videos (a skill since
2026-11-02) publishes the recordings that pytranscribe transcribes, with titles and chapters from
those transcripts.

**Things to fix:** many quiz questions, especially in strength of materials, would be clearer
with a figure. That waits for the figure tool. Until then, course-quiz marks figure candidates
in each quiz's review sheet ("Figur skulle hjälpa: ja — …"), so the figure tool has a ready list
to start from. The quiz format already supports images, through CanvasQuartoSync's rich
`::: {.answer}` blocks and images in the question text.

## Repository layout

```
TeachSkills/
├── README.md  CLAUDE.md  CHANGELOG.md  LICENSE
├── install.ps1  install.sh      install or update the skills; write local-config.json
├── docs/                        the design of the toolkit as a whole
├── shared/                      code several skills use (copied in at install): cqs_pages.py
└── skills/                      one self-contained folder per skill
    ├── course-quiz/
    │   ├── README.md            what the skill does, for people
    │   ├── SKILL.md             what Claude follows
    │   ├── CHANGELOG.md         the skill's versions (tags course-quiz-vX.Y.Z)
    │   ├── DESIGN.md            decisions, verification, checks (not installed)
    │   ├── reference/  examples/  scripts/  feedback/
    │   └── evals/               trial requests (not installed)
    ├── lecture-videos/          the same layout
    ├── whiteboard-walkthrough/  the same layout, plus fonts/ (the code font) and shared.txt
    ├── compendium-companion/    the same layout
    ├── screencast-chapter/      the same layout
    ├── assignment-writer/       planned (README only)
    └── course-development/      planned (README only)
```

Everything that belongs to one skill lives in its folder, so a skill can be read, versioned,
installed, or moved to a repository of its own as one unit.

Developing the skills: see [CLAUDE.md](CLAUDE.md).

## Licence

MIT: see [LICENSE](LICENSE). One exception: the code font in
[skills/whiteboard-walkthrough/fonts/](skills/whiteboard-walkthrough/fonts/), Latin Modern Mono,
keeps its own licence, the GUST Font License, which is in that folder.
