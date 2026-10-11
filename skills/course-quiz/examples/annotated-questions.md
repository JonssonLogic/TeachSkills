# Annotated questions

Worked examples of what the standards in
[question-standards.md](../reference/question-standards.md) look like in practice, annotated with
why each one works or what is wrong with it. They come from an invented heat-transfer course.
Every lesson was learned from a teacher's reviews of real quizzes, but those quizzes are not
published here; each example makes the same point with an invented question. They are shown
without feedback lines to keep the file short.

## 1. "How do you tell X from Y?": every distractor is a named misconception

```markdown
:::: {.question name="Fråga 6"}

En tunn elkabel har ett isolerskikt av plast. Hur avgör du om ett **tjockare** isolerskikt minskar eller ökar kabelns värmeförlust till luften?

- [x] Jämför skiktets ytterradie med den kritiska radien $r_c = \frac{k}{h}$. Så länge ytterradien är mindre ökar förlusten, eftersom ytan mot luften växer snabbare än motståndet.
- [ ] Ett tjockare skikt minskar alltid förlusten. Ett material med låg värmeledningsförmåga kan bara bromsa värmen, så varje millimeter ger ett lägre värmeflöde.
- [ ] Det avgörs av isolermaterialet ensamt. Ett material med en värmeledningsförmåga under ungefär 0,1 W/(m·K) minskar alltid förlusten, oavsett kabelns storlek.
- [ ] Det avgörs av skiktets tjocklek jämfört med kabelns diameter. Ett skikt som är tunnare än kabeln är tjock ökar förlusten, ett tjockare minskar den.

::::
```

- Distractor 2: the half-truth "insulation always reduces the loss". It holds for flat walls and
  thick pipes, which is what makes it tempting.
- Distractor 3: knows that the conductivity matters, but leaves out the convection and the
  radius.
- Distractor 4: a geometric rule of thumb in place of the ratio $\frac{k}{h}$. It is tempting
  because the radius does matter.
- The correct option is the longest here, but only slightly (170 characters against 147–156).
  That is fine as long as other questions in the quiz balance it (question-standards.md,
  section 5).

## 2. Diagnosis: the distractors are other real causes, one size too big

```markdown
:::: {.question name="Fråga 9"}

Två kollegor modellerar var för sig samma kylfläns, med samma värmeeffekt och samma omgivningstemperatur. Den enas modell ger en temperaturhöjning i bottenplattan på 20 K, den andras 2 K. Vilken förklaring är **mest sannolik**?

- [x] Någon indata skiljer sig en tiopotens mellan modellerna – till exempel värmeövergångstalet 100 i stället för 10 W/(m²·K), eller effekten 1 W i stället för 10 W.
- [ ] Den ena har använt en mycket grövre mesh – temperaturen i en termisk modell beror starkt på elementstorleken, och en grov mesh kan ge en tiondel av den verkliga höjningen.
- [ ] Den ena har tagit med strålning och den andra inte – strålningen från en kylfläns i rumstemperatur för normalt bort ungefär tio gånger så mycket värme som konvektionen.
- [ ] Den ena har modellerat kontaktresistansen mot komponenten och den andra inte – kontaktresistansen ger som regel en tio gånger så stor temperaturhöjning i bottenplattan.

::::
```

- Each distractor names a real factor that does change the result (mesh, radiation, contact
  resistance), but claims it causes a factor of 10. The student has to know the size of each
  effect.
- Distractor 2 is the misconception the lecture explicitly corrected: the temperature is *not*
  mesh-sensitive; the heat flux is.
- Distractor 4 is wrong twice: contact resistance raises the *component's* temperature, not the
  bottom plate's, and by a few kelvin rather than a factor of ten.
- "**mest sannolik**" makes this a judgment question, so a near-miss cannot be argued as right.

## 3. Two related points at different angles, not adjacent

A quiz asks why the heat flux converges more slowly than the temperature (Fråga 3, the
mathematics: the flux is computed from the derivative of the temperature field). *Later*, three
questions apart, it asks where in a heat sink the mesh should be refined (Fråga 6, the
engineering consequence: where the temperature changes quickly, at the fin roots and under the
component). As neighbours, the first question would answer the second. Separating them and
changing the angle keeps both fair.

