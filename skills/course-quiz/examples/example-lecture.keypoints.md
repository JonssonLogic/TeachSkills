---
source: "2026-09-08 10-15-02.md"
kind: transcript
date: 2026-09-08
headline: "Första termiska studien på en kylfläns"
prefix: "2026-09-08a"
book: ""
---

# Nyckelpunkter 2026-09-08a — Första termiska studien på en kylfläns

<!-- Worked example from an invented lecture in an invented heat-transfer course (the transcript
     itself is not included). It is a cleaned transcript: no timestamps, so sources are anchored
     by section heading plus a short quote. Shown AFTER the teacher's review: the teacher wrote
     "stryk alla procedure utom 36, och 3, 9", the remaining points were approved, and the five
     questions in practice-quiz-example.qmd were recorded with `keypoints.py use`. -->

### 2026-09-08a-01 · struck · procedure
Döp varje studie efter lastfallet, t.ex. "10 W, fri konvektion", så att resultaten går att skilja åt senare.
- source: § Introduktion — "döp studien efter lastfallet, annars vet ni inte om en vecka vilken körning som var vilken"
- used: —

### 2026-09-08a-02 · approved · concept
En elektronikkomponent har en högsta tillåten temperatur; kylflänsens uppgift är att hålla komponenten under den vid full effekt.
- source: § Introduktion — "Komponenten tål 85 grader. Hela poängen med flänsen är att vi ska ligga under det när den går för fullt."
- used: —

### 2026-09-08a-03 · struck · concept
Värme transporteras på tre sätt: ledning i fast material, konvektion till en omgivande fluid och strålning mellan ytor.
- source: § Introduktion — "ledning i materialet, konvektion ut i luften och strålning mellan ytor"
- used: —

### 2026-09-08a-04 · approved · concept
I en kylfläns leds värmen genom metallen ut i flänsarna och lämnar sedan flänsytorna genom konvektion och strålning.
- source: § Introduktion — "Värmen leds ut i flänsarna, och sen är det konvektionen och strålningen som tar den vidare."
- used: —

### 2026-09-08a-05 · approved · concept
En stationär studie ger temperaturfältet när ingenting längre ändras med tiden, alltså läget efter lång drift.
- source: § Studietyp och materialdata — "stationärt, alltså när allt har stabiliserat sig och ingenting ändras längre"
- used: —

### 2026-09-08a-06 · approved · judgment
En transient (tidsberoende) studie behövs när förloppet i tiden är frågan, t.ex. hur lång tid det tar att nå en viss temperatur efter start.
- source: § Studietyp och materialdata — "Vill ni veta hur lång tid det tar innan den når 70 grader, då måste ni köra transient."
- used: —

### 2026-09-08a-07 · approved · concept
Värmeledningsförmågan är den enda materialparameter som en stationär termisk studie behöver.
- source: § Studietyp och materialdata — "För stationärt räcker värmeledningsförmågan. Det är den enda materialdatan som används."
- used: —

### 2026-09-08a-08 · approved · concept
Densitet och specifik värmekapacitet används först i en transient studie, där de styr hur snabbt temperaturen ändras.
- source: § Studietyp och materialdata — "densitet och specifik värmekapacitet, de kommer in först när det är transient"
- used: —

### 2026-09-08a-09 · struck · concept
Aluminium leder värme ungefär fyra gånger bättre än kolstål och omkring tusen gånger bättre än plast (ca 200, 50 och 0,2 W/(m·K)).
- source: § Studietyp och materialdata — "aluminium runt 200, vanligt stål kanske 50 och plast 0,2"
- used: —

### 2026-09-08a-10 · struck · procedure
Kontrollera att materialet i biblioteket har värmeledningsförmåga ifylld; annars stoppar programmet först när studien körs.
- source: § Studietyp och materialdata — "Saknas den så klagar programmet först när ni trycker på kör."
- used: —

### 2026-09-08a-11 · approved · concept
Komponentens förlusteffekt läggs in som en värmeeffekt (W) på ytan där komponenten sitter.
- source: § Randvillkor och laster — "Komponenten avger tio watt, så vi lägger tio watt på ytan där den sitter."
- used: —

### 2026-09-08a-12 · approved · concept
Konvektion beskrivs med ett värmeövergångstal och omgivningens temperatur.
- source: § Randvillkor och laster — "Konvektion anger ni med ett värmeövergångstal och omgivningens temperatur."
- used: —

### 2026-09-08a-13 · approved · concept
Fri konvektion i luft ger ett värmeövergångstal på ungefär 5–25 W/(m²·K); med en fläkt (påtvingad konvektion) kan det bli många gånger mer.
- source: § Randvillkor och laster — "fri konvektion i luft, då pratar vi fem till tjugofem. Sätter ni på en fläkt kan det bli många gånger mer."
- used: —

### 2026-09-08a-14 · approved · pitfall
En yta utan randvillkor behandlas som perfekt isolerad: ingen värme passerar den.
- source: § Randvillkor och laster — "En yta som ni inte sätter något på, den är perfekt isolerad. Där går ingen värme ut alls."
- used: —

