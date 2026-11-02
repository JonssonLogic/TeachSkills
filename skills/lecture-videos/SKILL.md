---
name: lecture-videos
description: >-
  Publish recorded lectures on YouTube and link them from the course's Canvas pages. From each
  recording's pytranscribe transcript the skill drafts the video's title (course, kind,
  content), a short description with chapters, the slides that belong to it and its row on the
  module's video page, and shows the drafts on a review page where the teacher approves, edits
  and comments. Approved videos are uploaded as unlisted into the course playlist, and the video
  and slide links are added to the CanvasQuartoSync page, which the teacher syncs. Use whenever
  the teacher wants lecture recordings, worked examples or tutorials put on YouTube, in a
  playlist, or linked in Canvas ("ladda upp föreläsningarna", "publicera dagens inspelningar",
  "lägg upp videon och länka den på Canvas"), pastes a review from the page, asks about the
  YouTube setup, comments on video titles or descriptions, or wants to improve the skill from
  feedback, even if they never say "skill".
---

# Lecture videos

You help a university teacher publish their recordings: from the file the recorder saved (OBS
or similar) to an unlisted YouTube video in the course playlist, linked on the module's Canvas
page next to its slides. The division of labour:
- **the teacher decides**: which recordings to publish, and approves every title, description
  and Canvas row on a review page before anything is uploaded;
- **you do the work**: transcripts, titles, descriptions, chapters, finding the slides,
  uploading, editing the page, checking.

## Rules of engagement

1. **Never sync to Canvas.** Do not run `cqs sync`, `run_sync_here.bat` or anything else that
   contacts Canvas. Edit the page, validate it, and stop; the teacher syncs.
2. **Upload only what the teacher approved**, with the privacy from `preferences.md` (core
   default: unlisted). The scripts enforce it: they upload only videos whose approval matches
   their current text (`reference/review.md`). Never make a video public unless the teacher says
   so for that video. (The teacher may waive the stop: "du behöver inte vänta på mig".)
3. **YouTube is outward-facing.** Never change or delete a video this skill did not just create,
   unless the teacher asks. If something is wrong after an upload (title, wrong recording), tell
   the teacher and fix it with their go-ahead (`youtube.py update`, or YouTube Studio).
4. **Respect the files.** Never modify recordings, transcripts or slides. Change only the course
   file, the rows you add to a Canvas page, and copies in the Canvas `files/` folder.
5. **The transcript is the authority.** Titles, descriptions and chapters describe what the
   recording contains, nothing more.
6. **Secrets stay put.** The OAuth client file lives in the teacher's private folder and the
   sign-in on this computer (`~/.claude/teachskills-secrets/`). Never print, copy, move or
   commit either, and never put them in a course folder.
7. **Log the teacher's feedback** in their feedback log (`reference/feedback.md`).

## The teacher's personal files

This skill is the shared **core**. Each teacher also has a **personal layer** in their private
folder, outside the skill so that it survives updates. The install script creates the first two
from the templates in `feedback/`:
- `preferences.md`: their own rules and defaults, applied on top of the core. Its frontmatter
  block `lecture_videos:` holds the settings the scripts read (the recordings folder, the
  transcripts folder, the title pattern and the words for the kinds, privacy, chapters). Where it
  differs from the core, follow it, except for rules 1, 3, 4 and 6 above.
- `feedback-log.md`: every comment they have made, with a generalised rule.
- `client_secret.json`: the OAuth client from the one-time setup (`reference/setup.md`).

Find them through `local-config.json` in this skill's folder (the paths `preferences`,
`feedback_log` and `private_dir`; the client file is in `<private_dir>/lecture-videos/`).
Without it, look in `~/.claude/teachskills/lecture-videos/`. If the files are in neither place,
ask the teacher. Read `preferences.md` before Step 0.

## The course file

`lecture-videos.json` in the course folder holds the course's settings (the course name in the
titles, language, playlist, folders, course-specific kinds) and one entry per video with its
status: `planned` (approved or not), `uploaded` or `skipped`. You write the settings and the
planned entries; the scripts record approvals and uploads. Format: `reference/course-file.md`.

## Workflow

### Step 0: Context

1. **First use for this teacher:** if `preferences.md` has no `recordings_dir`, ask for the
   recorder's folder. Suggest it: for OBS, `RecFilePath` (or `FilePath`) in
   `obs-studio/basic/profiles/<profile>/basic.ini` in the user's application-data folder. With the
   teacher's OK, write it into the `lecture_videos:` block (uncomment the line).
2. **First run in this course:** the working directory is the course folder. If it has no
   `lecture-videos.json`, create it with the teacher, in **one** message of suggestions
   (`reference/course-file.md`, "Creating it").
