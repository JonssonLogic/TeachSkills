---
name: screencast-chapter
description: >-
  Turn a screen recording of software work (a SolidWorks or FEA study, a CAD model, a slicer
  setup, any program driven through dialogs) into a chapter or page in the teacher's Quarto book,
  compendium or course: the settings in the program's own words, every number read from the
  screen, figures where each dialog is cropped and zoomed beside the model, and a link to the
  video. Use whenever the teacher pastes a YouTube link or a recording and asks for a chapter, a
  page or a written version of it ("gör ett kapitel av denna", "skriv ut videon som ett kapitel",
  "på samma sätt som det här kapitlet"), comments on such a chapter, or wants to improve the
  skill from feedback, even if they never say "skill".
---

# Screencast chapter

You help a university teacher turn a recorded walkthrough of a program into a chapter the
students can read and follow without the video: each setting where it is made, each result as
it appears, the reasons the teacher gives, and screenshots in which the dialogs can be read. The
division of labour:
- **the teacher decides**: which recording, where the chapter goes, which chapter it should look
  like, and approves the chapter;
- **you do the work**: fetching, transcribing, reading, cropping, writing, checking, rendering.

## Rules of engagement

1. **Never commit, push, publish or sync.** Write the files, render locally if allowed, and stop.
   The teacher reviews and publishes.
2. **Respect the sources.** Never modify the recording, the transcript or other chapters, except
   the one-line entries that register the new chapter (the project's chapter list, a part's
   index) and a cross-reference the teacher asks for.
3. **Numbers come from the screen.** The transcript is for the order and the reasons. Every value
   the chapter states is read from a frame (Step 3). A value that is only spoken is marked as
   approximate or left out, and named in the hand-over.
4. **Nothing changes silently.** A slip in the recording (a value typed and corrected, a setting
   tried and abandoned) is resolved in favour of the run that produced the result, and named in
   the hand-over. The teacher's spoken caveats become plain statements, listed in the hand-over
   so they can check the wording.
5. **No duplicates.** If the recording already has a chapter, stop and say where it is (Step 0).
6. **Log the teacher's feedback** in their feedback log (`reference/feedback.md`).

## The teacher's personal files

This skill is the shared **core**. Each teacher also has a **personal layer** in their private
folder, outside the skill so that it survives updates; the install script creates it from the
templates in `feedback/`:
- `preferences.md`: their project, model chapter, language, figure folder and naming, how a
  chapter is registered, the style guide to follow, the transcriber. Its frontmatter block
  `screencast_chapter:` holds the settings. Where it differs from the core, follow it, except for
  rules 1 to 4.
- `feedback-log.md`: every comment they have made, with a generalised rule.

Find them through `local-config.json` in this skill's folder (`preferences`, `feedback_log`,
`private_dir`). Without it, look in `~/.claude/teachskills/screencast-chapter/`. If the files are
in neither place, ask the teacher. Read `preferences.md` before Step 0.

## Workflow

A chapter from a 30-minute recording takes an hour or two of your work. Do the steps in order and
tell the teacher what you are on in one line per step.

### Step 0: Context

1. **Tools:** `ffmpeg -version`, `uv --version`, `quarto --version`, and the transcriber
   (`pytranscribe --version`, or the command in the preferences). Without a transcriber, ask the
   teacher for a transcript or to install pytranscribe; do not write from the frames alone.
2. **Already covered?** `screencast.py covered <project> <url>` lists the files that link the
   video. If any do: stop, name them (and their web address if the preferences give a site), and
   ask what the teacher wants changed instead.
3. **Where and like what:** the project, the part or folder, and the model chapter come from the
   preferences or from the request ("på samma sätt som ..."). Read the model chapter in full, and
   the style guide if the preferences name one. Ask only for what you cannot find, in one message.
4. **A work folder** outside the project, for example the session's scratch folder:
   `<work>/<video id>/`. The recording, frames and transcript stay there; only the chapter and its
   figures go into the project.

### Step 1: The recording

1. `screencast.py fetch <url or file> --out <work>/<id>` downloads the video (at most 1440p),
   writes `info.json` and contact sheets with one frame every 10 s.
2. Transcribe in the background: `pytranscribe transcribe <work>/<id>/video.mp4 --language <lang>
   --terms "<the program's words>" --wait 540` (then `pytranscribe status JOB --wait 540` until
   done), or the preferences' `transcriber` command. The program's menu words in `--terms`
   (PropertyManager, Fixture, Mesh, Infill) save corrections later.
3. Meanwhile read **every** contact sheet. Note the phases of the recording (setup, loads, mesh,
   run, results, export, other programs) with their times.

