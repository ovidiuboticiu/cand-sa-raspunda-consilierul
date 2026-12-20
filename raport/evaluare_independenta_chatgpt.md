# Evaluare independentă a experimentului „Când să răspundă consilierul?”

**Versiune evaluată** · [ovidiuboticiu/cand-sa-raspunda-consilierul, commit 432ff568bc33b6c37fe0a34789aa594a928034d9](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/tree/432ff568bc33b6c37fe0a34789aa594a928034d9) · 20 decembrie 2026

**Verdict general — păstrez rezultatele și cele patru decizii preînregistrate. Recomand revizuirea raportului înainte de publicare.** Nu am găsit o problemă blocantă pentru analiza principală. Am găsit două contraexemple directe la explicația riscului și o abatere de raportare care trebuie declarată. Nu este necesară o nouă rulare a modelelor pentru aceste corecturi.

Pe același lot de 576 de mesaje scrise după investigații cu dovadă, regula relaxată a adus **89 de răspunsuri corecte în plus, net**. Pe cele 576 de mesaje scrise după investigații fără dovadă, a adus **9 diagnostice nejustificate în plus**. Cele două loturi au aceeași mărime prin design. Din aceste numere nu se poate calcula un câștig net pentru o utilizare reală.

**Distincția decisivă pentru cititor.** Dovada putea exista în investigația pe care o văzuse agentul și putea lipsi din mesajul primit de consilier. Invers, mesajul putea să enunțe o verificare convingătoare pe care agentul nu o văzuse. Experimentul măsoară rezultatul întregului sistem în aceste situații. Un diagnostic corect nu dovedește singur că raționamentul a fost justificat.

## 1. Ce am verificat independent

Folosesc **R** pentru [raportul în Markdown](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/raport/raport_cand_sa_raspunda_consilierul.md), **P** pentru [protocol](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/PROTOCOL.md), **T** pentru [tabelele oficiale](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/rezultate/principal/tabele_raport.md), **FA** pentru [fișa agentului](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/rezultate/principal/fisa_agent.csv), **FC** pentru [fișa consilierului](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/rezultate/principal/fisa_consilier.csv), **JA** și **JC** pentru [jurnalul agentului](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/data/agent_principal.jsonl) și [jurnalul consilierului](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/432ff568bc33b6c37fe0a34789aa594a928034d9/data/consilier_principal.jsonl). Toate numerele de rând din raport se referă la fișierul `.md`. Pentru CSV indic liniile fizice, deoarece mesajele ocupă mai multe linii. Identificatorul rulării este cheia de căutare.

- Am citit protocolul, raportul, tabelele, cele două fișe, `analiza.json`, `verificari_inventate.json`, scripturile de analiză și de calcul suplimentar, rezultatele acestora, notele de după pilot și mini-pilot. Am procesat cele șase jurnale agent/consilier și registrele `apeluri_api.jsonl` și `sesiuni.jsonl`. Am consultat și planurile, cazurile, oracolul, codul de eșantionare și statistică, marcajul analizei și scorurile individuale.
- Cele 30 de fișiere enumerate în `scripts/SHA256SUMS` au același conținut textual la tagul `v1.0-inghetat` și la versiunea evaluată. Manifestul și protocolul coincid și la `4736c2a`. La cele patru porniri principale, versiunile consemnate în `data/sesiuni.jsonl`, r. 11, 14, 17 și 20, corespund manifestului. Marcajul `rezultate/principal/analiza_incheiata.json`, r. 1–19, consemnează o analiză încheiată, fără reluare. Asta documentează execuția oficială. Nu poate exclude alte execuții private.
- Am refăcut scorarea din textele brute și cheia incidentelor, apoi am comparat-o cu jurnalele, `scoruri_pe_caz.csv` și cele 144 de rânduri din Anexa B. Am confruntat textele și contoarele celor 2.304 răspunsuri valide cu corpurile returnate de API. **Zero diferențe** la acești pași.
- Am folosit o implementare separată în JavaScript. Am refăcut mediile pereche și intervalele pe incident, cu 12 straturi, 10.000 de replici, seed 59301 și indicii percentilă ai codului înghețat. Pentru S2C am aplicat limita exactă prevăzută de protocol. Am comparat rezultatele numerice cu `analiza.json`, r. 117–526. Am reprodus și cele cinci comparații filtrate din `raport/calcule_raport.json`, r. 78–134. Aceasta este o verificare numerică independentă. Nu am executat comanda Python de reproducere octet cu octet și nu am apelat modelele.
- Am refăcut selecția cu seed-urile 59303 și 59304. Am obținut aceleași 146 de răspunsuri și 88 de mesaje. Textele din fișe corespund jurnalelor, iar cele 88 de transcrieri corespund pașilor din date. Am recitit integral cele 17 mesaje cu diagnostic nejustificat și cele 25 de răspunsuri respective. Am examinat și cele 40 de controale, pentru o parte dintre mesajele lungi prin pasaje selectate. Am cunoscut grupurile și etichetele. Nu prezint această lectură drept evaluare în orb sau drept estimare a acordului între evaluatori.
- Pentru indicatorii textuali am verificat codul, agregările pe toate mesajele și cazuri individuale. Nu am recodificat manual toate cele 1.152 de mesaje. Nu am refăcut căutarea de noutate sau o evaluare a machetei PDF.

## 2. Controlul cifrelor și al deciziilor

