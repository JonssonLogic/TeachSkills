# course-quiz: design

Why [course-quiz](README.md) works the way it does: the decisions, how the standards were
calibrated, how the skill was verified, and the checks to run after a change. This file is for
developers; the installers leave it out.

**Goal:** turn recorded lectures and course compendia into Canvas quizzes that test
understanding and engineering judgment. The teacher decides *what* is tested; the skill does the
writing and checking.

**Status (2026-10-11):** version 1.0.0. The scripts and examples are tested, and one round of
trial runs on real course material is done (below). The skill has not yet produced a quiz for a
live course.

**Status (2026-12-07):** version 1.0.1. In use since October 2026: the skill has made the practice
quizzes, a practice exam and the exam for a live course. What that use taught is in the
developer's private feedback log, waiting for the next improvement pass.

## How it was calibrated

The standards were derived from a teacher's real quizzes in two engineering courses: an
application-level course in FE analysis and an introductory course built on a compendium. The
material covered practice quizzes, exams, re-exams and practice exams, the drafts behind them,
and the teacher's review comments. None of it is in this repository; the examples here are
invented and make the same points.

## Decisions

| Topic | Decision |
|---|---|
| Generality | **Generic.** No course is hard-coded. The skill asks for course context each run (subject, language, level, terminology, the tool whose operation must not become the subject, literature, Canvas settings), with defaults from the teacher's `preferences.md`. |
| Sources | pytranscribe output (timestamped), cleaned transcripts (headings, no timestamps), compendium or book chapters. Not slides. |
| Source preparation | The skill has **its own** reading spec (`reference/sources.md`), because cleanup depends on the purpose. It cleans while reading and never rewrites the source files. |
| Workflow | **Key points first.** An exhaustive, granular, numbered list per source, never summarised or merged. The teacher strikes what they don't want. Questions are written only for approved points. |
| Key-point storage | One `<source>.keypoints.md` next to each source. Stable IDs (`2026-09-08a-07`), a status per point (`proposed` / `approved` / `struck`), a source anchor with a short quote, and a `used:` record per deliverable. |
| Two-step selection | **Reviewing, once per source:** a review page, Behåll / Stryk per point, stored as the point's status. **Composing, every quiz:** a compose page over the approved points, with usage history and the skill's ★ suggestion; Ta med / Valfri / Inte nu steers that quiz only and is not stored. If the teacher changes nothing, the suggestion stands. On both pages the teacher pastes the copied choices into the chat. |
| Question count | The quiz size: the cap for practice quizzes (default 20), the teacher's number for exams. |
| Errors in the sources | Flagged on the key point. A lecture point may be used, built on the correct fact. Compendium errors are listed for the teacher to fix ("Att rätta i kompendiet"). |
| Terms | Software-neutral terms first, the software name in parentheses; phenomena named with their proper term. |
| Option length | Variation across the quiz (the correct option sometimes longest, sometimes shortest, sometimes in between), not uniform lengths. |
| Format | **New Quizzes `.qmd`** (`type: new_quiz`) for CanvasQuartoSync. |
| Practice gradebook | Default **hidden**: `hide_in_gradebook: true` and `points_possible="0"` on every question. Students see right/wrong per question but no score. A teacher can change the default in `preferences.md`. |
| Quiz description | `canvas.instructions`, which is New Quizzes' "Instructions". It is sent as raw HTML, so simple HTML only. Recording dates plus headlines and generic tips; no "what you need to know" list. |
| Feedback | Practice deliverables: on each wrong option, a pointer to the **recording** (date plus timestamp, or section heading) and to the **compendium or book section**. It says where to look and never states the answer. Exams get no feedback. |
| Book pointers | A file is available: section from the file. Paper book with a chapter overview from the teacher: chapter from the overview. Paper book without an overview: **left out**. |
| Deliverables | Practice quizzes, exam, practice exam, re-exams. |
| Practice exam | **All new questions**, overlapping neither the practice quizzes nor the exam. Checked with `check_quiz.py --against`. |
| Re-exam | **Fresh draw** from the whole approved pool (`keypoints.py draw` with a new seed); new questions. |
| Notation | Personal: the teacher's `preferences.md` sets the decimal format and whether division is always written as a fraction, and the validator checks what it sets. |
| Feedback log | Every teacher comment (on questions, key points, pages, process) goes into the teacher's private log: verbatim words, the question excerpt, the verdict, the layer (core or personal), a generalised rule, and a status (pending / reinforces / adopted / rejected / merged). Rules change only in an improvement pass the teacher asks for. |
| Two layers | The core (this folder) and the teacher's own `preferences.md` and log (private). A teacher's improvement pass changes only their preferences; the developer changes the core. See the [toolkit design](../../docs/toolkit-design.md). |
| Never sync | The skill writes and validates files; the teacher runs `cqs sync`. |
| Running the scripts | Each script declares its dependencies inline (a `# /// script` block, PEP 723) and is run with `uv run`, which builds and caches an environment on first use. Plain `python` works too when the dependencies are installed. No venv in the skill folder: the installers replace that folder on every update, and the interpreter path would differ per operating system. `keypoints.py` uses only the standard library; `check_quiz.py` needs PyYAML, to read the YAML the way CanvasQuartoSync does. |

