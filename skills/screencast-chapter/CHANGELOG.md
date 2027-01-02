# Changelog: screencast-chapter

Releases are tagged `screencast-chapter-vX.Y.Z` in the TeachSkills repository.

## 0.1.0 — 2026-12-22

The first version, built from the method worked out by hand on recorded SolidWorks sessions.

- Workflow: check that the recording has no chapter yet; fetch it and make contact sheets;
  transcribe with pytranscribe (or the teacher's own command); read every sheet and the whole
  transcript; read every value from a full-resolution frame; build composite figures of the
  dialog and the zoomed model; write the chapter in the form of the teacher's model chapter;
  register, check, render; hand over with the spoken-only values, what was left out and the
  caveats put into words; stop. Never commits, pushes or publishes.
- `scripts/screencast.py`: `covered` (files that already link the video), `fetch` (yt-dlp,
  `info.json`, contact sheets from keyframes with time stamps), `frame` (full-resolution frames),
  `composite` (figures from a JSON spec of crops, one height, at most 1800 px wide), `check`
  (images exist, have captions and labels, are referenced and not too wide; the video is linked;
  no em dashes; spec times inside the video).
- An invented example: a chapter on a hook bracket and its figure spec.
