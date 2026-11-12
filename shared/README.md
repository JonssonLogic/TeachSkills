# shared/

Code that several skills use, kept once.

| File | What it is | Used by |
|---|---|---|
| `cqs_pages.py` | CanvasQuartoSync course folders: copy a file into the course's `files/` folder under a link-safe name (an identical copy reported, a different file never overwritten unless asked), check a schedule page (weekday and ISO week of every day row against its date, local links), add a column to every week table of a page (with its widths and the header comment), put a link in a day row's cell (mirroring the page's bullets and `<br>`). Standard library only. | whiteboard-walkthrough; lecture-videos still has its own copies of the first two in `videos.py` and switches the next time it changes |
| `test_cqs_pages.py` | checks for `cqs_pages.py` on invented pages in a temporary folder: `uv run shared/test_cqs_pages.py` (or `python`, or `pytest`). Run it after every change to `cqs_pages.py`. Not installed. | the developer |

The next candidate is the page shell of the review pages (colours, cards, toolbar, the copy
button and its dialog): course-quiz has it in `skills/course-quiz/scripts/keypoints.py`, and
since 2026-11-02 lecture-videos has its own copy in `skills/lecture-videos/scripts/review-page.html`.
Move it here the next time one of the two pages changes.

Installed skills must be self-contained, so the install script copies shared code into each
skill that asks for it:

1. The skill lists what it needs in `skills/<skill>/shared.txt`, one path per line, relative
   to this folder (blank lines and lines starting with `#` are ignored):

   ```
   cqs_pages.py
   ```

2. The installer copies each listed file or folder to `<installed skill>/shared/<path>`.

3. A script finds it in both places: installed (`<skill>/shared/`) and in the repository
   (`shared/` at the root):

   ```python
   import sys
   from pathlib import Path

   here = Path(__file__).resolve()
   for candidate in (here.parents[1] / "shared", here.parents[3] / "shared"):
       if candidate.is_dir():
           sys.path.insert(0, str(candidate))
           break
   import cqs_pages
   ```

A shared module's packages must be listed in the `# /// script` block of every script that
imports it, since `uv run` builds the environment from that block alone. (`cqs_pages.py` needs
none.)

Keep shared code generic: no course names, no paths, no personal settings. A change to a shared
module changes every skill that lists it: run `test_cqs_pages.py` and the checks of each such
skill (the "Checks" section of its `DESIGN.md`), and note the change in the root `CHANGELOG.md`.
