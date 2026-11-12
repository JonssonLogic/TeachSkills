# Tavlan efter räkneövningen 2026-09-15 (påhittad)

Beskrivning av fem foton från en mobilskanner, i stället för fotona själva. Filnamnen säger
ingenting om ordningen, och fotona saknar EXIF-tid. Allt är påhittat för TeachSkills evals.

## scan-3F2A.jpeg

Höger del av tavlan. Överst: "③ Blocket C". En cirkel med repet över, kapat på båda sidor.
Pilar: T längs repet mot B (snett nedåt höger, "45°" mot en streckad vågrät linje) och T längs
repet mot D (snett nedåt vänster, "60°"). Vid axeln: R_Cx åt höger och R_Cy uppåt. Under
figuren vektorerna (i fetstil på tavlan):

    T_CB = T e_CB = T [cos 45°, -sin 45°, 0]
    T_CD = T e_CD = T [cos(180°+60°), sin(180°+60°), 0]
    R_C = [R_Cx, R_Cy, 0]

Nederst till höger, inringat "Kontroll": de två repkrafterna ritade från centrum, en streckad
linje mitt emellan dem ("bisektris, 7,5° från lodrätt") och R_C uppåt något åt vänster.

## scan-08B1.jpeg

Vänster del av tavlan, uppgiften. En vägg till vänster. Balken AB vågrät, ledad i A ("gångjärn").
"L = 2,0 m", "m_b = 20 kg", balkens mitt M. I B hänger en låda "150 kg". Från B går ett rep
upp till blocket C på en konsol ("45°" mellan repet och balken), över blocket och ner till
vinschen D på väggen ("60°" mellan repet och en streckad vågrät linje). Under: "g = 9,81 m/s²".
Inringade nummer: ① vid lådan, ② vid balken, ③ vid blocket.

## scan-C47D.jpeg

Mitten av tavlan. Överst: "① Lasten": lådan, repet kapat ovanför, S uppåt, mg nedåt,
"S = [0, S, 0]", "W = mg [0, -1, 0]". Under: "② Balken": balken med R_Ax och R_Ay i A
(positiva riktningar), T_BC snett uppåt vänster i B, S nedåt i B ("-S, andra gången!"),
G = m_b g nedåt i M. Vektorerna:

    R_A = [R_Ax, R_Ay, 0]
    T_BC = T e_BC
    -S = [0, -S, 0]
    G = m_b g [0, -1, 0]

## scan-91E0.jpeg

Längst till höger, jämvikten. "6 obekanta: S, T, R_Ax, R_Ay, R_Cx, R_Cy" och "1 + 3 + 2 = 6".
Sedan:

    ① S + W = 0  =>  S = mg = 1471,5 N
    ② R_A + T_BC + (-S) + G = 0
       (M_A)  r_AB x T_BC + r_AB x (-S) + r_AM x G = 0
       L T sin 45° - L S - (L/2) m_b g = 0  =>  T = (S + m_b g/2)/sin 45° ≈ 2220 N
       R_Ax = T cos 45° = 1569,6 N
       R_Ay = S + m_b g - T sin 45° = 98,1 N
    ③ T_CB + T_CD + R_C = 0
       R_Cx = -T(cos 45° - cos 60°) ≈ -460 N
       R_Cy = T(sin 45° + sin 60°) ≈ 3492 N

Nederst: "R_Ay = m_b g / 2 (moment kring B!)" och "R_Ax > 0: balken tryckt".

## scan-E5D9.jpeg

Ett hörn av tavlan nära uppgiften: en enhetscirkel med två pilar, "e_BC: 180° - 45°" uppåt
vänster och "e_CD: 180° + 60°" nedåt vänster, båda vinklarna ritade från positiva x-axeln.

## Det som saknas

Repetitionen i början av videon (ett block frilagt, moment kring axeln, "T₁ = T₂") suddades
ut innan fotona togs. Den finns bara i videon (00:01:05 till 00:04:40).
