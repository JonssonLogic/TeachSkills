# course-quiz

Turns lecture transcripts and course compendia into Canvas quizzes: practice quizzes, exams,
practice exams and re-exams, as New Quizzes `.qmd` files for CanvasQuartoSync. One of the
[TeachSkills](../../README.md) skills, written with AI ([how](../../README.md#made-with-ai)).

**Status:** 1.0.1 ([CHANGELOG.md](CHANGELOG.md)). Tested in trial runs, and in use since
October 2026: it has made the practice quizzes, a practice exam and the exam for a live course.

## What it does

The teacher decides what is tested; the skill does the volume:

```
recording (.mp4)
  └─ pytranscribe ──► transcript (.transcript.md, timestamped)
                          │      + compendium / book chapters
                          ▼
                     course-quiz
                       1. key points, once per source     ◄── teacher reviews: Behåll / Stryk
                       2. compose each quiz from the pool ◄── teacher: Ta med / Valfri / Inte nu
                       3. questions + automatic checks (own validator + cqs check)
                       4. draft + review sheet            ◄── teacher reviews the draft
                          │
                          ▼
                     quiz .qmd files in the CQS course folder
                          │
                          ▼  teacher reviews and runs the sync (never the AI)
                       Canvas
```

- Questions test understanding and engineering judgment, not recall or how to operate a tool.
- Four options per question; every distractor is a misconception that can be named.
- Practice quizzes get feedback on each wrong option that says where to look (the recording's
  date and time, or the compendium section), never what is right.
- Two validators check every quiz: the skill's own `check_quiz.py`, and CanvasQuartoSync's
  `cqs check`.
- It never syncs to Canvas.

## Using it

Install TeachSkills (see the [main README](../../README.md#installing)), open Claude Code in a
course folder and ask in your own words, for example "Gör ett övningsquiz från föreläsningarna
2026-09-08" or "Granska det här quizzet".

Your comments on the questions go into your private feedback log. Saying "förbättra skillen
utifrån feedbackloggen" turns them into rules in your private `preferences.md`, which the skill
applies on top of its own rules.

Needs [uv](https://docs.astral.sh/uv/), which runs the scripts and provides their dependencies
(or else Python 3.9+ with PyYAML), and CanvasQuartoSync (`cqs`) for the second check.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | the instructions Claude follows |
| `reference/` | the detailed rules: sources, key points, question standards, deliverables, feedback, the Canvas format |
| `examples/` | invented worked examples: annotated questions, a key-point list, a complete quiz |
| `scripts/` | `check_quiz.py` (the validator) and `keypoints.py` (key-point files and the review and compose pages) |
| `feedback/` | templates for the teacher's private `preferences.md` and feedback log |
| `CHANGELOG.md` | the versions |
| `DESIGN.md` | why the skill works the way it does (for developers; not installed) |
| `evals/` | trial requests and what a good run must achieve (for developers; not installed) |
