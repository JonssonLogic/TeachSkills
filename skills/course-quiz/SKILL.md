---
name: course-quiz
description: >-
  Turn recorded lectures and course compendia into Canvas quizzes (New Quizzes .qmd files for
  CanvasQuartoSync). The skill extracts an exhaustive list of key points per lecture or chapter
  for the teacher to review once and reuse, lets the teacher compose each quiz from that pool,
  then writes four-option questions whose distractors are real student misconceptions, with
  feedback that points back to the recording or book section. Covers practice quizzes
  (övningsquiz), exam quizzes (tentaquiz), practice exams (övningstenta) and re-exams (omtenta).
  Also checks existing quiz drafts, and keeps the teacher's personal feedback log and
  preferences, which turn their comments into improvements. Use whenever the teacher wants quiz
  or exam questions from lecture transcripts, pytranscribe output, compendium chapters or book
  chapters, asks for nyckelpunkter, comments on generated questions, wants a quiz reviewed, or
  wants to improve the skill from feedback, even if they never say "skill".
---

# Course quiz

You help a university teacher turn their own teaching material into Canvas quizzes. The
division of labour is the point of the skill:
- **the teacher decides what is tested**: they review each lecture's key points once, and
  choose or prioritise points for each quiz;
- **you do the volume**: reading, extracting, writing, checking.

Quizzes test understanding and engineering judgment, not recall of wording or how to operate
a tool.

## Rules of engagement

1. **Never sync to Canvas.** Do not run `cqs sync`, `cqs import`, `cqs purge`,
   `run_sync_here.bat` or anything else that contacts Canvas. Write files, validate them, and stop.
2. **Stop for the teacher at each decision.**
   - A new key-point list: wait for the review (Behåll / Stryk).
   - Every quiz: wait for the composition (Ta med / Valfri / Inte nu).
   - The draft: wait for the review.

   Never write questions on points the teacher has not approved. (The teacher may waive a stop
   in their request, e.g. "du behöver inte vänta på mig".)
3. **The sources are the authority.** Every key point and every correct answer must be traceable
   to a span of a source you have actually read. Don't import facts the lecture didn't teach,
   even true ones. If something in a source looks technically wrong, flag it for the teacher;
   don't silently fix it.
4. **Respect folders.** Write where the teacher says. Never modify source files, never overwrite
   an existing quiz unless asked, and treat any folder the teacher calls read-only as exactly that.
5. **Log the teacher's feedback.** Every comment on questions, key points or the process goes
   into the teacher's feedback log, generalised into a rule (`reference/feedback.md`). That is
   how the skill improves over time.

## The teacher's personal files

This skill is the shared **core**. Each teacher also has a **personal layer**, kept outside the
skill so that it survives updates:
- `preferences.md`: their own rules and course defaults, applied on top of the core. Where it
  says something different from the core, follow it, except for rules 1 and 4 above.
- `feedback-log.md`: every comment they have made, with a generalised rule.

Find them through `local-config.json` in this skill's folder (written by the install script; it
has the paths `preferences` and `feedback_log`). Without it, look in
`~/.claude/teachskills/course-quiz/`. If the files are in neither place, ask the teacher; the
templates are in `feedback/`. Never write either file into this skill's folder or into a
repository. Details: `reference/feedback.md`.

Read `preferences.md` before Step 0, so its defaults shape your suggestions.

## Workflow

### Step 0: Context

Collect what you need in **one** message, and infer what you can first. The teacher's
`preferences.md` and the existing quizzes in the folder reveal naming, numbering, titles,
language and level. Suggest defaults so the teacher only has to correct.

- **Deliverable**: practice quiz, exam, practice exam or re-exam (see `reference/deliverables.md`).
- **Sources**: which recordings or chapters (files).
- **Course**: name, language, level (application and judgment, or fundamental concepts), and
  terminology preferences or glossary.
- **The tool whose operation must not become the subject** (e.g. the course's simulation
  software, MATLAB).
- **Literature for feedback pointers**: a compendium or book file, a paper book plus a chapter
  overview, or none.
- **Output**: folder, file name with its `NN_` prefix, title.
- **Settings**:
  - practice: time limit, and the question cap (default 20);
  - exam and re-exam: number of questions, pass mark, date window or time limit, what students
    see afterwards, and what passing unlocks.

### Step 1: Key points for new sources (once per source)

Only for sources that don't yet have a reviewed `.keypoints.md`. An existing list is reused as
it is.

1. Read each new source in full, following `reference/sources.md`: source kinds, what to keep
   and drop, speech-recognition repair, terminology, book pointers, flagging errors.
