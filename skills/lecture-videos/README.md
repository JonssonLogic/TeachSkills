# lecture-videos

Publishes recorded lectures: each recording becomes an unlisted YouTube video in the course's
playlist, with a title and a short description with chapters written from its transcript, and a
link on the module's Canvas page next to its slides. One of the [TeachSkills](../../README.md)
skills, written with AI ([how](../../README.md#made-with-ai)).

**Status:** 0.1.1 ([CHANGELOG.md](CHANGELOG.md)). The scripts are tested offline, against a
simulated YouTube and, for the review page, in a simulated browser. In use since November 2026,
publishing the recordings of a live course.

## What it does

The teacher decides which recordings go up and approves every text; the skill does the rest:

```
recording (OBS .mkv, named by date and time)
  └─ pytranscribe ──► transcript in the course's transcriptions/ folder
                          │      + slides (PDF) in the course folder
                          ▼
                     lecture-videos
                       1. which recordings belong to this course
                       2. title, description, chapters, slides, Canvas page
                       3. review page: Godkänn / Ändra / Inte nu, edits, comments ◄── teacher
                       4. upload the approved ones: unlisted, in the course playlist
                       5. a row on the module's video page + the slides (CQS .qmd)
                          │
                          ▼  teacher reviews and runs the sync (never the AI)
                       Canvas
```

- Titles follow a pattern (default `Kurs - Föreläsning/Räkneexempel/Genomgång - innehåll`); a
  course can add its own kinds.
- Descriptions: a 1–3 sentence summary, chapters from the transcript's timestamps, the
  recording date. No links, nothing about students or exams.
- The drafts are shown on an HTML review page, like course-quiz's: approve, edit in place or
  comment, then copy the review into the chat. Only approved videos are uploaded, and a change
  after approval needs a new approval (the scripts check it).
- MKV is remuxed to MP4 without re-encoding before upload.
- Checks: YouTube's limits and chapter rules, the title pattern, weekdays and weeks on the
  Canvas page against the dates, and CanvasQuartoSync's own checker.
- It never syncs to Canvas, and never touches videos it didn't upload.

## Using it

1. Install TeachSkills (see the [main README](../../README.md#installing)). The installer creates
   your private `preferences.md` and feedback log.
2. Once: create your own Google Cloud project with access to your channel. The steps are in
   [reference/setup.md](reference/setup.md) (about 20 minutes; Claude walks you through them).
   Google keeps such a private app in "Testing", so you sign in again in the browser about once
   a week; the skill tells you when.
3. Open Claude Code in a course folder and ask, for example, "Publicera dagens föreläsningar".
   The first time, the skill asks for your recorder's folder and saves it in your preferences.
   The first time in a course, it creates `lecture-videos.json` there with you (the course name
   for titles, the playlist, the folders). New transcripts go to `transcriptions/` in the course
   folder.

Needs [uv](https://docs.astral.sh/uv/) (or Python 3.9+ with PyYAML, `google-api-python-client`
and `google-auth-oauthlib`), [ffmpeg](https://ffmpeg.org/) (`ffmpeg` and `ffprobe` on the PATH),
[pytranscribe](../../README.md#the-tools-around-the-skills) for the transcripts, and
CanvasQuartoSync for the Canvas pages.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | the instructions Claude follows |
| `reference/` | the course file, titles and descriptions, the review, the Canvas page, the one-time setup, feedback |
| `examples/` | an invented course file, video page, and annotated titles and descriptions |
| `scripts/` | `videos.py` (recordings, checks, review page, approvals, Canvas helpers; offline), its page template `review-page.html`, and `youtube.py` (sign-in, playlists, upload, status) |
| `feedback/` | templates for the teacher's private `preferences.md` and feedback log |
| `CHANGELOG.md` | the versions |
| `DESIGN.md` | why the skill works the way it does (for developers; not installed) |
| `evals/` | trial requests and what a good run must achieve (for developers; not installed) |
