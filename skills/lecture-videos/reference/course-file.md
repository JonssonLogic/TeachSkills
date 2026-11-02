# The course file: lecture-videos.json

One file per course folder, next to the course's other folders. It holds the course's settings
and one entry per video, so it is also the course's record of what is on YouTube. It is course
material: it lives in the course folder, never in a repository of tools.

## Format (`lecture-videos/1`)

```json
{
  "schema": "lecture-videos/1",
  "course": "Värmeöverföring",
  "language": "sv",
  "playlist": "PL...",
  "canvas_dir": "Canvas",
  "slides_dir": "1. Föreläsningar",
  "kinds": ["Laboration"],
  "videos": [
    {
      "recording": "D:/Inspelningar/2026-09-08 10-15-02.mkv",
      "recorded": "2026-09-08T10:15:02",
      "kind": "Föreläsning",
      "title": "Värmeöverföring - Föreläsning - Första termiska studien på en kylfläns",
      "description": "Vi gör ...\n\nInnehåll:\n00:00 ...\n\nInspelad 2026-09-08.",
      "page": "Canvas/02_Kylning_av_elektronik/05_videos_från_föreläsningar.qmd",
      "slides": ["1. Föreläsningar/2. Kylflänsar/2. Första termiska studien på en kylfläns.pdf"],
      "status": "planned",
      "approved": "3f9c2a71b0d4"
    }
  ]
}
```

A complete invented file: `examples/lecture-videos.json`.

| Field | What it holds | Written by |
|---|---|---|
| `course` | the course name as it appears in the titles; short enough that titles stay under 100 characters | you, with the teacher |
| `language` | the course language as a code (`sv`, `en`): the videos' language, and the words for the kinds | you |
| `playlist` | the YouTube playlist id (`PL…`) the videos go into | you, or `youtube.py playlist-create` |
| `canvas_dir` | the CanvasQuartoSync course folder (the one with `config.toml`) | you |
| `slides_dir` | the folder with the lecture slides | you |
| `kinds` | optional: the course's own words for `{kind}`, **added to** the teacher's (`preferences.md`) or the core's, e.g. `["Laboration", "Seminarium"]` | you, when the teacher wants them |
| `videos[].recording` | the recording's path, as `videos.py recordings` printed it | you |
| `videos[].recorded` | when the recording started (from the file name), `YYYY-MM-DDThh:mm:ss` | you |
| `videos[].kind` | the kind, as in the title | you |
| `videos[].title`, `.description` | `reference/metadata.md` | you, approved by the teacher |
| `videos[].tags` | optional list of tags; none by default | you, if the teacher wants them |
| `videos[].privacy` | optional, overrides the privacy in `preferences.md` for this video only, and only when the teacher asked | you |
| `videos[].page` | the Canvas page the video is linked from | you |
| `videos[].slides` | the slide PDFs that belong to the video (may be empty) | you |
| `videos[].status` | `planned`, then `uploaded`; `skipped` when the teacher chose "Inte nu" | you write `planned`; the scripts the rest |
| `videos[].approved` | the teacher's approval: a fingerprint of the texts, kind, slides, page and privacy (`reference/review.md`) | `videos.py apply` or `approve` |
| `videos[].video_id`, `.url`, `.uploaded`, `.playlist_item` | the result of the upload | `youtube.py` |

All paths except `recording` are relative to the course file's folder; `recording` may be
absolute (the recorder's folder is usually outside the course folder). Transcripts are not
listed here: new ones go to the teacher's transcripts folder (`transcripts_dir` in
`preferences.md`, default `transcriptions` in the course folder), and the scripts find existing
ones anywhere in the course folder.

## Rules

- Write the settings and the `planned` entries yourself. Never write `approved`, `video_id`,
  `url`, `uploaded` or `playlist_item`, and never set `uploaded` or `skipped` by hand: the scripts
  set them, so the file never claims an approval or an upload that did not happen. (When the
  teacher says a video is already on YouTube, use `youtube.py adopt`, or ask.)
- Any change to an approved entry's texts, kind, slides, page or privacy cancels the approval;
  show the video to the teacher again.
- Don't edit the file while `youtube.py upload` runs: it rewrites the file after each video.
- Run `videos.py check` after every change you make.
- Changing the title or description of an uploaded entry changes nothing on YouTube by itself:
  after the teacher has approved the change, run `youtube.py update --only "<stem>"`.
- Keep entries after upload, and skipped ones: they are the record of the course's videos.
- A skipped video the teacher wants after all: set its status back to `planned` and review it.

## Creating it

On the course's first run, ask in **one** message, with your suggestions filled in:

| Setting | Suggest |
|---|---|
| `course` | the course name from the CQS `config.toml` (`course_name`) or the folder name; a shorter form if titles would exceed 100 characters (course + kind + a 50-character topic) |
| `language` | from `config.toml` (`language = "swedish"` → `sv`), else the teacher's preferences |
| `playlist` | run `youtube.py playlists` and suggest the one that matches the course; else offer to create one after the file exists: `youtube.py playlist-create --title "<course> <semester>"` (unlisted, like the videos; it records the id in the course file) |
| `canvas_dir` | the folder under the course folder that has CQS's `config.toml` |
| `slides_dir` | the folder the teacher's preferences name, else a folder whose name has "föreläsning", "lecture" or "slides" |
| `kinds` | only if the course has kinds of recordings beyond the teacher's usual ones (labs, seminars) |

Then write the file with `"schema": "lecture-videos/1"` and `"videos": []`, and run
`videos.py check`.
