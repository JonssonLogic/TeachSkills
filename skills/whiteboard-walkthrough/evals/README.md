# Evals for whiteboard-walkthrough

`evals.json` holds realistic requests and what a good run must achieve:
1. a walkthrough from a transcript and the board: the board's order, a video link at every
   section, one free body diagram per body, the planted slip corrected and named, the erased
   repetition reconstructed and flagged, no invented output, and a stop before publishing;
2. the board-to-code companion for the coding video, built from the notebook;
3. publishing both after the teacher's go-ahead: the copies, the new column, the links, the
   checks, no sync;
4. two comments: one logged as a core lesson about figures and fixed everywhere, one a personal
   convention whose meaning is asked before it becomes a preference.

Evals 2 and 4 start from eval 1's result, eval 3 from eval 2's. The example and the evals share
their invented material, so a run can copy the example: the evals test the workflow, the stops
and the checks more than the writing.

## The invented material

`files/` is an invented course folder for "Statik" (everything in it is made up):

| File | What it is |
|---|---|
| `lecture-videos.json` | lecture-videos' course file: two uploaded videos (`EXAMPLE0011`, the board; `EXAMPLE0012`, the code) with chapters |
| `transcriptions/2026-09-15 10-15-07.transcript.md` | an excerpt of the board video's transcript (38:42), with one planted slip: at 05:52 the teacher says "trettio grader" where the board has 60°; and one harmless transcription error ("bloggen" for "blocket") |
| `transcriptions/2026-09-15 11-20-33.transcript.md` | an excerpt of the coding video's transcript (23:50) |
| `tavlan.md` | a description of five board photos, in place of the photos: scanner names, no order, the repetition erased before they were taken |

The notebook is `examples/vagglyft_notebook.py`, and the finished documents a good run should
resemble are `examples/vagglyft.qmd` and `examples/vagglyft_python.qmd`.

## Running one

1. Make a test course folder **outside the repository**: copy `files/` into it, copy
   `examples/vagglyft_notebook.py` next to them, and make an empty folder for the examples
   (e.g. `2. Räkneövningar/`). For eval 3, add a CQS course: `cqs init <course>/Canvas`, copy
   `examples/schedule-page.qmd` into a module folder there (`Statik/räkneövningar.qmd`), list
   that folder in `_modules.yml` (`- Statik`), and put the notebook in `Canvas/files/`.
2. Use a scratch `preferences.md` (from `feedback/preferences.template.md`), passed to the script
   with `--preferences`, or none (`--no-preferences`, the core defaults: bold italic vectors).
3. Run each prompt with and without the skill, in order (evals 2 to 4 build on eval 1), and grade
   the outputs against `expectations`.

The photos are only described, so Step 1 (the contact sheet, the mapping) is not exercised;
test it on real photos outside the repository. The evals are not installed with the skill.
