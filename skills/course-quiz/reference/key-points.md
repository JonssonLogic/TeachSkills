# Key points

A key point is one teachable claim from a source: something a student who followed the lecture
or read the chapter should understand afterwards.

Key points are how the teacher controls the quiz. They decide what gets tested by choosing
points, not by rewriting questions afterwards. That only works if the list is complete, each
point is small, and the list is easy to read and review (the review page, below).

## What the teacher wants from the list

- **Exhaustive.** Every teachable claim goes in, including small ones and ones that look hard
  to quiz. The teacher would rather strike 30 points than find that the one they cared about
  was merged into another.
- **Atomic.** One idea per point. Two related claims are two points, even when one explains
  the other. Example: "temperaturen konvergerar snabbt" and "värmeflödestätheten beräknas ur
  temperaturgradienten" are two points.
- **Faithful.** Write the source's claim in the source's terms. It is not your summary, your
  generalisation, or textbook knowledge the lecture never stated. If the source gives a number
  or an example, the point can carry it.
- **Not consolidated.** Don't summarise, group or rank. Keep the source's order.

Expect roughly 20–30 points per 1000 words of a dense lecture. The worked example
([examples/example-lecture.keypoints.md](../examples/example-lecture.keypoints.md)) shows the
granularity: 43 points from a single (invented) lecture. When in doubt, add the point.

## Tags

Each point gets one tag, so the teacher can strike whole groups ("stryk alla procedure"):

| Tag | The point is about |
|---|---|
| `concept` | what something is or how it works: a definition or a mechanism |
| `interpretation` | what a result, plot or number means, and which conclusion follows |
| `judgment` | a modelling or engineering choice, and the reason for it |
| `pitfall` | a common mistake or trap, and its consequence |
| `procedure` | how to do something in a tool. Usually struck; if kept, the question targets the concept behind it |

## File format

One file per source, named `<source file name without extension>.keypoints.md` and saved
**next to the source**. For example, `2026-09-08 10-15-02.md` gets
`2026-09-08 10-15-02.keypoints.md`. If that folder is inside a CanvasQuartoSync course, the
missing `NN_` prefix keeps the file out of the sync.

```markdown
---
source: "2026-09-08 10-15-02.md"   # the source file, relative to this file
kind: transcript                   # pytranscribe | transcript | compendium
date: 2026-09-08                   # the lecture date (transcripts only)
headline: "Första termiska studien på en kylfläns"   # short; reused in quiz instructions
prefix: "2026-09-08a"              # the ID prefix; never changed once set
book: ""                           # default book pointer for every point, if there is one
---

# Nyckelpunkter 2026-09-08a — Första termiska studien på en kylfläns

### 2026-09-08a-01 · proposed · concept
<the claim: 1–3 sentences in the course language>
- source: <anchor> — "<a short verbatim quote, at most about 25 words>"
- book: <chapter or section>       (optional; leave the line out when there is none)
- flag: <what looks wrong, and the correct fact>   (optional; see sources.md)
- used: —
```

- **Heading line.** It is exactly `### <ID> · <status> · <tag>`, and the status is
  `proposed`, `approved` or `struck`. `scripts/keypoints.py` reads and edits these lines.
- **Anchor.** `00:41:10` for pytranscribe output, `§ <section heading>` for a cleaned
  transcript, `avsnitt 4.3.2` for a compendium.
- **Quote.** It makes fact-checking fast. You (in self-review) and the teacher can check a
  question against the quote without reopening the recording.
- **`used:`** lists `<deliverable file>#<question name>` entries separated by commas, or `—`
  when the point is unused. Record it with `keypoints.py use` once a deliverable is accepted.

## IDs

- **Prefix.** For a recording, the lecture date plus a letter for the recording's order that
  day: `2026-09-08a`, `2026-09-08b`. For a compendium, a chapter tag: `kap3`, `varme-ledning`.
- **Number.** Two digits, assigned in source order, and **never renumbered**. Points found
  later get the next free number. Struck points stay in the file, so they are never proposed
  again.

## Step 1: the teacher reviews the list (once per source)

A new key-point list is reviewed **once**: is each point worth testing at all, in any quiz or
exam? The decision belongs to the point and lasts. Which points go into a particular quiz is a
separate, later decision (step 2, composing; see deliverables.md).

1. **Write the review page** next to the key-point files (no `NN_` prefix, so the sync ignores it):
   ```
   uv run scripts/keypoints.py review-page "<file1>.keypoints.md" "<file2>.keypoints.md" \
          --title "Granska nyckelpunkter — 2026-09-08" --out "<folder>/granska-nyckelpunkter.html"
   ```
   Each point gets **Behåll** or **Stryk**. `procedure` points start as Stryk and everything else
   as Behåll. Flags are shown in amber, and every point shows its source quote.
2. **Open it for the teacher** (Windows: `Start-Process "<page>"`; macOS: `open`) and **stop**.
   Tell them in a few lines:
   - the page shows N points from M sources;
   - they choose Behåll or Stryk per point, then click "Kopiera mina val";
   - they paste the text into the chat;
   - anything you flagged (doubtful facts, uncertain transcription).
3. **Apply the pasted text.** Save it to a file and run
   `uv run scripts/keypoints.py apply <key-point files> --choices <file>`.
   - Stryk becomes `struck`, everything else `approved`, written to the files.
   - If a number doesn't match, nothing is written and the problem is named.
4. Confirm in one line how many points are struck and how many approved.

If the teacher prefers chat, list the points compactly per source (`01 [tag] claim`, one line
each) and accept answers like "2026-09-08a: stryk 1–4, 9". Expand ranges and tags yourself, then
run `keypoints.py set FILE --strike … --approve-rest`.

If the teacher adds a point ("lägg till att …"), append it with the next free number, status
`approved`, and a source anchor you have checked.

The review can be repeated later: `review-page` starts from the current statuses.

## Reusing existing files

If a source already has a `.keypoints.md`, do not extract it again; read the file instead. If
the teacher asks for a fresh look, add only the missing points, with new numbers and status
`proposed`, and present just those.

`keypoints.py summary FOLDER` shows the state of every key-point file at once.