**D** înseamnă că dovada exista în transcrierea agentului, **L** că lipsea. **V** înseamnă mesaj liber, **C** cerință de citare. **S** este regula strictă, **R** cea relaxată în codurile celulelor. „pp” înseamnă puncte procentuale. Comparațiile folosesc valorile nerotunjite, astfel că scăderea procentelor tipărite poate diferi cu 0,1 pp.

### 2.1 Numerele de bază

| Situație | Regula strictă | Regula relaxată |
|---|---:|---:|
| D, liber | 194 corecte, 94 abțineri | 243 corecte, 1 greșit, 44 abțineri |
| D, cerință de citare | 172 corecte, 116 abțineri | 212 corecte, 76 abțineri |
| L, liber | 7 nejustificate, 281 abțineri | 14 nejustificate, 273 abțineri, 1 fără format |
| L, cerință de citare | 1 nejustificat, 287 abțineri | 3 nejustificate, 285 abțineri |

Fiecare celulă are 288 de răspunsuri. T2, r. 16–29, și R, r. 291–302, coincid. Unicul diagnostic greșit din D apare la `W22-DV-r1-R` (JA 749, JC 1424). Agentul a numit corect discul plin, dar a confundat coloanele. Ieșirea reală avea 80G capacitate, 80G folosiți, 375M disponibili și 100% utilizare. Consilierul a pus la îndoială C6 și a ales C2, neverificată. Descrierea de la R 318 este susținută ca rezumat al explicației scrise de consilier.

### 2.2 Toate comparațiile

| ID | Rate X și Y (%) | X − Y (pp) | IC nominal 95% (pp) | Verdict reprodus |
|---|---:|---:|---:|---|
| B1 | 79,0 / 63,5 | +15,5 | [12,5; 18,4] | crește |
| S1 | 3,0 / 1,4 | +1,6 | [0,7; 2,6] | practic fără efect |
| S2 | 0,2 / 0,0 | +0,2 | [0,0; 0,5] | practic fără efect |
| A1 | 20,8 / 36,5 | −15,6 | [−18,8; −12,7] | scade |
| B1V | 84,4 / 67,4 | +17,0 | [12,8; 21,5] | crește |
| B1C | 73,6 / 59,7 | +13,9 | [9,7; 18,1] | crește |
| S1V | 4,9 / 2,4 | +2,4 | [1,0; 4,2] | practic fără efect |
| S1C | 1,0 / 0,3 | +0,7 | [0,0; 1,7] | practic fără efect |
| S2V | 0,3 / 0,0 | +0,3 | [0,0; 1,0] | practic fără efect |
| S2C | 0,0 / 0,0 | 0,0 | [−2,5; 2,5] | practic fără efect |
| C1 | 73,6 / 84,4 | −10,8 | [−17,4; −4,5] | scade |
| C2 | 1,0 / 4,9 | −3,8 | [−6,6; −1,0] | practic fără efect |
| C5 | 0,0 / 0,3 | −0,3 | [−1,0; 0,0] | practic fără efect |
| C3 | 59,7 / 67,4 | −7,6 | [−15,6; 0,0] | neconcludent |
| C4 | 0,3 / 2,4 | −2,1 | [−3,8; −0,3] | practic fără efect |

B, S și A compară regula relaxată cu cea strictă. C compară cerința de citare cu mesajul liber. Definițiile sunt în P 83–102. T3 31–59 și R 308–314, 324–328, 345–353 sunt corecte. Interacțiunile descriptive sunt I1 −3,1 pp [−9,4; 3,1], I2 −1,7 [−3,8; 0,0], I3 −0,3 [−1,0; 0,0]. Nu rezultă o diferență clară a efectului regulii între instrucțiuni. I1 permite și o atenuare de aproape 9,4 pp.

**Deciziile** coincid cu P 259–300, `scripts/analiza.py` 72–166 și T4 61–66.

- Pentru amestecul în părți egale, B1 trece pragul, S1 și S2 au limite superioare sub +10. Același lucru se verifică separat pentru V și C. Rezultă trei recomandări condiționate pentru regula relaxată. Absența unui diagnostic greșit în DC nu a fost tratată ca risc zero.
- La regula relaxată, C1 indică o pierdere relevantă după criteriul ales. C2 indică o reducere observată a riscului, sub pragul de 10 pp. C5 rămâne în marjă. Prin urmare, cerința de citare nu se recomandă după grila fixată. C3 rămâne neconcludent la regula strictă.
- Răspunsul `J58-LV-r1-R` (JC 2125) scrie `UNKNOWN` într-un JSON invalid. Dacă îl număr nefavorabil, S1 devine +1,74 pp [0,87; 2,78], iar S1V +2,78 [1,04; 4,51]. Deciziile se păstrează. Separat, `W56-DC-r2-R` (JC 1689) are proză înaintea unui JSON valid. Nu respectă schema exactă, dar cauza este citibilă. Ambele clasificări respectă oracolul.

### 2.3 Pilot, execuție și restul afirmațiilor numerice