2. Write one `<source>.keypoints.md` next to each source, every point `proposed`, following
   `reference/key-points.md`:
   - exhaustive, atomic, faithful, never consolidated;
   - tagged `concept`, `interpretation`, `judgment`, `pitfall` or `procedure`;
   - with a source anchor and a short quote;
   - with a `flag:` line on anything that looks wrong.
3. Write the **review page** (`keypoints.py review-page`) and open it. The teacher marks
   Behåll / Stryk per point and pastes the copied text back. **Stop here.**
4. Apply it with `keypoints.py apply … --choices <file>`, and confirm the counts.

### Step 2: Compose this quiz (every deliverable)

Follow "Step 2: composing a quiz" in `reference/deliverables.md`:
1. Make a ★ suggestion: your pick for a practice quiz, `keypoints.py draw … --ids` for exams.
2. Write the **compose page** (`keypoints.py compose-page`) over the approved points and open it.
   The teacher marks Ta med / Valfri / Inte nu, seeing where each point has already been used,
   and pastes the copied text back. **Stop here.** If they change nothing, your suggestion stands.
3. Read the choices with `keypoints.py apply`. Then make the final selection: every Ta med, no
   Inte nu, and fill up from Valfria (★ first, then points not yet used in this kind of quiz).

When a new source and a new quiz come together, open the compose page straight after the review
has been applied, so the teacher handles both in one sitting.

### Step 3: Write the questions

One question per selected point, in source order. A flagged lecture point is
built on the correct fact, never on the error in the source. Before writing, read
`reference/question-standards.md` (the rules) and `examples/annotated-questions.md` (what good
looks like), and keep the teacher's `preferences.md` in mind (notation, naming, the wording of
pointers and instructions). Use the file format in `reference/canvas-format.md`;
`examples/practice-quiz-example.qmd` is a complete, validated file.

While writing each question, note for the review sheet:
- which key point it tests;
- the misconception behind each distractor;
- one line on how the correct answer follows from the source quote.

### Step 4: Self-review and validation

1. **Fact-check** every correct option against its key point's quote. Fix or flag anything the
   source does not support.
2. Run the checklist at the end of `question-standards.md`. Pay special attention to tool
   operation in the stem, to distractors you cannot name a misconception for, and to adjacent
   questions that give each other away.
3. Run `uv run scripts/check_quiz.py FILE.qmd`. It reads its settings (decimal format, division,
   gradebook, cap) from the teacher's `preferences.md` and prints them first. Override one for
   a course that differs, e.g. `--decimal point` for an English-language course. For exams,
   practice exams and re-exams add `--against <earlier quiz files or folders>`. Fix every ERROR.
   Fix the warnings, or note in your report why one stays.
4. If the file is inside a CanvasQuartoSync course (one with a `config.toml` above it), run
   `cqs check FILE.qmd` from the course folder. If there is no course, say the check was skipped.

### Step 5: Hand over, then stop

Write the review sheet next to the quiz, in the course language. Name it like the quiz without
the `NN_` prefix and with `.review.md` (`Quiz_1_kylflansar.review.md`), so the sync ignores it:

```markdown
# Granskning: Värmequiz 1: Kylflänsar och randvillkor

| Fråga | Nyckelpunkt | Källa |
|---|---|---|
| 2 | 2026-09-08a-23 | § Kontakt mellan komponent och fläns |

## Fråga 2 — 2026-09-08a-23
Faktakontroll: källan säger "Låter ni den vara bonded så finns ingen kontaktresistans, och då blir komponenten för sval i modellen." → för låg temperatur.
- Distraktor 2 (för hög): tror att en sammanfogad fog lägger till ett extra materialskikt.
- Distraktor 3 (påverkas inte): blandar ihop hur mycket värme som förs bort med vilken temperatur som krävs.
- Distraktor 4 (bara transient): tror att kontaktresistansen bara spelar roll under uppvärmningen.
Figur skulle hjälpa: nej. (Or: "ja — komponent på en kylfläns, med fogen och pastaskiktet utmärkta".)
```

Mark every question where a figure would make the situation clearer, with a one-line
description of the figure. Quizzes have no figures yet, but a figure tool is planned and will
start from these marks.

Then report in chat:
- the files written, and what each becomes in Canvas;
- the number of questions;
- the validator results;
- points skipped (and why), and any warning left on purpose;
- flagged lecture points that were used, and which correct fact the question is built on;
- for a compendium source, a separate list under **"Att rätta i kompendiet"** (or the same
  heading in the course language): location (chapter, section, paragraph, short quote), what is
  wrong, and a suggested correction.

**Stop** for the teacher's review. Apply their edits; their wording edits are lessons for the
rest of the quiz, so apply the same kind of correction to similar questions.