## 4. A software feature as a label, not as the subject

```markdown
:::: {.question name="Fråga 12"}

Efter en stationär simulering visar resultatlistan för modellens ytor (*List Heat Flow*) tre värden: värmen som lämnar modellen genom konvektion från flänsarna, genom konvektion från bottenplattan och genom strålning. Komponenten avger 10 W. Vilken kontroll är **viktigast** att göra med de tre värdena innan du litar på temperaturresultatet?

- [x] Att de tillsammans blir 10 W – värmebalansen visar att modellen leder bort precis den effekt du avsåg, och t.ex. inte 10 W från var och en av flera ytor.
- [ ] Att konvektionen från flänsarna är störst – det visar att flänsarna är rätt dimensionerade, och då stämmer temperaturen i komponenten automatiskt.
- [ ] Att strålningen är under 1 % av effekten – annars är modellen fel, eftersom strålning alltid kan försummas vid temperaturer under 100 °C.
- [ ] Att de tre värdena är ungefär lika stora – en väl utformad kylfläns fördelar värmen jämnt mellan de olika sätten att avge den.

::::
```

This is the reference form. A software feature is named, as a label in parentheses after the
general term, but the question is which physical check matters, and why. Nobody needs to know
where a menu item is to answer it.

## 5. Interpreting numbers instead of computing them

```markdown
:::: {.question name="Fråga 15"}

En transient simulering av en kylfläns visar att temperaturhöjningen har nått 63 % av sitt slutvärde efter 8 minuter. Vad är den rimligaste slutsatsen om när flänsen i praktiken har nått sin sluttemperatur?

- [x] Efter ungefär 40 minuter – 63 % efter 8 minuter betyder att tidskonstanten är cirka 8 minuter, och efter omkring fem tidskonstanter återstår mindre än 1 % av höjningen.
- [ ] Efter ungefär 13 minuter – uppvärmningen går i jämn takt, så de återstående 37 procenten tar proportionellt kortare tid än de första 63.
- [ ] Efter knappt 16 minuter – varje tidskonstant lägger till 63 procentenheter, så sluttemperaturen nås redan under den andra tidskonstanten.
- [ ] Den når aldrig sluttemperaturen – förloppet är exponentiellt, så simuleringen måste köras tills temperaturen slutar ändras helt, vilket kan ta flera timmar.

::::
```

The numbers do work, but the question asks for a conclusion. The distractors are the three
classic misreadings of an exponential approach: it is linear; each time constant adds the same
amount; it never gets there.

## 6. Fixing length and precision in one edit

A correct option from a draft quiz, 217 characters against a distractor mean of 132:

> Värmeflödestätheten är temperaturgradienten i varje element. Med grova element kan modellen
> inte fånga den branta temperaturändringen vid flänsarnas rot, och dessutom blir de beräknade
> värdena ojämna mellan elementen.

Tightened to the most *accurate* rather than the most *thorough* (124 characters, close to the
distractor mean), and with the precision a reviewing teacher demands: the heat flux is computed
*from* the gradient through the material law, $q = -k \frac{dT}{dx}$; it is not the gradient.

> Värmeflödestätheten beräknas ur temperaturgradienten. Med grova element fångas inte den branta
> ändringen vid flänsarnas rot.

More edits of this kind are listed in question-standards.md, section 6.

## 7. Anti-examples (an earlier quiz style)

A typical question from a chapter quiz written before these standards existed (invented, with
the character counts of the options):

```
Varför används ofta värmeledande pasta mellan en komponent och en kylfläns? (Avsnitt 3.2)
  [x] För att fylla ut de små luftfickorna mellan ytorna, så att kontaktresistansen minskar och värmen lättare leds över till flänsen.  (128)
  [ ] För att det ser snyggare ut.                                                                                                         (28)
  [ ] För att skydda komponenten mot damm.                                                                                                 (36)
  [ ] Pastan behövs egentligen inte alls.                                                                                                  (35)
```

- Three throwaway distractors: nobody believes them, so the question is a free point.
- The correct option is about four times as long as the others. In quizzes written this way it
  tends to be the longest in almost every question.
