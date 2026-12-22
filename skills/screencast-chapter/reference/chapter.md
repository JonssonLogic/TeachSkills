# Writing the chapter

The chapter is read on a screen, often beside the program. The reader wants to know what to set,
where, to which value, and why; then what the result looks like and how to read it.

## Form

- **Title and label** as the project names chapters (`# Linear static analysis of a hook bracket
  {#sec-hook}`).
- **An opening of one to three sentences:** the object and the question. No roadmap.
- **One section per step of the work**, with a short noun heading: Material, Loads and fixtures,
  Mesh, Running the study, Reading the result, Exporting. Several examples in one recording get
  `## Example 1: ...` each, with these as `###` sections.
- **The menu path in the program's own words**, in the order they are clicked, separated by
  commas: "Fixtures, Fixed Geometry, on the upper face of the pocket." Then the values, with
  units, as typeset numbers.
- **A figure per step** that changes the screen, referenced in the text (`@fig-...`).
- **Reasons as prose**, a sentence or two where the teacher gives one: why this fixture, why
  this mesh size, what the warning means.
- **The result:** what is plotted, the value read and where, and a check where the teacher made
  one (a hand calculation, a mesh refinement, a comparison with a test).
- **Cross-references** to sibling chapters for steps they already describe ("Starting a study
  and saving it are as in @sec-...").
- **A closing section with the video**: "The study is worked through on screen, in Swedish, in
  [<video title>](<url>)." The language is the recording's.

## Language and style

- The chapter's language is the project's (from the preferences); the program's words stay as
  the program shows them, also in a chapter in another language.
- The teacher's style guide, if the preferences name one, wins over this list.
- Short paragraphs; no "In this chapter we ...", no summaries at the end, no "the video shows".
- No opinions or verdicts ("an excellent setting", "too coarse!"): state the value and its
  consequence, and let the teacher add their voice.
- No em dashes.

## Numbers

- Every number is from a frame (SKILL.md, Step 3), with the unit the dialog shows.
- A spoken-only value: "about 12 minutes", or left out. Never stated as exact.
- A computed value (a percentage, a ratio) is computed from the frame values and the result
  checked against the screen when the program shows it too.

## The hand-over

List, briefly, in the teacher's language:
- spoken-only values and how they are written;
- what was left out and why;
- caveats and reasons put into words (the sentences, so they can be checked);
- figures whose crop hides something the teacher pointed at.