## What the calibration quizzes taught

- **The teacher's last-minute edits were about precision**: "is" became "depends on", a model was
  named by its element type, a scenario gained where the hole is and where the load acts, and a
  wrong compound word was corrected. These became question-standards.md, section 6.
- **Exam settings are deployment details** that change per sitting: a time window rather than a
  time limit, one question at a time, the pass mark in the description. Pass marks differ per
  course, so the skill always asks.
- **The description text drifted from the settings**: a draft said 120 minutes against a setting
  of 180. The validator now compares minutes and question counts.
- **Re-exams were identical copies of the exam.** That motivated the fresh-draw rule.
- **Courses run at different levels**, so the skill asks for the level instead of assuming one.
- **The older quizzes are the anti-pattern**: throwaway distractors, a correct option 2–3 times
  longer than the others, section references in the stem.
- **Terminology is course-specific**, so glossaries and the teacher's preferences are an input.

## Why the validator exists

The rules had been written down in prose, and prose rules drift. Run on the calibration quizzes,
`check_quiz.py` found every known regression:
- the correct option was the longest in 85 % of the questions of one exam, and in every question
  of one practice quiz;
- after that was pointed out, one quiz overcorrected: the correct option became the shortest in
  11 of 14 questions;
- a decimal point instead of the decimal comma in three quizzes;
- description text that disagreed with the settings;
- a content slip, and questions about operating the software.

Fixing the old quizzes was not part of the skill.

## Verification

- **`check_quiz.py`** found every known regression in the calibration quizzes. A deliberately
  broken quiz triggered all its error checks (points on a hidden quiz, a question worth points,
  a duplicate question name, an answer continued on a second line, two correct options, two
  identical options) and every warning type.
- **The example practice quiz** passes `check_quiz.py` with no warnings, and passes `cqs check`
  (CQS 0.12.0) in a throwaway course as a valid `new_quiz`.
- **`keypoints.py`** was run through summary, list, set (including refusing an unknown number
  without writing anything), use, draw (proportional, reproducible with a seed), both pages and
  apply.
- **A Canvas test course** (2026-10-10). Two quizzes were synced with `cqs sync --only` and read
  back through the API:
  - The practice settings were stored as intended: hidden from the gradebook, 0-point items,
    unlimited attempts keeping the highest score, a time limit in seconds, correctness and
    feedback shown but not the answers, the HTML instructions intact, per-option feedback.
  - So were the exam settings: one question at a time, a single attempt, points only
    afterwards, and dates across a daylight-saving change.
  - One trap was found and fixed: **an exam synced without `points:` gets no points total** on
    its Canvas assignment, even with 1-point questions. The skeleton now includes `points:`, and
    the validator warns when it is missing.
  - The teacher confirmed the student view in the New Quizzes preview.

