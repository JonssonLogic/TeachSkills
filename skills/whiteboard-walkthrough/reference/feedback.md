# Feedback: the log and the two layers

The teacher's comments on the walkthroughs and companions are how this skill learns their taste.
The feedback log keeps those comments, generalises each one into a rule, and tracks whether the
rule has been built in. It works like lecture-videos' and course-quiz's logs.

## Two layers

| Layer | Where | Changed by |
|---|---|---|
| **Core** | this skill's folder (from the TeachSkills repository): the rules, the script, the invented examples | the developer only, in the repository |
| **Personal** | the teacher's own `preferences.md` and `feedback-log.md`, outside the installed skill, so they survive updates | the teacher's own improvement pass |

Where the two disagree, follow `preferences.md`, except for the rules of engagement in SKILL.md
that it names (never sync, never modify the sources, nothing changed silently).

## Finding the teacher's files

1. Read `local-config.json` in this skill's folder (the install script writes it): the paths
   `preferences` and `feedback_log`.
2. Without it (the skill run straight from the repository), look in
   `~/.claude/teachskills/whiteboard-walkthrough/`.
3. If neither has them, ask the teacher before writing anything. Templates are in `feedback/`.

Never write the log or the preferences into this skill's folder or into a repository: the log
quotes the teacher and names their courses.

## When to log

- The teacher comments on a walkthrough or companion in the chat (Step 7): every point, and
  praise too ("precis rätt mängd text"): it tells you what to keep doing.
- They answer the hand-over's lists: an addition struck or kept, a correction confirmed or
  undone, a reconstruction compared with what they drew.
- They edit the `.qmd`, a figure or the page by hand afterwards, and you can see the before and
  after: log it with the verdict `edit`.
- They comment on the process (the order of the steps, what you asked, how long it took).

Not a comment: a request ("Gör också en från tavlan till Python") or an answer to a question.
Do it; if it shows a default (a companion every time, a column, the notation), offer the
setting in `preferences.md` instead of logging a rule.

## How to log

1. **One entry per distinct point.**
2. **The teacher's words verbatim**, in their language.
3. **The excerpt**: the section, the sentence, the figure or the code concerned, before and
   after.
4. **Generalise it into one rule** that would help with another example, written as an
   instruction ("Put each equation's code on one line under the board's equation").
5. **Choose the layer:** `core` for a lesson about good walkthroughs that would help any teacher;
   `personal` for this teacher's convention or taste (notation, wording, columns, link texts) or
   a fact about their courses.
6. **Compare with the existing rules** (`preferences.md`, then the reference files): new →
   `pending`; already a rule → `reinforces` (name it; a correction that keeps reinforcing a rule
   means the rule isn't working well enough, while praise of what a rule asks for means it
   works); contradicts a rule → `pending`, and ask which applies.
7. **Fix the current document now**: apply the lesson everywhere it applies, not only where it
   was pointed out, and to the companion too.
8. **Tell the teacher in one line**, e.g. "Loggade 2 kommentarer i feedbackloggen (1 ny regel,
   1 förstärker en befintlig)."

During normal work, **don't change any rules** because of a comment: log it. Rules change in the
improvement pass, unless the teacher says it should apply from now on ("lägg in det i
skillen", "alltid … framöver"); then add it to `preferences.md` straight away, once its meaning
is clear.

A comment with two plausible meanings ("i mina rubriker": the PDF's headings, or the schedule
page's column?): log it verbatim with the readings, ask which was meant, and write nothing into
`preferences.md` until the teacher answers. A rule written in the wrong place acts in every
later walkthrough.

## Entry format

Entries are appended at the end, numbered in order (`FB-001`, `FB-002`, …). An invented example:

```markdown
### FB-003 · pending · figures
- date: 2026-09-16
- layer: core
- context: Statik, "Jämvikt: vägglyft med block", figure 6 (blocket frilagt)
- excerpt: the reactions' labels inside a small pulley, crowded → the pulley drawn larger
- verdict: edit
- teacher: "Etiketterna i blocket går inte att läsa, gör hjulet större."
- rule: Draw a pulley large enough for its two reactions and their labels inside it; say in the figure script that it is not to scale.
```

- **Heading:** `### FB-NNN · <status> · <category>`.
- **verdict:** `good`, `borderline`, `rejected`, `edit` or `comment`.
- **related** (optional): rules the entry also touches, e.g. one it reinforces while it
  contradicts a number in it.
- **adopted in** (for `adopted`): where the rule now lives. For `reinforces`:
  `reinforces: <file §section>`. For `rejected`: `reason: …`.

| Status | Meaning |
|---|---|
| `pending` | logged; not yet built in |
| `reinforces` | an existing rule, said again |
| `adopted` | built in (see `adopted in`) |
| `rejected` | considered and not adopted (see `reason`) |
| `merged` | a duplicate; the entry names the FB number it was merged into |

**Categories:** `structure` (order, sections, what goes in), `prose` (the explanations, the
amount of text, additions), `notation`, `figures`, `layout` (pages, fonts, the look), `code`
(the companion), `linking` (video links, the Canvas page), `process`.

## The improvement pass (personal)

Run it when the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"). It changes **only the teacher's `preferences.md`**.

1. Read the whole log; collect every `pending` and `reinforces` entry.
2. Group them by category, and merge duplicates (`merged`).
3. Propose concrete changes to `preferences.md`: rule text with the section it goes in, and a
   setting in the `whiteboard_walkthrough:` block when the script reads it (`vectors`,
   `decimal`, `link_column`, `companion_column`, `link_text`, `companion_link_text`). For
   `reinforces` entries: why the rule wasn't followed, and how to make it stronger.
4. Show the proposal as a short list, and apply what the teacher accepts.
5. Mark each entry `adopted` (with `adopted in`) or `rejected` (with `reason`).
6. `core` entries that would help every teacher stay `pending` for the developer. Name them; a
   teacher who is not the developer can suggest them through an issue in the TeachSkills
   repository, with the rule and an invented example (never the quote or the real course).

## The improvement pass (developer)

Inside the TeachSkills repository, follow the repository's `CLAUDE.md` instead. That pass changes
the core: rule text, invented examples and script checks. **The core is public**: it carries the
generalised lesson, never the teacher's words or a real course's material.
