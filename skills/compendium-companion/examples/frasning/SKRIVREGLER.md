# Skrivregler – Konstruktion för fräsning

Det här kompendiets egna regler. Skillens grundregler och lärarens inställningar gäller också; där de skiljer sig från den här filen gäller den här filen. Läs filen före `ARBETSLÄGE.md`. En allmän synpunkt på hur texten ska skrivas förs in här, med datum, och gäller de avsnitt som skrivs efter den.

## Läsarna

Studenter i årskurs två på ett maskiningenjörsprogram, som konstruerar detaljer som andra fräser. Texten säger vad deras konstruktionsval betyder för tillverkningen och kostnaden. Den gör dem inte till beredare: hur verkstaden väljer skärdata och verktygsbanor tas bara med när det förklarar en regel.

## Utgångsfallet

Fräsning i tre axlar i aluminium, i små och medelstora serier, med standardverktyg. En regel beskrivs som den ser ut i det fallet. Ett värde ur en källa som är skriven för stål, fem axlar eller stora serier översätts till utgångsfallet, och chatten säger att det är gjort och hur.

## Språk och form

- Svenska, decimalkomma, millimeter. Tabeller med två decimaler.
- Ett stycke per rad i källfilen, och citattecknen ”…” (båda kontrolleras av skriptet genom `compendium:`-blocket i huvudfilen).
- Formler, storheter med symbol och räkneexempel i LaTeX, ett räkneexempel som ekvationer i egen rad. Ett värde i löptexten skrivs med siffror och enhet, som ”1,3 gånger verktygets radie” eller ”5\ mm”.

## Källor

- Teori, som skärkrafter, nedböjning och vibrationer: @exempelsson2020.
- Riktvärden: i första hand @exempelguide, som är svensk och skriven för aluminium. @sample_dfm är skriven för stål och räknar i tum; dess värden räknas om till millimeter och översätts till utgångsfallet.
- Leverantörens kursmaterial (`källor/leverantor_kurs/`) är internt och får inte citeras. Det får ge innehåll och värden, och dess värden räknas när källorna jämförs, men citatet sätts bara på de citerbara värdena. Chatten säger vad som kommer därifrån.
- Lärarens inspelade föreläsningar ger ämnena, upplägget och lärarens ordval. Ett värde eller en definition som bara finns i en föreläsning får stöd i läroboken eller en guide innan det står i texten.

## Mätsätt

- Ett verktygs storlek anges med dess diameter, $D$. En källa som räknar i radie räknas om till diameter innan värdena jämförs.
- Fickdjupet mäts från den yta verktyget går in från till fickans botten.

## Avsnittsmönster

Ett regelavsnitt i Konstruktionsregler täcker, i den här ordningen:

1. vad regeln skyddar mot,
2. riktvärdet och när det varierar, med källorna,
3. vad det kostar att gå utanför riktvärdet, och vad man kan göra i stället,
4. en figurplats direkt efter det stycke där texten först nämner figuren.

Punkterna är vad avsnittet ska täcka, inte ett stycke var: ett regelavsnitt är två till fyra korta stycken (2026-10-08). Det som gruppens ingress redan säger upprepas inte, och ett värde som en annan regel äger hänvisas dit.

## Kapitelanvisningar

- Inledning (färdig 2026-10-02): kort och utan regler. Motiverar varför formen styr kostnaden, med ett räkneexempel med påhittade siffror, och beskriver fräsning bara så långt reglerna behöver det.

## Figurer

Bestäms i figurgenomgången.
