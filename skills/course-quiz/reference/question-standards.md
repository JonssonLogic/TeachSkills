# Question standards

These standards come from a teacher's reviews of real quizzes in two engineering courses, not
from theory. Every rule below exists because a draft broke it and the teacher corrected it. The
examples are invented (an invented heat-transfer course), and make the same points as the
reviewed questions did. Worked examples are in
[examples/annotated-questions.md](../examples/annotated-questions.md).

The teacher's `preferences.md` (see feedback.md) can add to these standards or adjust them, for
example with notation rules. Follow it where it says something different.

## Contents
1. What a good question tests
2. The stem
3. The correct answer
4. Distractors
5. Length: variation, not uniformity
6. Precision and language
7. The quiz as a whole
8. Feedback pointers
9. Level
10. Checklist before handing over

## 1. What a good question tests

Understanding and engineering judgment, not recall of wording or operation of a tool. A student
who understood the lecture should find the question fair; a student who only skimmed it should
find two options plausible.

Every question must be answerable from a 1–3 minute span of one listed source (or one section
of the compendium). If you need two sources, it is an integration question; those belong only
in exams (see deliverables.md).

## 2. The stem

**Pose a situation and ask for meaning, cause, choice or conclusion.** These archetypes work:

| Archetype | Example stem |
|---|---|
| Why does X happen? | "Varför stabiliseras temperaturen redan vid en grov mesh, medan värmeflödestätheten fortsätter att ändras?" |
| Interpret a result | "Tre körningar med allt finare mesh ger maxtemperaturen 61,8, 62,3 och 62,4 °C. Vilken slutsats kan du dra?" |
| Diagnose an anomaly | "Två kollegor modellerar samma kylfläns. Den enas modell ger en temperaturhöjning på 20 K, den andras 2 K. Vilken förklaring är mest sannolik?" |
| Choose an analysis or model | "Du ska ta reda på hur lång tid det tar innan en elmotor når sin driftstemperatur efter start. Vilken studietyp passar bäst?" |
| Compare a model with a hand calculation | "Simuleringen ger 47,6 °C, överslagsräkningen med $R = \frac{1}{hA}$ ger 45 °C. Vilken slutsats drar du?" |
| What matters, and why | "Vilken storhet avgör om ett tjockare isolerskikt runt en tunn kabel minskar eller ökar värmeförlusten?" |
| Consequence of a modelling choice | "Vad blir konsekvensen för komponentens temperatur om fogen mot kylflänsen är perfekt sammanfogad (*Bonded*)?" |

**Concepts, not tool operation.** Naming a software feature is fine, and often the natural label
for a concept. What is not fine is a question whose *subject* is the tool: "what do you click",
"which setting gives X", "what does menu option Y do". This was the most repeated correction
across the reviewed quizzes. Rewrite around the physics or the judgment:

| Tool-operation question (reject) | Concept question (accept) |
|---|---|
| Vad betyder termometerikonen i resultatträdet? | Vilken resultatstorhet avgör om komponenten håller sin högsta tillåtna temperatur, och varför? |
| Var i menyn ställer du in färgskalans max? | Varför bör färgskalan låsas till samma intervall när två konstruktionsvarianter jämförs? |
| Hur slår du på strålning i studien? | När behöver strålningen tas med i en simulering av en kylfläns, och när kan den försummas? |
| Hur tar du fram värmeflödena i *List Heat Flow*? | Vilken kontroll av resultatet visar att modellen leder bort den effekt du avsåg, och varför är den meningsfull? |

The reference form (annotated-questions.md, section 4): "Resultatlistan för modellens ytor
(*List Heat Flow*) visar värmen som lämnar modellen genom konvektion från flänsarna, från
bottenplattan och genom strålning. … Vilken kontroll är viktigast att göra med de tre värdena?"
The feature is named, but the question is about which physical check matters and why.

