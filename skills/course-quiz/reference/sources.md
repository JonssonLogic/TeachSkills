# Reading the sources

The quiz can only be as good as the reading. Read every source **in full** before extracting
anything. Skimming produces generic points that could come from any textbook, and the teacher
wants the points *this* lecture or chapter actually made.

This is the quiz skill's own preparation step. Cleaning depends on the purpose, and here the
purpose is finding teachable claims, so no cleaned transcript is written. You clean as you
read (in scratch notes if it helps). **Never edit the source files.** The only output of this
step is the key-point file (see [key-points.md](key-points.md)).

## Source kinds

| `kind` | Looks like | Anchor used in pointers | Date |
|---|---|---|---|
| `pytranscribe` | `*.transcript.md`, frontmatter `format: pytranscribe-md/1`, each paragraph starts with `[HH:MM:SS]` | the timestamp, to the minute: "ca 00:41" | from the file name or frontmatter `title`; ask if neither has it |
| `transcript` | edited prose with headings and no timestamps (e.g. `2026-09-08 10-15-02.md`) | the section heading: avsnittet ”Mesh och konvergens” | from the file name |
| `compendium` | chapters as `.qmd`, `.md`, `.pdf` or `.docx` with numbered sections | section number and title: "kompendiet, avsnitt 4.3.2" | none |

A PDF is read with the pdf skill or a text extraction. A long source may be read in parts,
but read all of the parts.

## pytranscribe specifics

- A passage flagged `⚠ (low confidence)`, `(repetition)` or `(possible hallucination)` is not
  enough on its own to build a key point on. If the passage seems important, keep the point
  and add "(osäker transkribering, kontrollera 00:14)" to the claim, so the teacher checks it.
- `language_uncertain: true` in the frontmatter: confirm the text is in the expected language.
- Speaker labels (`**Speaker 2:**`) are not names. The lecturer is usually the one who speaks
  most. Answers to student questions often contain good key points.
- Read the `.md`, never the `.json`; the JSON is several times larger and adds nothing here.

## What to keep and what to drop

Keep. These are what key points are made of:
- explanations of **why**: mechanisms and reasons;
- rules of thumb and recommended practice, together with the reason given;
- warnings and pitfalls ("en vanlig fälla", "det här är viktigt", "glöm inte");
- interpretations: what a result, plot or number means, and what conclusion follows;
- comparisons and choices: which analysis, element type or method, and why;
- numbers that carry meaning: orders of magnitude, typical values, thresholds;
- definitions of the terms the lecture introduces;
- the lecturer's answers to student questions;
- the lecturer's live corrections, in their corrected form ("jag ritade först fel … det är 100").

Keep, but tag as `procedure`. The teacher usually strikes these, but it is their decision:
- how something is done in a tool (menus, buttons, settings). Write the point as *what it
  achieves and why*, not as a click path.

Drop:
- course logistics: files on Canvas, deadlines, breaks, rooms;
- false starts, filler, and jokes or anecdotes that carry no point;
- topics that are only mentioned and not taught ("det tar vi en annan gång").

## Repairing speech recognition

Transcripts garble technical terms and numbers. Normalise a term when the context leaves no
doubt about it (for example "furjes lag" → Fouriers lag). When a number or term is genuinely
doubtful, keep it and mark the claim "(osäker transkribering)".

## Flagging probable errors in the sources

The teacher values this, so read actively for statements that are probably wrong: physics
errors, wrong formulas, a number with an implausible unit, an explanation that names the wrong
mechanism. Don't silently "correct" them, and don't silently use them either. The source is the
authority on what was taught; the teacher is the authority on what is right.

Record a flag on the key point (format in key-points.md):

```
- flag: Transkriptionen säger "värmeflödet är proportionellt mot temperaturen"; korrekt är att det är proportionellt mot temperaturskillnaden (eller temperaturgradienten).
```

Say what looks wrong, quote it, and give the correct fact if you are confident. Mark doubtful
speech recognition as "(osäker transkribering)"; that is a different thing from a content error.

What happens next depends on the source:
- **Lecture (transcript):** the point can still be selected. If it is used, the question is built
  on the **correct** fact, never the wrong one, and the review sheet says which flag it resolves.
  The review and compose pages show flags prominently, so the teacher decides with the flag in
  view.
- **Compendium or other written course material:** the teacher wants to fix the text. Besides the
  flag, list every compendium flag in the hand-over under the heading **"Att rätta i
  kompendiet"**. Give the exact location (chapter, section, paragraph, plus a short quote), what
  is wrong, and a suggested correction.

## Terminology

Write in the course's language and with the course's terms. Look for a glossary:
- `pytranscribe-glossary.txt` next to the recordings;
- a course word-list page (ordlista);
- LESSONS_LEARNED or AI_CONTEXT files in the course folder;
- the course notes in the teacher's `preferences.md`.

Ask the teacher when terms compete; courses differ ("värmeövergångstal" in one,
"värmeövergångskoefficient" in another). Software feature names stay in the software's language
where the course uses them that way (*Convection*, *Heat Power*), in italics.

## Book and compendium pointers

Practice-quiz feedback can point to the course literature as well as to the recording:
- **Compendium or book available as a file:** use the section number and title, looked up in
  the file.
- **Paper-only book, and the teacher gave a chapter overview:** use the chapter from the overview.
- **Paper-only book with no overview:** leave the book pointer out. Never guess chapter numbers
  from what you remember about a book.

Record the mapping in the key point's `book:` line, or in the file's `book:` default, so it is
reused rather than looked up again.