### 2026-09-08a-15 · approved · pitfall
Glömmer man konvektion på några av flänsytorna blir den beräknade temperaturen för hög, eftersom värmen inte kan lämna modellen där.
- source: § Randvillkor och laster — "glömmer ni flänsarnas sidor så blir det för varmt, för där får ju värmen inte gå ut"
- used: practice-quiz-example.qmd#Fråga 1

### 2026-09-08a-16 · approved · concept
Strålningen beror på ytans emissivitet och på yttemperaturen och omgivningens temperatur i fjärde potens (absolut temperatur).
- source: § Randvillkor och laster — "Strålningen beror på emissiviteten och på temperaturerna i kelvin upphöjt till fyra."
- used: —

### 2026-09-08a-17 · approved · judgment
Vid fri konvektion kan strålningen stå för en betydande del av värmeavgivningen och bör då tas med; en blank aluminiumyta har dock så låg emissivitet att den strålar lite.
- source: § Randvillkor och laster — "Vid fri konvektion kan strålningen vara en rejäl del, men en blank aluminiumyta strålar nästan ingenting."
- used: —

### 2026-09-08a-18 · approved · judgment
Anodisering höjer ytans emissivitet kraftigt, vilket är ett skäl till att många kylflänsar är anodiserade.
- source: § Randvillkor och laster — "Därför är många kylflänsar anodiserade, det höjer emissiviteten rejält."
- used: —

### 2026-09-08a-19 · approved · concept
Fogen mellan komponent och kylfläns har en termisk kontaktresistans, eftersom ytorna bara rör varandra i små toppar med luft emellan.
- source: § Kontakt mellan komponent och fläns — "ytorna nuddar bara i små toppar, däremellan är det luft, och luft leder dåligt"
- used: —

### 2026-09-08a-20 · approved · judgment
Värmeledande pasta fyller luftfickorna och sänker kontaktresistansen; pastan leder sämre än metallen men mycket bättre än luft.
- source: § Kontakt mellan komponent och fläns — "Pastan leder sämre än aluminiumet, men den är ju mycket bättre än luften den ersätter."
- used: —

### 2026-09-08a-21 · approved · pitfall
Ett tjockt lager pasta höjer resistansen igen; pastan ska bara fylla ut ojämnheterna.
- source: § Kontakt mellan komponent och fläns — "Kladdar ni på ett tjockt lager blir det sämre igen. Den ska bara fylla ut ojämnheterna."
- used: —

### 2026-09-08a-22 · approved · concept
Kontaktresistansen ger ett temperaturfall över fogen som är proportionellt mot värmeflödet genom den.
- source: § Kontakt mellan komponent och fläns — "Temperaturfallet över fogen är resistansen gånger värmeflödet genom den."
- used: —

### 2026-09-08a-23 · approved · pitfall
Modelleras fogen som perfekt sammanfogad (*Bonded*) försummas kontaktresistansen, och komponentens beräknade temperatur blir för låg.
- source: § Kontakt mellan komponent och fläns — "Låter ni den vara bonded så finns ingen kontaktresistans, och då blir komponenten för sval i modellen."
- used: practice-quiz-example.qmd#Fråga 2

### 2026-09-08a-24 · approved · judgment
Ta fram ett ungefärligt värde för hand innan du simulerar, så att du kan bedöma om simuleringens resultat är rimligt.
- source: § Överslagsräkning — "Räkna först på ett papper. Då vet ni ungefär var ni ska hamna och ser direkt om simuleringen spårar ur."
- used: —

### 2026-09-08a-25 · approved · concept
Den termiska resistansen för konvektion från en yta är $R = \frac{1}{hA}$, och temperaturhöjningen över den är effekten gånger resistansen.
- source: § Överslagsräkning — "resistansen är ett genom h gånger A, och temperaturhöjningen är effekten gånger resistansen"
- used: —

### 2026-09-08a-26 · approved · interpretation
Med 10 W, $h = 10$ W/(m²·K) och 0,05 m² flänsyta blir resistansen 2 K/W och temperaturhöjningen 20 K: ungefär 45 °C i 25 °C luft.
- source: § Överslagsräkning — "Två kelvin per watt gånger tio watt, tjugo grader över omgivningen, alltså runt 45 grader."
- used: —

### 2026-09-08a-27 · approved · concept
Överslaget antar att hela flänsytan är lika varm som bottenplattan; flänsarnas spetsar är svalare, så den verkliga temperaturen blir något högre.
- source: § Överslagsräkning — "vi låtsas att hela ytan är lika varm som botten, och det är den ju inte, spetsarna är svalare"
- used: —

### 2026-09-08a-28 · approved · concept
Det FE-programmet räknar fram är temperaturen i varje nod; värmeflödestätheten tas sedan fram ur hur temperaturen varierar mellan noderna (gradienten).
- source: § Mesh och konvergens — "Det programmet räknar ut är temperaturen i noderna. Värmeflödet får vi sen ur hur temperaturen lutar."
- used: —

