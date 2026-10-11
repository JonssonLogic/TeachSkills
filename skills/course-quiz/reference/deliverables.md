# Deliverables

Four kinds of quiz, all built from the same pool of approved key points. A key-point list is
made and reviewed **once** per lecture or chapter (step 1, key-points.md), then reused for every
quiz. This file covers step 2, **composing** a quiz from that pool, and what differs between the
four kinds. File skeletons are in [canvas-format.md](canvas-format.md).

| | Practice quiz | Exam | Practice exam | Re-exam |
|---|---|---|---|---|
| Pool | the approved points of the sources the teacher names | all approved points in the course | all approved points | all approved points |
| ★ suggestion | your pick of the most teachable points | a proportional draw | a proportional draw | a fresh proportional draw (new seed) |
| Size | the cap (default 20); fewer if the sources are thin | the teacher decides (e.g. 40) | the teacher decides (e.g. half the exam) | same as the exam |
| Questions | new | new: not copies of practice questions | **all new**: overlaps neither the practice quizzes nor the exam | new: overlaps nothing earlier |
| Gradebook | hidden; every question 0 points (the default; preferences.md can change it) | graded; 1 point per question | hidden; every question 0 points (as the practice quiz) | graded; 1 point per question |
| Attempts | unlimited | 1 | unlimited | 1 |
| Feedback | source pointer on wrong options | none | source pointer on wrong options | none |
| Instructions | lecture dates and headlines, plus tips | pass mark, size, time, attempts, what passing unlocks | what it mirrors, size, time | as the exam, plus which sitting it is |

## Step 2: composing a quiz (every deliverable)

1. **Check that the pool is reviewed.** Run `keypoints.py summary FOLDER`. Any source with
   `proposed` points, or with no key-point file at all, goes through step 1 first
   (key-points.md).
2. **Make a ★ suggestion** of exactly the quiz size:
   - **Practice quiz:** the most teachable points of the named sources. Spread them over the
     sources, avoid points that would give each other away, and prefer points not yet used in a
     practice quiz.
   - **Exam, practice exam, re-exam:** `keypoints.py draw FOLDER --n 40 --ids`, a proportional
     random draw that prints the IDs ready for the page. Use a new seed for every re-exam.
3. **Write the compose page** and open it for the teacher:
   ```
   uv run scripts/keypoints.py compose-page <key-point files or folder> --suggest <ids> \
          --cap 40 --title "Tenta: välj nyckelpunkter" --out "<folder>/valj-nyckelpunkter.html"
   ```
   The page shows only approved points, each with where it has already been used and a ★ on
   your suggestion. Per point the teacher picks **Ta med** (must be a question), **Valfri** (you
   may use it) or **Inte nu** (not in this quiz). Filters include "Aldrig använd" and
   "Bara ★ förslag".
4. **Stop** and tell the teacher:
   - the page is open;
   - what ★ means;
   - **if they change nothing and just copy, you use your suggestion**;
   - they paste the copied text into the chat.
5. **Read the choices.** Save the pasted text to a file and run
   `keypoints.py apply <files> --choices <file>`. It prints the Ta med, Inte nu and Valfria lists
   and writes nothing: the choice steers this quiz only.
6. **Make the final selection yourself:**
   - every **Ta med** point is in. If there are more than the quiz size, ask which to drop, or
     whether to raise the size;
   - no **Inte nu** point is in;
   - fill up to the size from **Valfria**: ★ points first, then points not yet used in this kind
     of quiz. Keep the spread over sources (proportional for exams) and avoid points that give
     each other away.
7. **Say in the review sheet** which points the teacher chose (Ta med) and which you added.

## Practice quiz

1. The teacher names the sources: usually 1–4 recordings or one compendium chapter. New sources
   go through step 1 (extract, review) first.
2. Compose (step 2 above), then write one question per selected point, in source order
   (question-standards.md).
3. Instructions list the recordings as `<strong>YYYY-MM-DD</strong> — headline`, one line per
   recording. Use the date only, never the clock time; two recordings on the same date are two
   lines. Add 2–3 generic tips. Do **not** list "what you need to know": the teacher removed
   such lists because each item telegraphed a question. If the teacher's `preferences.md` has
   a wording for the instructions, use it.
4. Name the file and title after the course's existing pattern (e.g. `21_Quiz_1_kylflansar.qmd`,
   "Värmequiz 1: Kylflänsar och randvillkor"), or the pattern in `preferences.md`; ask if there
   is none.

## Exam

1. Compose (step 2) over every source in the course; the ★ suggestion is the proportional draw.
2. Write **new** questions for the selected points. A point already used in a practice quiz
   gets a different scenario or angle: read the earlier question (the `used:` record says where
   it is) and don't repeat it. Check with `check_quiz.py EXAM.qmd --against <practice quizzes>`.
3. Optionally make a few of the hardest questions (at most about 10 %) **integration**
   questions that need two points from different lectures (e.g. contact resistance together
   with the heat balance). Exams have no feedback, but list both points in the review sheet.
4. Ask for, and put in the instructions, everything a student needs:
   - the pass mark (it differs per course, e.g. 75 % = 30/40 or 80 % = 32/40);
   - the number of questions;
   - the time window or limit;
   - that there is one attempt;
   - what passing unlocks (e.g. the oral exam).

   Keep these numbers identical to the settings; the validator compares the minutes and the
   question count.
5. Settings come from the teacher, every time: `unlock_at` / `lock_at` (local time, no offset),
   `time_limit` in seconds if any, `one_question_at_a_time`, and what students see afterwards
   (`result_view`). Always set `points:` to the question total. Without it, Canvas stores no
   points total for the exam (see canvas-format.md).

## Practice exam

- Compose (step 2) with a draw of the practice exam's size.
- **All new** questions: no copies or close variants of practice-quiz or exam questions. Check
  against every earlier deliverable:
  `check_quiz.py PRACTICE_EXAM.qmd --against <practice quizzes> <exam>`. Whichever of the exam
  and the practice exam is written second is checked against the other.
- Same level and mix as the exam, practice settings (hidden, unlimited attempts, pointers).
- Instructions say it mirrors the exam's format and size relation ("hälften så många frågor").
  Do not say where the questions come from.

## Re-exam (omtenta)

- Compose (step 2) with a **fresh draw** (new seed). Coverage may differ from the exam; that is
  intended. Points already used may be selected again, but every question is new.
- Check against everything earlier:
  `check_quiz.py OMTENTA.qmd --against <practice quizzes> <exam> <practice exam> <earlier re-exams>`.
- Same size, level, settings and instructions as the exam, with the new dates, and a title such
  as "Tenta-quiz i värmeöverföring – Omtentamen 1".

## Recording usage

When the teacher accepts a deliverable, record which point each question tests:

```
uv run scripts/keypoints.py use "<source>.keypoints.md" 12 "21_Quiz_1_kylflansar.qmd#Fråga 3" 15 "21_Quiz_1_kylflansar.qmd#Fråga 4"
```

The compose page shows this history for every point, and later quizzes depend on it. It lets
them pick untested points, write new angles on points already tested, and find every question
that relies on a point if that point is ever corrected.
