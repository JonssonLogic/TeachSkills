# screencast-chapter: design

Why [screencast-chapter](README.md) works the way it does: what it makes, the decisions, how it
was verified, the invented material, and the checks to run after a change. This file is for
developers; the installers leave it out.

**Goal:** a teacher records themself working in a program (a SolidWorks Simulation study, a
topology study, a slicer setup) and puts the recording on YouTube. Students who want to repeat
the work later must scrub through the video for each setting. The skill turns the recording into
a chapter of the teacher's book or course: each step with its menu path and values, a readable
figure per step, the reasons, and the video link.

**Status (2026-12-22):** version 0.1.0. The method was worked out by hand, with Claude, on three
recordings in Swedish (two linear static studies and a topology study followed by a slicer
setup) turned into English chapters of a mechanics book; the teacher reviewed each chapter. This
answers the open question in [whiteboard-walkthrough's design](../whiteboard-walkthrough/DESIGN.md#scope)
about recorded sessions in simulation software. The script is tested on one of those recordings
(see Verification); the skill has not yet written a chapter on its own.

## What it makes

One Quarto chapter (`.qmd`) per recording, in the teacher's project, plus its figures (PNG) in
the project's figure folder, and the entries that register the chapter (a chapter list, a part's
index). The work files (video, frames, transcript, figure spec) stay outside the project.

## Decisions

| Topic | Decision |
|---|---|
| Source of numbers | Frames, never the transcript. Speech recognition garbles numbers ("15" for "50"), and a typed value may be corrected on screen a second later. The hand-made chapters needed every value checked; the skill makes it a step. |
| Spoken-only values | Written as approximate ("about 12 minutes") or left out, and listed in the hand-over. |
| Figures | Composites of crops scaled to one height (900 px), dialog left and model right, at most 1800 px wide. Whole screenshots were unreadable in a text column; the teacher asked for "zoom in and crop the dialogs". |
| Crop boxes | Chosen by Claude from full frames and kept in a JSON spec, so a figure can be rebuilt after a comment without starting over. No automatic dialog detection: layouts differ per program and theme, and a wrong automatic crop is harder to notice than a wrong box. |
| Contact sheets | From keyframes only (`-skip_frame nokey`): about ten times faster than decoding every frame (12 s against 110 s for 33 minutes of 1080p); the stamps are good to a few seconds, and exact frames come from `frame`. |
| Transcriber | pytranscribe by default (KB-Whisper for Swedish), or a command in the preferences that writes `<stem>.transcript.md`. Without either the skill asks: a chapter from frames alone loses the reasons. |
| Duplicates | `covered` searches the project for the video's id before anything else. In the hand-made sessions a request named a recording that already had a chapter. |
| Form | The teacher's model chapter and style guide decide; `reference/chapter.md` is the default when there is none. |
| Detours | The chapter follows the run that produced the result; a setting tried and abandoned stays only if it teaches something, and is named in the hand-over. |
| Never publishes | Like every TeachSkills skill: the teacher reviews and commits or syncs. |

## Verification

- `screencast.py` on a real 33-minute 1080p recording: `fetch` (YouTube download, metadata,
  11 contact sheets in 12 s), `covered` (found the chapter already linking it), `frame`,
  `composite` (a 1366×900 figure identical to the hand-made one) and `check` (0 errors on the
  hand-made chapter; 4 expected errors on the invented example, whose figures are not included).
- Not yet: a full run of the skill from a request, and the evals.

## The invented material

`examples/hook-bracket.qmd`: an aluminium wall bracket with a hook load in SolidWorks
Simulation, its values invented and consistent (275 MPa yield, 118 MPa peak, safety factor 2.3).
The video id `EXAMPLE0021` follows the other skills' invented ids. `examples/hook-bracket.spec.json`
holds plausible crop boxes for a 1920×1080 SolidWorks layout.

## Checks after a change

1. `uv run scripts/screencast.py --help` and each subcommand's `--help`.
2. `fetch` on a short public screen recording, then `frame`, `composite` with a two-panel spec,
   and a look at the output.
3. `check` on `examples/hook-bracket.qmd` with its spec: only the four missing-image errors.
4. If `SKILL.md` changed: run the evals in `evals/` with the skill.

## Open questions

- Recordings with several programs (CAD, then simulation, then a slicer) may want one chapter
  per program; so far one chapter with sections has worked.
- A local recording (not on YouTube) has no link to give; the chapter then ends without the
  video section unless the teacher names where it is published.
