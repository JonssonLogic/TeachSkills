# Arbetsläge – Konstruktion för fräsning

Läget i arbetet och allt som är bestämt hittills, skrivet för den som fortsätter i nästa session. Reglerna för texten finns i `SKRIVREGLER.md`; läs den först.

## Vad vi gör

Ett kompendium på svenska om konstruktionsregler för fräsade detaljer, till en kurs i tillverkningsmetoder. Läsarna och utgångsfallet står i `SKRIVREGLER.md`. Arbetet går i fem steg: (1) källöversikt, (2) kapitelskelett, (3) brödtext avsnitt för avsnitt, (4) figurgenomgång, (5) slutgenomgång.

## Var vi är (2026-10-09)

Steg 1 och 2 är klara. Steg 3 pågår. Inledningen är färdig. I Konstruktionsregler är kapitelingressen, gruppingressen till Fickor och hörn och avsnittet Inre hörnradier godkända.

Nästa avsnitt: Fickdjup (`#sec-fickdjup`, i `Frasning_ch_Regler.qmd`). Sedan Tunna väggar. Toleranser och kostnad är skelett.

Väntar på läraren: inget.

## Kapitel

### Inledning (färdig 2026-10-02)

- Ingressen (godkänd 2026-10-01): formen styr kostnaden genom verktyg, maskintid och uppspänningar (@exempelguide). Utgångsfallet nämns i en mening.
- Varför formen styr kostnaden, `#sec-kostnad-form` (godkänt 2026-10-01): engångskostnad, rörlig kostnad per detalj och total kostnad per detalj, med ekvationen `#eq-kostnad`. Maskintidens beroende av volym och verktygsbyten: @exempelguide. Räkneexemplet är räknat med skript; siffrorna är påhittade, och texten säger det. Läraren strök en mening om ränta på fixturens kostnad.
- Fräsning i korthet, `#sec-frasning-i-korthet` (godkänt 2026-10-02): tre axlar och att verktyget bara når ytor som vetter mot spindeln (@exempelsson2020); en ny uppspänning kostar ställtid och kan flytta detaljen (@exempelguide). Termbeslut: pinnfräs. Figurplats `fig-pinnfras-horn`. Gränsen mot Konstruktionsregler: här bara att hörnet får verktygets radie; varför radien bör vara större står i `#sec-horn`.

### Konstruktionsregler (pågår)

- Kapitelingressen (godkänd 2026-10-07): reglerna handlar om att verktyget ska nå, vara styvt och arbeta med normal matning (@exempelguide).
- Fickor och hörn, gruppingress, `#sec-fickor` (godkänd 2026-10-07): vad en ficka är; djupet styr utsticket, hörnen styr verktygets storlek. Säger inget om värden.
- Inre hörnradier, `#sec-horn` (godkänt 2026-10-08): minst 1,3 gånger verktygets radie (@exempelguide); kursmaterialets 1,5 gånger står utan citat, som det värde som ger jämnare belastning; i djupa fickor minst en tredjedel av fickdjupet (@sample_dfm, skriven för stål; läraren godtog värdet för aluminium). Meningen om att det större värdet gäller kom till efter lärarens ja på en fråga. Egen förklaring, godkänd: att en större radie låter verktyget följa hörnet i en båge. Läraren bad om tre stycken i stället för fyra, vilket blev en regel i SKRIVREGLER.md. Termbeslut: hörnfrigång. Figurplats `fig-horn-frigang`.
- Fickdjup, `#sec-fickdjup`: nästa.
- Tunna väggar, `#sec-tunna-vaggar`: skelett.

### Toleranser och kostnad (skelett)

## Till figurgenomgången

- `fig-pinnfras-horn`: läraren vill pröva om en 3D-vy av verktyget i hörnet gör figuren tydligare (2026-10-02).
- `fig-horn-frigang`: visa samma rektangulära detalj i båda hörnen, så att skillnaden syns utan text (2026-10-08).

## Källor

| Nyckel | Vad | Citerbar | Skriven för | Text i projektet |
|---|---|---|---|---|
| `exempelguide` | Exempelverkstaden AB, *Konstruktionsguide för fräsade detaljer* (2024) | ja | aluminium, tre axlar | `källor/exempelguide/` |
| `sample_dfm` | Sample Machining Inc., *DFM Guide: CNC Milling* (2023) | ja | stål; tum | `källor/sample_dfm/` |
| `exempelsson2020` | Exempelsson, *Fräsning i teori och praktik* (2020), lärobok | ja | allmänt | `källor/exempelsson/` (kapitel 4) |
| – | Leverantörens kursmaterial | nej, internt material | aluminium | `källor/leverantor_kurs/` |
| `iso2768` | ISO 2768-1:1989, allmäntoleranser | ja, men bara för toleransklassernas innebörd, som är välkänd | – | ingen; standardtexten finns inte i projektet |

## Viktiga filer

- `Frasning_main.qmd`: huvudfilen. Dess `compendium:`-block namnger arbetsfilerna och mapparna.
- `Frasning_ch_*.qmd`: kapitlen.
- `SKRIVREGLER.md`, `BEGREPP.md`, `KÄLLÖVERSIKT.md`: reglerna, termerna och vad källorna säger.
- `källor/`: källorna som text, en mapp per källa. Originalen ändras aldrig.
- `granskning/`: de PDF:er läraren läser; checkas inte in.

## Starta en ny session

Säg ”fortsätt med kompendiet”. Skillen läser `SKRIVREGLER.md`, den här filen och kapitlets skrivanvisning, och tar vid vid ”Nästa avsnitt” ovan.