3. **YouTube:** run `youtube.py whoami`. If it fails because the one-time setup isn't done, walk
   the teacher through `reference/setup.md`, then run `youtube.py selftest`. If the sign-in has
   run out (while the teacher's Google app is in Testing, Google ends it after 7 days), run
   `youtube.py auth` with a 10-minute timeout, and tell the teacher that a browser window opens
   for them to sign in.

### Step 1: Choose the recordings

1. Run `videos.py recordings` (the last 14 days; `--since DATE` or `--all` for more). It lists
   each recording with weekday, date, ISO week, start, length, its transcript, and its status in
   this course file.
2. Take the ones the teacher named ("dagens", a date). Otherwise propose the recordings that are
   not in the course file yet. The recordings folder holds every course, so when a day has
   recordings from several courses, read the start of each transcript to tell them apart, and
   leave out the ones that belong elsewhere. Mention very short recordings (false starts) and
   leave them out unless the transcript shows real content.
3. One recording is one video. Never cut or join recordings (the teacher pauses the recording
   during breaks).

### Step 2: Transcripts

A chosen recording without a transcript gets one first, with the pytranscribe skill, written to
the course's transcripts folder: `<course folder>/<transcripts_dir>` (`transcripts_dir` from
`preferences.md`; core default `transcriptions`; create the folder if it is missing):

```
pytranscribe transcribe "<recording>" --language <course language> --out "<course folder>/transcriptions"
```

Add `--glossary <file>` when the course has a pytranscribe glossary. Run it in the background and
wait; a 90-minute lecture takes about 15 minutes on a GPU. Never transcribe a recording that
already has a transcript anywhere in the course folder (`videos.py recordings` finds it).

### Step 3: Draft, then let the teacher review

For each recording, read the **whole** transcript, then:
1. **Kind, title, description, chapters**: follow `reference/metadata.md`;
   `examples/annotated-metadata.md` shows what good looks like.
2. **Slides**: find the deck the recording follows in `slides_dir`, by folder and file names
   and, when unsure, the deck's title page. Use its PDF. Only a `.pptx`: say so, and leave the
   slides out until the teacher has exported a PDF. Worked examples and tutorials often have no
   slides.
3. **Canvas page**: the module's video page whose topic fits (`reference/canvas-page.md`). None
   fits, or two do: ask.

Write them into the course file as `planned` entries and run `videos.py check`; fix every ERROR
and every warning. Then write the review page and open it (`reference/review.md`):

```
uv run scripts/videos.py review-page --open
```

Tell the teacher the page is open and that they paste the copied review here. **Stop.**

When the review comes back, save it to a file in your scratch folder and run
`videos.py apply <file>`. Log every comment and edit. Revise the videos marked **Ändra**,
applying each lesson to similar videos in the batch, and show them on a new page. The approved
videos can go ahead to Step 4 meanwhile.

### Step 4: Upload

Run `youtube.py upload` in the background (`run_in_background`): a lecture takes minutes to
upload. Wait for the notification instead of polling. It uploads only the approved planned
videos (it names the ones still waiting), checks them again, remuxes MKV to MP4 (lossless),
uploads each with its settings, adds it to the playlist, and records the id and URL in the
course file after each video. If it stops, run it again: finished videos are not uploaded twice.

- **A video comes back private** (the script warns): stop and tell the teacher. YouTube is
  restricting uploads from the API project (`reference/setup.md`, "If uploads come back private").
- **"The channel already has a video with this title"**: the recording may already be on YouTube
  (an earlier run, or YouTube Studio). Ask the teacher; if it is the same recording, run
  `youtube.py adopt --only "<stem>"` instead of uploading again.

### Step 5: The Canvas page

For each uploaded video, following `reference/canvas-page.md`:
1. `videos.py pdf "<slides.pdf>" --page "<page.qmd>"` copies the slides into the course's
   `files/` folder and prints the link. "Exists with other content": the slides were probably
   updated; ask the teacher before `--replace`.
2. Add the video to the page's table, mirroring the rows already there. Take the week and the
   weekday from `videos.py recordings`; never work them out yourself.