**Choosing a software function is tool operation too, even inside a scenario.** "Komponenten
sitter fastskruvad med ett tunt lager värmeledande pasta emellan. Vilket kontaktvillkor bör du
välja?" with *Thermal Resistance* as the answer is a "what do you click in the program" question.
Ask what the physics requires instead: which property the model of the joint must have for the
component's temperature to come out right, or what happens to that temperature if the joint is
modelled as perfectly bonded. Choosing an *analysis type* in general terms (a transient study
for a warm-up time) is a modelling judgment and stays acceptable.

**Software-neutral terms first, software names in parentheses.** Describe the modelling concept
with a term that exists in any program, and add the software's name only as a clarification:
"adiabatisk rand (*Perfectly Insulated*)", "ett konvektionsvillkor (*Convection*)", "ett
kontaktvillkor som ger ett temperaturfall över fogen (*Thermal Resistance*)". A term that is
general across programs needs no software name at all ("bonded"). The teacher's verdicts on
questions of this kind:
- a convection condition described in general terms, with *Convection* in parentheses, asking
  which real situation it represents: **good**. It builds on understanding.
- a question that refers to a boundary condition only by the program's name for it
  (*Perfectly Insulated*): **borderline**, saved only because it asks about the consequence.
- "lokal kontakt av typen *Thermal Resistance*": **the principle is OK, but the wording is
  software-specific**. Say what the condition does.

Questions that build on understanding are always better than questions about which function to
choose.

**No references to a specific lecture, exercise or example.** "I föreläsningens
kylflänsexempel…" makes the question useless to anyone who did not see that recording, cues
recall instead of reasoning, and stops the question from surviving changes to the course. Pose
the same situation generically: "En kylfläns i aluminium med raka, vertikala flänsar kyls av
stillastående luft…". Section references in the stem ("(Avsnitt 4.1)") are out too: the book
pointer belongs in the feedback.

**No bare arithmetic.** "Beräkna $\frac{10}{10 \cdot 0{,}05}$" tests arithmetic, not
understanding. Keep the numbers but ask for an interpretation: "the simulation gives 47,6 °C, the
hand calculation 45 °C; what do you conclude?" A one-step calculation is acceptable only when the
teacher asks for that level (see section 9).

**Specify the situation completely.** Every detail needed to pick one answer must be in the
stem; a reader should not have to guess the geometry, the load or the surroundings. "En kylfläns
kyls med luft" leaves open whether a fan blows. Write "En kylfläns med vertikala flänsar kyls av
**stillastående** luft (fri konvektion) **i ett rum med 25 °C**". In the reviewed quizzes, the
teacher's own last edits before publishing were often of exactly this kind.

**Choose scenarios whose geometry is clear in words.** Prefer situations a reader can picture
unambiguously from one or two sentences: a flat wall between two fluids, a pipe with a uniform
insulation layer, a straight rectangular fin, a cantilever with a load at the tip. If the
scenario only becomes clear with a figure (an irregular casting, a heat exchanger with several
flow paths), pick another scenario. If that is not possible, keep it and mark it as a figure
candidate in the review sheet (quizzes have no figures yet; a figure tool is planned).

**Ask concretely.** Vague question words leave the student guessing what is being asked:
"Vilken roll har seriekopplingen i lösningen?", "Vad är betydelsen av …?", "Vad innebär X för
Y?". Ask the specific thing instead: "Varför adderas skiktens termiska resistanser när
värmeflödet genom väggen ska beräknas?"

**Emphasis** with `**…**` on the one word that turns the question (en **lägre** temperatur,
**var** meshen ska förfinas). Use it sparingly, at most once or twice per stem.

## 3. The correct answer

- Exactly one option is right, and it is right *according to the source*. Fact-check it against
  the key point's quote before anything else.
- Write the most **accurate** answer, not the most **thorough** one. Over-specifying the right
  answer to make it airtight is what makes it the longest option (section 5).
- It may state the reason ("… eftersom …") but should not repeat the stem.

## 4. Distractors

