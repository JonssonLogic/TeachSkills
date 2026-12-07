# lecture-videos: design

Why [lecture-videos](README.md) works the way it does: the decisions, what the YouTube research
found, how the skill was verified, and the checks to run after a change. This file is for
developers; the installers leave it out.

**Goal:** take the admin out of publishing recorded lectures. The teacher records (OBS), and
used to upload each file to YouTube by hand as unlisted, put it in the course's playlist, and
link it from the module's Canvas page with its slides. The skill does all of that; the teacher
chooses the recordings and approves the texts.

**Status (2026-11-02):** version 0.1.1. Both scripts are tested offline, `youtube.py`'s upload
logic against a simulated YouTube service, and the review page in a simulated browser (jsdom).
On the teacher's channel the sign-in and `selftest` work; no lecture has been uploaded yet.

**Status (2026-12-07):** in use since November 2026: the recordings of a live course are
uploaded into its playlist and linked on its Canvas pages. What that use taught is in the
developer's private feedback log, waiting for the next improvement pass.

## Decisions

| Topic | Decision |
|---|---|
| Where it lives | **A skill in TeachSkills, not a CQS feature and not its own repository** (the teacher's decision, 2026-11-02). The 2026-10-11 toolkit design had planned a separate repository for a video tool, because it talks to an external service with credentials. But the API part is one small script that serves only this skill, and most of the work is judgment: titles, descriptions, chapters, Canvas rows. It moves to its own repository if the script grows into software (other platforms, use without Claude). |
| Platform | **YouTube, through the YouTube Data API v3** with the teacher's own Google Cloud project and OAuth client. Browser automation of YouTube Studio was rejected (fragile, against YouTube's terms); no-code services (Zapier, Make) were rejected (files must go through cloud storage, another account with limits and costs). |
| Upload restriction | Uploads from unaudited API projects were locked as private from 2020 on; the reference says they no longer are (below). `selftest` checks it on the teacher's channel, `upload` warns on every private result, and `adopt` is the fallback: the teacher uploads in YouTube Studio, the script does the rest. |
| Sign-in | OAuth for installed apps (loopback redirect), one scope: `youtube.force-ssl`, which covers uploads, playlists, updates and later captions. The Google app stays in **Testing**, with the teacher as its test user: Google no longer lets an app be published without a public home page and privacy policy on an authorized domain, even one only its developer uses. In Testing, refresh tokens expire after 7 days, so the teacher signs in about once a week: `whoami` at the start of a run finds out, and `auth` renews it. Publishing (with the two pages; unverified is fine for one user) is optional and removes that. |
| Secrets | The OAuth client file is in the teacher's private folder (it travels with them, e.g. in Dropbox; Google does not treat a desktop client's secret as confidential). The sign-in token stays on the computer (`~/.claude/teachskills-secrets/`), outside synced folders and outside the skill folder, which the installers replace. |
| Course file | `lecture-videos.json` in the course folder: the course's settings plus one entry per video. Claude writes the planned entries; only the scripts write approvals and upload results, so the file never claims either without it happening. It is written after each video, so an interrupted run resumes. |
| Course settings: JSON, not TOML | Course-specific settings (e.g. the course's own `kinds`) go in the course file, not in a separate TOML file (the teacher asked, 2026-11-02). One file per course keeps everything about its videos together; the scripts write to it (the playlist id, approvals, uploads), and Python 3.9's standard library can neither read nor write TOML (`tomllib` is 3.11+ and read-only), so TOML would add packages for little gain. CQS's `config.toml` belongs to CQS and is not written to. Course kinds **add to** the teacher's (or the core's) words. |
| Review | The drafts are shown on an HTML page in the style of course-quiz's review pages (the teacher's wish): Godkänn / Ändra / Inte nu per video, the title, description and slides editable in place, a comment per video and a general one, and "Kopiera min granskning", whose text `videos.py apply` reads. A comment switches the card to Ändra, so a request for a change is never approved by mistake. "Inte nu" gives the status `skipped`, so the recording isn't proposed again. |
| Approval | The teacher's approval is stored as a fingerprint of what they saw (texts, kind, slides, page, privacy). `upload`, `adopt` and `update` act only on videos whose fingerprint still matches, so a draft can't be uploaded unreviewed, and a change after approval needs a new one. `videos.py approve` records an approval given in the chat. |
| Corrections | `update` changes only what the skill manages. It reads each named video from YouTube and sends its snippet back with the course file's title and description (and tags, if the course file has its own); the languages go in only where YouTube has none, and privacy and the recording date are never sent. So a category, tags or an audio language the teacher set in YouTube Studio survive a correction. It needs `--only`, so a correction never touches every video in the course. `adopt` still sets everything: it takes over a fresh Studio upload. |
| Page code | `review-page.html` is this skill's own template, with course-quiz's colours and components copied in. `shared/README.md` names the page shell as the first candidate for shared code; extracting it means changing course-quiz too, so it waits until one of the two pages changes next. |
| Transcripts | New transcripts go to `transcriptions/` in the course folder (the teacher's wish), a setting in `preferences.md` (`transcripts_dir`). Existing transcripts anywhere in the course folder are found and reused, never made again. |
| Personal setup | The installer creates the teacher's `preferences.md` and feedback log from the templates; the skill fills in the recordings folder on first use, with the teacher's OK. (An early draft wrote the teacher's preferences directly; the teacher wanted that to be part of installing and using the skill.) |
| One recording, one video | No cutting or joining: the teacher pauses OBS during breaks, so a recording is a teaching session, and the transcript's timestamps match the video. |
| Which recordings | The recorder's folder holds every course; the teacher works in one course folder. The skill proposes the new recordings and tells courses apart by their transcripts; the teacher confirms in the draft. |
| Titles | A pattern with `{course}`, `{kind}`, `{topic}` and, if wanted, `{year}` (the recording's year; the teacher puts it after the course name, in their preferences, to see at a glance which run of a course a video is from); core default `{course} - {kind} - {topic}`, with kinds Föreläsning / Räkneexempel / Genomgång (sv) and Lecture / Worked example / Tutorial (en). The pattern and the words are settings in `preferences.md`, and the check enforces them. |
| Descriptions | A 1–3 sentence summary, chapters, a date line. No links, nothing about students, exams or administration: an unlisted video is public to anyone with the link, and outlives the course run. |
| Chapters | On by default; YouTube's rules are checked (first at 00:00, at least three, increasing, each at least 10 s, the last too, which needs ffprobe). |
| Captions | Not uploaded in 0.1.0. YouTube auto-captions Swedish; uploading pytranscribe's KB-Whisper captions (probably better on technical terms) needs an SRT writer and line splitting, and the teacher did not ask for it. The scope already allows `captions.insert`. |
| Formats | OBS's MKV is not on YouTube's list of formats: remuxed to MP4 with ffmpeg (`-c copy`, so lossless and fast). Already-supported files go up as they are. |
| Privacy | Unlisted by default; `privacy` in preferences, or per video only when the teacher asks. Playlists are created with the same privacy. |
| Duplicates | Before uploading, the channel's latest 50 uploads are compared by title: a match stops the run and points to `adopt`. |
| Comments | The API cannot set them per video; the setup guide points to the channel default. |
| Canvas | Claude adds rows to the teacher's own module page, mirroring its rows. The slides are copied into the CQS `files/` folder under a link-safe name (lowercase, underscores), the same names CQS's import produced. Weekday and week come from the script, and `check-page` checks every day row against its date, because a weekday that doesn't match its date is the typical slip on these pages. The skill never syncs. |
| Two layers | The core (this folder) and the teacher's `preferences.md` and feedback log (private). As in course-quiz. |

## The YouTube research (2026-11-02)

- **The upload restriction.** The `videos.insert` reference, last updated 2026-10-15, says:
  "Videos uploaded from unverified API projects are not restricted to private viewing mode." An
  archived copy from 2026-07-10 still had the 2020 notice ("All videos uploaded via the
  videos.insert endpoint from unverified API projects created after 28 July 2020 will be
  restricted to private viewing mode"). The revision history has no entry for the change, hence
  `selftest`, which confirmed it on the teacher's channel on 2026-11-02.
- **Quota.** Since 2026-06-01, `videos.insert` has its own quota bucket, 100 calls a day at 1 unit
  each (before: about 1600 units, from 2025-12-04 about 100, from the shared 10,000). Everything
  else shares 10,000 units a day: `playlistItems.insert` and `videos.update` cost 50,
  `captions.insert` 400, list calls 1.
- **OAuth.** External apps in Testing get refresh tokens that expire after 7 days. Unverified apps
  show a warning at sign-in and are limited to 100 users. Publishing an app needs a home page and
  a privacy policy link on the Branding page, with their domain authorized: Google's branding help
  says the links are "required for all external production apps", and since August 2026 the
  console's Publish app button stays disabled without them (its tooltip: "Valid app name, support
  email, homepage url, and privacy policy url are required"). Developer-forum threads from
  August–October 2026 show personal-use apps stuck there, with no answer from Google.
- **Limits.** Title at most 100 characters, description at most 5000 bytes, neither with `<` or `>`.
  Chapters: first at 00:00, at least three, ascending, at least 10 s each. Videos over 15 minutes
  need a verified channel.
- **Studio upload defaults** (privacy, category, language, …) apply only to uploads in the browser,
  which is what the `adopt` fallback relies on.
- **Updates.** `videos.update` replaces the whole of each part it sends: a snippet field left out
  is cleared. Videos that had no audio language got `en-US` from a snippet update without
  `defaultAudioLanguage` (2026-11-02), so uploads and `adopt` always send it, and `update` fills it
  in where YouTube has none. A read straight after an update can still return the old values for
  a few seconds.

## Verification (2026-11-02)

- **`videos.py`** on a scratch course with OBS-style test recordings (made with ffmpeg):
  `recordings` (times from file names, the file date as fallback, lengths, transcripts found,
  statuses), `check` on a deliberately broken course file (every rule fired: 16 errors and 9
  warnings, as intended), `pdf` (copy, already there, refused a changed file, `--replace`),
  `check-page` (a wrong weekday, a day under the wrong week, a missing link target; a table inside
  a code block ignored), `status`, and the preferences template (commented, set, invalid).
- **`youtube.py`** against a simulated YouTube service: 28 assertions over upload (progress, a
  retried 503, MKV remuxed and the temporary MP4 deleted, the course file updated, the private
  warning), a second run uploading nothing, a duplicate title stopping the run, an interrupted
  playlist step repaired by the next run without uploading twice, an unapproved draft left for
  later, `adopt`, `update` (refused without `--only` and until a changed title is approved; only
  the snippet sent),
  `status`, and `--only` not blocked by another draft's error. The remux keeps codecs and length
  (H.264 + AAC from OBS). The Google libraries' sign-in calls were checked against
  google-auth-oauthlib 1.5.0 and google-api-python-client 2.201.0.
- **The review page** in jsdom 26 (18 checks): four cards with weekday, date, week, row and file
  links; a comment switching to Ändra once, and not again after the teacher switched back;
  in-place edits keeping Godkänn with an "ändrad" badge; the title counter over 100; Inte nu;
  the counts; the copy dialog; choices and comments surviving a reload; Återställ; no script
  errors. The copied text, applied with `videos.py apply`, gave two approved, one to revise and
  one skipped, with the edits in place; a later change to an approved title made it a draft
  again, `approve` restored it, the next page showed only the one left to revise, and a review
  naming a skipped video was refused without changing anything.
- **On the teacher's channel** (2026-11-02, the Google app in Testing): `auth` (sign-in in the
  browser, the channel confirmed by the teacher); `selftest` (the 10-second clip stayed unlisted
  and was deleted, so the 2020 lock does not apply to this unaudited project); the channel's
  playlists and their videos read with the saved sign-in; a snippet update of three existing
  videos (title corrections the teacher asked for).
- **`update`** against a fake YouTube that keeps each video's snippet (12 checks): refused without
  `--only` and for an unapproved change, with nothing read or sent; only the snippet part sent;
  title and description from the course file; category, tags and languages set on YouTube kept;
  missing languages filled in; the course file's own tags replacing YouTube's; an unchanged video
  left alone; a deleted video stopping the run before anything is sent.
- **The `{year}` placeholder** (6 checks with `check` on variants of the example course file):
  titles without the year warn and name it, the recording's year passes, a wrong year warns, an
  unknown placeholder is refused, the core default still passes, and the kind is still checked.
- **Verified in use (2026-11 to 2026-12):** lecture-length uploads and playlist inserts, for a
  live course.
- **Not yet verified:** `adopt` and `update` on a real channel, and the sign-in running out after
  7 days.

## Invented examples

Every example in this folder comes from course-quiz's invented heat-transfer course,
"Värmeöverföring": the lecture recorded 2026-09-08 10-15-02 ("Första termiska studien på en
kylfläns"), a worked example from 13-05-40 the same day, and a tutorial on 2026-09-11. The video
ids (`EXAMPLE0001`) and the playlist id are placeholders. When adding examples, extend that
course or invent another, and never adapt a real course's titles, pages or dates.

## Checks

Run these from the repository root after any change to this skill:

```
uv run skills/lecture-videos/scripts/videos.py check --course-file skills/lecture-videos/examples/lecture-videos.json --no-files --no-preferences
uv run skills/lecture-videos/scripts/videos.py check-page skills/lecture-videos/examples/videos-page.qmd --course-file skills/lecture-videos/examples/lecture-videos.json --no-files
uv run skills/lecture-videos/scripts/youtube.py --help
```

- The first two must show 0 errors and 0 warnings; the third must list the commands (it proves
  the dependencies resolve).
- Also write the example's review page to a scratch folder:
  `uv run skills/lecture-videos/scripts/videos.py review-page --course-file skills/lecture-videos/examples/lecture-videos.json --no-files --no-preferences --out <scratch>/review.html`
  must write a page with 1 video.
- After a change to `review-page.html` or to the review text: drive the page in a browser, or
  in jsdom with `TextEncoder`, `confirm` and `HTMLDialogElement.showModal` stubbed. Edit, comment,
  choose Inte nu, reload, and copy. Then run `videos.py apply` on the copied text in a scratch
  course.
- After a change to a rule in `videos.py`: test it on a course file or page that breaks the rule
  and on one that follows it, in a scratch folder outside the repository.
- After a change to `youtube.py`: run `upload --dry-run` on a scratch course with a short test
  recording (`ffmpeg -f lavfi -i testsrc=duration=20 ...`), and test the changed path against a
  stub of the YouTube service (replace `youtube.service` and `youtube.MediaFileUpload`), or, with
  the developer's channel, `youtube.py selftest`.
- After a change to the example page: run the CQS checker on it in a throwaway course
  (`cqs init <scratch folder>`, copy the page into a module folder there, list that folder in
  `_modules.yml`, put the linked PDF in `files/`, and run `cqs check`).

## Layout

```
skills/lecture-videos/
├── README.md                    what the skill does, for people
├── SKILL.md                     workflow, rules, the teacher's stop, hand-over
├── CHANGELOG.md
├── DESIGN.md                    this file (not installed)
├── reference/
│   ├── course-file.md           lecture-videos.json: fields, who writes what, creating it
│   ├── metadata.md              kind, title, description template, chapters
│   ├── review.md                the review page, the copied text, apply, approvals
│   ├── canvas-page.md           choosing the page, the table rows, slides, checking
│   ├── setup.md                 the one-time Google Cloud setup; if uploads come back private
│   └── feedback.md              the two layers; logging; the improvement passes
├── feedback/
│   ├── preferences.template.md  starting point for a teacher's preferences.md
│   └── feedback-log.template.md starting point for a teacher's feedback log
├── examples/
│   ├── lecture-videos.json      an invented course file: two uploaded, one planned
│   ├── videos-page.qmd          an invented video page after two uploads
│   └── annotated-metadata.md    transcript to title, description and chapters; anti-examples
├── scripts/
│   ├── videos.py                recordings / check / review-page / apply / approve / pdf / check-page / status (offline)
│   ├── review-page.html         the review page's template (read by videos.py)
│   └── youtube.py               auth / whoami / playlists / playlist-create / upload / adopt / update / status / selftest
└── evals/                       trial requests (not installed)
```

## Change history

- 2026-11-02: first version. The teacher chose YouTube through the API (option A of the research),
  a skill in TeachSkills rather than a CQS feature or its own repository, titles as course, kind
  and content, a short description from a template, and the slides column filled from the
  course's lecture folder.
- 2026-11-02, after the teacher's first look: the drafts are reviewed on an HTML page like
  course-quiz's, and the scripts enforce the approval; transcripts go to `transcriptions/` in the
  course folder; course-specific kinds live in the course file (JSON, not TOML); the private
  files are created by the installer, and the recordings folder is asked for on first use.
- 2026-11-02, during the teacher's setup: Google's console would not publish the app without a
  public home page and privacy policy, so the setup keeps the app in Testing with the teacher as
  test user (a new sign-in every 7 days, caught by `whoami` at the start of a run), and
  publishing became optional. The setup guide got direct links to the console's pages.
- 2026-11-02, after the setup: the title pattern can contain `{year}`, the recording's year. The
  teacher compared the skill's titles with their earlier hand-made ones ("kind: topic", no
  course), kept the skill's pattern, and added the year after the course name.
- 2026-11-02 (0.1.1), after going through the skill's security with the teacher: `update` keeps
  everything the skill doesn't manage (a correction used to replace the whole snippet, dropping
  tags set in YouTube Studio) and needs `--only`.
