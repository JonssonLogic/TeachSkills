---
# Settings the lecture-videos scripts read. Uncomment a line to use it; a missing line means the
# core default.
lecture_videos:
  # recordings_dir: "C:/Users/me/Videos"  # where the recorder saves files (OBS: Settings > Output > Recording Path)
  # transcripts_dir: transcriptions        # new transcripts, in the course folder (core default: transcriptions)
  # privacy: unlisted                      # unlisted | private | public (core default: unlisted)
  # category: 27                           # YouTube category number (core default: 27, Education)
  # made_for_kids: false                   # (core default: false)
  # title: "{course} - {kind} - {topic}"   # the title pattern (core default); {year} adds the
  #                                        # recording's year: "{course} {year} - {kind} - {topic}"
  # kinds: [Föreläsning, Räkneexempel, Genomgång]  # the words for {kind}; or one list per language:
  #                                        # {sv: [...], en: [Lecture, Worked example, Tutorial]}
  # chapters: true                         # chapters in the description (core default: true)
  # client_secret: "C:/path/client_secret.json"  # the OAuth client (core default: client_secret.json next to this file)
---

# My preferences: lecture-videos

Your own rules, which the skill applies on top of its core rules. Where this file and the core
disagree, this file wins, except for the rules of engagement (never sync to Canvas, never touch
videos the skill didn't create, never modify the recordings, keep the secrets out of folders).
The improvement pass ("förbättra skillen utifrån feedbackloggen") adds to this file, and you can
edit it by hand.

**Private.** Keep it outside any repository, next to your `feedback-log.md` and
`client_secret.json`.

## Recordings

<!-- For example: which recorder, how files are named, whether you pause during breaks, which
     recordings never go up (tests, exams). -->

## Titles and descriptions

<!-- For example: the words for the kinds, how long the summary should be, a line you always
     want at the end of the description, things you never want mentioned. -->

## The Canvas video pages

<!-- For example: where the slides are in your course folders, how a day row is written, the
     link texts you use for slides and videos. -->

## My courses

<!-- One section per course when something differs: the course name in titles, the playlist,
     the language. Words for a course's own kinds of recordings go in its lecture-videos.json
     ("kinds"). -->
