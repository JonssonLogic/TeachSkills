# CLAUDE.md

This repository is TeachSkills, a collection of Claude Code skills for university teaching
admin. README.md says what the skills are; docs/toolkit-design.md says how the repository is
organised. The developer is also a teacher who uses the skills.

## The rule above all: everything committed must be fit to publish

The GitHub repository is private for now, but it is developed as if it were public, so that
making it public is just a switch. Nothing written into this repository may contain:
- material from a real course: questions, key points, transcripts, compendium text, course
  names, file names, lecture dates;
- exam questions or fragments of them;
- a teacher's verbatim feedback (quotes stay in the private feedback log);
- local paths, Canvas course ids or domains, tokens or other secrets;
- student data of any kind.

Examples are **invented**. A skill's `DESIGN.md` says which invented material its examples come
from; extend that, or invent new material, rather than adapting a real question.

## One folder per skill

Everything that belongs to one skill lives in `skills/<skill>/`, so the skill can be read,
versioned, installed, or moved to a repository of its own as one unit:

| File or folder | What it is | Installed? |
|---|---|---|
| `SKILL.md` | what Claude follows; a folder without one is a planned skill | yes |
| `README.md` | what the skill does, for people | yes |
| `CHANGELOG.md` | the skill's versions | yes |
| `reference/`, `examples/`, `scripts/`, `feedback/` (templates) | what `SKILL.md` uses | yes |
| `DESIGN.md` | decisions, verification, the invented material, and the **checks** to run after a change | no |
| `evals/` | trial requests and expectations | no |

The repository root holds only what all skills share: `README.md`, this file, `CHANGELOG.md`
(the repository's own changes: structure, installers, shared code, docs), `LICENSE` (MIT), the
installers, `docs/` (the toolkit as a whole) and `shared/` (code several skills use, copied
into skills by the installers; see `shared/README.md`). Don't put one skill's material at the root.

## The developer's private files

They live outside the repository, in the folder named `private_dir` in
`~/.claude/skills/<skill>/local-config.json` (default `~/.claude/teachskills/`), one subfolder per
skill: `preferences.md`, `feedback-log.md`, and for course-quiz also `design-history.md` (the
course-specific notes). Read them when a task needs them (the improvement pass below), but
never copy their content into the repository.

## Conventions

- Skill docs are in English; examples of output are in the course language (Swedish in the
  current examples). Match the style of the existing reference files: short sections, rules
  written as instructions, tables for choices.
- A rule that a script can check gets a check in the script, not only prose.
- Python scripts declare their dependencies in a `# /// script` block at the top (PEP 723),
  require Python 3.9 or newer, and are run with `uv run` (in docs, `SKILL.md` and checks). Keep
  them runnable with plain `python` too. Prefer the standard library; when a script needs a
  package, add it to the block, and the installers' check picks it up.
- A teacher's own conventions (notation, naming, wording, defaults) belong in their
  `preferences.md`, not in the core. The core holds what helps every teacher.
- `install.ps1` stays pure ASCII: Windows PowerShell 5.1 reads a file without a BOM as ANSI.
- `install.sh` stays compatible with bash 3.2 (macOS) and keeps LF line endings
  (`.gitattributes`).
- Commit only when the teacher asks, and never push unless asked.

## Checks

After changing a skill, run the checks in the "Checks" section of its `DESIGN.md`. After
changing an installer, run it into scratch folders outside the repository (`-SkillsDir` and
`-PrivateDir`, or `--skills-dir` and `--private-dir`), never into the real `~/.claude/skills`.
Before committing, read the diff for anything that is not fit to publish.

## Releasing a skill

1. Add an entry at the top of the skill's `CHANGELOG.md` (`## X.Y.Z — YYYY-MM-DD`): a patch
   for fixes and wording, a minor version for new rules or checks, a major version for a
   changed workflow or file format.
2. When a design decision changed, add a dated line to the skill's `DESIGN.md`.
3. Commit when the teacher asks. A release is tagged `<skill>-vX.Y.Z`.
4. Run the installer (`.\install.ps1`, or `bash install.sh`) so the installed copy matches.

## Improving a skill from the feedback (the developer's pass)

When the teacher asks for "förbättra skillen utifrån feedbackloggen" here in the repository:
1. Read the skill's private feedback log (the path is in `local-config.json`). Collect the
   `pending` and `reinforces` entries, plus suggestions from GitHub issues if the teacher points
   to them.
2. Sort them by layer:
   - `personal`: propose changes to the teacher's private `preferences.md`;
   - `core`: propose changes to the skill's folder: rule text in `reference/`, an **invented**
     example in `examples/`, a check in `scripts/`. Generalise the lesson; never carry over the
     quote or the real question.
3. Show the proposal as a short list, and apply what the teacher accepts. A rule that comes up
   while working on a compendium or a course is handled the same way: propose it and wait for a
   yes before adding it to a skill.
4. In the private log, mark each entry `adopted` (with `adopted in`) or `rejected` (with
   `reason`).
5. Run the skill's checks, update its changelog, and put any course-specific notes in the
   private `design-history.md`.

## Adding a skill

1. Create `skills/<name>/` with a `SKILL.md` (the skill-creator skill helps), a `README.md`, a
   `CHANGELOG.md` starting at `0.1.0`, and a `DESIGN.md` with at least the invented material and
   the checks. Add `reference/`, `scripts/` and `examples/` as needed. If the skill keeps a
   personal layer, add `feedback/preferences.template.md` and `feedback/feedback-log.template.md`;
   the installers create the teacher's files from them.
2. Update the skill's row in the table in the root `README.md` (a planned skill already has a
   folder with a README; replace that README).
3. The installers pick the skill up by themselves: every folder in `skills/` that has a
   `SKILL.md`.
