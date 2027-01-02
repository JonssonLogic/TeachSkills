# screencast-chapter

Turns a screen recording of software work into a chapter of a Quarto book, compendium or course:
the settings in the program's own words, every number read from the screen, figures in which each
dialog is cropped and zoomed beside the model, and a link to the video. One of the
[TeachSkills](../../README.md) skills, written with AI ([how](../../README.md#made-with-ai)).

**Status:** 0.1.0 ([CHANGELOG.md](CHANGELOG.md)). Built from a method worked out by hand on three
recorded SolidWorks sessions (linear static studies and a topology study with a slicer), whose
chapters the teacher reviewed. The script is tested on a real recording; the skill as a whole has
not yet made a chapter on its own.

## What it does

```
YouTube link or recording
  └─ screencast.py fetch ──► video, info, contact sheets
  └─ pytranscribe ─────────► transcript (order and reasons)
                                 │
                                 ▼
                     screencast-chapter
                       0. already a chapter? model chapter, project, style guide
                       1. read every contact sheet and the whole transcript
                       2. every value read from a full-resolution frame
                       3. figures: the dialog cropped beside the zoomed model
                       4. the chapter, in the model chapter's form, registered in the project
                       5. checks, render, hand-over ◄── teacher
```

- **Numbers from the screen:** the transcript gives the order and the reasons; every value the
  chapter states is read from a frame. Values only spoken are marked as approximate or left out,
  and listed in the hand-over.
- **Readable figures:** a 1080p screen shrunk into a text column is unreadable, so each figure
  puts the dialog and the model side by side, both scaled up to the same height.
- **The teacher's form:** a model chapter and a style guide from the preferences decide the
  headings, the wording and how a chapter is registered.
- **No duplicates:** a recording that already has a chapter is reported, not written again.
- It never commits, pushes or publishes.

## Using it

1. Install TeachSkills (see the [main README](../../README.md#installing)). The installer creates
   your private `preferences.md` and feedback log; fill in at least `project` and
   `model_chapter`.
2. Open Claude Code in your book or course project and paste a link: "Gör ett kapitel av den här
   videon på samma sätt som kapitlet om plattan".
3. Read the chapter and the hand-over, and answer in the chat.

Needs [ffmpeg](https://ffmpeg.org/) on PATH, [uv](https://docs.astral.sh/uv/) (which installs
the script's packages, among them yt-dlp), [Quarto](https://quarto.org/) to render, and
[pytranscribe](../../README.md#the-tools-around-the-skills) for the transcript (or your own
transcriber, named in the preferences).

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | the instructions Claude follows |
| `reference/chapter.md` | the chapter's form, language and numbers; the hand-over |
| `reference/figures.md` | the composite figures: crops, variants, finding boxes, naming, captions |
| `reference/feedback.md` | the feedback log and the improvement passes |
| `scripts/screencast.py` | `covered`, `fetch`, `frame`, `composite`, `check` |
| `examples/` | an invented chapter ("hook bracket") and its figure spec |
| `feedback/` | templates for the teacher's private `preferences.md` and feedback log |
| `CHANGELOG.md` | the versions |
| `DESIGN.md` | why the skill works the way it does, and the checks (for developers; not installed) |
| `evals/` | trial requests (for developers; not installed) |
