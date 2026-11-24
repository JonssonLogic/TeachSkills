# Feedback: the log and the layers

The teacher's comments on the drafts are how the skill learns their taste. Every comment goes
into the feedback log, verbatim, with a generalised rule and a status; a comment about how to
write also becomes a rule in the project's rules file at once, because it applies to the
sections still to come. It works like the other TeachSkills skills' logs.

## Three layers

| Layer | Where | Holds | Changed by |
|---|---|---|---|
| **Core** | this skill's folder (from the TeachSkills repository) | the rules that help every teacher, the script, the invented example | the developer, in the repository |
| **Personal** | the teacher's `preferences.md` and `feedback-log.md`, in their private folder | their conventions for every compendium; every comment they made | the teacher's improvement pass |
| **Project** | the compendium's rules file, in the teacher's compendium folder | this compendium's rules: readers, default case, sources, section patterns, chapter guidance | you, during the work, from the teacher's remarks |

Where they differ, the project's rules file wins over the preferences, and the preferences over
the core, except for the rules of engagement in `SKILL.md`.

## Finding the teacher's files

1. Read `local-config.json` in this skill's folder (the install script writes it): the paths
   `preferences` and `feedback_log`.
2. Without it (the skill run straight from the repository), look in
   `~/.claude/teachskills/compendium-companion/`.
3. If neither has them, ask the teacher before writing anything. Templates are in `feedback/`.

Never write the log or the preferences into this skill's folder or into a repository: the log
quotes the teacher and names their courses. The project's rules file is part of the compendium
and lives with it.

## When to log

- The teacher comments on a draft, a figure or the process: every point, and praise too ("precis
  lagom långt"): it tells you what to keep doing.
- They answer the report's points: an own explanation kept or struck, a translated value accepted,
  a term chosen.
- They edit a section by hand and you can see the before and after: log it with the verdict
  `edit`.
- They object to a claim, also when the objection comes as a question ("Varför står det tre? Det
  står ju sex i källan.").

Not a comment: a request ("skriv nästa avsnitt"), a plain question, or a plain answer to a
question. Do it; if it shows a default for every compendium, offer the setting in
`preferences.md` instead of logging a rule.

## How to log

1. **One entry per distinct point.**
2. **The teacher's words verbatim**, in their language.
3. **The excerpt**: the section and the sentence concerned, before and after; for a comment that
   changes nothing, the sentence and what it refers to.
4. **Generalise it into one rule** that would help in another section or another compendium,
   written as an instruction.
5. **Choose the layer:** `core` for a lesson about writing compendia that would help any teacher;
   `personal` for this teacher's convention or taste; `project` for something that only holds for
   this compendium (its subject, its readers, its sources). How long or how detailed the teacher
   wants the text is usually taste: `personal`, offered for their `preferences.md`. A remark that
   shows a core rule is not working is logged against that rule (`reinforces`) whatever its layer.
6. **Compare with the existing rules** (the project's rules file, `preferences.md`, then the
   reference files): new → `pending`; already a rule → `reinforces` (name it: a correction that
   keeps reinforcing a rule means the rule isn't working, while praise of what a rule asks for
   means it works); contradicts a rule → `pending`, and ask which applies.
7. **Act on it now:** a change to the current section is made (it was asked for); a remark on how to
   write goes into the project's rules file as a dated rule, or tightens the rule it already has,
   in place; approved sections are left alone.
8. **Tell the teacher in one line**, e.g. "Loggade 2 kommentarer (1 ny regel i SKRIVREGLER.md,
   1 förstärker en befintlig)."

A remark on how to write is a rule for the coming sections, so it goes into the project's rules
file during normal work. The teacher's `preferences.md` changes only in the improvement pass, or
when the teacher says that something should hold from now on in every compendium ("alltid",
"framöver i alla kompendier"); then add it there once its meaning is clear.

A comment with two plausible meanings: log it verbatim with both readings, ask which was meant,
and write no rule until the teacher answers. A rule written in the wrong place acts in every later
section.

## Entry format

Entries are appended at the end, numbered in order (`FB-001`, `FB-002`, …). Re-read the end of the
log right before you append, and take the next free number: another session may have written to
it since you read it. An invented example:

```markdown
### FB-004 · pending · sources
- date: 2026-10-10
- layer: core
- context: Konstruktion för fräsning, 2.1.2 Fickdjup, the second paragraph
- excerpt: "högst 6 gånger verktygets radie [@sample_dfm]" next to "högst 4 gånger diametern [@exempelguide]" → both as diameters, each with its condition: 4 gånger diametern i aluminium, 3 gånger i stål
- verdict: edit
- teacher: "Du jämför radie med diameter, det ser ut som om källorna är oense fast de inte är det."
- rule: Convert every source's value to the compendium's way of measuring before comparing; a limit in radii is half the number of a limit in diameters.
```

- **Heading:** `### FB-NNN · <status> · <category>`.
- **verdict:** `good`, `borderline`, `rejected`, `edit` or `comment`.
- **related** (optional): rules the entry also touches.
- **adopted in** (for `adopted`): where the rule now lives. For `reinforces`:
  `reinforces: <file §section>`. For `rejected`: `reason: …`.

| Status | Meaning |
|---|---|
| `pending` | logged; not yet built in |
| `reinforces` | an existing rule, said again |
| `adopted` | built in (see `adopted in`) |
| `rejected` | considered and not adopted (see `reason`) |
| `merged` | a duplicate; the entry names the FB number it was merged into |

**Categories:** `prose` (the explanations, the amount of text, the reader's role), `language`
(sentence structure, translation patterns), `terms`, `sources` (citations, values, uncitable
sources, own explanations), `structure` (sections, patterns, what goes where), `figures`, `layout`
(the PDF, spacing, line breaks), `process` (the steps, the reports, the stops).

## The improvement pass (personal)

Run it when the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"). It changes **only the teacher's `preferences.md`**.

1. Read the whole log; collect every `pending` and `reinforces` entry.
2. Group them by category, and merge duplicates (`merged`).
3. Propose concrete changes to `preferences.md`: rule text with the section it goes in, and a
   setting in the `compendium_companion:` block when the script checks it. For `reinforces`
   entries: why the rule wasn't followed, and how to make it stronger. `project` entries usually
   stay in their project's rules file; propose one for the preferences only when it has come up in
   more than one compendium.
4. Show the proposal as a short numbered list, and apply what the teacher accepts.
5. Mark each entry `adopted` (with `adopted in`) or `rejected` (with `reason`).
6. `core` entries that would help every teacher stay `pending` for the developer. Name them; a
   teacher who is not the developer can suggest them through an issue in the TeachSkills
   repository, with the rule and an invented example (never the quote or the real compendium).

## The improvement pass (developer)

Inside the TeachSkills repository, follow the repository's `CLAUDE.md` instead. That pass changes
the core: rule text, invented examples and script checks. **The core is public**: it carries the
generalised lesson, never the teacher's words or a real compendium's text.
