# Sources and citations

The compendium is only as good as its reading of the sources. Read every source in full before
you write from it, from its converted text in the project's `sources` folder, and never change
the originals or the converted text. The progress file lists the sources, whether each may be
cited, and the method or setting each was written for.

## Citations

- Put the citation on the sentence that carries the claim, not on a sentence that only points to
  another section.
- Cite in the project's style (author–year unless the teacher says otherwise), with `@key`
  (`reference/quarto.md`).
- A standard is cited the way readers know it, by number and year: "(ISO 2768-1:1989)", not
  "(ISO 1989)", which does not say which standard is meant (`reference/quarto.md` has the
  bibliography trick).
- Name a term from another language once, as an alternative name, with the citation after it:
  "…, som ibland kallas ”dog-bone” [@sample_dfm]". Never "som källorna kallar", "enligt
  källorna" or the like: it is clumsy, it moves the reader's attention from the subject to the
  sources, and the citation does the referring anyway. `check` warns about such phrases.

## Does the source say what the sentence says?

- A value about one quantity must not be reported as a value about another, and never write a
  negative the source does not make. If a source's sentence can be read two ways, leave the
  number out and tell the teacher.
- An example taken from a source must fit the compendium's situation, not only the source's. A
  handbook example from a neighbouring process can describe a case the reader never meets.
- When a source says that one thing is better than another, check what it is compared with. A
  comparison with the worst case of a method says nothing about the method used as intended.
- Most handbooks are written for one method, material or setting. When the compendium's default
  case differs, translate the value to it instead of repeating it, say in the text when a value
  depends on the method, and name the translation in the report. When there is no way to
  translate it (a limit for steel says nothing exact about aluminium), either give the value with
  its condition ("i stål …") or leave it out of the text, and say in the report which you did and
  why.

## One way of measuring

Before you compare values from different sources, check that they measure the same thing in the
same way. A height measured from one face of a part and a height measured from the opposite face
differ by the material thickness; a limit given in tool radii is half the number of a limit
given in diameters. Taken at face value, such values make the sources look as if they disagree
when they do not, or agree when they do not.

- The compendium defines once how it measures a recurring quantity, and the rules file records
  it ("Mätsätt" in `examples/frasning/SKRIVREGLER.md`): for example, a tool's size by its
  diameter, a depth from the face the tool enters.
- Convert every source's value to that way of measuring before you compare or write it.
- When a source does not say how it measures, say so in the report, and read the value the way
  that lies on the safe side.

## When the sources agree, and when they don't

- When they agree, give one value and explain why it holds. Show no comparison.
- When they disagree, give the range, and explain when each end applies.
- Prefer sources and designations that match the readers' country: the suppliers and standards
  they will meet in practice, rather than a foreign supplier's catalogue converted to their
  units.
- Reference data, such as material properties and typical values, can go into an appendix for
  rough estimates and examples. Say so where it is used, and say that real work always takes the
  data from the supplier of the material actually used.

## Sources that may not be cited

A source can be useful and still not citable: internal course material, a document shared in
confidence, a book the project has no right to quote. A source whose citability the teacher has
not stated is treated as one that may not be cited until they say otherwise: ask.
- It may supply content and facts, but it is never referenced.
- Its values count fully when the sources are compared. If its value differs from the citable
  ones, the text gives the range and explains it, as for any disagreement; leaving its value out
  and keeping quiet is wrong.
- The citation goes only on the value from a citable source, so that the uncitable value is never
  attributed to the citable source.
- Say in the report what came from it.

## Your own explanations

- Your own explanation may fill a gap where a source gives a value without a reason. It must never
  read as the source's, and it is always named in the report, so that the teacher can decide
  whether it stays.
- Naming an explanation as your own is no excuse for imprecision. Check it before you write it,
  against the physics and against a proper reference, especially concrete facts about tools,
  machines and equipment, which are easily confused with a neighbouring method or with the
  machine that carries the tool.
- Test every technical claim against the governing physics before writing it
  (`reference/writing.md`).

## The teacher's own material

- Oral material, such as the teacher's recorded lectures and their transcripts, shows what to
  cover, how the teacher presents it and which words they use, which helps with structure and
  vocabulary. The teacher's framing, their advice, and what follows from geometry or the physics
  may go into the text as they said it; name it in the report. Definitions, formulas, values and
  claims about how things turn out in practice need a written source first, such as a textbook,
  a standard or a guide. A statement you cannot confirm goes into the report, not the text.
- A source you find yourself, for example by a search, is a candidate: name it in the report.
  It enters the progress file's source list and the bibliography, and can carry a claim, only
  after the teacher's OK.
- The teacher's professional experience outweighs a design guide. When the teacher objects to a
  claim, cut it rather than defend it, and check what the source actually supported. An objection
  about what a source says is different: the source's text settles it. Quote the sentence and its
  page, and correct whichever reading is wrong.

## Machine-translated sources

Take the concept from a machine-translated source and find the established term; never take its
wording. Such sources are especially dangerous for terms translated word by word
(`reference/writing.md`).

## What the report names

After each draft, the report names (`SKILL.md`, "Reporting"):
- your own explanations;
- content from sources that may not be cited;
- values from a source written for another method or setting, and how you translated them;
- values you converted to the compendium's way of measuring;
- disagreements, and how the text presents them;
- statements from the teacher's lectures that you could not confirm.
