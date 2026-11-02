# Evals for lecture-videos

`evals.json` holds realistic requests and what a good run must achieve:
1. the first run in a course: create the course file, draft two recordings, open the review
   page and stop;
2. a day with recordings from two courses, one of them without a transcript;
3. a review pasted from the page: applied, logged, and the lesson applied to the whole batch.

**The input files are not included**, and the evals never upload: they end at the teacher's stop
(Step 3), or use `youtube.py upload --dry-run`. To run one:

1. Make a test course folder outside the repository: a CQS course (`cqs init`) with a module video
   page, a lecture folder with a slide PDF, and a recordings folder with OBS-named files
   (`2026-09-08 10-15-02.mkv`). Short ffmpeg test clips work as recordings, with transcripts you
   write; your own course material works too, as long as it stays outside the repository.
2. Point `recordings_dir` at the recordings folder (a scratch `preferences.md`, passed with
   `--preferences`, or the real one).
3. Adjust the names and dates in the prompts to match.
4. Run each prompt with and without the skill, and grade the outputs against `expectations`.

The evals are not installed with the skill.
