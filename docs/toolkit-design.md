# Toolkit design

This document covers how TeachSkills fits with the other tools, the conventions every skill
follows, and how the shared core and each teacher's private files fit together. The principles
themselves are in the [README](../README.md#principles).

## One repository for skills, one per software tool

Decided 2026-10-11: one repository for the teaching **skills** (this one), and a separate
repository for each tool that is real **software**. CanvasQuartoSync already follows this
pattern: it is software with its own repository, and it ships a skill (`canvas-content`) that
teaches Claude to use it.

A tool gets its own repository if any of these hold:
- it has its own dependencies or installer (Python packages, ML models, Node);
- it is useful without Claude, from the command line or as a library;
- it talks to an external service with credentials (Canvas, a video platform);
- it is released on its own schedule, or others would use it on its own.

Everything else is a skill folder here. Each software repository ships its own thin skill,
versioned together with the tool.

One exception, decided 2026-11-02: **lecture-videos** is a skill here although its script talks
to YouTube with credentials. The API part is one small script that serves only this skill, and
most of the work is judgment (titles, descriptions, Canvas rows). It moves to its own repository
if the script grows into software, for example other video platforms or use without Claude.

```
GitHub
├── CanvasQuartoSync        software (exists)   course ⇄ Canvas, ships its skill
├── pytranscribe            software (exists)   recordings → transcripts, ships its skill
├── TeachSkills             skills (this repo)  one repo, one install script
│   ├── skills/course-quiz/              one self-contained folder per skill
│   ├── skills/lecture-videos/           recordings → YouTube playlist → Canvas page (its script uses the YouTube API)
│   ├── skills/whiteboard-walkthrough/   whiteboard + recording → PDF walkthrough → Canvas schedule page
│   ├── skills/compendium-companion/     sources → a Quarto compendium, section by section, with its working files
│   ├── skills/screencast-chapter/       screen recording of software work → a Quarto chapter with cropped, zoomed dialogs
│   ├── skills/assignment-writer/        project descriptions and other assignments (planned)
│   ├── skills/course-development/       the teacher's ideas + course evaluations (planned)
│   ├── shared/                          code several skills use (cqs_pages.py: CQS files and schedule pages)
│   └── docs/  install.ps1  install.sh  CHANGELOG.md  LICENSE   what all skills share
└── <figure library>        software (later)    Python package: building blocks + colour schemes, plus its skill
```

| Tool idea | Where | Why |
|---|---|---|
| Quizzes, assignments, course development, compendium companion, oral exam | skills here | instructions plus small scripts; they share principles and conventions |
| Figures for mechanics, strength of materials and FEM | its own repository | a real Python library, useful without Claude, from the compendia and the quizzes |
| Uploading and linking recorded lectures | a skill here: lecture-videos (decided 2026-11-02; first planned as its own repository) | the YouTube client is one small script; the rest is judgment, and linking is editing CQS pages, not a CQS feature |
| Walkthroughs of recorded whiteboard work | a skill here: whiteboard-walkthrough (specified and built 2026-11-11, own skill rather than part of lecture-videos) | the work is reading and writing; it connects to lecture-videos through its course file, shares the Canvas page helpers with it (`shared/cqs_pages.py`), and its mechanics figures come from MechanicsKit, a separate package |
| Writing compendia | a skill here: compendium-companion (built 2026-11-21 from the lessons of writing one) | the work is reading, writing and judgment; its script checks the Quarto source and the PDF. Converting PDF sources to text, and drawing figures, are left to other tools: a converter with its own models, or a figure library, is software for a repository of its own |
| Chapters from screen recordings of software (SolidWorks, FEA, slicers) | a skill here: screencast-chapter (built 2026-12-22 from three hand-made chapters) | the work is reading, cropping and writing; its one script fetches the recording, cuts frames and figures and checks the chapter; transcription is pytranscribe's. It covers the recorded sessions in simulation software that whiteboard-walkthrough leaves out |
| Exam scheduling | a skill here | small, unless it grows into a program |

## Conventions

- **One repository, many skills, one folder per skill.** Everything that belongs to a skill
  lives in `skills/<skill>/`: `SKILL.md`, a `README.md` for people, its own `CHANGELOG.md`, a
  `DESIGN.md` (decisions, verification and checks), and its `reference/`, `examples/`,
  `scripts/`, `feedback/` templates and `evals/`. The root holds only what all skills share.
  Each skill is released on its own, with a tag such as `course-quiz-v1.2.0`. A skill that grows
  into software moves, folder and all, to its own repository.
- **Ready for a plugin.** `skills/<skill>/SKILL.md` is also the layout of a Claude Code plugin,
  so the repository can later become a plugin marketplace without moving anything.
- **Tools connect through file formats, not paths.** The pytranscribe transcript
  (`pytranscribe-md/1`), the key-point file (`*.keypoints.md`) and CQS's `.qmd` files are the
  contracts between tools. A skill checks whether a tool is installed (e.g. `cqs --version`)
  and falls back gracefully if it isn't.
- **Installed skills are self-contained.** Code several skills use is kept once in `shared/`,
  and the install script copies it into each skill that needs it
  ([shared/README.md](../shared/README.md)).
- **Scripts declare their own dependencies.** Each Python script has a `# /// script` block
  (PEP 723) with its Python version and packages, and is run with `uv run`, which builds and
  caches a matching environment on first use. No virtual environment is created at install
  time: the installers replace a skill's folder on every update, and a venv's interpreter path
  differs per operating system. Plain `python` still works when the packages are installed.
- **Private material is never in a tool repository** (next section).
- **Student data is handled with extra care.** Course evaluations and oral exam assessments
  contain personal data and belong only in private course folders, never in a tool repository
  or a feedback log.
- **A plugin is a possible later step.** If colleagues start using the tools, this repository
  can also become a Claude Code plugin marketplace (see "Ready for a plugin" above).

## Public by design

The repository may be private on GitHub, but it is developed as if it were public. Everything
committed must be fit to publish from the first commit, so making it public is just a switch.
That means:
- **all examples are invented and generic**, never taken from a real course;
- no exam questions or fragments of them, and no verbatim quotes from a teacher's feedback;
- no course names, lecture dates, Canvas ids or domains, and no local paths;
- no secrets (Canvas tokens, OAuth client files, sign-in tokens) and no student data.

Private material lives in two places:
- **the teacher's private folder** (default `~/.claude/teachskills/`, or for example a folder in
  Dropbox): every skill's `preferences.md` and feedback log;
