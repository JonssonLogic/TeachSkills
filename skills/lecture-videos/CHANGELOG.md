# Changelog: lecture-videos

Releases are tagged `lecture-videos-vX.Y.Z` in the TeachSkills repository.

## 0.1.1 — 2026-11-02

- `youtube.py update` reads each video from YouTube first and changes only the title and the
  description (and the tags, if the course file has its own). Category, tags, languages and other
  edits made in YouTube Studio stay. A language is filled in only where YouTube has none (left
  out, YouTube sets en-US).
- `update` needs `--only`: a correction never touches every video in the course at once.

## 0.1.0 — 2026-11-02

The first version.

- Workflow: on first use, ask for the recorder's folder and save it in the teacher's
  preferences; choose the course's recordings; transcribe the ones without a transcript
  (pytranscribe, into `transcriptions/` in the course folder); draft title, description,
  chapters, slides and Canvas page from the transcript; the teacher reviews on an HTML page;
  upload the approved videos; add the rows to the module's video page; validate; stop. The skill
  never syncs to Canvas.
- The course file `lecture-videos.json` (`lecture-videos/1`) in each course folder: the course's
  settings (with optional course-specific kinds) and a record of every planned, uploaded and
  skipped video.
- The review page (`videos.py review-page`), in the style of course-quiz's pages: Godkänn /
  Ändra / Inte nu per video, title, description and slides editable in place with live counters
  against YouTube's limits, comments, and one button that copies the review for the chat.
  `videos.py apply` applies it; `videos.py approve` records an approval given in the chat.
- Titles follow a pattern from the teacher's preferences, with `{course}`, `{year}` (the
  recording's year), `{kind}` and `{topic}`; core default `{course} - {kind} - {topic}`.
- Approvals are fingerprints of what the teacher approved: a later change makes the video
  unapproved again, and `youtube.py` uploads, adopts and updates only approved videos.
- `videos.py`: `recordings`, `check` (YouTube's limits, the chapter rules, the title pattern and
  kinds, the files), `review-page`, `apply`, `approve`, `pdf` (slides into the CQS `files/`
  folder under a link-safe name), `check-page` (weekdays and ISO weeks against the dates, local
  links, unlinked uploads) and `status`.
- `youtube.py`: `auth`, `whoami`, `playlists`, `playlist-create`, `upload` (MKV remuxed to MP4,
  resumable upload with retries, the course file updated after each video, a warning if YouTube
  makes a video private), `adopt` (videos uploaded in YouTube Studio), `update`, `status` and
  `selftest`.
- Two layers: the teacher's `preferences.md` (settings in its `lecture_videos:` block) and
  `feedback-log.md`, created by the installer and found through `local-config.json`. The OAuth
  client file lives in the private folder; the sign-in on the computer only
  (`~/.claude/teachskills-secrets/`).
- All examples are invented (course-quiz's invented heat-transfer course).