A distractor is a **plausible wrong belief about the right phenomenon**. Before keeping one,
name in one sentence the misconception it captures:
- "confuses heat flux with temperature";
- "thinks insulation always reduces the heat loss, whatever the radius";
- "believes the temperature is as mesh-sensitive as the heat flux".

If you cannot name it, rewrite the distractor as an alternative engineering claim a B-grade
student might actually believe. Good sources of misconceptions:
- a neighbouring concept from the same lecture (study types, boundary conditions, result
  quantities);
- a half-truth taken too far ("alltid", "per definition");
- the right mechanism applied in the wrong direction (contact resistance → a *cooler* component);
- a real phenomenon that does not apply here (radiation, heat capacity, buoyancy).

Reject:
- **Word salad**: real terms (Biots tal, formfunktioner, Gausspunkter) combined into sentences
  that mean nothing. To anyone who knows the subject, they read as gibberish, catch no real
  confusion, and cost the quiz its credibility.
- **Invented mechanisms**: a technical-sounding cause attached to an unrelated phenomenon
  ("emissiviteten styr hur snabbt värmen leds inuti flänsen"). A distractor may be wrong about
  the phenomenon; it may not make up a mechanism that does not exist.
- **Throwaway options**: "För att det ser snyggare ut", "Ingenting, det är ett avrundningsfel",
  "Pastan behövs egentligen inte alls". Nobody chooses them, so a four-option question silently
  becomes a two-option one.
- **Distractors that are also true**, or true under a reasonable reading. If the teacher could
  argue for it, rewrite it.

The four options should be parallel in form, with the same grammatical start where natural
("En transient studie … / En stationär studie … / En stationär studie med … / …").

## 5. Length: variation, not uniformity

Students learn that the longest option is usually right. In one reviewed exam the correct
option was the longest in 34 of 40 questions, so "pick the longest" alone would have passed.
After that was pointed out, one quiz overcorrected: the correct option became the *shortest*
in 11 of 14 questions. That is just as much of a tell.

The options do **not** need to be equally long; the reviewing teacher said so explicitly. What
matters is that the length gives nothing away *across the quiz*. The correct option should be
the longest in some questions, the shortest in some, and in between in others, with no pattern.
Making every option the same length is unnecessary, and it creates its own weak tell: the
correct option ends up "in between" almost every time.

Targets across a quiz:
- the correct option is the longest in roughly a quarter of the questions, and the shortest in
  roughly a quarter;
- it is in between in roughly half, not almost always;
- the mean ratio of the correct option's length to the distractors' is within 0.85–1.15.

How to adjust: when a question needs a long correct answer, let it be long, and balance it
elsewhere with questions where the correct answer is the short one. Write the most *accurate*
answer, not the most *thorough* (drop a second justification or a "dessutom" that only adds
length). Never pad a distractor with filler, and never cut one into a throwaway.
`scripts/check_quiz.py` reports the pattern for the whole quiz, and it flags single options that
are far shorter than the rest.

## 6. Precision and language

In the reviewed quizzes, the teacher's final edits before publishing were all about precision.
Expect the same scrutiny. Typical edits, shown here with invented examples of the same kinds:

| Draft | Edit | Why |
|---|---|---|
| värmeflödestätheten **är** temperaturgradienten | värmeflödestätheten **beräknas ur** temperaturgradienten | the flux follows from the gradient through the material law ($q = -k \frac{dT}{dx}$); it is not the gradient |
| en modell med 200 000 element | en **solidelements**-modell med 200 000 element | name the model type when the answer depends on it; a shell model of the same part is a different model |
| flänsarverkningsgrad | flänsverkningsgrad | correct Swedish compound |
| värmeavledare | kylfläns | prefer the common term over a rare one |
| Detaljens längd | Flänsens längd | name the thing being modelled |

Also:
- Use the course's terminology and glossary (see sources.md).
- **Name the phenomenon with its proper term.** If the answer is about fin efficiency, the word
  *flänsverkningsgrad* belongs in the question or the answer. Paraphrases like "den yttre delen
  gör nästan ingen nytta" are vaguer and teach less.
