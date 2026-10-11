# Canvas format (New Quizzes via CanvasQuartoSync)

Quizzes are `.qmd` files with `canvas.type: new_quiz`, synced to Canvas by CanvasQuartoSync
(`cqs`). If the course folder contains CQS's own `canvas-content` skill, it is the authority on
syntax. This file covers what the quiz skill needs, plus the traps found while building it.

**Never sync.** Do not run `cqs sync`, `cqs import`, `cqs purge`, `run_sync_here.bat` or
anything else that contacts Canvas. Write the files, validate them, and stop. Pushing to a live
course is always the teacher's call.

## Practice quiz (also used for the practice exam)

The skeleton shows the default: a practice quiz hidden from the gradebook. The teacher's
`preferences.md` can change the defaults.

```yaml
---
canvas:
  type: new_quiz
  title: "Värmequiz 1: Kylflänsar och randvillkor"
  published: true
  hide_in_gradebook: true        # out of the gradebook: every question must be 0 points
  omit_from_final_grade: true
  allowed_attempts: -1           # unlimited
  score_to_keep: highest         # Canvas requires it whenever attempts > 1
  shuffle_answers: true
  time_limit: 3600               # SECONDS on New Quizzes (3600 = 60 min); leave out for none
  result_view:
    restricted: true
    show_questions: true
    show_student_responses: true
    show_correctness: true       # right/wrong per question
    show_correct_answers: false  # never reveal the key on an unlimited-attempt quiz
    show_feedback: true          # needed for the source pointers to appear
  instructions: |
    <p>Det här övningsquizzet täcker materialet från följande inspelade föreläsningar:</p>
    <ul>
      <li><strong>2026-09-08</strong> — Första termiska studien på en kylfläns</li>
      <li><strong>2026-09-08</strong> — Kontaktresistans och transient uppvärmning</li>
    </ul>
    <p>Du har obegränsat antal försök. Två svarsalternativ kan ofta verka rimliga, så läs noga.
    Svarar du fel får du veta var i föreläsningen du kan repetera.</p>
---
```

Do not set `points:` on a hidden quiz: Canvas requires the quiz to be worth 0. That includes
the questions, which default to 1 point each, so every question carries `points_possible="0"`.

## Exam (also used for re-exams)

```yaml
---
canvas:
  type: new_quiz
  title: "Tenta-quiz i värmeöverföring"
  published: true
  points: 40                         # REQUIRED: the sum of the question points (see below)
  allowed_attempts: 1
  shuffle_answers: true
  one_question_at_a_time: true
  unlock_at: "2027-01-14T13:00:00"   # course-local time; no +01:00 offset (DST is handled)
  lock_at: "2027-01-14T16:05:00"
  result_view:                       # ask the teacher what students see afterwards
    restricted: true
    show_questions: false
    show_student_responses: false
    show_correctness: false
    show_correct_answers: false
    show_points_awarded: true
  instructions: |
    <p>Det här är den skarpa delen av examinationen. För godkänt krävs minst
    <strong>75 %</strong> rätt (30 av 40). Ett godkänt resultat ger tillträde till den muntliga delen.</p>
    <p>Tentan har 40 frågor och ett försök. Den är öppen 13.00–16.05.</p>
---
```

Exam questions use the default 1 point; leave `points_possible` out or set it to `1`.

**Always set `points:` on an exam, equal to the question total.** In a test course, an exam synced
without it got no points total on its Canvas assignment, even though every question was worth 1
point. Adding `points: 2` to that test exam fixed it.

## A question

```markdown
:::: {.question name="Fråga 2" points_possible="0"}

En komponent sitter fastskruvad på en kylfläns med ett tunt lager värmeledande pasta emellan.
I modellen är fogen mellan komponent och kylfläns perfekt sammanfogad (*Bonded*). Hur påverkar
det komponentens beräknade temperatur?

- [x] Den blir för låg, eftersom fogens kontaktresistans försummas och värmen passerar fogen utan temperaturfall.
- [ ] Den blir för hög, eftersom en sammanfogad fog räknas som ett extra materialskikt som värmen måste ledas igenom.
  - Repetera: föreläsningen 2026-09-08 (kylflänsen), avsnittet ”Kontakt mellan komponent och fläns”.
- [ ] Den påverkas inte, eftersom kontaktresistansen bara ändrar hur värmen fördelar sig i flänsen, inte hur mycket värme som förs bort.
  - Repetera: föreläsningen 2026-09-08 (kylflänsen), avsnittet ”Kontakt mellan komponent och fläns”.
- [ ] Den blir rätt i en stationär studie men för låg i en transient, eftersom kontaktresistansen bara spelar roll medan fogen värms upp.
  - Repetera: föreläsningen 2026-09-08 (kylflänsen), avsnittet ”Kontakt mellan komponent och fläns”.

::::
```

A complete, validated file: [examples/practice-quiz-example.qmd](../examples/practice-quiz-example.qmd).

## Parser rules that fail silently

CanvasQuartoSync's parser accepts these files without complaint and quietly does the wrong thing:

| Rule | What happens otherwise |
|---|---|
| **Each answer on one line.** | Only the first line of a checklist item becomes the answer; the rest is dropped. |
| Feedback is **one** indented sub-item (`  - …`) under the option. | Only the last sub-item is kept. |
| Never mix `::: {.answer}` divs and `- [x]` checklists in one question. | The checklist answers are dropped. |
| Four colons open and close a question; three colons are for blocks inside it. | Blocks are misread. |
| Every question has a unique `name=`. Keep names stable after publishing. | Questions are matched by name across syncs; a renamed question is deleted and recreated, and its statistics are lost. |
| Quiz-level text goes in `canvas.instructions`. | Text in the body outside question blocks is ignored. |
| `canvas.instructions` is sent as raw HTML, without Quarto rendering. | `**bold**` and `$\sigma$` show up literally. Use `<strong>` and plain numbers. |
| `time_limit` is in seconds. | `time_limit: 60` is one minute. |
| Dates are local times without an offset. | A fixed `+02:00` shifts by an hour in winter. |

Per-question alternatives exist: `::: incorrect-comment` / `::: correct-comment` blocks give
whole-question feedback. The skill uses per-option feedback on the distractors instead, because
it is shown when that option is chosen, whatever the question's points.

**Checked in a test course (2026-10-10):** Canvas stores all the settings above as written,
including 0-point items, per-option feedback, the result view and the HTML instructions. The
teacher's New Quizzes preview confirmed that 0-point questions show right/wrong and the
feedback as intended.

## Files and naming

- A synced quiz file needs an `NN_` prefix (`21_Quiz_1_kylflansar.qmd`). Without one, the sync
  ignores the file, with no warning.
- Working files must **not** have an `NN_` prefix, so the sync never picks them up:
  key-point files (`<source>.keypoints.md`) and review sheets (`Quiz_1_kylflansar.review.md`).
- Write where the teacher says. If that is a live course folder, say so in your report; never
  overwrite an existing quiz file without being asked.

## Validating

1. `uv run scripts/check_quiz.py FILE.qmd` checks the skill's own rules and the silent parser
   traps. Add `--against …` for exams, practice exams and re-exams.
2. `cqs check FILE.qmd`, run from inside the course folder, is CQS's offline checker. It needs a
   `config.toml` somewhere above the file. If it says "not inside a course folder", tell the
   teacher it was skipped and why; don't create a `config.toml` in their folders.
