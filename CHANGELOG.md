# Changelog

Changes to the repository as a whole: structure, installers, shared code and docs. Each skill
keeps its own changelog in its folder, e.g.
[skills/course-quiz/CHANGELOG.md](skills/course-quiz/CHANGELOG.md).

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