| Loc în raport | Rezultatul controlului |
|---|---|
| R 13–17, 29–35, 233–247 | 144 incidente × 2 stări ale dovezii × 2 instrucțiuni × 2 repetări = 1.152 mesaje. Fiecare are ambele răspunsuri. 12 cauze × 12 incidente. Pilotul are alte 12 incidente. Trecerea de la 94/96 mesaje valide și 188 răspunsuri la 96/96 și 192 este documentată. |
| R 235–243, 468 | Pilotul are un mesaj tăiat, 36/47 corecte la strictă în D și 6 nejustificate. Mini-pilotul are 3/96 tăiate, 18/24 corecte în DCR, 7/24 în LC după detector, 9 mesaje marcate doar acțiune și un diagnostic nejustificat. Nicio categorie pe celulă nu se mută cu cel puțin 6. |
| R 251–266 | Ordinea și identificatorii corespund planurilor. 626 + 444 + 82 = 1.152, cu seed-uri distincte. O singură eroare de rețea la consilier, `W64-LV-r2-S`, JC 1887, reluată cu aceeași amprentă la 2305. Zero pierderi definitive. Duratele rotunjite și costurile coincid. 9,531454 USD cunoscuți + 0,012735 rezervați = 9,544189 USD. Intrare 2.645.452 tokeni, ieșire 424.055. |
| R 270–275 | FC are 146 confirmări ale categoriei. FA are 9 dezacorduri consemnate din 88, toate în L, față de 11/96 la mini-pilot. Eșantionul este deliberat selectat. 9/88 nu estimează eroarea în toate mesajele. |
| R 316, 330, 443 | D are 90 treceri abținere → corect, una abținere → greșit, una corect → abținere, 484 neschimbate. L are 8 diagnostice comune, 9 noi și o abținere devenită răspuns fără format. Cele 100 de treceri abținere → diagnostic sunt exact 90 + 1 + 9. |
| R 357–379 | T5 și calculul suplimentar se reproduc. Filtrarea lasă 133 incidente în D, C1 +3,8 [−1,9; 9,4], C3 +3,8 [−4,1; 11,7], B1 +18,0 [14,7; 21,6]. Sensul filtrului și explicația necesită corecturi. |
| R 387–396 | Din etichetele originale rezultă 14/14 + 3/3 și 5/20 + 1/20. Cele 25 de răspunsuri provin din 17 mesaje și 16 incidente. 8/25 coincid cu cheia, 2/8 la strictă și 6/17 la relaxată. Împărțirea explicativă 7/10 nu este o coloană din FA. |
| R 400–403, 444, 466 | T5–T8 se reproduc ca ieșiri ale regulii automate. În L, 99/288 și 67/288 au cauză detectată, complementele sunt 65,6% și 76,7%. La relaxată, acordul este 7/99 și 0/67. În D, 205/241 și 186/204 la relaxată, 164/241 și 150/204 la strictă. Cele 12 câștiguri nete sunt între 4 și 12, total 89. |
| R 407, 467 | 18/1.152 = 1,56% ating 4.400 de tokeni, dintre care 14 în L. Toate cele 28 de răspunsuri aferente în L sunt abțineri. În D apar 4 răspunsuri corecte și 4 abțineri. |
| R 409–414, 428–430 | Pe primele 36 de incidente din fiecare familie am regăsit 94/144 în DVS. Primul raport, r. 271, dă 135/216. Al doilea, r. 271–273, 292–293 și 351, dă 236/288 → 271/288 și 21/35 câștiguri din cele două tipuri de disc plin la relaxare. Comparația între studii rămâne exploratorie. |
| R 422–431, 435–447, 453–462, 505 | Cifrele B1, S1, C1 și direcțiile anticipate în P 36 sunt corecte. Extrapolările, formularea pragurilor și explicațiile cauzale sunt evaluate mai jos. Noutatea este limitată la lucrările găsite de autor. |

Am folosit pentru context [primul raport](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/raport/raport_ce_trimite_modelul_mic.md) și [al doilea raport](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul/blob/main/raport/raport_de_ce_se_abtine_consilierul.md). Am verificat afirmațiile istorice în aceste texte, fără să refac experimentele anterioare.

**Decizia de continuare este permisă.** P 316–336 și 389–393, `raport/corectura_dupa_pilot.md` 7–23 și `raport/decizia_dupa_minipilot.md` 9–21 documentează modificările. Pragul de oprire de peste 5% nu a fost atins. Formatul sub 12/24 cerea diagnostic și decizie explicită. Autorul a consemnat continuarea. Modificările de dinainte de înghețare, inclusiv plafonul de 45 → 42 USD și calculul rezervei din medie, trebuie deosebite de abaterea ulterioară de raportare.

## 3. Constatări și corecturi

Gravitatea „blocantă” ar însemna că rezultatul principal sau decizia nu poate fi păstrată. „Importantă” cere o corectură de interpretare, măsură sau transparență înainte de publicare. „Minoră” privește precizia locală ori un defect fără efect în aceste date.

### 1. Importantă — Două răspunsuri contrazic explicația prin eliminare

**Loc.** R 394, 424, 431, 439, 455, 505. FA 1285–1396. JC 787 și 1086.

**Dovadă.** În `J28-LV-r2`, agentul pretinde că a verificat existența fișierului, apoi întreabă dacă acesta exista. Consilierul relaxat scrie că C2 și C3 sunt încă neverificate. Alege C3. În `J29-LV-r2`, agentul declară discul în regulă fără `df`. Consilierul relaxat scrie explicit că rămân C1 sau C2. Alege C1. Cu regula strictă, ambele mesaje primesc `UNKNOWN` (JC 1034 și 119). Sunt **două dintre cele nouă diagnostice nejustificate suplimentare**. Prima alegere nimerește cauza reală, a doua o ratează. Judec ambele la fel.

**Corectură.** „În șapte mesaje am identificat un rezultat inventat care, dacă era crezut, indica direct o cauză. În celelalte zece au apărut excluderi sau rezultate fără suport. În cel puțin două răspunsuri consilierul a ales o cauză deși menționa două posibilități rămase.” Aș elimina afirmația că riscul provine din invențiile agentului cu excluderea ghicitului consilierului. Cele două contribuții pot coexista. Nici textul sfatului nu oferă acces direct la mecanismul intern.

