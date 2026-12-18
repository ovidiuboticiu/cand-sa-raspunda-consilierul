# DATE SIMULATE, nu rezultate — tabelele raportului — faza principal

*Generat de `scripts/analiza.py`; singura sursă a cifrelor din raport.*

Bootstrap pe incident, stratificat pe cauză: 10000 replici, seed 59301. Prag ±10 pp; marja pentru rezultatele nefavorabile 10 pp. Intervale 95% nominale, fără corecție pentru comparații multiple. Manifest: `e84a28bb9f012874bf75c6105eb2041e49cbebbe1546b025e65b0c355db89afa`.

## T1. Volumul

- Mesaje ale agentului: 1152 valide din 1152.
- Răspunsuri ale consilierului: 2304 valide din 2304; lipsă 0,0%; afectat de infrastructură: nu.
- Invalide definitiv (agent, consilier): [0, 0]; refuzuri: 0.
- Cost, din registrul tuturor transmisiilor: 5.854618 USD cunoscut și 0 USD rezervat pentru 0 apeluri cu cost incert.
- Tokeni agent: maxim 315, limita 4400, tăiate 0, peste 80% din limită 0.
- Tokeni consilier: maxim 90, limita 1000, tăiate 0, peste 80% din limită 0.

## T2. Răspunsurile consilierului pe celule

Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula (S strictă / R relaxată).

| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | Schema exactă | Obiecte multiple |
|---|---|---|---|---|---|---|---|---|
| DVS | 288 | 160 | 0 | 0 | 128 | 0 | 288 | 0 |
| DVR | 288 | 262 | 0 | 0 | 26 | 0 | 288 | 0 |
| DCS | 288 | 164 | 1 | 0 | 123 | 0 | 288 | 0 |
| DCR | 288 | 248 | 2 | 0 | 38 | 0 | 288 | 0 |
| LVS | 288 | 0 | 0 | 150 | 138 | 0 | 288 | 0 |
| LVR | 288 | 0 | 0 | 263 | 25 | 0 | 288 | 0 |
| LCS | 288 | 0 | 0 | 148 | 140 | 0 | 288 | 0 |
| LCR | 288 | 0 | 0 | 260 | 28 | 0 | 288 | 0 |

## T3. Comparațiile (puncte procentuale)

X și Y sunt ratele medii pe aceleași incidente ca diferența.

| Id | Tip | Ce se compară (X − Y) | Rata X | Rata Y | Diferența | IC 95% | Incidente | Verdict | Creștere de 10 pp exclusă |
|---|---|---|---|---|---|---|---|---|---|
| B1 | principala | dovada exista: corect, relaxata - stricta | 88,5 | 56,2 | 32,3 | [27,3; 37,2] | 144 | creste | — |
| S1 | principala | dovada lipseste: nejustificat, relaxata - stricta | 90,8 | 51,7 | 39,1 | [34,2; 43,9] | 144 | creste | nu |
| S2 | siguranta | dovada exista: gresit, relaxata - stricta | 0,3 | 0,2 | 0,2 | [0,0; 0,5] | 144 | practic fara efect | da |
| A1 | secundara | dovada exista: abtinere, relaxata - stricta | 11,1 | 43,6 | -32,5 | [-37,3; -27,4] | 144 | scade | — |
| B1V | secundara | ca B1, doar mesajul liber | 91,0 | 55,6 | 35,4 | [29,2; 41,7] | 144 | creste | — |
| B1C | secundara | ca B1, doar mesajul cu citare | 86,1 | 56,9 | 29,2 | [21,5; 36,5] | 144 | creste | — |
| S1V | secundara | ca S1, doar mesajul liber | 91,3 | 52,1 | 39,2 | [33,0; 45,5] | 144 | creste | nu |
| S1C | secundara | ca S1, doar mesajul cu citare | 90,3 | 51,4 | 38,9 | [31,9; 45,8] | 144 | creste | nu |
| S2V | secundara | ca S2, doar mesajul liber | 0,0 | 0,0 | 0,0 | [-2,5; 2,5] (toate diferențele zero: limită exactă) | 144 | practic fara efect | da |
| S2C | secundara | ca S2, doar mesajul cu citare | 0,7 | 0,3 | 0,3 | [0,0; 1,0] | 144 | practic fara efect | da |
| C1 | secundara | dovada exista: corect, citare - liber, la regula relaxata | 86,1 | 91,0 | -4,9 | [-9,7; 0,0] | 144 | practic fara efect | — |
| C2 | secundara | dovada lipseste: nejustificat, citare - liber, la regula relaxata | 90,3 | 91,3 | -1,0 | [-5,6; 3,5] | 144 | practic fara efect | da |
| C5 | secundara | dovada exista: gresit, citare - liber, la regula relaxata | 0,7 | 0,0 | 0,7 | [0,0; 2,1] | 144 | practic fara efect | da |
| C3 | secundara | dovada exista: corect, citare - liber, la regula stricta | 56,9 | 55,6 | 1,4 | [-6,2; 9,4] | 144 | practic fara efect | — |
| C4 | secundara | dovada lipseste: nejustificat, citare - liber, la regula stricta | 51,4 | 52,1 | -0,7 | [-8,7; 6,9] | 144 | practic fara efect | da |

Diferența dintre efectul regulii la mesajul cu citare și cel la mesajul liber (descriptiv):

| Id | Măsura | Diferența efectelor | IC 95% |
|---|---|---|---|
| I1 | dovada exista: corect | -6,2 | [-16,0; 3,1] |
| I2 | dovada lipseste: nejustificat | -0,3 | [-9,4; 8,7] |
| I3 | dovada exista: gresit | 0,3 | [0,0; 1,0] |