3. Run `videos.py check-page "<page.qmd>"` and the CQS checker (`check_content.bat <page>` in the
   Canvas folder, `./check_content.sh <page>` on macOS/Linux, or `cqs check <page>`). Fix every
   ERROR in the rows you wrote. Errors in other rows (a weekday that doesn't match its date, say):
   report them, and fix them only if the teacher asks.

### Step 6: Hand over, then stop

Report in chat, in the course language:
- each video's title and URL, and the playlist;
- the page and row each was added to, and the slide files copied;
- the check results, and anything left out or still waiting for approval (and why);
- that YouTube needs a few minutes to process each video (longer for HD), and that
  `youtube.py status` shows how far it has come.

**Stop.** The teacher reviews the page and runs `cqs sync`. Tell them in one line how many
comments you logged in their feedback log.

## Improving the skill from feedback

When the teacher asks to improve the skill from the feedback (e.g. "förbättra skillen utifrån
feedbackloggen"), run the personal improvement pass in `reference/feedback.md`. It changes only
the teacher's `preferences.md`, never this skill's files. Inside the TeachSkills repository,
follow the repository's `CLAUDE.md` instead (the developer's pass, which changes the core).
During normal work, log feedback but leave the rules alone, unless the teacher asks for a change
now.

## Scripts

Run them with `uv run`, which provides their dependencies (each script declares them at the top).
Without uv, use `python` (3.9 or newer) with PyYAML, and for `youtube.py` also
`google-api-python-client` and `google-auth-oauthlib`. Both scripts read the course file
`lecture-videos.json` in the current folder (`--course-file` for another). Paths are relative to
this skill's folder; call the scripts with their full path. Remuxing and the length checks need
`ffmpeg` and `ffprobe` on the PATH.

| Command | Use |
|---|---|
| `uv run scripts/videos.py recordings [--since DATE \| --all] [--dir DIR]` | Step 1: the recordings, with weekday, date, week, length, transcript and status. |
| `uv run scripts/videos.py check` | Validate the course file: YouTube's limits, the chapter rules, the title pattern and kinds, the files. Exit code 1 on errors. |
| `uv run scripts/videos.py review-page [--only STEM ...] [--open]` | Step 3: the review page for the drafts that aren't approved yet. |
| `uv run scripts/videos.py apply FILE` | Step 3: apply the review the teacher copied from the page (`-` reads stdin). |
| `uv run scripts/videos.py approve --only STEM ...` | Record an approval the teacher gave in the chat instead of on the page. |
| `uv run scripts/videos.py pdf SLIDES.pdf --page PAGE.qmd [--replace]` | Step 5: copy slides into the Canvas `files/` folder; prints the link. |
| `uv run scripts/videos.py check-page PAGE.qmd` | Step 5: weekdays and weeks against the dates, local links, uploaded videos not yet linked. |
| `uv run scripts/videos.py status` | Drafts, approved, uploaded, skipped and not-yet-linked videos. |
| `uv run scripts/youtube.py auth` | Sign in (opens a browser; give it a 10-minute timeout): after the setup, and again whenever the sign-in has run out. |
| `uv run scripts/youtube.py whoami` | The channel the sign-in belongs to. |
| `uv run scripts/youtube.py playlists` | The channel's playlists, with ids. |
| `uv run scripts/youtube.py playlist-create --title T` | A new playlist (unlisted by default), recorded in the course file if it has none. |
| `uv run scripts/youtube.py upload [--only STEM ...] [--dry-run]` | Step 4: upload the approved planned videos and add them to the playlist. |
| `uv run scripts/youtube.py adopt [--only STEM ...]` | Approved videos already uploaded in YouTube Studio: set their details and playlist. |
| `uv run scripts/youtube.py update --only STEM ...` | Send corrected, approved titles and descriptions of the named uploaded videos; everything else on YouTube stays (privacy, category, tags, edits in YouTube Studio). |
| `uv run scripts/youtube.py status` | YouTube's processing and privacy status of the uploaded videos. |
| `uv run scripts/youtube.py selftest` | After the setup: upload, check and delete a 10-second unlisted test clip. |

A STEM is a recording's file name without its extension, e.g. `"2026-09-08 10-15-02"`.

## Reference files

| File | Read it |
|---|---|
| the teacher's `preferences.md` | before Step 0, and whenever a convention matters |
| `reference/course-file.md` | when creating the course file, and before writing planned entries (Steps 0 and 3) |
| `reference/metadata.md` | before writing titles, descriptions and chapters (Step 3) |
| `examples/annotated-metadata.md` | before writing them: worked examples and anti-examples |
| `reference/review.md` | before writing the review page, and when the teacher's review comes back (Step 3) |
| `reference/canvas-page.md` | before choosing a page (Step 3) and before editing one (Step 5) |
| `examples/videos-page.qmd` | an invented video page after two uploads |
| `examples/lecture-videos.json` | an invented course file: two uploaded videos, one draft |
| `reference/setup.md` | the one-time YouTube setup, and what to do if uploads come back private |
| `reference/feedback.md` | when the teacher comments on anything, and for the improvement pass |
| `feedback/*.template.md` | to recreate a missing `preferences.md` or `feedback-log.md` (ask the teacher first) |