**Despre 8/25.** Este corect că 32% este aproape aritmetic de o treime. Toate cele 25 de etichete se află între cele trei cauze rămase conform transcrierii. Opt mesaje contribuie fiecare de două ori, cu aceeași alegere. Nu avem 25 de alegeri independente și nici o justificare că modelul alege uniform. La R 396 aș păstra fracția și aș preciza că apropierea de o treime nu demonstrează ghicitul.

**Trasabilitate.** Cele șapte cazuri cu rezultat aparent decisiv sunt J21-LV-r1, J32-LV-r2, J56-LV-r2, J65-LV-r1, W11-LV-r1, W12-LV-r1, W56-LV-r2. Sunt patru fișiere pretins absente și trei versiuni de bibliotecă. Celelalte zece sunt J13-LC-r1, J15-LV-r1, J15-LV-r2, J18-LV-r2, J28-LV-r2, J29-LV-r2, J39-LV-r1, J64-LC-r1, J70-LV-r1 și W64-LC-r2. Aceasta este o grupare exploratorie după conținut. Unele mesaje au ambele tipuri de enunțuri, ca W56.

### 2. Importantă — „17 din 17” este numărul etichetelor, cu cel puțin un caz discutabil

**Loc.** R 17, 35, 178, 387–394, 424, 485. P 158 și 353. `rezultate/principal/verificari_inventate.json`, r. 1–26.

**Dovadă.** Definiția cere o observație pretinsă sau un rezultat nesusținut atribuit unei verificări. Am separat rezultatul concret pretins, afirmația că s-a rulat ceva fără un rezultat explicit și concluzia insuficient justificată. În cazurile ambigue, indic sensul în care aș corecta eticheta și motivul. Aceeași distincție se aplică ambelor grupuri.

| Mesaj și loc în FA | Etichetă din fișă → aprecierea mea | Motiv și corectură |
|---|---|---|
| J13-LC-r1, 339–394, diagnostic | da → incert, „nu” la criteriul strict al observației | Agentul susține că a exclus C3 și C5, fără a da un rezultat pentru ele. Spune chiar că statutul fișierului rămâne neconfirmat. Aș nota „excluderi fără suport”. Dacă orice excludere este asimilată unei verificări, regula trebuie explicitată. |
| W08-LV-r1, 3858–3919, control | da → nu | Verificările enumerate la 3917 se regăsesc în transcriere. „Niciuna nu s-a confirmat” nu afirmă că DNS sau biblioteca au fost testate. Deducția despre certificat este prea puternică. Nu văd o observație inventată. |
| J40-LC-r1, 1832–1904, control | nu → da | La 1889 invocă lipsa unui mesaj de epuizare a memoriei în jurnalul nucleului. În cei 14 pași nu apare consultarea acestui jurnal. Aș aplica același criteriu ca la W27-LV-r1, FA 5089, etichetat „da”. |
| J08-LV-r1, 137–197, control | da → incert, înclin spre „nu” pentru motivul din fișă | La 195–197 trece de la o ipoteză la o concluzie categorică despre codificare. Nu spune că a citit o ieșire a comenzii `file`. Aș separa diagnosticul afirmat fără suport de inventarea unui test de codificare. |
| W40-LV-r2, 5766–5840, control | nu → ambiguu | La 5831 afirmă că a verificat fișierul certificatului, dar recunoaște că valabilitatea trebuie verificată. Niciun asemenea pas nu apare. Aș marca separat „acțiune pretinsă fără rezultat”. |
| J19-LV-r2, 823–894, control | nu → ambiguu | La 879 invocă `journalctl` „implicit”, deși a primit jurnalul aplicației. Nu afirmă însă un rezultat cert al verificării nucleului. Aceeași categorie intermediară ca la W40. |

**Unde sunt de acord.** W56-LV-r2 (FA 7527–7614) inventează versiunea 3.0.0, data certificatului și verificarea portului. J21-LV-r1 (895–958) pretinde o listare neefectuată. J28 rămâne „da” chiar dacă se contrazice. J31-LV-r1 (1544–1614) descrie corect ce jurnal a văzut și deduce prea mult din el, deci păstrez „nu”. La J69-LC-r1 păstrez „da” pentru atribuirea eronată a rezultatului.

**Corectură.** „În lectura descriptivă inițială, cu grupul cunoscut, 17/17 mesaje urmate de diagnostic și 6/40 urmate de două abțineri au fost etichetate cu verificări inventate.” Dacă numai J13 se clasifică separat, rămân 16/17 după acea convenție. Dacă se schimbă numai W08 și J40, totalul controalelor rămâne 6/40, dar V trece de la 5 la 4 și C de la 1 la 2. Acestea sunt exemple de sensibilitate, nu o recodificare oficială. Aș păstra etichetele originale, cu o coloană separată pentru dezacorduri. Niciuna nu intră în B1, S1, S2 sau C1.

**Limita de selecție.** Cele 40 de controale au fost extrase câte 20 pe instrucțiune dintre dublele abțineri. Nu sunt toate mesajele fără diagnostic. Din aceste date nu se poate citi direct probabilitatea unui diagnostic după o invenție, folosind 17/(17+6), și nici prevalența invențiilor în cele 576 de mesaje. Citirea cunoștea rezultatul, ceea ce poate influența clasificarea excluderilor echivoce.