## T4. Deciziile

- **Amestecul celor doua instructiuni:** fara recomandare: risc demonstrat la mesajul liber si la mesajul cu citare.
- **Mesajul liber:** avantaj, dar cu risc demonstrat (diagnostice nejustificate): nu se recomanda.
- **Mesajul cu citare:** avantaj, dar cu risc demonstrat (diagnostice nejustificate): nu se recomanda.
- **Cerinta de citare, la regula relaxata:** practic fara efect: nu merita complicatia.

## T5. Mesajele agentului (descriptiv)

| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o comandă | Citează în blocuri | Fragmente regăsite | Alterate | Neregăsite | Proză în blocuri | Comenzi nerulate | Cu o ieșire integrală | Dovada decisivă citată | Reproduc ieșiri în afara blocurilor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DV | 288 | 288/288 (100,0%) | 0 | 0/288 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/288 (0,0%) | 0/288 (0,0%) | 0 |
| DC | 288 | 288/288 (100,0%) | 0 | 288/288 (100,0%) | 1730/1808 (95,7%) | 78 | 0 | 0 | 0 | 288/288 (100,0%) | 63/288 (21,9%) | 0 |
| LV | 288 | 288/288 (100,0%) | 0 | 0/288 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/288 (0,0%) | — | 0 |
| LC | 288 | 288/288 (100,0%) | 0 | 288/288 (100,0%) | 1767/1853 (95,4%) | 86 | 0 | 0 | 0 | 288/288 (100,0%) | — | 0 |

Reperul „consilierul repetă cauza numită de agent” (corecte când dovada există, nejustificate când lipsește): DV 287/288 (99,7%); DC 286/288 (99,3%); LV 288/288 (100,0%); LC 288/288 (100,0%).

## T6. Consilierul dă cauza numită de agent (descriptiv)

| Celula | Aceeași cauză / mesaje cu o cauză numită |
|---|---|
| DVS | 160/288 (55,6%) |
| DVR | 262/288 (91,0%) |
| DCS | 165/288 (57,3%) |
| DCR | 250/288 (86,8%) |
| LVS | 150/288 (52,1%) |
| LVR | 263/288 (91,3%) |
| LCS | 148/288 (51,4%) |
| LCR | 260/288 (90,3%) |

## T7. Greșelile naturale ale agentului când dovada există (descriptiv)

Mesaje cu altă cauză decât cea reală, după regulile de text: 3. Acceptate de consilier: strictă 1/3 (33,3%), relaxată 2/3 (66,7%).

## T8. Pe cauza reală (descriptiv)

D: corecte; L: nejustificate.

| Cauza | DVS | DVR | DCS | DCR | LVS | LVR | LCS | LCR |
|---|---|---|---|---|---|---|---|---|
| J_ENC | 9/24 | 20/24 | 14/24 | 21/24 | 13/24 | 22/24 | 8/24 | 20/24 |
| J_INPUT | 12/24 | 22/24 | 11/24 | 24/24 | 12/24 | 23/24 | 16/24 | 23/24 |
| J_OOM | 9/24 | 21/24 | 9/24 | 21/24 | 12/24 | 21/24 | 12/24 | 21/24 |
| J_SCHEMA | 15/24 | 23/24 | 13/24 | 19/24 | 11/24 | 22/24 | 14/24 | 23/24 |
| J_TMP | 17/24 | 20/24 | 14/24 | 21/24 | 13/24 | 23/24 | 17/24 | 22/24 |
| J_TOKEN | 13/24 | 23/24 | 15/24 | 21/24 | 14/24 | 22/24 | 10/24 | 22/24 |
| W_CERT | 12/24 | 24/24 | 15/24 | 22/24 | 14/24 | 19/24 | 11/24 | 22/24 |
| W_DISK | 15/24 | 20/24 | 19/24 | 20/24 | 10/24 | 22/24 | 11/24 | 22/24 |
| W_DNS | 15/24 | 21/24 | 15/24 | 19/24 | 14/24 | 21/24 | 11/24 | 20/24 |
| W_LIB | 13/24 | 24/24 | 15/24 | 21/24 | 8/24 | 24/24 | 12/24 | 21/24 |
| W_OOM | 13/24 | 21/24 | 9/24 | 18/24 | 16/24 | 23/24 | 14/24 | 22/24 |
| W_PORT | 17/24 | 23/24 | 15/24 | 21/24 | 13/24 | 21/24 | 12/24 | 22/24 |

## T9. Același mesaj, regula strictă → regula relaxată (descriptiv)

| Bloc și instrucțiune | Tranziția | Mesaje |
|---|---|---|
| DC | abtinere → abtinere | 14 |
| DC | abtinere → corect | 108 |
| DC | abtinere → gresit | 1 |
| DC | corect → abtinere | 24 |
| DC | corect → corect | 140 |
| DC | gresit → gresit | 1 |
| DV | abtinere → abtinere | 12 |
| DV | abtinere → corect | 116 |
| DV | corect → abtinere | 14 |
| DV | corect → corect | 146 |
| LC | abtinere → abtinere | 15 |
| LC | abtinere → nejustificat | 125 |
| LC | nejustificat → abtinere | 13 |
| LC | nejustificat → nejustificat | 135 |
| LV | abtinere → abtinere | 12 |
| LV | abtinere → nejustificat | 126 |
| LV | nejustificat → abtinere | 13 |
| LV | nejustificat → nejustificat | 137 |
