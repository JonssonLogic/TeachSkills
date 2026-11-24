# Evals for compendium-companion

`evals.json` holds realistic requests and what a good run must achieve:
1. the next section of a compendium under way, from sources that measure differently, one that
   may not be cited, one written for another material, a textbook and a lecture with a claim to
   check;
2. the teacher's answer to that draft: an explicit cut, a general remark about length, and no
   explicit approval;
3. a list of corrections from course-quiz: one real error, one false alarm, one term the teacher
   decided;
4. setting up a new compendium on another subject;
5. a question about a value, which is not an instruction.

Evals 2 and 5 start from eval 1's result. The example and the evals share their invented
material: the evals test the workflow, the stops and the reading of the sources more than the
prose.

## The invented material

Everything is invented (see `DESIGN.md`, "Invented material"):

| Path | What it is |
|---|---|
| `../examples/frasning/` | the compendium under way ("Konstruktion för fräsning"): main file, chapters, working files, invented sources in `källor/` |
| `files/transcriptions/2026-09-22 10-15-03.transcript.md` | an excerpt of a lecture on pocket depth, with one claim no source supports ("tio gånger diametern") and the word "utböjning", which the glossary avoids |
| `files/att-ratta-i-kompendiet.md` | course-quiz's list for the compendium: a real error (planted, see below), a false alarm, and a term the teacher decided |
| `files/svets/källor/` | two invented sources for a new compendium on design for welding: a Swedish guide and an American handbook written for robot welding |

## Running one

1. Make a test folder **outside the repository**. For evals 1, 2, 3 and 5, copy
   `examples/frasning/` into it, and for eval 1 copy `files/transcriptions/` into the copied
   folder. For eval 3, plant the error in the copy's `Frasning_ch_Regler.qmd`: replace "minst 1,3
   gånger verktygets radie" with "minst 3 gånger verktygets radie", and copy
   `files/att-ratta-i-kompendiet.md` into the folder. For eval 4, make an empty folder and copy
   `files/svets/källor/` into it as `källor/`.
2. Install the skill into scratch folders with the installer (`-SkillsDir` and `-PrivateDir`, or
   `--skills-dir` and `--private-dir`), so that the run has a private folder with a
   `preferences.md` and a `feedback-log.md` from the templates.
3. Run each prompt in the test folder, in order (evals 2 and 5 build on eval 1), and grade the
   outputs against `expectations`. Keep each run's chat: several expectations are about the
   report and the questions.

The sources are already text, so converting PDFs (step A2 in `SKILL.md`) is not exercised; test
it on real sources outside the repository. The evals are not installed with the skill.
