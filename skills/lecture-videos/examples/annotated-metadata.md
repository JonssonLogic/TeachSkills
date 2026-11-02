# Annotated example: from transcript to title, description and chapters

<!-- Invented: the heat-transfer course that course-quiz's examples use. The recording
     2026-09-08 10-15-02 is the lecture "Första termiska studien på en kylfläns"; the transcript
     is not included, only the paragraph openings that matter here. -->

## The transcript (paragraph openings)

```markdown
[00:00:04] Välkomna. Idag gör vi vår första termiska studie, och vi tar en kylfläns, för den här komponenten tål 85 grader ...
[00:06:40] Okej, då skapar vi studien. Det första valet är studietyp: stationär eller transient ...
[00:11:02] Materialet på flänsen är aluminium, och här är det värmeledningsförmågan som spelar roll ...
[00:17:25] Nu till randvillkoren. Komponenten ger tio watt, och den effekten lägger vi som en värmelast ...
[00:24:50] Konvektionen: vilket värmeövergångstal ska vi ha? Fri konvektion i luft ligger kanske på ...
[00:31:10] Och nu det viktiga: kontakten mellan komponenten och flänsen. Låter ni den vara bonded ...
[00:44:05] Mesh. Hur fint behöver vi? Vi gör en konvergensstudie och tittar på maxtemperaturen ...
[00:55:30] Då har vi resultat. Innan ni tror på dem: titta på var det är varmast, är det rimligt ...
[01:04:50] Och sist en överslagsräkning: effekten gånger det termiska motståndet ger ungefär ...
[01:11:58] Det var allt för idag. Till torsdag: läs kapitel tre, och tänk på att inlämningen ...
```

## The result

**Kind:** Föreläsning: concepts and modelling choices presented, with slides (deck "2. Första
termiska studien på en kylfläns").

**Title:** `Värmeöverföring - Föreläsning - Första termiska studien på en kylfläns`
- The topic is the slide deck's title, so students can match the video to the slides.

**Description:**

```
Vi gör den första termiska studien på en kylfläns: hur värmen leds från komponenten genom flänsen ut till luften, vilka randvillkor modellen behöver och hur man avgör om resultatet är rimligt.

Innehåll:
00:00 Varför komponenten behöver kylas
06:40 Studietyp och materialdata
17:25 Randvillkor och laster
31:10 Kontakt mellan komponent och fläns
44:05 Mesh och konvergens
55:30 Granska resultatet
1:04:50 Överslagsräkning som kontroll

Inspelad 2026-09-08.
```

- **The summary** names what a student would search for: heat conduction through the heat sink,
  boundary conditions, judging the result. One sentence, no praise, no "i den här föreläsningen".
- **00:00** is the opening topic, not "Inledning" for its own sake: the first six minutes are about
  why the component needs cooling.
- **06:40 merges two paragraphs** (study type at 06:40, material at 11:02): four minutes of
  material data is not worth its own chapter, and the slides treat them together.
- **24:50 is not a chapter**: convection is part of the boundary conditions that start at 17:25.
- **1:04:50** uses `h:mm:ss` from one hour.
- **The last paragraph (01:11:58) is left out**: the closing words are about reading for Thursday
  and a hand-in, which is course administration, and it is under a minute long.
- **The date line** comes from the file name.

## Anti-examples

| Draft | What's wrong | Better |
|---|---|---|
| `Värmeöverföring - Föreläsning - Föreläsning 2` | The topic names the occasion; nobody can find it in a playlist. | `… - Första termiska studien på en kylfläns` |
| `Värmeöverföring - Räkneexempel - Exempel på kontaktresistans` | "Exempel" repeats the kind; it doesn't say what is solved. | `… - Kontaktresistans i en skruvad fog` |
| `Värmeöverföring - Föreläsning - Kylfläns, randvillkor, kontakt, mesh, konvergens och resultatgranskning` | A list of every chapter; it also pushes the title past 100 characters. | Name the whole; the chapters carry the parts. |
| "En spännande föreläsning där vi går igenom massor av viktiga saker om kylflänsar." | Praise, and no content a student could search for. | Name the concepts covered. |
| "… Det här kommer på tentan!" | An exam hint: it outlives the course run and isn't the video's content. | Leave it out. |
| "Bilderna finns på https://…" | A link: the slides are on Canvas, behind the login. | Leave it out. |
| "Lisa frågade om strålning, och …" | A student's name and question, in a public-by-link text. | Leave students out. |
| Chapters every two minutes (00:00, 02:00, 04:00, …) | Not topic shifts, just a clock; nobody jumps by that. | One chapter per topic: 4–10 for a lecture. |
| `00:00 Inledning`, `00:08 Studietyp`, … | A chapter under 10 seconds: YouTube shows no chapters at all. | Merge it into the next chapter. |
| `64:50 Överslagsräkning` | Minutes over 59. | `1:04:50` |
