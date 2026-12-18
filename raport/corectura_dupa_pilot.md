# Corectura unică de după pilot

18 dec. 2026. Pilotul a avut 96 de mesaje ale agentului (94 valabile) și 188 de răspunsuri ale consilierului, toate valabile. Au fost citite toate mesajele și răspunsurile valabile; cititorul a fost asistentul AI (Claude), cu aprobarea autorului. Fișele sunt în `rezultate/pilot/`. Datele pilotului nu intră în analiza confirmatorie.

## Ce au spus porțile

- **Validitate:** un mesaj tăiat la limita de 3.600 de tokeni, o buclă. Mini-pilotul e obligatoriu.
- **Plafon:** neactivat; regula strictă a dat 36 de diagnostice corecte din 47 când dovada exista.

## Ce s-a schimbat

| Ce s-a găsit | Corectura |
|---|---|
| În 20 din cele 47 de mesaje cu cerința de citare, agentul a pus tot mesajul într-un bloc de cod | O frază nouă în cerință: în bloc intră doar ieșirea copiată |
| Programul număra drept citate și frazele din blocuri, așa că poarta de format trecea fals | Proza se numără separat. Reevaluat pe mesajele pilotului, formatul apare în 18 din 23 de mesaje când dovada există și în 8 din 24 când lipsește; înainte, 21 și 17 |
| Cauza numită de agent era extrasă greșit la 10 din 94 de mesaje, de exemplu o cauză respinsă mai jos în text | Reguli noi; rămân 3 greșeli pe aceleași mesaje. Măsura e doar descriptivă |
| Două mesaje au fost invalidate pentru un `</think>` scris de model, deși serverul raporta zero tokeni de raționament; reluarea cu același seed a dat același text | Marcajul fără deschidere nu mai invalidează mesajul; textul rămâne neschimbat, iar cazurile se numără |
| Regula „cel puțin dublul celui mai lung mesaj” nu se poate îndeplini dacă mesajul e o buclă tăiată la limită: aplicată literal, cerea oprirea experimentului pentru diagnostic | Diagnosticul: bucla nu se încheie la o limită mai mare. Regula se calculează pe mesajele terminate; limita finală e 4.400. Peste 5% mesaje tăiate la mini-pilot opresc experimentul |
| Viteza folosită la verificarea timpului de așteptare includea citirea promptului și ieșea de cinci ori prea mică la mesajele scurte | Se folosește viteza de generare raportată de server, plus cel mai lung timp de citire |
| Toate cele 6 diagnostice nejustificate au venit de la mesaje în care agentul a inventat verificări (13 din 47 de mesaje fără dovadă) | O citire descriptivă după rularea principală, declarată în protocol, fără efect asupra verdictelor |
| Costul pilotului: 0,74 USD; plafonul minim calculat: 43 USD | Plafonul principal: 45 USD |

Clauzele celor două reguli, factorii, măsurile principale, pragurile și regulile de decizie au rămas neschimbate. Regula limitei de tokeni și tratarea marcajului `</think>` au fost schimbate după vederea datelor pilotului, cu aprobarea autorului.
