# Evals for course-quiz

`evals.json` holds three realistic requests and what a good run must achieve:
1. a practice quiz from two lecture transcripts;
2. a fundamentals-level quiz from a compendium chapter;
3. a review and rewrite of an old quiz in Canvas's Classic format.

**The input files are not included.** In the developer's own test runs they were real course
material, which never goes into this repository. To run an eval:

1. Make a test workspace outside the repository with an `inputs/` folder (read-only) and an
   empty `outputs/` folder.
2. Put matching inputs in `inputs/`: two lecture transcripts, a compendium chapter with numbered
   sections, and an old quiz with a few flaws planted on purpose (the correct option the longest
   in most questions, and one content slip). Your own course material works, as long as it
   stays outside the repository.
3. Adjust the file names, course name and titles in the prompts to match.
4. Run each prompt with and without the skill, and grade the outputs against `expectations`.

The evals are not installed with the skill.