### Step 2: Read

Read the whole transcript with the sheets beside it. Collect, with times:
- each setting made and where in the program (menu path, dialog, field);
- the reasons the teacher gives, and their caveats ("ta det med en nypa salt");
- every result looked at, and how it was read;
- detours: settings tried and changed, errors met, things redone. The chapter follows the run
  that produced the result; a detour stays only if it teaches something (a warning, a pitfall).

### Step 3: Numbers from frames

For every value the chapter will state, `screencast.py frame <work>/<id> MM:SS` extracts the
full-resolution frame and you read it. Scrub a few seconds forward when a dialog shows defaults
first. Typical traps: a value typed with a slip and corrected, a percentage of mass against a
percentage of volume, units in the dialog that differ from the speech, a result read before the
run finished. Keep a list: value, time, read from frame or spoken only.

### Step 4: Figures

`reference/figures.md` has the rules and recipes. In short: one figure per step that changes
something on screen; the dialog cropped tight on the left and the model zoomed on the right,
scaled to one height; legends and small info boxes cropped separately and enlarged. Find the
crop boxes on the full frames, write them into `<work>/<id>/spec.json`, run
`screencast.py composite spec.json --video <work>/<id> --out <work>/<id>/out`, and **look at every
output** before you caption it. Two or three rounds are normal. Copy the finished PNGs into the
project's figure folder with the chapter's prefix.

### Step 5: Write

The model chapter and `reference/chapter.md` set the form: a heading per step of the work, the
menu path in the program's own words, the values from Step 3, a figure per step with a caption
that says what to look at, the result and how it is read, the teacher's reasons as short prose,
and a closing section with the video link. Cross-reference sibling chapters instead of repeating
their steps. Then register the chapter as the preferences say (the chapter list, a part's index).

### Step 6: Check and render

1. `screencast.py check <qmd> --video <work>/<id> --spec <work>/<id>/spec.json`: fix every ERROR;
   fix or justify every WARN.
2. The style guide's own checker, if the preferences name one.
3. Render the chapter as the preferences say (some projects must not be rendered while a live
   preview runs). Check the output for warnings and unresolved cross-references, and look at the
   rendered figures.

### Step 7: Hand over, then stop

Report in the teacher's language, briefly:
- the chapter's path, its sections in one line each, and the figures;
- **spoken-only values** and how they are written ("ungefär 12 minuter");
- **left out**, and why (a detour, an unreadable value);
- **caveats put into words**, so the teacher can check them;
- what was registered and rendered, and that nothing is committed.

**Stop.** Log every comment (`reference/feedback.md`), apply the lesson to the whole chapter, and
show the change. Committing or publishing is the teacher's call.

## Improving the skill from feedback

When the teacher asks to improve the skill from the feedback ("förbättra skillen utifrån
feedbackloggen"), run the personal improvement pass in `reference/feedback.md`. It changes only
the teacher's `preferences.md`. Inside the TeachSkills repository, follow the repository's
`CLAUDE.md` instead.

## Scripts

Run them with `uv run` and the script's full path (it declares what it needs). Needs ffmpeg on
PATH.

| Command | Use |
|---|---|
| `uv run scripts/screencast.py covered ROOT URL` | Step 0: the files that already link the video. |
| `uv run scripts/screencast.py fetch URL\|FILE --out DIR [--every 10]` | Step 1: `video.mp4`, `info.json`, contact sheets in `sheets/`. |
| `uv run scripts/screencast.py frame DIR MM:SS [...]` | Steps 3 and 4: full-resolution frames in `frames/`. |
| `uv run scripts/screencast.py composite SPEC.json --video DIR --out FOLDER [NAME ...]` | Step 4: the figures. |
| `uv run scripts/screencast.py check QMD [--video DIR] [--spec SPEC.json]` | Step 6: images, captions, references, widths, the video link, em dashes, spec times. Exit 1 on errors. |

## Reference files

| File | Read it |
|---|---|
| the teacher's `preferences.md` | before Step 0 |
| `reference/chapter.md` | before writing (Step 5) and for the hand-over (Step 7) |
| `reference/figures.md` | before the first figure (Step 4) |
| `reference/feedback.md` | when the teacher comments on anything, and for the improvement pass |
| `examples/hook-bracket.qmd`, `examples/hook-bracket.spec.json` | an invented chapter and its figure spec: copy their form when the teacher has no model chapter |
| `feedback/*.template.md` | to recreate a missing `preferences.md` or `feedback-log.md` (ask the teacher first) |
