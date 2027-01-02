# Changelog

Changes to the repository as a whole: structure, installers, shared code and docs. Each skill
keeps its own changelog in its folder, e.g.
[skills/course-quiz/CHANGELOG.md](skills/course-quiz/CHANGELOG.md).

## 2026-12-22

- New skill: screencast-chapter 0.1.0 (a screen recording of software work → a Quarto chapter,
  with every value read from a frame and composite figures of the cropped dialogs and the zoomed
  model).
- `README.md`: the skill's row and the layout. `docs/toolkit-design.md`: where it lives, and why.

## 2026-12-07

A review before the repository goes public.
- Checked: every file in every commit, for personal data, local paths, Canvas ids, YouTube ids,
  secrets and course codes, and for word runs shared with real course material and the private
  files (transcripts, quizzes, worked examples, compendia, feedback logs, preferences). One
  example sentence was too close to a real exam description and was rewritten (course-quiz
  1.0.1).
- `README.md`: a "Made with AI" section; what a skill is and whom these were built for; the
  skills' status (all four are in use) and versions; a link to pytranscribe's repository, now
  public.
- Each built skill's `README.md` points to the AI disclosure and gives its current status; the
  `DESIGN.md` files record the live use.
- `LICENSE`: the MIT licence. The code font in whiteboard-walkthrough keeps its GUST Font
  License. `README.md`, `CLAUDE.md` and `docs/toolkit-design.md` list it among the root files.
- The missing release tag `course-quiz-v1.0.0` is added, on the commit that released it.

## 2026-11-24

- New skill: compendium-companion 0.1.0 (sources → a Quarto compendium written section by section,
  with the teacher approving each; the project's working files named in the main file's
  `compendium:` block; a script for the checks, the render and the PDF's line breaks).
- `README.md`: the skill's row, the layout, and the roadmap (the compendium companion is done; the
  figure library is now item 3). `docs/toolkit-design.md`: where compendium writing lives, and why
  source conversion and figure drawing are not part of it.

## 2026-11-13

- compendium-companion (planned): a `DESIGN.md` with the decisions and lessons so far from writing a
  compendium with a teacher, section by section: the workflow and its three working files, sources
  and citations, writing for the reader, language, terminology, figures and cross-references, the
  teacher's own conventions, and candidate checks for a script. The skill's README points to it, and
  the repository layout in `README.md` says so.

## 2026-11-12

- New skill: whiteboard-walkthrough 0.1.0 (a worked example solved on the whiteboard while
  recording → a PDF walkthrough with the LaTeX look, and a board-to-code companion → links on the
  course's schedule page).
- The first shared module, `shared/cqs_pages.py`: copying a file into a CanvasQuartoSync
  course's `files/` folder under a link-safe name, checking a schedule page (weekdays and weeks
  against the dates, local links), adding a column to every week table, putting a link in a day
  row's cell. Standard library only, with its checks in `shared/test_cqs_pages.py` (not
  installed). whiteboard-walkthrough uses it through `shared.txt`; lecture-videos switches at its
  next change. `shared/README.md` describes it.
- `.gitignore`: the invented course file in a skill's `evals/files/` is kept; the figures and
  PDFs that whiteboard-walkthrough's example writes when run in place are not.
- `.gitattributes`: `.otf` fonts are binary (whiteboard-walkthrough ships one).
- `README.md` and `docs/toolkit-design.md`: whiteboard-walkthrough specified, then built.
- Installers: a skill installed for the first time takes the private folder recorded by the
  TeachSkills skills already installed. Before, a new skill installed alone (`-Skill`, or a name
  to `install.sh`) fell back to `~/.claude/teachskills`, away from the teacher's files.

## 2026-11-02

- New skill: lecture-videos 0.1.0 (recordings → unlisted YouTube videos in the course playlist →
  links on the module's Canvas page).
- `docs/toolkit-design.md`: uploading and linking recorded lectures is a skill here, not its own
  repository or a CQS feature (an exception to the rule for tools with credentials, with the
  reason); the roadmap item in the README is done.
- `shared/README.md`: the review pages' shell is the first candidate for shared code, now that
  two skills have such a page.
- `.gitignore`: OAuth client files, sign-in tokens, course files and review pages, as a safety
  net.

## 2026-10-11

- The repository was set up from the toolkit's first working copy (then called
  "Lärarverktyg"), now named TeachSkills.
- `install.ps1` (Windows) and `install.sh` (macOS, Linux, Git Bash): install or update the
  skills in `~/.claude/skills/`, write each installed skill's `local-config.json`, and create
  the teacher's private files from templates when they are missing. At the end they check that
  the scripts can run: uv, or else Python 3.9+ with the packages the scripts declare.
- Python scripts declare their dependencies inline (PEP 723) and are run with `uv run`; no
  virtual environments are set up at install time.
- One self-contained folder per skill under `skills/`; the root holds only what all skills
  share.
- `docs/toolkit-design.md`: how the tools are split into repositories, the conventions, the
  two layers (core and personal), and installation.
- `shared/` for code that several skills use (empty so far).
- Planned skills, each a README for now: assignment-writer, course-development,
  compendium-companion.
- First skill: course-quiz 1.0.0.