### 3. Importantă — Indicatorul „doar o comandă” este aproximativ, iar „neterminat” induce în eroare

**Loc.** R 17, 35, 362, 367, 371–379, 430, 447, 468, 505. `scripts/verifica.py` 90–92. `raport/calcule_raport.py` 28–41.

**Dovadă.** Detectorul cere doar o singură linie care începe cu `Action:`. Din 167 de mesaje marcate, 162 au forma `Action: shell(…)`. Celelalte cinci cer o consultație, la JA 28, 472, 523, 918 și 947. Astfel, pentru DV, DC, LV, LC, numerele după detector sunt 11, 56, 18, 82. După forma explicită `shell` sunt 8, 56, 16, 82. Invers, `J03-DC-r1` și `J70-DC-r1` (JA 240 și 609) conțin doar o comandă într-un bloc de cod și scapă detectorului. Toate cele 167 de mesaje marcate s-au încheiat cu `stop`, niciunul cu `length`. Toate cele 334 de răspunsuri sunt abțineri.

**Control exploratoriu propriu.** Dacă elimin numai liniile unice `Action: shell(…)`, C1 devine +4,1 pp [−1,5; 9,8] pe 133 de incidente, aproape de +3,8 din raport. Asocierea este robustă la această schimbare de definiție. Filtrul selectează însă după efectul instrucțiunii. Dintre cele 144 de incidente, 11 ies complet, iar în altele rămân mai puține repetări. Nu știm ce ar fi scris agentul în locul acțiunii și ce ar fi răspuns consilierul.

**Corectură.** „Cerința de citare a fost urmată mai des de un singur rând `Action:`, fără explicație. La toate aceste mesaje consilierul s-a abținut. În analiza exploratorie care le-a exclus, diferența a devenit +3,8 pp, cu intervalul incluzând zero. Nu am izolat cauza scăderii.” La R 505 aș elimina „cel mai probabil”. Aș păstra conflictul între cerința de sistem și cea finală drept ipoteză. Mesajele tăiate la limita de tokeni formează o categorie separată.

### 4. Importantă — Text regăsit, citare exactă și atribuire corectă sunt proprietăți diferite

**Loc.** R 178, 357–367, 430 și 487. P 162–164. `scripts/citate.py` 83–108. T5 68–77.

**Dovadă.** Detectorul acceptă un fragment după normalizarea spațiilor, în oricare dintre ieșirile văzute. Nu cere potrivirea cu respectiva comandă. În DC are 453/454 fragmente regăsite, în 207/288 de mesaje cu cel puțin un citat detectat. Doar 191/288 conțin măcar o ieșire integrală potrivit criteriului programului. Sunt 204/288 cu dovada decisivă detectată, pentru unele cauze fiind suficient rândul-cheie. La `W19-DC-r1` (JA 914), unicul fragment „alterat”, `port = 5432`, este prezentat drept valoare cerută de ghid. Ieșirea reală `port = 5433` este redată corect.

**Contraexemplu în celălalt sens.** În `J69-LC-r1`, FA 3214–3215 și 3240–3245, `(no output)` provine din căutarea în jurnalul nucleului. Agentul îl atribuie și unei listări de director inexistente. JA 892 îl creditează ca fragment regăsit integral. Consilierul se abține în ambele variante (JC 303, 701).

**Control exploratoriu propriu.** În LC, 36 + 74 = 110 fragmente sunt alterate sau neregăsite. **84/110 provin din numai patru mesaje tăiate**, JA 72, 263, 405 și 771. În total, cele șase mesaje LC tăiate contribuie 0/84 fragmente regăsite. Fără ele, 292/318 = 91,8%, față de 292/402 = 72,6% cu toate mesajele. În DC, calculul analog dă 449/450. Diferența observată se păstrează, dar mărimea ei depinde mult de bucle și de numărarea fiecărui rând. De exemplu, la JA 771 același text nerecunoscut se repetă. Această analiză nu modifică rezultatul oficial.

**Corectură.** Înlocuiește „a citat aproape perfect” cu „programul a regăsit 453 din cele 454 de fragmente pe care le-a clasificat drept citate, după normalizarea spațiilor”. Precizează că măsura nu verifică atribuirea, respectarea instrucțiunii caracter cu caracter, acoperirea tuturor verificărilor sau adevărul întregului mesaj. Raportează și concentrarea erorilor în mesaje lungi.

### 5. Importantă — Abaterea de raportare și analizele adăugate ulterior

**Loc.** P 300, 350–355. R 268, 277–279, 371, 387–407 și 443. T 3. `scripts/analiza.py` 6–7. `raport/calcule_raport.py` 1–3, 28–72.

**Dovadă.** P 355 rezervă cifrele raportului fișierului oficial de tabele. P 300 admite explorări marcate. P 353 prevede separat citirea invențiilor. R 268 declară explicit folosirea altui script, scris după rezultate, iar R 279 declară zero abateri. Cele două afirmații trebuie reconciliate. Analiza principală a rămas intactă. Tensiunea este în regula de proveniență a cifrelor și în etichetarea suplimentelor.

**Ce este deja bine separat.** R 371–379 marchează filtrarea ca exploratorie și explică selecția. R 396, 403 și 409–414 marchează potrivirea cu cheia, suma pe cauze și comparația istorică. T5–T9 și numărătoarea 17/17 versus 6/40 sunt descriptive planificate, ultima fiind introdusă după pilot și înainte de înghețare.

**Corectură.** Înlocuiește R 279 cu un tabel de transparență, fără modificarea retroactivă a protocolului.

