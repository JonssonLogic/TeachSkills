# Changelog: course-quiz

Releases are tagged `course-quiz-vX.Y.Z` in the TeachSkills repository.

## 1.0.1 — 2026-12-07

- `reference/canvas-format.md`: the example exam's instructions are written in the example's own
  words; one sentence followed a real exam description too closely.
- `README.md`: the status says the skill is in use (since October 2026), and that it is written
  with AI.

## 1.0.0 — 2026-10-11

The first version in the TeachSkills repository. The skill was developed and tested earlier
under the working name "Lärarverktyg".

- Workflow: key points once per source (review page: Behåll / Stryk), a compose page for every
  quiz (Ta med / Valfri / Inte nu), questions whose distractors are named misconceptions,
  self-review and validation, a review sheet, and a stop for the teacher at each decision.
- Deliverables: practice quiz, exam, practice exam and re-exam, as New Quizzes `.qmd` files for
  CanvasQuartoSync. The skill never syncs.
- `check_quiz.py`: structure, CanvasQuartoSync's silent parser traps, settings, the length
  pattern across a quiz, number format, division written as fractions, lecture references,
  tool-operation stems, software names outside parentheses, reuse of earlier questions.
- `keypoints.py`: review and compose pages, apply, summary, list, set, use, draw.
- Both scripts declare their dependencies inline (PEP 723) and are run with `uv run`; plain
  `python` works too (Python 3.9+, and PyYAML for the validator).
- Two layers: the teacher's own `preferences.md` and `feedback-log.md` live outside the skill,
  found through `local-config.json`, and the teacher's improvement pass changes only the
  preferences. `check_quiz.py` reads its settings (`decimal`, `division`, `practice_hidden`,
  `cap`) from the preferences; the decimal-comma and fraction checks are off by default.
- All examples are invented (an invented heat-transfer course); none come from real courses.
