# Writing for the reader

How a compendium's text is written: for a reader who looks something up, in the course language,
with one word for each thing. The examples are Swedish, the language of the current compendia;
the rules hold in any language. The project's rules file and the teacher's preferences add to
these rules and win where they differ.

## A reference work

- Never assume the compendium is read from the start. No "som vi såg", "föregående kapitel", "så
  här långt", "längre fram" or "härnäst". Say in the present tense where something is, with a
  cross-reference: "…står i avsnittet om hörnradier (@sec-horn)". `check` warns about such
  phrases.
- Never write the conversation with the teacher into the text, and no meta-commentary on the
  compendium's own layout: not why something is or is not covered here, not that a section "only
  refers onward". When something does not belong in a paragraph, move it or cut it; don't write a
  sentence about it. Every sentence must stand on its own for a reader who never saw the
  conversation.
- Start with why the subject matters to the reader and what it means for their decisions; then
  explain, briefly.

## To the point

- Clear and thorough where it matters, nothing beyond that. Ask of every sentence whether the
  reader needs it, and write compactly in the first draft instead of waiting for a cutting round.
- Write from the reader's role. A text for the people who design a product says what their design
  decisions mean; it does not turn them into the people who choose the production equipment.
  What belongs to another profession's job is cut rather than kept.

## Section patterns

Chapters of the same kind get the same layout, so that the reader recognises it: when the main
rules chapter has a heading per group and a subheading per rule, a later chapter with rules for
another method follows the same pattern.

- The rules file records a **section pattern** for each kind of chapter (`examples/frasning/
  SKRIVREGLER.md`, "Avsnittsmönster"): what a section covers, in which order.
- The pattern's points are what the section must **cover**, not one paragraph each. A rule section
  of three or four points is still two to four short paragraphs.
- Don't repeat what the group's introduction already says, and don't repeat a value or a
  mechanism that another rule owns: refer to that rule in one sentence and write only what is
  particular to this section. A section that builds on a form with a rule of its own can then be
  very short.
- Background and explanation sections may repeat a little when it clarifies something said
  elsewhere or puts it in a new light; the rule against repeating is strictest in sections that
  build on other rules.

## Saying it precisely

- Don't describe something that varies as if it were always there. Say that it varies, and give a
  counter-example. The same goes for an effect that depends on conditions: write that it can
  happen, not that it happens or often happens.
- Explain a relation instead of listing factors: say what moves the result and in which direction.
  Not "Nedböjningen beror på lasten, längden och tvärsnittet", but "Nedböjningen växer med lasten
  och med längden i kubik, och minskar när tvärsnittets tröghetsmoment ökar".
- When a word can mean two things, say which one is meant. In cost reasoning, always say whether
  it is the one-off cost, the variable cost per unit or the total cost per unit, and use the
  established terms of cost accounting rather than everyday words.
- No vague referents: name the part ("balkens överkant", not "den").
- Hedge correctly: "en vanlig lösning", not "den vanliga lösningen", when the sources do not rank
  the options.
- Test every technical claim against the governing physics before writing it. Describe
  consequences as they happen in practice (the part cracks and is scrapped), not academic ones
  (the part "becomes weaker" when it is scrapped anyway).

## Numbers, quantities and formulas

- Give every quantity its own name and symbol, and use them: never "båda krafterna" when the
  reader cannot tell which two are meant. Avoid symbols that are easy to confuse, such as $L$ and
  $l$.
- Write formulas and calculations as display equations, not in running text. Show each step of a
  worked example as an equation, and make the result follow from the numbers shown: if a rounded
  intermediate value is displayed, carry on with that value.
- Say when a formula is simplified and what it leaves out.
- A worked example with numbers helps. Compute it with a script before it goes in, and say in the
  text when the numbers are invented.
- Keep a number and its unit together with a non-breaking space (`reference/quarto.md`).

## Language: compendia not written in English

Most sources are in English, and translation creeps into the sentence structure more often than
into single words. Write from the meaning, never from an English sentence in your head. Patterns
that slipped through, with invented examples:

| Pattern | Avoid | Write instead |
|---|---|---|
| English rhetorical moves | "Svaret ligger i materialet." "Det finns två saker att säga om det." "Haken är att …" "Det lönar sig att komma ihåg …" | Say it directly: "Det beror på materialet.", "Det innebär två saker.", "Metoden kan bara …" |
| Elliptical parallels | "Varje modell har sina antaganden, och de enklaste har de grövsta." | Two plain sentences. |
| Definite superlative | "ger den bästa noggrannheten" | "ger bäst noggrannhet" |
| Things as agents | "modellen måste offra noggrannheten" | "noggrannheten blir sämre" |
| Participle openings | "Belastad i mitten böjer balken mest." | "När balken belastas i mitten böjer den mest." |
| Terms translated word by word | "fri kropp-diagram" | the established term, here "friläggning" |
| A colon that starts a chain of clauses, stacked subordinate clauses | | Short main clauses. |

- Put a word used loosely or figuratively in quotation marks ("balken ”andas” med
  temperaturen").
- Prefer a descriptive term in the course language over a loanword, and never borrow a term that
  already means something else in the course language.

## Terms

- Keep the project's glossary and follow it strictly. One word for one thing: if an everyday word
  has two meanings in the compendium, give one of them another word.
- Before you introduce a term, search for an established one: in the sources written in the course
  language, the course-language editions of the standards, terminology banks (for Swedish,
  Rikstermbanken), textbooks, and suppliers' material in the course language. A retailer's product
  page is weak evidence. Report what you found and where, and let the teacher choose. Sometimes
  they prefer an established compound with a loanword over a new descriptive term, so don't
  decide for them.
- Record each decision, with its reason, in the glossary when the term is first used in the text.
  Record the words to avoid in the glossary's column for them ("Undvik"), so that `check` can flag
  them.