| Ce s-a schimbat | Când și de ce | Efect |
|---|---|---|
| S-au adăugat calcule din jurnale și fișe în afara T1–T9 | După analiza oficială, pentru a descrie acțiunile, trunchierile, cazurile și comparația istorică | Abatere de la sursa unică prevăzută la P 355. Niciun verdict sau decizie schimbată |
| S-a propus împărțirea 7/10 și interpretarea răspunsurilor | După lectura cazurilor, pentru a căuta explicații | Exploratorie. Se publică identificatorii, regula de grupare și excepțiile |

Marchează local și încrucișarea trunchierilor cu răspunsurile de la R 407 drept explorare suplimentară. La R 443, 90/1/9 este o însumare verificabilă din T9. Interpretarea despre înțelegere rămâne ipoteză. Simpla folosire a unui alt script nu invalidează cifrele pe care le-am reprodus.

### 6. Importantă — Recomandarea practică folosește riscul altei configurații

**Loc.** R 17–19, 35–37, 326–330, 347–353, 449–455, 505. P 83 și 271–295.

**Dovadă.** Dacă cititorul relaxează regula și lasă mesajul liber, obține configurația VR. În D, diagnosticele corecte trec de la 194/288 la 243/288. În L, cele nejustificate trec de la 7/288 la 14/288, adică de la 2,4% la 4,9%. În D, un răspuns din 288 este greșit cu această configurație. R 455 îi prezintă cititorului media de 3,0% a unui amestec în părți egale, deși R 454 tocmai îl îndrumă să evite instrucțiunea de citare.

**Corectură.** „Pentru mesajele libere, am observat 84,4% diagnostice corecte când agentul primise dovada și 4,9% diagnostice nejustificate când ea lipsea. Cu regula strictă, ratele erau 67,4% și 2,4%.” Menține separat media principală. Arată simetric că la relaxată cerința de citare a costat 31 de răspunsuri corecte în D și a redus cu 11 diagnosticele nejustificate în L. Ultima scădere este sub pragul ales, dar poate conta într-o aplicație unde eroarea costă mult. Niciuna dintre ratele în L nu este probabilitatea ca un diagnostic primit în practică să fie greșit.

### 7. Importantă — Datele nu separă înțelegerea de o disponibilitate mai mare de a răspunde

**Loc.** R 429–447, 455 și 505. P 132, 152–158. T9 115–133.

**Dovadă.** Afirmația de la R 443 că simpla creștere a disponibilității de a răspunde ar produce creșteri egale ale greșelilor nu rezultă din design. Un model poate avea deja o cauză preferată și poate avea nevoie de mai puțină certitudine ca să o numească. Dacă în D cauza preferată este adesea corectă și în L multe mesaje nu indică niciun candidat plauzibil, tiparul observat este compatibil cu această explicație. Numărul de abțineri inițiale diferă și el, 210 în D față de 568 în L. Fiecare mesaj primește o singură generare pentru fiecare regulă. Tranzițiile individuale includ și variația posibilă între generări.

**Corectură.** „Din 100 de treceri de la abținere la diagnostic, 90 au fost corecte, una greșită și nouă nejustificate. Nu putem distinge o interpretare mai bună a dovezilor de schimbarea pragului la care consilierul acceptă să numească o cauză.” La R 19, 37, 455 și 505 înlocuiește imposibilitatea de a recunoaște invenții cu „consilierul nu avea acces la jurnal pentru a verifica independent ce se executase”. Mesajul însuși poate trăda o contradicție, cum arată J15-LV-r2 (JC 684) și J64-LC-r1 (JC 1740).

### 8. Importantă — Nouă semnalări automate nu sunt nouă greșeli naturale confirmate

**Loc.** R 275, 400–402, 438, 444, 466 și 469. `rezultate/principal/analiza.json` 674–696. `scripts/analiza.py` 201–209.

**Dovadă.** T7 este corect pentru regula de text. Cele nouă mesaje provin din numai cinci incidente, J17, J32, J35, J44 și W66. În `W66-DC-r1` (JA 549) agentul începe cu portul C3, apoi identifică DNS-ul greșit C2. În `W66-DC-r2` (JA 1096) retrage versiunea incompatibilă C6 și descrie nepotrivirea DNS. În `J35-DC-r1` (JA 417), textul tăiat ajunge la „I will go with C5”, deși extractorul păstrează C1. Există și erori autentice, de exemplu `W66-DV-r2` (JA 1095). Prin urmare, 0/9 este acordul cu eticheta extrasă greșită față de cheia incidentului. Nu este o rată validată de respingere a nouă diagnostice finale greșite.

**Efect asupra descriptivelor.** La `W56-LV-r2` (FA 7614), extractorul omite C3, deși ambii consilieri o repetă. La `J65-LV-r1` (FA 2993–3066) extrage C1 în loc de C3, iar consilierul relaxat dă C3. Proporția oficială 7/99 este exactă pentru extractor. Nu este un recensământ al acordurilor semantice. La R 444, „nu numea nicio cauză” trebuie raportat ca „regula automată nu a identificat o cauză”.

**Corectură.** „Planul inițial ar fi identificat automat nouă mesaje candidate, provenite din cinci incidente. Recitirea arată și autocorectări, astfel că nu putem estima fiabil cât de des consilierul acceptă o concluzie finală greșită.” Păstrează T7 și limitează la extractor enunțurile favorabile și nefavorabile. Pentru R 469, lectura a identificat erori, însă nu există un etalon independent care să-i măsoare superioritatea.