- **Numbers follow the course language.** A Swedish course uses the decimal comma: `0,05` in
  running text, and `$0{,}05$` in math (the braces stop LaTeX adding a space after the comma).
  An English course uses the decimal point.
- LaTeX in `.qmd` uses single backslashes: `$\sigma_y$`, not the JSON-escaped `$\\sigma_y$`.
- **Notation preferences** (for example, division always written as a fraction, inline too) are
  set in the teacher's `preferences.md`, and the validator checks them when the preferences
  switch them on (`decimal`, `division`).
- Units: `MPa`, `mm`, `N`, `W`, `°C`, with a space after the number, outside the math or as
  `$45$ °C`.
- Software feature names in italics, as the course writes them: *Convection*.

## 7. The quiz as a whole

- **Adjacent questions must not give each other away.** If one question establishes that the
  heat flux is computed from the temperature gradient and converges slowly where the gradient
  is steep, the next must not ask where the mesh should be refined. Likewise, "the convective
  resistance is $R = \frac{1}{hA}$" followed by "h = 10 W/(m²·K) and A = 0,05 m²: what is the
  resistance?" reduces to inserting numbers. When two questions touch related points, give them
  different angles: one about the mathematics, one about the engineering consequence; one about
  the primary unknown, one about the practical cost. Read the finished quiz top to bottom
  checking that question N reveals nothing about N+1 or N+2.
- Order the questions roughly as the sources are ordered. Shuffling the answers is Canvas's job
  (`shuffle_answers: true`).
- One question per approved key point is the norm. Skip a point that cannot become a fair
  four-option question, and say which points you skipped and why.

## 8. Feedback pointers (practice deliverables only)

Each wrong option in a practice question gets feedback that **says where to look, not what is
right**, for example:

```
Repetera: föreläsningen 2026-09-08 (kylflänsen), ca 00:41 — och kompendiet avsnitt 3.2.
```

- From pytranscribe output: the date plus the timestamp to the minute.
- From a cleaned transcript: the date plus the section heading.
- From a compendium: the section number, plus the title when it helps.
- Add the book or compendium section when one exists (see sources.md for paper-only books).
- Never "Rätt svar är …". Avoid naming the answer's key term if the section title would give it
  away; describe the topic one level up instead.
- The same pointer on all three wrong options is fine and expected.
- The exact wording is the teacher's choice; use the form in their `preferences.md` if it has one.

Exams get no feedback.

## 9. Level

Ask the teacher which level the deliverable targets, unless it is obvious from earlier quizzes
in the course or from the teacher's `preferences.md`:
- **Application and judgment** (the default): scenarios, interpretation, diagnosis, choices.
  Options run to one or two full sentences.
- **Fundamental concepts** (an introductory course): shorter stems and options, definitions and
  relationships, single-step reasoning such as what a safety factor does to the allowed stress.
  Distractors still encode real misconceptions.

The rest of the standards apply at both levels.

## 10. Checklist before handing over

For each question:
- [ ] Its key point is approved, and the correct answer is checked against the point's quote.
- [ ] The stem poses a situation with clear geometry. It does not reference a lecture or exercise,
      ask how to operate a tool or which function to choose, test bare arithmetic, or use a vague
      question word ("vilken roll").
- [ ] Software-neutral terms, with any software name only in parentheses. The phenomenon is
      named with its proper term.
- [ ] Each distractor has a misconception you can name in one sentence, and is clearly wrong.
- [ ] No option is a throwaway; length varies across the quiz without a pattern.
- [ ] The terms are precise, numbers follow the course language, the teacher's notation
      preferences are followed, and the language is correct.
- [ ] Practice deliverables: every wrong option has a pointer that does not reveal the answer.

For the quiz:
- [ ] No adjacent question gives another away.
- [ ] `scripts/check_quiz.py` shows no errors, and every warning is fixed or explained.
