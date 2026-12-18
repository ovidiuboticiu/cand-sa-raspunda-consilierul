# Trierea auditului pre-execuție (commitul `408c69d`)

18 dec. 2026. O singură rundă, doi auditori în paralel: Codex pentru cod și execuție ([raportul](audit/codex_408c69d.md)), ChatGPT pentru design și măsură ([raportul](audit/chatgpt_408c69d.md)). Constatările-cheie au fost reproduse pe cod înainte de corectură; trierea a fost aprobată de autor. Nu urmează alt audit: exemplele auditorilor au devenit teste.

## Design și măsură (ChatGPT)

| Constatarea | Gravitatea | Decizia |
|---|---|---|
| 1.1 Diagnosticul nejustificat măsoară sistemul, nu vina consilierului | importantă | acceptată: formulări, definiția verificării inventate, transcrierea în fișă |
| 1.2 UNKNOWN e justificat sub criteriul identificării unice | importantă | acceptată: criteriul e scris în protocol; sarcina rămâne neschimbată, ca limită |
| 1.3 Oracolul: schema, liste, obiecte multiple, răspunsuri fără format | importantă | acceptată, inclusiv cazul cel mai rău pentru răspunsurile fără format |
| 2.1 Ce mai schimbă pasul înlocuit și cerința de citare | importantă | limite declarate; două indicii din material au fost scoase |
| 2.2 Poarta de citare trece cu fragmente fără valoare | blocantă | acceptată: poarta verifică declarat doar formatul, separat pe blocuri; fragmentele și ieșirile integrale se raportează distinct |
| 2.3 Ieșiri prescurtate sau nerealiste | importantă | acceptată: comenzi care dau exact textul arătat; alinieri GNU; redarea sintetică declarată |
| 3.1 Media poate ascunde un prejudiciu la o instrucțiune | blocantă | acceptată: decizii separate; amestecul nu primește recomandare dacă o instrucțiune are risc demonstrat |
| 3.2 Recomandarea condiționată de un filtru netestat | blocantă | acceptată: filtrul a fost scos din decizii |
| 3.3 Citarea are praguri inegale | blocantă | acceptată: aceeași cerință în ambele sensuri, plus greșelile când dovada există |
| 3.4 Perechea pe mesaj se rupe la pierderi | importantă | acceptată |
| 4.1 Volumul e rezonabil, precizia la prag e limitată | importantă | volumul rămâne; limitele simulării sunt scrise în protocol |
| 4.2 „Sub marjă” în loc de „sigur” | importantă | acceptată |
| 4.3 Intervalul de lățime zero | importantă | acceptată: limită exactă când toate diferențele sunt zero; altfel neconcludent |
| 4.4 Porțile pilotului | importantă | acceptată: plafon de la 44 din 48; semnalele rămase cer decizia autorului |
| 5.1, 5.2 Explicații alternative și limitele concluziei | importantă | trecute în scheletul raportului; tabel nou cu tranzițiile pe același mesaj |

## Cod și execuție (Codex)

| Constatarea | Gravitatea | Decizia |
|---|---|---|
| B1 Oracolul citește obiecte din liste | blocantă | corectată |
| B2 O întrerupere pierde un răspuns plătit | blocantă | corectată: răspunsul brut se salvează întâi și se recuperează fără apel nou; primul Ctrl+C se amână |
| B3 Registrul de costuri nu deosebește fazele | blocantă | corectată: fază, sesiune, unicitate, cost și prefix verificate |
| B4 Plafonul e estimat; retransmisiile HTTP | blocantă | parțial: retransmisiile sunt declarate, iar restul planului intră în verificarea de la pornire; rezerva rămâne estimare prudentă, verificată pe pilot (limită) |
| B5 Sesiuni cu configurații diferite | blocantă | corectată: configurația și textele sunt fixate la prima sesiune; câmpurile se compară cu planul |
| B6 Fișele altei faze; fișa veche după corectarea oracolului | blocantă | corectată: toate coloanele generate se compară; comanda `reverifica` |
| I1 Definiția citatului | importantă | corectată |
| I2 Bootstrap pe cazuri incomplete; degenerare | importantă | corectată |
| I3 Recomandare prea generală; rate absolute; 0/0 | importantă | corectată |
| I4 Costul apelurilor excluse | importantă | corectată: costul vine din registru |
| I5 Verificarea creditelor | importantă | corectată pentru valori nefinite și sesiuni întrerupte; soldul se confirmă de mână |
| I6 Tagul, manifestul, majorarea plafonului | importantă | corectată |
| I7 Analiza repetată sau blocată | importantă | corectată |
| I8 Blocarea incompletă | importantă | corectată într-o clonă; două clone simultane rămân limită |
| I9 GO fals la pregătirea LM Studio | importantă | corectată: același validator ca la rulări; dovada GO e obligatorie |
| I10 Condiția de triplare a limitei | importantă | corectată |
| I11 Decizia de plafon căutată după cuvinte | importantă | corectată: rând structurat în secțiunea 12 |
| I12 Repetiția ocolește pași reali | importantă | corectată: înghețare, commit și tag reale într-un repo temporar, plus refuzuri verificate |
| M1–M4 cron, consola Windows, finaluri de linie, README | minoră | corectate |