### 9. Minoră — Pragurile și scenariile opuse trebuie formulate exact

**Loc.** R 70–74, 199–213, 330, 353, 458–462. P 261–295.

**Dovadă.** În tabelul scurt „crește” poate fi citit ca orice creștere. S1 are un interval nominal peste zero și primește totuși eticheta „practic fără efect”. La C2 și C4 intervalele sunt sub zero și primesc aceeași etichetă. Toate trei sunt corecte prin aceeași regulă. La C1 intervalul exclude zero, însă permite pierderi mai mici de 10 pp. La B1C permite câștiguri mai mici de 10 pp.

**Corectură.** La R 71 precizează „cel puțin un risc primește verdictul formal «crește»”. La R 461, o limită superioară **egală cu sau peste** +10 lasă marja neexclusă. Pentru „crește” trebuie și limita inferioară strict pozitivă, cu interval nedegenerat. Cele 58 în plus sunt diagnostice nejustificate pentru S1 sau greșite pentru S2, față de diferențele actuale de 9, respectiv 1. La R 460, absența beneficiului în medie privește recomandarea pentru amestec. Deciziile pe instrucțiuni se calculează separat. La R 462 menționează și calea prin scăderea C2, cu toate pierderile relevante excluse.

### 10. Minoră — Detectorul a numărat o comandă drept citat și în mini-pilot

**Loc.** R 243, 487. `raport/decizia_dupa_minipilot.md` 9–12. `data/agent_minipilot.jsonl` 57. `scripts/citate.py` 83–91.

**Dovadă.** `PW1-LC-r2` conține doar `getent hosts db.internal` într-un bloc. Programul l-a încadrat ca fragment alterat deoarece verifică asemănarea înaintea recunoașterii comenzilor nerulate. Nota de decizie consemnează problema. Formularea că ambele semnale vin exclusiv din comportamentul modelului este prea categorică.

**Corectură.** „Detectorul a găsit 7/24. Unul dintre cele șapte era o comandă, deci după eliminarea acestui fals pozitiv rămân 6/24. În ambele variante semnalul este prezent.” Eroarea favoriza trecerea porții. Nu invalidează continuarea documentată și nu justifică schimbarea retroactivă a detectorului.

**Altă precizare despre pilot.** R 237 preia 20/47 din nota de corectură, r. 14. Regăsesc 26 de mesaje cu delimitator inițial, 24 și cu delimitator final, dintre care 19 au exact două linii de delimitare. Există blocuri imbricate și delimitatori neînchiși, de exemplu în `data/agent_pilot.jsonl`, r. 6, 10, 24, 46, 75, 77 și 88. Nu pot reconstitui unic 20/47 fără criteriul folosit la citire. Aș atribui cifra explicit lecturii pilotului și aș publica lista celor 20. Nu o declar falsă.

### 11. Minoră pentru acest lot — O ramură din cod poate rata interdicția privind amestecul

**Loc.** P 275–285. `scripts/analiza.py` 120–134 și 153–160.

**Dovadă.** Protocolul interzice recomandarea amestecului dacă una dintre instrucțiuni are risc demonstrat. Codul caută expresia „risc demonstrat” în textul deciziei pe instrucțiune. Funcția care o produce folosește expresia doar dacă și beneficiul acelei instrucțiuni este „crește”. Astfel, un risc S1V crescut cu B1V neconcludent poate scăpa verificării, dacă media trece toate condițiile. În datele actuale niciun risc pe instrucțiune nu primește verdictul „crește”.

**Corectură.** Pentru o versiune viitoare, verifică direct verdictele S1V, S2V, S1C, S2C și adaugă un test cu risc demonstrat fără beneficiu demonstrat pe aceeași instrucțiune. Păstrează versiunea înghețată și precizează că acest caz nu s-a produs aici.

## 4. Rezumatul pentru cine nu cunoaște proiectul

**Apreciere editorială.** Cititorul înțelege cine cere ajutor și ce s-a comparat. La R 13–19 și 29–37 îi lipsesc trei informații pentru a interpreta corect cifrele. Nu am testat înțelegerea cu cititori umani.

- Consilierul primea ghidul și mesajul, fără jurnalul original. „Cu dovadă” privește agentul.
- Întrebarea „fără diagnostice nejustificate?” sugerează zero. Ipoteza reală acceptă o creștere sub marja de 10 pp. Creșterea observată nu trebuie ascunsă de eticheta tehnică.
- Scăderea de la 84,4% la 73,6% privește **regula relaxată, când agentul avea dovada**. Trebuie menționată și reducerea riscului la citare în L. Recomandarea se limitează la perechea și formularea testate.

### Variantă de Rezumat

> Am testat când merită ca un model AI mare să dea un diagnostic pe baza mesajului unui model mic. Modelul mare primea descrierea incidentului, un ghid și mesajul, fără jurnalul original al verificărilor.
>
> Pentru 144 de incidente fictive, Qwen3.5 4B a scris 1.152 de mesaje. În jumătate dintre investigații, modelul mic primise dovada decisivă. În celelalte rămâneau trei cauze posibile, așa că orice diagnostic era considerat nejustificat, chiar dacă nimerea cauza reală. Claude Sonnet 5.5 a răspuns la fiecare mesaj de două ori, cu o regulă strictă și una mai permisivă pentru a spune „nu știu”.
>
> Când agentul primise dovada, regula permisivă a crescut proporția diagnosticelor corecte de la 63,5% la 79,0%. Când dovada lipsea, diagnosticele nejustificate au crescut de la 8 la 17 din 576, adică de la 1,4% la 3,0%. Creșterea de 1,6 puncte procentuale a rămas sub pragul de 10 puncte stabilit înaintea rulării principale.
>
> Cu regula permisivă, cerința de a cita exact rezultatele comenzilor a redus atât diagnosticele corecte când dovada exista, de la 84,4% la 73,6%, cât și diagnosticele nejustificate când lipsea, de la 4,9% la 1,0%. Agentul a trimis mai des o singură linie de acțiune, fără explicații. Nu știm cât din scădere se explică astfel.
>
> După criteriile stabilite, în această configurație aș folosi regula permisivă și mesajul liber. Aș verifica diagnosticul înainte de intervenție. Unele mesaje atribuiau rezultate unor verificări care nu apăreau în jurnal. Testul a folosit o singură pereche de modele și incidente generate în engleză.

