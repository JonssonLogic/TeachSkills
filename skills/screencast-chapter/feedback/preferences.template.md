---
# Settings for screencast-chapter. Uncomment a line to use it; a missing line means the core
# default (or a question to you the first time it matters).
screencast_chapter:
  # project: "C:/path/to/my-book"          # the Quarto project the chapters go into
  # model_chapter: "Part/SomeChapter.qmd"  # the chapter a new one should look like (relative to project)
  # language: en                           # the chapters' language (core default: the project's)
  # recording_language: sv                 # the recordings' language, for the transcriber
  # figure_dir: graphics                   # figure folder, relative to the chapter's folder
  # figure_prefix: ask                     # ask, or a fixed pattern such as "{Short}_{step}"
  # register: "_quarto.yml"                # where a new chapter is listed (core default: ask)
  # style_guide: "C:/path/to/STYLE.md"     # read before writing
  # style_check: "python C:/path/to/audit.py {qmd}"   # run in Step 6
  # render: "quarto render {qmd}"          # or "never" when a live preview must not be disturbed
  # site: "https://example.org/{path}.html"  # web address of a chapter, for the hand-over
  # transcriber: pytranscribe              # or a command that writes {stem}.transcript.md next to {video}
---

# My preferences: screencast-chapter

Your own rules, which the skill applies on top of its core rules. Where this file and the core
disagree, this file wins, except for the rules of engagement (never commit, push or publish;
never modify the sources; numbers from the screen; nothing changed silently). The improvement
pass ("förbättra skillen utifrån feedbackloggen") adds to this file, and you can edit it by hand.

**Private.** Keep it outside any repository, next to your `feedback-log.md`.

## My recordings

<!-- Which programs, which screen size, whether you narrate in another language than the
chapters, your channel. -->

## My chapters

<!-- How a chapter starts and ends, headings you use, what a video section says, terms you keep
in the original language. -->

## My figures

<!-- Layout, prefixes, what to crop away, light or dark theme of the program. -->
