# Feedback: the log and the two layers

The teacher's comments on the chapters and figures this skill writes are how it learns their
taste. The feedback log keeps those comments, generalises each one into a rule, and
tracks whether the rule has been built in. It works like the other TeachSkills skills' logs.

## Two layers

| Layer | Where | Changed by |
|---|---|---|
| **Core** | this skill's folder (from the TeachSkills repository): the rules, scripts and invented examples | the developer only, in the repository |
| **Personal** | the teacher's own `preferences.md` and `feedback-log.md`, outside the installed skill, so they survive updates | the teacher's own improvement pass |

Where the two disagree, follow `preferences.md`, except for the rules of engagement in SKILL.md
that it names (never commit, push or publish; never modify the sources; numbers from the
screen; nothing changed silently).

## Finding the teacher's files

1. Read `local-config.json` in this skill's folder (the install script writes it): the paths
   `preferences` and `feedback_log`.
2. Without it (the skill run straight from the repository), look in
   `~/.claude/teachskills/screencast-chapter/`.
3. If neither has them, ask the teacher before writing anything. Templates are in `feedback/`.

Never write the log or the preferences into this skill's folder or into a repository: the log
quotes the teacher and names their courses.

## When to log

- The teacher comments on the chapter, a figure, a crop, a caption or the hand-over, in the chat
  or as notes in the chapter.
- They comment on the process (what you asked, what you stopped for).
- They correct the chapter by hand afterwards and you can see the before and after: log it with
  the verdict `edit`.
- **Positive comments too** ("bra titel", "precis så"): they tell you what to keep doing.

## How to log

1. **One entry per distinct point.**
2. **The teacher's words verbatim**, in their language.
3. **The excerpt**: the sentence, caption or figure concerned, before and after.
4. **Generalise it into one rule** that would help in another course, written as an
   instruction ("Give the menu path in the order it is clicked").
5. **Choose the layer:** `core` for a lesson about good chapters, figures or captions that would
   help any teacher; `personal` for this teacher's convention or taste (wording, naming, figure
   layout, defaults) or a fact about their projects.
6. **Compare with the existing rules** (`preferences.md`, then `chapter.md`, `figures.md`):
   new → `pending`; already a rule → `reinforces` (name it; a rule that keeps being reinforced
   isn't working well enough); contradicts a rule → `pending`, and ask which applies.
7. **Fix the current batch now**: apply the lesson to the whole chapter, not only the place
   commented on.
8. **Tell the teacher in one line**, e.g. "Loggade 2 kommentarer i feedbackloggen (1 ny regel,
   1 förstärker en befintlig)."

During normal work, **don't change any rules** because of a comment: log it. Rules change in the
improvement pass, unless the teacher says it should apply from now on ("lägg in det i
skillen"); then add it to `preferences.md` straight away.

## Entry format

Entries are appended at the end, numbered in order (`FB-001`, `FB-002`, …). An invented example:

```markdown
### FB-004 · pending · figure
- date: 2026-09-11
- layer: core
- context: chapter "Linear static analysis of a hook bracket", figure Hook_mesh
- excerpt: whole screen, dialog unreadable → dialog cropped and zoomed beside the model
- verdict: edit
- teacher: "Man kan inte läsa dialogrutan. Zooma in."
- rule: Crop every dialog tight and scale it to the figure's height; never show the whole screen.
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

**Categories:** `structure`, `wording`, `numbers`, `figure`, `caption`, `menu-path`, `reasons`,
`register` (how the chapter is added to the project), `process`, `setup`.

## The improvement pass (personal)

Run it when the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"). It changes **only the teacher's `preferences.md`**.

1. Read the whole log; collect every `pending` and `reinforces` entry.
2. Group them by category, and merge duplicates (`merged`).
3. Propose concrete changes to `preferences.md`: rule text with the section it goes in, and a
   setting in the `screencast_chapter:` block when it is one (`model_chapter`, `figure_prefix`,
   `language`). For `reinforces` entries: why the rule wasn't followed, and how to make
   it stronger.
4. Show the proposal as a short list, and apply what the teacher accepts.
5. Mark each entry `adopted` (with `adopted in`) or `rejected` (with `reason`).
6. `core` entries that would help every teacher stay `pending` for the developer. Name them; a
   teacher who is not the developer can suggest them through an issue in the TeachSkills
   repository, with the rule and an invented example (never the quote or the real chapter).

## The improvement pass (developer)

Inside the TeachSkills repository, follow the repository's `CLAUDE.md` instead. That pass changes
the core: rule text, invented examples and script checks. **The core is public**: it carries the
generalised lesson, never the teacher's words or a real chapter's text.