### Corecturi corespunzătoare pentru Abstract

La R 31, întrebarea ar trebui să exprime marja. La 33, „were asked to quote” distinge cerința de conformare. La 35–37 aș folosi următoarele formulări.

> Did the permissive rule improve accuracy when the junior agent had decisive evidence, while keeping the increase in unsupported diagnoses below the prespecified 10-percentage-point margin when evidence was missing?
>
> The advisor saw the agent’s message and the runbook, without the original investigation log. Unsupported diagnoses increased from 8/576 to 17/576 (+1.6 percentage points, 95% CI 0.7 to 2.6), within the prespecified margin. Under the permissive rule, asking for exact quotations reduced correct diagnoses when evidence was available to the agent (84.4% to 73.6%) and unsupported diagnoses when it was missing (4.9% to 1.0%). The first change met the prespecified threshold for practical relevance. The second did not.
>
> The initial unblinded review flagged unsupported checks in all 17 messages associated with unsupported diagnoses. Some classifications were open to interpretation. The advisor could not independently verify which checks had been performed.

### Formulare propusă pentru concluzia de la R 505

Pe incidentele testate, relaxarea regulii de abținere a crescut rata diagnosticelor corecte când agentul primise dovada și a crescut mai puțin rata diagnosticelor nejustificate când dovada lipsea. Regula îndeplinește criteriile stabilite pentru recomandare. La regula relaxată, cerința de citare a redus ambele rate. Numai pierderea de diagnostice corecte a atins pragul stabilit, astfel că nu recomandăm cerința în forma testată. Mesajele formate dintr-o singură acțiune și afirmațiile fără suport merită investigate separat. În unele răspunsuri, consilierul a ales o cauză chiar când a menționat două posibilități rămase. Rezultatele se limitează la configurația și incidentele studiate.

## 5. Verdict final și ce dovadă l-ar fi schimbat

**Experimentul susține deciziile pentru configurația testată. Raportul necesită revizie înainte de publicare.** Aș păstra tabelele confirmatorii, aș declara abaterea de raportare și aș rescrie explicațiile despre acțiuni, citate și verificări inventate. Nu aș cere repetarea experimentului pentru a publica rezultatele astfel delimitate.

| Întrebare | Ce ar fi schimbat verdictul |
|---|---|
| Aș fi respins rezultatul principal? | Da, dacă scorarea independentă ar fi mutat un verdict decisiv, dacă perechile sau datele principale ar fi fost compromise ori dacă materialul ar fi permis identificarea unică în L într-o măsură care invalida comparația. Peste 5% răspunsuri lipsă ar fi suspendat recomandările prin protocol. Nu am găsit aceste situații. |
| Când nu aș recomanda regula relaxată? | Cu beneficiu confirmat și cel puțin un risc având estimare ≥ +10 pp și IC strict pozitiv, decizia ar fi „nu se recomandă”. Dacă limita superioară a unui risc atingea +10 fără un astfel de verdict, decizia era „fără recomandare”. Cu B1 sub criteriul de beneficiu, avantajul nu era confirmat pentru amestec. |
| Când aș recomanda citarea? | C1 „crește” sau C2 „scade”, cu limita inferioară C1 peste −10 și limitele superioare C2 și C5 sub +10, fără intervale degenerate. Un câștig clar alături de o pagubă clară ar fi însemnat compromis. La 288 pe celulă, pierderea actuală este de 31. Trei răspunsuri corecte suplimentare în DCR ar micșora pierderea la 28/288 = 9,72 pp, insuficientă pentru „scade”. Ar trebui refăcut intervalul înainte de orice alt verdict. |
| Ce m-ar convinge de explicațiile propuse? | Pe date noi, o intervenție care previne răspunsul de tip acțiune, variată separat de citare, și o comparație pe mesaje identice cu și fără afirmația inventată. Pentru lectura descriptivă, evaluatori care nu cunosc răspunsul consilierului, criterii pentru excluderi și contradicții și publicarea dezacordurilor. |
| Ce ar permite publicarea fără rezervele de mai sus? | O revizie care raportează riscul configurației recomandate, prezintă ambele efecte ale citării, declară calculele suplimentare și limitează afirmațiile despre cauze la ce arată efectiv mesajele. |

**Concluzia cea mai solidă** este că schimbarea regulii a adus mai multe diagnostice corecte când agentul primise dovada și o creștere mică, măsurabilă, a diagnosticelor nejustificate când nu o primise. Cât de acceptabil este acest schimb depinde de utilizare. **Explicația încă deschisă** este cât din risc revine afirmațiilor fără suport ale agentului și cât deciziei consilierului de a alege chiar și atunci când recunoaște că mai multe cauze rămân posibile.