- **the course folders**, ideally one private repository per course, which CQS supports: the
  transcripts, key-point files, quizzes and exams.

## Two layers: the core and the teacher's own

Decided 2026-10-11. Each skill is shared, so its rules live in two layers:

| | Core | Personal |
|---|---|---|
| What | the general standards, scripts and invented examples | a `preferences.md` and a feedback log per skill |
| Where | this repository, installed into `~/.claude/skills/<skill>/` | the teacher's private folder, outside the installed skill, so it survives updates |
| Changed by | the developer, in this repository | the teacher's own improvement pass |

The skill applies a teacher's `preferences.md` on top of the core. Each teacher's improvement
pass changes only their own preferences. The developer's log entries are also marked `core` or
`personal`; core lessons are promoted into this repository with invented examples, and other
teachers can suggest core changes through issues.

## Installation

`install.ps1` (Windows) and `install.sh` (macOS, Linux, Git Bash) do the same thing. For each
skill folder with a `SKILL.md`, they:
1. replace the installed copy in `~/.claude/skills/<skill>/` with a fresh copy of the skill's
   folder (without the developer files `DESIGN.md` and `evals/`, and without Python caches),
   plus the shared code listed in the skill's `shared.txt`;
2. create the teacher's private files from the skill's `feedback/*.template.md` if they are
   missing; existing files are never overwritten;
3. write `local-config.json` into the installed copy:

```json
{
  "installed_by": "TeachSkills",
  "skill": "course-quiz",
  "version": "1.0.0",
  "repo": "C:/Users/me/code/TeachSkills",
  "commit": "1a2b3c4",
  "installed_at": "2026-10-11T20:15:00",
  "private_dir": "C:/Users/me/.claude/teachskills",
  "preferences": "C:/Users/me/.claude/teachskills/course-quiz/preferences.md",
  "feedback_log": "C:/Users/me/.claude/teachskills/course-quiz/feedback-log.md"
}
```

Last, the installers check that the scripts can run, and only report: if `uv` is on the PATH,
it provides everything; if not, they look for Python 3.9 or newer and name any package from the
scripts' `# /// script` blocks that it lacks.

The skill and its scripts read the private paths from `local-config.json`. Without one (running
straight from the repository), they fall back to `~/.claude/teachskills/<skill>/`.
`commit` ends in `+uncommitted` when the install came from a working tree with uncommitted
changes. A folder in the skills folder with the same name that was not installed from
TeachSkills is left alone, unless the script is run with `-Force` / `--force`.
