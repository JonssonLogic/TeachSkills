# Feedback: the log and the two layers

The teacher's comments on generated questions are the best source of improvements to this
skill. Every rule in `question-standards.md` started as such a comment. The feedback log keeps
those comments, generalises each one into a rule, and tracks whether the rule has been built in.

## Two layers

The skill is shared, so its rules live in two layers:

| Layer | Where | Changed by |
|---|---|---|
| **Core** | this skill's folder (from the TeachSkills repository): the standards, scripts and invented examples | the developer only, in the repository |
| **Personal** | the teacher's own `preferences.md` and `feedback-log.md`, outside the installed skill, so they survive updates | the teacher's own improvement pass |

The core is what every teacher gets. A teacher's `preferences.md` adds to it and adjusts it:
their conventions (notation, naming, the wording of feedback and instructions), their course
defaults, and the rules their own feedback has produced. Where the two disagree, follow
`preferences.md`, except for the rules of engagement in SKILL.md (never sync, never modify the
sources).

## Finding the teacher's files

1. Read `local-config.json` in this skill's folder. The install script writes it, with the paths
   `preferences` and `feedback_log`.
2. If there is no `local-config.json` (for example, the skill is run straight from the
   repository), look in `~/.claude/teachskills/course-quiz/`.
3. If neither has the files, ask the teacher where they are before writing anything. Templates
   are in this skill's `feedback/` folder.

Never write the log or the preferences into this skill's folder or into a repository: the log
quotes real questions, some of them from exams.

## When to log

- The teacher comments on generated questions: in the review at Step 5, or later.
- The teacher comments on key points, the pages, the instructions text or the process.
- The teacher edits a delivered quiz by hand. If you can see the before and after, log each
  kind of edit with the verdict `edit`.
- **Positive comments too** ("bra", "ok", "den här är bra ställd"). They tell you what to keep
  doing, and good questions become reference examples.

## How to log

1. **One entry per distinct point.** "Fråga 4 är bra, men skriv det allmänna begreppet först"
   is one entry; a comment covering three questions with three different lessons is three.
2. **The teacher's words verbatim**, in their language. The exact wording carries nuance a
   paraphrase loses.
3. **Shorten the question to an excerpt**: the part of the stem that matters, plus the correct
   option.
4. **Generalise it into one rule** that would help in another course:
   - write it as an instruction;
   - replace course specifics with the general case (the program's name becomes "the
     software", the scenario becomes "the scenario");
   - ask what would have prevented the problem, or what made the good question good.
5. **Choose the layer:**
   - `core`: a lesson about good questions or a good process that would help any teacher in any
     course;
   - `personal`: this teacher's convention or taste (notation, naming, wording, settings), or a
     fact about their courses.
6. **Compare it with the existing rules** (`preferences.md`, then `question-standards.md`,
   `key-points.md`, `deliverables.md`, `canvas-format.md`):
   - **new**: status `pending`;
   - **already a rule**: status `reinforces`, and name where the rule is. A rule that keeps
     being reinforced isn't working well enough in practice; the improvement pass should make
     it stronger (clearer wording, an example, a validator check);
   - **contradicts a rule**: status `pending`, and ask the teacher which one applies.
7. **Fix the current quiz now.** Apply the lesson to every similar question, not only the one
   commented on (Step 5).
8. **Tell the teacher in one line**, for example: "Loggade 4 kommentarer i feedbackloggen (2 nya
   regler, 2 förstärker befintliga)."

During normal quiz work, **don't change any rules** because of a comment: log it. The rules
change in an improvement pass, unless the teacher says outright that it should apply now ("lägg
in det i skillen"); then add it to `preferences.md` straight away.

## Entry format

Entries are appended at the end of the log, numbered in order (`FB-001`, `FB-002`, …). An
example (invented):

```markdown
### FB-031 · pending · tool-operation
- date: 2026-09-15
- layer: core
- context: Värmeöverföring, utkast till 22_Quiz_2_kontakt, Fråga 4
- question: "Komponenten sitter fastskruvad med pasta emellan. Vilket kontaktvillkor bör du välja?" — rätt: *Thermal Resistance*
- verdict: rejected
- teacher: "Det här är en fråga om vad man klickar på i programmet, inte om värmeöverföring."
- rule: Choosing a software function is tool operation even inside a scenario; ask what the physics requires.
```

- **Heading:** `### FB-NNN · <status> · <category>`.
- **layer:** `core` or `personal` (step 5 above).
- **verdict:** `good`, `borderline`, `rejected`, `edit` or `comment` (a general remark not tied
  to one question).
- **adopted in:** only for `adopted`; say where the rule now lives (`preferences.md`, or a core
  file and section). For `reinforces`, write `reinforces: <file §section>`. For `rejected`,
  write `reason: …`.

**Statuses:**

| Status | Meaning |
|---|---|
| `pending` | logged; not yet built in |
| `reinforces` | an existing rule, said again |
| `adopted` | built in (see `adopted in`) |
| `rejected` | considered and not adopted (see `reason`) |
| `merged` | a duplicate; the entry says which FB number it was merged into |

**Categories:** `tool-operation`, `terminology`, `notation`, `precision`, `scenario`,
`distractors`, `length`, `structure` (relations between questions), `scope`, `level`,
`feedback` (source pointers), `instructions` (quiz description text), `key-points`, `sources`,
`process`, `pages`.

## The improvement pass (personal)

Run it when the teacher asks to improve the skill from the feedback (e.g. "förbättra skillen
utifrån feedbackloggen"). It changes **only the teacher's `preferences.md`**, never this skill's
files, which an update would overwrite anyway.

1. Read the whole log. Collect every `pending` and `reinforces` entry.
2. Group them by category, and merge duplicates (mark them `merged`).
3. For each group, propose concrete changes to `preferences.md`:
   - **rule text**: the section it goes in, and the exact wording;
   - **a validator setting**, if the rule is one `check_quiz.py` can check (the `check_quiz:`
     block at the top of `preferences.md`);
   - for `reinforces` entries: why the existing rule wasn't followed, and how to make it
     stronger (clearer wording, an example of the teacher's own).
4. Show the teacher the proposal as a short list, and apply what they accept.
5. Mark each entry `adopted` (with `adopted in: preferences.md …`) or `rejected` (with
   `reason`).
6. `core` entries that would help every teacher are left `pending` for the developer. Tell the
   teacher which ones they are; a teacher who is not the developer can suggest them through an
   issue in the TeachSkills repository, with the rule and an invented example (never the quote
   or the real question).

## The improvement pass (developer)

When the request comes inside the TeachSkills repository, follow the repository's `CLAUDE.md`
instead. That pass changes the core: rule text, invented examples and validator checks, built
from the developer's own `core` entries and from suggestions sent in by others. **The core is
public.** Its rule text and examples carry the generalised lesson, never an exam question, a
fragment of one, or the teacher's verbatim words; those stay in the private log.