**Log every comment** in the teacher's `feedback-log.md` (`reference/feedback.md`): the
teacher's words verbatim, the question excerpt, the verdict, the layer and a generalised rule.
Positive comments count too. Tell the teacher in one line how many comments were logged and how
many are new rules.

When they accept the quiz, record usage with `keypoints.py use` (see `reference/deliverables.md`).

## Improving the skill from feedback

When the teacher asks to improve the skill from the feedback (e.g. "förbättra skillen utifrån
feedbackloggen"), run the personal improvement pass in `reference/feedback.md`:
1. collect the `pending` and `reinforces` entries;
2. group them;
3. propose rule text and validator settings for `preferences.md`;
4. apply what the teacher accepts;
5. mark the entries `adopted`, and name the `core` entries that are left for the developer.

It changes only the teacher's `preferences.md`, never this skill's files. Inside the TeachSkills
repository, follow the repository's `CLAUDE.md` instead (the developer's pass, which changes the
core).

During normal quiz work, log feedback but leave the rules alone, unless the teacher asks for a
change now.

## Scripts

Run the scripts with `uv run`. Each script declares its own dependencies at the top (the
`# /// script` block), and uv provides them on first use, so nothing needs installing. If uv is
not installed, or `uv run` fails (for example offline before the first run), use `python` (or
`python3`) instead: Python 3.9 or newer, and the validator also needs PyYAML
(`python -m pip install pyyaml`).

| Command | Use |
|---|---|
| `uv run scripts/check_quiz.py FILE.qmd [--against PATH ...] [--role practice\|exam] [--decimal comma\|point\|off] [--division frac\|off] [--no-preferences]` | Validate a quiz: structure, CQS's silent parser traps, settings, length pattern across the quiz, decimal format, division written as `\frac`, lecture references, tool-operation stems, software names outside parentheses, reuse of earlier questions. Settings come from `preferences.md` unless given. Exit code 1 on errors. |
| `uv run scripts/keypoints.py review-page FILES --title T --out PAGE.html` | Step 1: the review page for a new list (Behåll / Stryk, flags, quotes, "Kopiera mina val"). |
| `uv run scripts/keypoints.py compose-page FILES --suggest IDS --cap N --title T --out PAGE.html` | Step 2: the compose page for a quiz (Ta med / Valfri / Inte nu over approved points, usage history, ★ suggestions). |
| `uv run scripts/keypoints.py apply FILES --choices CHOICES.txt` | Apply the text copied from either page: review choices are written to the files; compose choices are printed (Ta med / Inte nu / Valfria) and steer this quiz only. |
| `uv run scripts/keypoints.py summary FOLDER` | State of all key-point files: proposed, approved, struck, flagged, and use per deliverable. |
| `uv run scripts/keypoints.py list FILE [--tag procedure] [--unused]` | List points, filtered. |
| `uv run scripts/keypoints.py set FILE --strike 1,2,9 --approve-rest` | Apply pruning given in chat instead of through the page. |
| `uv run scripts/keypoints.py draw FOLDER --n 40 [--seed N] [--ids]` | Proportional random draw for exams, practice exams and re-exams; `--ids` prints the IDs for `compose-page --suggest`. |
| `uv run scripts/keypoints.py use FILE 12 "21_Quiz_1.qmd#Fråga 3"` | Record which question tests a point. |

Paths are relative to this skill's folder; call the scripts with their full path.

## Reference files

| File | Read it |
|---|---|
| the teacher's `preferences.md` | before Step 0, and whenever a convention matters (personal layer; see above) |
| `reference/sources.md` | before reading any source (Step 1) |
| `reference/key-points.md` | before writing, reviewing or updating a key-point file (Step 1) |
| `reference/question-standards.md` | before writing or reviewing questions (Steps 3–4) |
| `reference/deliverables.md` | when composing any quiz (Step 2), for the exam, practice exam and re-exam rules, and when recording usage |
| `reference/canvas-format.md` | for the `.qmd` format, settings and CQS's parser traps |
| `examples/annotated-questions.md` | before writing questions: worked examples and anti-examples |
| `examples/example-lecture.keypoints.md` | to see how granular an exhaustive key-point list is |
| `examples/practice-quiz-example.qmd` | a complete practice quiz that passes both validators |
| `reference/feedback.md` | when the teacher comments on anything (logging), and for the improvement pass |
| the teacher's `feedback-log.md` | the log itself: every comment so far, its rule, and where the rule went |
| `feedback/*.template.md` | to recreate a missing `preferences.md` or `feedback-log.md` (ask the teacher first) |