### 2026-09-08a-29 · approved · concept
Värmeflödestätheten konvergerar långsammare än temperaturen, eftersom den bygger på derivatan av temperaturfältet och grova element approximerar derivatan sämre.
- source: § Mesh och konvergens — "Det är derivatan som är känslig. Grova element fångar inte lutningen."
- used: practice-quiz-example.qmd#Fråga 3

### 2026-09-08a-30 · approved · interpretation
Maxtemperaturen ändrades knappt när meshen förfinades (47,2, 47,5 och 47,6 °C), medan den största värmeflödestätheten fortsatte att ändras märkbart.
- source: § Mesh och konvergens — "Temperaturen står nästan still, 47,2, 47,5, 47,6. Värmeflödet i hörnen fortsätter däremot att flytta sig."
- used: —

### 2026-09-08a-31 · struck · procedure
Lokal förfining läggs in genom att markera ytorna och ange en mindre elementstorlek.
- source: § Mesh och konvergens — "markera ytorna, högerklicka, välj meshkontroll och skriv in storleken"
- used: —

### 2026-09-08a-32 · approved · judgment
Förfina meshen där temperaturen ändras snabbt, t.ex. vid flänsarnas rot och under komponenten; långt ut i flänsarna räcker grövre element.
- source: § Mesh och konvergens — "Förfina där det händer något, vid roten av flänsarna och under komponenten."
- used: —

### 2026-09-08a-33 · approved · concept
Konvergens: kör med allt finare mesh tills den storhet du bryr dig om slutar ändra sig nämnvärt.
- source: § Mesh och konvergens — "Ni förfinar tills det ni är intresserade av slutar röra sig."
- used: —

### 2026-09-08a-34 · approved · interpretation
Simuleringen gav 47,6 °C i bottenplattan mot överslagets 45 °C; att simuleringen ligger något högre är väntat, eftersom överslaget räknar med att flänsarna är lika varma hela vägen ut.
- source: § Granska resultatet — "47,6 mot 45. Att vi hamnar lite över är helt rimligt, för överslaget låtsas att flänsarna är lika varma hela vägen ut."
- used: practice-quiz-example.qmd#Fråga 4

### 2026-09-08a-35 · approved · judgment
Kontrollera värmebalansen: den värme som lämnar alla ytor ska tillsammans vara lika med den pålagda effekten; avviker den har effekten lagts på fel.
- source: § Granska resultatet — "Summerar ni det som går ut genom alla ytor ska det bli tio watt. Blir det inte det har ni lagt på effekten fel."
- used: —

### 2026-09-08a-36 · approved · procedure
Temperaturen längs en linje från flänsens rot till spetsen visar hur stor del av flänsen som gör nytta.
- source: § Granska resultatet — "Ta ut temperaturen längs en linje från roten och ut, så ser ni hur långt ut flänsen gör nytta."
- used: —

### 2026-09-08a-37 · approved · interpretation
Temperaturen sjunker längs varje fläns från roten mot spetsen; nära spetsen är skillnaden mot luften liten, och där gör flänsen liten nytta.
- source: § Granska resultatet — "Ute vid spetsen är den nästan lika kall som luften, där gör flänsen inte mycket."
- used: —

### 2026-09-08a-38 · approved · judgment
Att förlänga flänsar som redan är nästan lika kalla som luften vid spetsen ger nästan ingenting; ett material som leder bättre, eller mer luft från en fläkt, gör större nytta.
- source: § Granska resultatet — "Göra dem längre ger nästan ingenting då. Ett material som leder bättre, eller en fläkt, ger mer."
- used: —

### 2026-09-08a-39 · approved · pitfall
Ett värmeövergångstal som matas in i fel enhet (per mm² i stället för per m²) ger fel med en faktor en miljon; överslaget avslöjar det direkt.
- source: § Granska resultatet — "Skriver ni in h per kvadratmillimeter så är ni fel med en faktor en miljon. Det ser ni direkt på överslaget."
- used: —

### 2026-09-08a-40 · approved · pitfall
Lås färgskalan när två varianter jämförs; annars ser båda plottarna lika varma ut trots olika temperaturer.
- source: § Granska resultatet — "Lås skalan, annars är båda plottarna röda i hörnet och ni tror att de är lika."
- used: —

### 2026-09-08a-41 · approved · interpretation
En tyngre kylfläns med samma yta mot luften tar längre tid att värmas upp men når i stort sett samma sluttemperatur.
- source: § Transient uppvärmning — "En tyngre fläns tar längre tid på sig, men den hamnar på samma temperatur till slut."
- used: practice-quiz-example.qmd#Fråga 5

### 2026-09-08a-42 · approved · concept
Med tidskonstanten $\tau = R C$ har temperaturhöjningen nått ungefär 63 % av slutvärdet efter en tidskonstant och omkring 99 % efter fem.
- source: § Transient uppvärmning — "Efter en tidskonstant är ni på 63 procent, efter fem är ni i princip framme."
- used: —

### 2026-09-08a-43 · approved · concept
En transient studie behöver ett starttillstånd, oftast att hela modellen har omgivningens temperatur.
- source: § Transient uppvärmning — "Ni måste säga var den börjar, oftast att allt är 25 grader."
- used: —
