# Feedback: the log and the two layers

The teacher's comments on titles, descriptions, chapters and Canvas rows are how this skill
learns their taste. The feedback log keeps those comments, generalises each one into a rule, and
tracks whether the rule has been built in. It works like course-quiz's log.

## Two layers

| Layer | Where | Changed by |
|---|---|---|
| **Core** | this skill's folder (from the TeachSkills repository): the rules, scripts and invented examples | the developer only, in the repository |
| **Personal** | the teacher's own `preferences.md` and `feedback-log.md`, outside the installed skill, so they survive updates | the teacher's own improvement pass |

Where the two disagree, follow `preferences.md`, except for the rules of engagement in SKILL.md
that it names (never sync, never touch others' videos, never modify source files, secrets).

## Finding the teacher's files

1. Read `local-config.json` in this skill's folder (the install script writes it): the paths
   `preferences` and `feedback_log`.
2. Without it (the skill run straight from the repository), look in
   `~/.claude/teachskills/lecture-videos/`.
3. If neither has them, ask the teacher before writing anything. Templates are in `feedback/`.

Never write the log or the preferences into this skill's folder or into a repository: the log
quotes the teacher and names their courses.

## When to log

- The teacher's review from the page (Step 3, `reference/review.md`): every comment, every box
  they edited (title, description, slides: before → after, verdict `edit`), praise (verdict
  `good`), and the general comment under "Övrigt". The same for comments made in the chat.
- They comment on the result (the page, the playlist) or on the process.
- They correct something by hand afterwards, in the course file, the page or YouTube Studio, and
  you can see the before and after: log it with the verdict `edit`.
- **Positive comments too** ("bra titel", "precis så"): they tell you what to keep doing.

## How to log

1. **One entry per distinct point.**
2. **The teacher's words verbatim**, in their language.
3. **The excerpt**: the title, the sentence or the chapter line concerned, before and after.
4. **Generalise it into one rule** that would help in another course, written as an
   instruction ("Name the method in the topic, not the course moment").
5. **Choose the layer:** `core` for a lesson about good titles, descriptions or pages that would
   help any teacher; `personal` for this teacher's convention or taste (wording, naming, the
   table, defaults) or a fact about their courses.
6. **Compare with the existing rules** (`preferences.md`, then `metadata.md`, `canvas-page.md`):
   new → `pending`; already a rule → `reinforces` (name it; a rule that keeps being reinforced
   isn't working well enough); contradicts a rule → `pending`, and ask which applies.
7. **Fix the current batch now**: apply the lesson to every similar video, not only the one
   commented on.
8. **Tell the teacher in one line**, e.g. "Loggade 2 kommentarer i feedbackloggen (1 ny regel,
   1 förstärker en befintlig)."

During normal work, **don't change any rules** because of a comment: log it. Rules change in the
improvement pass, unless the teacher says it should apply from now on ("lägg in det i
skillen"); then add it to `preferences.md` straight away.

## Entry format

Entries are appended at the end, numbered in order (`FB-001`, `FB-002`, …). An invented example:

```markdown
### FB-004 · pending · title
- date: 2026-09-11
- layer: personal
- context: Värmeöverföring, 2026-09-08 13-05-40
- excerpt: "Värmeöverföring - Räkneexempel - Exempel på kontaktresistans" → "Värmeöverföring - Räkneexempel - Kontaktresistans i en skruvad fog"
- verdict: edit
- teacher: "Säg vad som räknas ut, inte att det är ett exempel."
- rule: In a worked example's title, name the problem that is solved; the kind already says it is an example.
```

- **Heading:** `### FB-NNN · <status> · <category>`.
- **verdict:** `good`, `borderline`, `rejected`, `edit` or `comment`.
- **adopted in** (for `adopted`): where the rule now lives. For `reinforces`:
  `reinforces: <file §section>`. For `rejected`: `reason: …`.

| Status | Meaning |
|---|---|
| `pending` | logged; not yet built in |
| `reinforces` | an existing rule, said again |
| `adopted` | built in (see `adopted in`) |
| `rejected` | considered and not adopted (see `reason`) |
| `merged` | a duplicate; the entry names the FB number it was merged into |

**Categories:** `title`, `kind`, `summary`, `chapters`, `slides`, `page`, `row`, `recordings`
(which ones were chosen), `settings`, `review-page`, `process`, `setup`.

## The improvement pass (personal)

Run it when the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"). It changes **only the teacher's `preferences.md`**.

1. Read the whole log; collect every `pending` and `reinforces` entry.
2. Group them by category, and merge duplicates (`merged`).
3. Propose concrete changes to `preferences.md`: rule text with the section it goes in, and a
   setting in the `lecture_videos:` block when the scripts can check it (`title`, `kinds`,
   `chapters`, `privacy`). For `reinforces` entries: why the rule wasn't followed, and how to make
   it stronger.
4. Show the proposal as a short list, and apply what the teacher accepts.
5. Mark each entry `adopted` (with `adopted in`) or `rejected` (with `reason`).
6. `core` entries that would help every teacher stay `pending` for the developer. Name them; a
   teacher who is not the developer can suggest them through an issue in the TeachSkills
   repository, with the rule and an invented example (never the quote or the real course).

## The improvement pass (developer)

Inside the TeachSkills repository, follow the repository's `CLAUDE.md` instead. That pass changes
the core: rule text, invented examples and script checks. **The core is public**: it carries the
generalised lesson, never the teacher's words or a real course's titles.
