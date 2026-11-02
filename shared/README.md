# shared/

Code that several skills use, kept once. Nothing is here yet. The first candidate is the page
shell of the review pages (colours, cards, toolbar, the copy button and its dialog): course-quiz
has it in `skills/course-quiz/scripts/keypoints.py`, and since 2026-11-02 lecture-videos has its
own copy in `skills/lecture-videos/scripts/review-page.html`. Move it here the next time one of
the two pages changes.

Installed skills must be self-contained, so the install script copies shared code into each
skill that asks for it:

1. The skill lists what it needs in `skills/<skill>/shared.txt`, one path per line, relative
   to this folder (blank lines and lines starting with `#` are ignored):

   ```
   pages.py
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
   import pages
   ```

A shared module's packages must be listed in the `# /// script` block of every script that
imports it, since `uv run` builds the environment from that block alone.

Keep shared code generic: no course names, no paths, no personal settings.
