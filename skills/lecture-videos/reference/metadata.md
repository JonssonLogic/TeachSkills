# Titles, descriptions and chapters

Read the whole transcript before writing anything. Everything you write must be supported by
it: describe what the recording contains, in the course's own terms, and nothing more. The
teacher's `preferences.md` may change the pattern, the words and the template below; where it
does, follow it.

Students meet these texts in two places: in the playlist, where only the titles show, and under
the video. Write for a student who is looking for one particular recording.

## 1. The kind

| Kind (sv / en) | The recording is | Signs in the transcript |
|---|---|---|
| Föreläsning / Lecture | theory, concepts and methods presented, usually with slides | "idag ska vi prata om", definitions, explanations, references to slides |
| Räkneexempel / Worked example | one or more problems solved step by step | given data, "vi börjar med att ställa upp", calculation steps, an answer checked at the end |
| Genomgång / Tutorial | how to do something in software or in the lab, shown step by step | "nu klickar vi", "välj", menus, settings, a workflow done live |

- A recording that mixes kinds gets the kind that takes most of the time. Mention the other part
  in the description ("…och avslutas med ett räkneexempel").
- The words come from `preferences.md` (`kinds`); the core defaults are the ones above, by the
  course language. A course can add its own in the course file (`kinds`, e.g. "Laboration" for a
  recorded lab introduction). `videos.py check` warns about a kind that is in neither list.

## 2. The title

The pattern comes from `preferences.md` (`title`); the core default is
`{course} - {kind} - {topic}`:

- **{course}**: the course file's `course`.
- **{year}**, if the pattern has it: the year of the recording (from `recorded`), e.g.
  `{course} {year} - {kind} - {topic}` for a teacher who wants to see at a glance which run of
  the course a video comes from.
- **{kind}**: from section 1.
- **{topic}**: what this recording is about. Make it **specific to the content**: name the
  subject, not the occasion ("Kontaktresistans i en skruvad fog", never "Föreläsning 4", "Del 2"
  or "Fortsättning"). When the recording follows a slide deck, start from the deck's title, so
  that students can match video and slides. Usually 3–8 words and at most about 50 characters;
  in Swedish, capital letter only on the first word and on names.
- Two recordings on the same topic: say what differs ("…, del 1: stationärt", "…, del 2:
  transient"). Two identical titles are an error.
- The whole title: at most 100 characters, and no `<` or `>` (YouTube's limits; checked).

| The recording (invented) | Title |
|---|---|
| A lecture on the first thermal study of a heat sink | Värmeöverföring - Föreläsning - Första termiska studien på en kylfläns |
| A board calculation of a bolted joint's contact resistance | Värmeöverföring - Räkneexempel - Kontaktresistans i en skruvad fog |
| A screen recording that sets up a transient study | Värmeöverföring - Genomgång - Transient termisk studie steg för steg |

## 3. The description

Template, in the course language (core default; `preferences.md` may change it):

```
<Sammanfattning: 1–3 meningar om vad videon tar upp.>

Innehåll:
00:00 <kapitel>
…

Inspelad <YYYY-MM-DD>.
```

In English-language courses: `Contents:` and `Recorded <YYYY-MM-DD>.`

**The summary**
- Tells a student whether this is the video they need: the concepts, methods or the example's
  subject, in the course's terms. Not "I den här föreläsningen pratar vi om olika saker".
- One to three sentences, at most about 400 characters (`videos.py check` warns above 500).
- Present tense, neutral and factual; no praise ("en spännande föreläsning").
- A worked example names the problem; a tutorial names the task and the result.

**Never in a description**
- Links: slides and material are on Canvas, behind the course login; an unlisted video's
  description is visible to anyone who has the link (checked).
- Students: names, questions they asked, anything said by someone other than the teacher.
- Exam hints ("det här kommer på tentan"), grading, deadlines, rooms, course administration:
  the video outlives the course run.
- Facts the recording does not contain, even true ones.
- `<` or `>`, and more than 5000 bytes (YouTube's limits; checked).

**The date line**: the recording date from the file name, so that students can tell this year's
recording from an earlier one.

## 4. Chapters

YouTube turns the timestamps in a description into chapters when the first is `00:00`, there are
at least three, they increase, and each chapter is at least 10 seconds long. `videos.py check`
enforces all of it, the last chapter included (it needs the recording's length, from ffprobe).

- **Times from the transcript.** Use the timestamps of the paragraphs where a new topic starts.
  The video starts where the recording starts (nothing is cut), so the times match.
- **One chapter per real shift of topic**: typically 4–10 for a 45–90 minute lecture, fewer for
  a short worked example. A chapter should be worth jumping to: rarely under 2 minutes (the check
  warns under 1 minute).
- **Names**: 2–6 words naming the topic, in the course language; mirror the slide headings when
  the lecture follows slides. Not "Del 1", not full sentences.
- `00:00` is the start: the first topic, or what the opening is about. No "Paus" chapters: the
  recording is paused during breaks.
- Format `mm:ss` under one hour and `h:mm:ss` from one hour (`1:04:50`, not `64:50`; checked).
- `chapters: false` in `preferences.md`: leave out the heading and the list.

## 5. Tags

None by default: unlisted videos are not found through search, so tags do nothing for students.
Add them (`tags` in the course file) only if the teacher's preferences ask for them.

## Before you show the draft

- [ ] The kind matches what the recording mostly is.
- [ ] The topic names the content, and matches the slide deck when there is one.
- [ ] The summary would let a student choose this video from the playlist.
- [ ] Every chapter starts where its topic starts in the transcript.
- [ ] Nothing about students, exams or administration; no links.
- [ ] `videos.py check` shows no errors and no warnings.
