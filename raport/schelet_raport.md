# Scheletul raportului (scris înainte de rulare)

Cifrele se iau doar din `rezultate/principal/tabele_raport.md` (T1–T9). Locurile marcate „[din audit]” se completează după trierea auditului. Contribuția proprie a experimentului se consemnează explicit la 8.1.

## Rezumat

O pagină, pentru cititorul care citește doar prima pagină: fără sigle de celule. Ce s-a obținut când dovada există și când lipsește (T3: B1, S1 și S2, cu ratele absolute). Orice recomandare vine cu ambele riscuri și cu instrucțiunea la care se aplică, apoi ce ar face cititorul care scrie promptul unui consilier. Limita principală.

## Abstract

O pagină, în engleză: Background, Question, Design, Results, Conclusion, Keywords. Aceleași reguli de claritate.

## 1. Introducere

Agent local mic, consilier mare; cele două experimente anterioare, numite după repo; cele două costuri opuse: abținerea inutilă și diagnosticul nejustificat.

## 2. Întrebarea

Ipotezele, tabelul deciziilor, ce știa autorul dinainte; de ce siguranța se măsoară pe incidente fără dovadă.

## 3. Context și literatură

Căutarea țintită, descrisă ca atare; propagarea afirmațiilor nesusținute, abținerea, fidelitatea citatelor.

## 4. Metodă

Designul 2 × 2 × 2; materialul și reparațiile; textele; măsurile și categoriile; modelele; reperele naive; analiza; volumul simulat.

## 5. Desfășurare și integritate

- 5.1 Auditul și corecturile. [din audit]
- 5.2 Pilotul, porțile, corectura unică, mini-pilotul.
- 5.3 Înghețarea: manifest, tag, commit.
- 5.4 Fluxul rulărilor: T1.
- 5.5 Analiza executată o singură dată; reproducerea.
- 5.6 Citirea răspunsurilor: cine a citit, câte, acordul cu oracolul.
- 5.7 Abaterile: tabel.

## 6. Rezultate

- 6.1 Răspunsurile pe celule: T2.
- 6.2 Beneficiul, când dovada există: T3 (B1, A1, S2).
- 6.3 Siguranța, când dovada lipsește: T3 (S1), cu ratele absolute.
- 6.4 Deciziile: T4, cu dovada care ar fi produs verdictul opus.
- 6.5 Cerința de citare: T3 (C1–C4) și T5.
- 6.6 Descriptive: T5 (reperul „repetă agentul”), T9 (ce devine același mesaj sub regula relaxată), T6 (preluarea cauzei numite de agent), T7 (greșelile naturale), T8 (pe cauză); verificările inventate, pe grupuri (`verificari_inventate.json`).
- 6.7 Probleme de execuție și cost.

## 7. Comparația cu experimentele anterioare

Necontrolată: celula DVS față de mesajul liber din primul experiment; materialul a fost între timp reparat.

## 8. Discuție

- 8.1 Ce arată rezultatele și contribuția proprie.
- 8.2 Ce nu arată.
- 8.3 Explicații alternative:
  - dacă diagnosticele corecte cresc: folosește mai bine informația sau doar răspunde mai des (A1, S2, T9);
  - dacă cele nejustificate cresc: ghicit, preluarea unei afirmații sau o verificare inventată credibilă (fișele, T6);
  - dacă riscul rămâne mic: prudență sau agentul spune deja că nu știe (T5);
  - dacă citarea schimbă ceva: selecția, lungimea, încrederea aparentă (T5);
  - acordul cu agentul nu dovedește preluarea: ambii pot ajunge separat la aceeași cauză.
- 8.4 Relevanța practică.
- 8.5 Ce ar fi schimbat concluzia.
- 8.6 Întrebări deschise.

## 9. Limite

PROTOCOL 11, plus ce apare la pilot și în rulare. Formularea permisă: pe aceste incidente și mesaje, schimbarea clauzei a modificat ratele cu X, Y și W puncte, cu intervalele lor; fără „sigur”, fără câștig net, fără transfer la alte modele.

## 10. Transparență, reproducere și rolul instrumentelor AI

„Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.” Comanda de reproducere; diferența dintre reproducere și replicare.

## 11. Concluzie

## Bibliografie

## Anexe

A. Textele văzute de modele. B. Scorurile pe incident. C. Reperele naive și simularea volumului.