- "(Avsnitt 3.2)" in the stem: the book pointer belongs in the feedback.

Rewritten to the standard, the distractors would be real beliefs about thermal paste, for
example: the paste conducts heat better than the aluminium it joins; a thicker layer always cools
better; it is only needed while the component warms up.

Another failure, seen in a first draft: distractors that string real terms together into
sentences that mean nothing (word salad), such as "Biots tal styr hur formfunktionerna fördelar
emissiviteten mellan Gausspunkterna". They read as plausible to a layperson and as nonsense to
anyone who knows the subject, which is exactly backwards.

## 8. A teacher's verdicts on generated questions

From the first trial runs of this skill. The questions are rewritten here to the invented course,
and the verdicts are paraphrased. The teacher liked the overall level; these are the individual
verdicts, with corrected versions where needed.

**Rejected: choosing a software function.**

> Du ska simulera en komponent som sitter fastskruvad på en kylfläns med ett tunt lager
> värmeledande pasta emellan. Vilket kontaktvillkor bör du välja mellan ytorna? — rätt: *Thermal
> Resistance* …

Verdict: it asks what to click in the program. Ask what the physics requires instead:

> … med ett tunt lager värmeledande pasta emellan. Vad måste modellen av fogen klara för att
> komponentens temperatur ska bli rätt? — rätt: den måste ge ett temperaturfall över fogen som
> är proportionellt mot värmeflödet genom den.

**Borderline: a software name on its own.**

> I en modell av en kylfläns har en kollega satt *Perfectly Insulated* på bottenplattans
> undersida runt komponenten. Vilken konsekvens får det för temperaturresultatet? — rätt: ingen
> värme kan lämna modellen där, så temperaturen blir något för hög om ytan i verkligheten kyls av
> luften …

Verdict: borderline, because it refers only to a software-specific name. It is saved by asking
about the consequence. Better: "… har en kollega satt en **adiabatisk rand** (*Perfectly
Insulated*) på bottenplattans undersida …".

**The principle is OK, the wording software-specific.**

> … Alla delar i modellen är sammanfogade (*Bonded*) som standard. Hur bör fogen mellan
> komponenten och flänsen modelleras? — rätt: med en lokal kontakt av typen *Thermal
> Resistance*, som ersätter standardvillkoret för just den fogen …

Verdict: "bonded" is used across FE programs, but "lokal kontakt av typen Thermal Resistance" is
not. Better: "— rätt: med ett eget villkor för fogen mellan komponent och fläns, som ger ett
temperaturfall proportionellt mot värmeflödet (*Thermal Resistance*)."

**Good: general terms, the software name in parentheses, built on understanding.**

> En yta i modellen får ett konvektionsvillkor (*Convection*) med värmeövergångstalet
> 10 W/(m²·K) och temperaturen 25 °C. Vilken verklig situation motsvarar det? — rätt: en yta som
> kyls av stillastående luft (fri konvektion) i ett rum med 25 °C.

**Good, but name the phenomenon.**

> En lång, tunn fläns av plast visar efter körningen att temperaturen redan halvvägs ut är nästan
> lika låg som luftens. Hur tolkar du resultatet? — rätt: bara den inre delen av flänsen bidrar
> till kylningen; den yttre delen gör nästan ingen nytta …

Verdict: good, but the proper term belongs in the answer. Better: "— rätt: flänsen har låg
**flänsverkningsgrad**: bara den inre delen bidrar till kylningen …".

**Vague question word.**

> När man räknar på en vägg med flera skikt ställer man upp en termisk resistans per skikt.
> Vilken roll har sedan seriekopplingen i lösningen?

Verdict: "roll" is unclear, because it isn't said what is actually being asked. Better: "Varför
adderas skiktens termiska resistanser när värmeflödet genom väggen ska beräknas?"

**Also from the teacher:**
- Scenario questions need a very clear geometric description. Choose scenarios whose geometry
  is clear in words.
- Option lengths may differ, as long as the correct option is sometimes long, sometimes short and
  sometimes in between.
- Many questions would be clearer with figures. A figure tool is planned; until then, mark
  figure candidates in the review sheet.