## Trial runs (2026-10-10/11)

Three realistic requests were run, each with and without the skill, on copies of real course
material. They were graded by script and reviewed by the teacher. The requests are now generic
in [evals/evals.json](evals/evals.json).

| Request | With the skill | Without |
|---|---|---|
| 1. Practice quiz from two lecture transcripts | 12/12 | 5/12 |
| 2. Fundamentals quiz from a compendium chapter | 11/11 | 5/11 |
| 3. Review and rewrite of an old quiz | 12/12 | 12/12 (the baseline found the CQS docs) |

The skill costs about 60 % more tokens. The teacher's review led to:
- the rules on choosing a software function, software-neutral terms, naming phenomena, clear
  geometry, concrete question words and length variation;
- the figure candidates in the review sheet;
- splitting key-point selection into a review page and a compose page.

Further formal test rounds are not planned; the skill improves through the feedback log.

## Invented examples

Every example in this folder comes from one invented heat-transfer course: the lecture
2026-09-08, "Första termiska studien på en kylfläns". Its key points are in
`examples/example-lecture.keypoints.md`; the example quiz is built on five of them; the
annotated questions extend the same course. When adding examples, extend that course or invent
another, and never adapt a real question.

## Checks

Run these from the repository root after any change to this skill:

```
uv run skills/course-quiz/scripts/check_quiz.py skills/course-quiz/examples/practice-quiz-example.qmd --no-preferences --decimal comma --division frac
uv run skills/course-quiz/scripts/keypoints.py summary skills/course-quiz/examples
```

- The example quiz must show 0 errors and 0 warnings.
- After a change to `check_quiz.py`: also test it on a quiz that breaks the rule you touched,
  and on one that follows it, in a scratch folder outside the repository.
- After a change to the example quiz: also run `cqs check` on it in a throwaway course
  (`cqs init <scratch folder>`, copy the file into a module folder there, run `cqs check`).

## Layout

```
skills/course-quiz/
├── README.md                         what the skill does, for people
├── SKILL.md                          workflow, rules, the teacher's stops, review sheet, improvement pass
├── CHANGELOG.md
├── DESIGN.md                         this file (not installed)
├── reference/
│   ├── sources.md                    reading each source kind; keep/drop; repair; book pointers
│   ├── key-points.md                 exhaustive extraction; file format; IDs; step 1, the review page
│   ├── question-standards.md         stems, distractors, length, precision, quiz-level, feedback, level
│   ├── deliverables.md               step 2, the compose page; practice quiz, exam, practice exam, re-exam
│   ├── feedback.md                   the two layers; logging; the improvement passes
│   └── canvas-format.md              New Quizzes skeletons, CQS's silent parser traps, validation
├── feedback/
│   ├── preferences.template.md       starting point for a teacher's preferences.md
│   └── feedback-log.template.md      starting point for a teacher's feedback log
├── examples/
│   ├── annotated-questions.md        worked examples with misconceptions named; anti-examples
│   ├── example-lecture.keypoints.md  43 key points from one (invented) lecture, after review
│   └── practice-quiz-example.qmd     complete practice quiz; passes both validators
├── scripts/
│   ├── check_quiz.py                 validator; reads its settings from preferences.md
│   └── keypoints.py                  pages / apply / summary / list / set / use / draw
└── evals/                            trial requests and expectations (not installed)
```

## Change history

- 2026-10-11: the repository was set up. The teacher's own conventions (notation, the gradebook
  default, question names, the wording of pointers and instructions) moved to the personal
  layer; `check_quiz.py` reads its settings from `preferences.md`. All examples were replaced
  with invented ones. The scripts declare their dependencies inline and are run with `uv run`.
