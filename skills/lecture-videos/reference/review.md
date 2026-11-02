# The review: page, copied text, apply

The teacher approves every video before it is uploaded (rule 2). They do it on an HTML page
like course-quiz's review pages: the drafts are shown nicely, the teacher can edit them in place
and comment, and one button copies the whole review as text for the chat.

## 1. Write the page

```
uv run scripts/videos.py review-page --open
```

- It shows every `planned` video that is not approved yet (`--only STEM ...` for some of them,
  `--all` to include approved ones), sorted by recording time.
- It refuses while a shown video has an ERROR in `videos.py check`: fix the drafts first.
- Each card: the recording (stem, kind, weekday, date, week, start, length), the title and the
  description in editable boxes with live counters against YouTube's limits, the slides (editable,
  with links to open the PDFs), the Canvas page and row, links to the transcript and the
  recording, and a comment box.
- The page is written next to the course file (`lecture-videos-review.html`, replaced each time;
  `--out` for another place). `--open` opens it in the default browser.
- The teacher's choices are kept in the browser while they work, so a reload loses nothing.

Tell the teacher in one line that the page is open and that they paste the copied review into
the chat. Then **stop**.

## 2. What the teacher does

| Choice | Means |
|---|---|
| **Godkänn** (default) | Upload this video, with whatever the teacher wrote in the boxes. |
| **Ändra** | Revise it as the comment says, then show it again. Typing a comment switches a card to Ändra; the teacher switches back if the comment is only praise. |
| **Inte nu** | Don't upload it. The entry gets the status `skipped`, so it isn't proposed again. |

A general comment box at the end takes remarks about the process, the page or the skill.

## 3. The copied text

```
Granskning av videor: Värmeöverföring

### 2026-09-08 10-15-02 · Godkänn
Kommentar: Bra titel, precis så.

### 2026-09-08 13-05-40 · Ändra
Titel: Värmeöverföring - Räkneexempel - Kontaktresistans i en skruvad fog
Kommentar:
"""
Säg vad som räknas ut.
Första kapitlet ska heta efter innehållet.
"""

### 2026-09-11 13-00-12 · Inte nu
Kommentar: Hör till en annan kurs.

### Övrigt
Kommentar: Bra upplägg.
```

- One `### <stem> · <choice>` section per video; only the fields the teacher changed are listed.
- `Titel:` and `Bilder:` (files separated by `;`, empty for none) are one line each.
- `Beskrivning:` is always followed by a block between two lines of `"""`; `Kommentar:` is too
  when it has several lines.

## 4. Apply it

Save the pasted text to a file in your scratch folder (not in the course folder), then:

```
uv run scripts/videos.py apply <file>
```

It changes the course file in one go, or refuses entirely if a section names a video that is not
planned:
- edited title, description and slides replace the draft's;
- **Godkänn** stamps the video as approved;
- **Ändra** leaves it unapproved;
- **Inte nu** sets the status `skipped`.

It prints one line per video (what changed, the state, the comment), the general comment, and
`videos.py check`'s findings for the videos it touched.

Then:
1. **Log** every comment and every edit in the teacher's feedback log (`reference/feedback.md`):
   comments verbatim, edits as before → after with the verdict `edit`, praise as `good`.
2. **Errors after the review** (an edited title over 100 characters, say): tell the teacher,
   suggest a fix, and show that video again.
3. **Ändra**: revise the videos as the comments say, apply the lesson to similar videos in the
   batch, run `videos.py check`, and write a new page; it shows only the unapproved videos. Repeat
   until nothing is left to revise.
4. The approved videos can be uploaded right away (Step 4); the others follow when approved.

## Approval is checked by the scripts

An approval is a fingerprint of the video's texts, kind, slides, page and privacy, stored in the
entry's `approved`. Any later change to them, by you or by hand, makes the video unapproved
again, and `youtube.py upload`, `adopt` and `update` leave unapproved videos alone. So:
- never edit an approved draft without showing it to the teacher again;
- when the teacher approves in the chat instead ("ser bra ut, kör"), or waived the stop for this
  batch, record it with `videos.py approve --only "<stem>" ...` and say so in your report.
