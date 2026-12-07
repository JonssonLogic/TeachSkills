# whiteboard-walkthrough

Turns a worked example that the teacher solved on the whiteboard during a recording into a
**walkthrough**: a PDF that follows the board step by step, with the mathematics typeset, the
figures redrawn, and the teacher's spoken explanations written out, every section linked to the
same moment in the video. When the example was also programmed in a notebook, in its own video,
a second PDF, the **board-to-code companion**, shows how each line on the board becomes a line
of code. The PDFs look like LaTeX documents. For mechanics, vector mathematics and strength of
materials. One of the [TeachSkills](../../README.md) skills, written with AI
([how](../../README.md#made-with-ai)).

**Status:** 0.2.0 ([CHANGELOG.md](CHANGELOG.md)). The method was worked out by hand on real
recordings, and the script and the invented example are tested. In use since November 2026,
writing the walkthroughs and companions for a live course.

## What it does

```
recording ──pytranscribe──► transcript ──┐
board photos, slides (PDF) ──────────────┤
lecture-videos' course file (video links, chapters) ──┤
notebook (if the example was programmed) ─────────────┘
                                         ▼
                     whiteboard-walkthrough
                       1. map the photos to the recordings, in the board's order
                       2. read the whole transcript: steps, explanations, slips
                       3. recompute the numbers; run the notebook
                       4. redraw the figures (MechanicsKit), compare with the photos
                       5. write the walkthrough (and the companion), render, check
                       6. hand over: additions, corrections, reconstructions ◄── teacher
                       7. copy the PDFs into the CQS files folder, link them on the
                          schedule page, cqs check
                                         │
                                         ▼  teacher reviews and runs the sync (never the AI)
                                       Canvas
```

- **The board's order**, one free body diagram at a time beside its force vectors, the
  equilibrium equations with their moment points, the solution and the teacher's checks.
- **The teacher's reasons** from the video, as prose: a short paragraph per step.
- **A video link at every section**, to the same moment.
- **Nothing changes silently**: corrected slips, added checks and reconstructed board work are
  listed in the hand-over for the teacher to accept or strike.
- **The companion**: the notebook's code beside the board, one vector per line of code, each
  equation's code on one unbroken line under the board's equation.
- **The LaTeX look**: Computer Modern for text and mathematics, Latin Modern Mono for code
  (shipped with the skill), Computer Modern in the figures; rendered by Quarto's Typst, no TeX
  installation needed.
- **Checks** in a script: video links and their times against the videos' lengths, the vector
  notation, decimal commas, symbols the text font lacks, the companion's code against the
  notebook; after rendering, the fonts in the PDF, headings left at a page bottom and empty
  areas.
- It never syncs to Canvas, and never modifies the photos, recordings, transcripts or notebooks.

## Using it

1. Install TeachSkills (see the [main README](../../README.md#installing)). The installer creates
   your private `preferences.md` and feedback log.
2. Open Claude Code in the course folder and ask, for example, "Renskriv tavlan från dagens
   räkneövning om vägglyften" or "Gör en genomgång av tavlan och en från tavlan till Python".
   The first time, the skill asks how you write vectors (bold italic or blackboard bold) and
   saves it in your preferences.
3. Read the PDF and answer the hand-over in the chat. When you say go, the skill copies the PDF
   into the CQS `files/` folder and links it on the schedule page; you check the page and sync.

Needs [Quarto](https://quarto.org/) 1.4 or newer (its bundled Typst renders the PDFs and the
figure previews) and [uv](https://docs.astral.sh/uv/), which installs the script's packages and
[MechanicsKit](https://github.com/cenmir/MechanicsKit) (from GitHub) for the figures. Transcripts
come from [pytranscribe](../../README.md#the-tools-around-the-skills), the video links from
[lecture-videos](../lecture-videos/)' course file, and the Canvas pages are CanvasQuartoSync's.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | the instructions Claude follows |
| `reference/` | the walkthrough, the companion, figures, Quarto and Typst, Canvas, feedback |
| `examples/` | an invented worked example ("Vägglyft med block"): the walkthrough, the companion, the figure script (also the template), the Marimo notebook, a schedule page |
| `scripts/walkthrough.py` | photos, slides, previews, the LaTeX look, non-breaking spaces, checks, rendering, publishing |
| `fonts/` | Latin Modern Mono (one file, unmodified, GUST Font License) for the code |
| `shared.txt` | the shared code the installer copies in: `cqs_pages.py` |
| `feedback/` | templates for the teacher's private `preferences.md` and feedback log |
| `CHANGELOG.md` | the versions |
| `DESIGN.md` | why the skill works the way it does, and the checks (for developers; not installed) |
| `evals/` | trial requests, with an invented transcript, board description and course file (for developers; not installed) |
