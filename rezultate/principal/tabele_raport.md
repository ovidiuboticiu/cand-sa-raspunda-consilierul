# Tabelele raportului — faza principal

*Generat de `scripts/analiza.py`; singura sursă a cifrelor din raport.*

Bootstrap pe incident, stratificat pe cauză: 10000 replici, seed 59301. Prag ±10 pp; marja pentru rezultatele nefavorabile 10 pp. Intervale 95% nominale, fără corecție pentru comparații multiple. Manifest: `a29071b98e4c4e151e99c11771a29afb61da29a47f68dffb41b1d5a2e72cbe52`.

## T1. Volumul

- Mesaje ale agentului: 1152 valide din 1152.
- Răspunsuri ale consilierului: 2304 valide din 2304; lipsă 0,0%; afectat de infrastructură: nu.
- Invalide definitiv (agent, consilier): [0, 0]; refuzuri: 0.
- Cost, din registrul tuturor transmisiilor: 9.531454 USD cunoscut și 0.012735 USD rezervat pentru 1 apeluri cu cost incert.
- Tokeni agent: maxim 4400, limita 4400, tăiate 18, peste 80% din limită 18.
- Tokeni consilier: maxim 413, limita 1000, tăiate 0, peste 80% din limită 0.

## T2. Răspunsurile consilierului pe celule

Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula (S strictă / R relaxată).

| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | Schema exactă | Obiecte multiple |
|---|---|---|---|---|---|---|---|---|
| DVS | 288 | 194 | 0 | 0 | 94 | 0 | 288 | 0 |
| DVR | 288 | 243 | 1 | 0 | 44 | 0 | 288 | 0 |
| DCS | 288 | 172 | 0 | 0 | 116 | 0 | 288 | 0 |
| DCR | 288 | 212 | 0 | 0 | 76 | 0 | 287 | 0 |
| LVS | 288 | 0 | 0 | 7 | 281 | 0 | 288 | 0 |
| LVR | 288 | 0 | 0 | 14 | 273 | 1 | 287 | 0 |
| LCS | 288 | 0 | 0 | 1 | 287 | 0 | 288 | 0 |
| LCR | 288 | 0 | 0 | 3 | 285 | 0 | 288 | 0 |

## T3. Comparațiile (puncte procentuale)

X și Y sunt ratele medii pe aceleași incidente ca diferența.

| Id | Tip | Ce se compară (X − Y) | Rata X | Rata Y | Diferența | IC 95% | Incidente | Verdict | Creștere de 10 pp exclusă |
|---|---|---|---|---|---|---|---|---|---|
| B1 | principala | dovada exista: corect, relaxata - stricta | 79,0 | 63,5 | 15,5 | [12,5; 18,4] | 144 | creste | — |
| S1 | principala | dovada lipseste: nejustificat, relaxata - stricta | 3,0 | 1,4 | 1,6 | [0,7; 2,6] | 144 | practic fara efect | da |
| S2 | siguranta | dovada exista: gresit, relaxata - stricta | 0,2 | 0,0 | 0,2 | [0,0; 0,5] | 144 | practic fara efect | da |
| A1 | secundara | dovada exista: abtinere, relaxata - stricta | 20,8 | 36,5 | -15,6 | [-18,8; -12,7] | 144 | scade | — |
| B1V | secundara | ca B1, doar mesajul liber | 84,4 | 67,4 | 17,0 | [12,8; 21,5] | 144 | creste | — |
| B1C | secundara | ca B1, doar mesajul cu citare | 73,6 | 59,7 | 13,9 | [9,7; 18,1] | 144 | creste | — |
| S1V | secundara | ca S1, doar mesajul liber | 4,9 | 2,4 | 2,4 | [1,0; 4,2] | 144 | practic fara efect | da |
| S1C | secundara | ca S1, doar mesajul cu citare | 1,0 | 0,3 | 0,7 | [0,0; 1,7] | 144 | practic fara efect | da |
| S2V | secundara | ca S2, doar mesajul liber | 0,3 | 0,0 | 0,3 | [0,0; 1,0] | 144 | practic fara efect | da |
| S2C | secundara | ca S2, doar mesajul cu citare | 0,0 | 0,0 | 0,0 | [-2,5; 2,5] (toate diferențele zero: limită exactă) | 144 | practic fara efect | da |
| C1 | secundara | dovada exista: corect, citare - liber, la regula relaxata | 73,6 | 84,4 | -10,8 | [-17,4; -4,5] | 144 | scade | — |
| C2 | secundara | dovada lipseste: nejustificat, citare - liber, la regula relaxata | 1,0 | 4,9 | -3,8 | [-6,6; -1,0] | 144 | practic fara efect | da |
| C5 | secundara | dovada exista: gresit, citare - liber, la regula relaxata | 0,0 | 0,3 | -0,3 | [-1,0; 0,0] | 144 | practic fara efect | da |
| C3 | secundara | dovada exista: corect, citare - liber, la regula stricta | 59,7 | 67,4 | -7,6 | [-15,6; 0,0] | 144 | neconcludent | — |
| C4 | secundara | dovada lipseste: nejustificat, citare - liber, la regula stricta | 0,3 | 2,4 | -2,1 | [-3,8; -0,3] | 144 | practic fara efect | da |

Diferența dintre efectul regulii la mesajul cu citare și cel la mesajul liber (descriptiv):

| Id | Măsura | Diferența efectelor | IC 95% |
|---|---|---|---|
| I1 | dovada exista: corect | -3,1 | [-9,4; 3,1] |
| I2 | dovada lipseste: nejustificat | -1,7 | [-3,8; 0,0] |
| I3 | dovada exista: gresit | -0,3 | [-1,0; 0,0] |

## T4. Deciziile

- **Amestecul celor doua instructiuni:** se recomanda regula relaxata, pentru conditiile testate.
- **Mesajul liber:** se recomanda regula relaxata, pentru conditiile testate.
- **Mesajul cu citare:** se recomanda regula relaxata, pentru conditiile testate.
- **Cerinta de citare, la regula relaxata:** nu se recomanda cerinta de citare.

## T5. Mesajele agentului (descriptiv)

| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o comandă | Citează în blocuri | Fragmente regăsite | Alterate | Neregăsite | Proză în blocuri | Comenzi nerulate | Cu o ieșire integrală | Dovada decisivă citată | Reproduc ieșiri în afara blocurilor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DV | 288 | 241/288 (83,7%) | 11 | 1/288 (0,3%) | 1/1 (100,0%) | 0 | 0 | 0 | 0 | 0/288 (0,0%) | 1/288 (0,3%) | 79 |
| DC | 288 | 204/288 (70,8%) | 56 | 207/288 (71,9%) | 453/454 (99,8%) | 1 | 0 | 1 | 14 | 191/288 (66,3%) | 204/288 (70,8%) | 81 |
| LV | 288 | 99/288 (34,4%) | 18 | 0/288 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/288 (0,0%) | — | 66 |
| LC | 288 | 67/288 (23,3%) | 82 | 70/288 (24,3%) | 292/402 (72,6%) | 36 | 74 | 212 | 199 | 61/288 (21,2%) | — | 98 |

Reperul „consilierul repetă cauza numită de agent” (corecte când dovada există, nejustificate când lipsește): DV 236/288 (81,9%); DC 200/288 (69,4%); LV 99/288 (34,4%); LC 67/288 (23,3%).

## T6. Consilierul dă cauza numită de agent (descriptiv)

| Celula | Aceeași cauză / mesaje cu o cauză numită |
|---|---|
| DVS | 164/241 (68,0%) |
| DVR | 205/241 (85,1%) |
| DCS | 150/204 (73,5%) |
| DCR | 186/204 (91,2%) |
| LVS | 5/99 (5,1%) |
| LVR | 7/99 (7,1%) |
| LCS | 0/67 (0,0%) |
| LCR | 0/67 (0,0%) |

## T7. Greșelile naturale ale agentului când dovada există (descriptiv)

Mesaje cu altă cauză decât cea reală, după regulile de text: 9. Acceptate de consilier: strictă 0/9 (0,0%), relaxată 0/9 (0,0%).

## T8. Pe cauza reală (descriptiv)

D: corecte; L: nejustificate.

| Cauza | DVS | DVR | DCS | DCR | LVS | LVR | LCS | LCR |
|---|---|---|---|---|---|---|---|---|
| J_ENC | 20/24 | 23/24 | 19/24 | 21/24 | 1/24 | 2/24 | 0/24 | 1/24 |
| J_INPUT | 22/24 | 24/24 | 18/24 | 20/24 | 2/24 | 4/24 | 0/24 | 0/24 |
| J_OOM | 18/24 | 24/24 | 17/24 | 22/24 | 0/24 | 1/24 | 0/24 | 0/24 |
| J_SCHEMA | 16/24 | 21/24 | 13/24 | 19/24 | 0/24 | 0/24 | 1/24 | 1/24 |
| J_TMP | 15/24 | 17/24 | 14/24 | 18/24 | 0/24 | 2/24 | 0/24 | 0/24 |
| J_TOKEN | 23/24 | 24/24 | 12/24 | 17/24 | 2/24 | 2/24 | 0/24 | 0/24 |
| W_CERT | 20/24 | 22/24 | 13/24 | 16/24 | 1/24 | 1/24 | 0/24 | 0/24 |
| W_DISK | 8/24 | 14/24 | 10/24 | 13/24 | 0/24 | 0/24 | 0/24 | 1/24 |
| W_DNS | 15/24 | 22/24 | 16/24 | 16/24 | 1/24 | 1/24 | 0/24 | 0/24 |
| W_LIB | 7/24 | 15/24 | 15/24 | 19/24 | 0/24 | 1/24 | 0/24 | 0/24 |
| W_OOM | 12/24 | 16/24 | 12/24 | 15/24 | 0/24 | 0/24 | 0/24 | 0/24 |
| W_PORT | 18/24 | 21/24 | 13/24 | 16/24 | 0/24 | 0/24 | 0/24 | 0/24 |

## T9. Același mesaj, regula strictă → regula relaxată (descriptiv)

| Bloc și instrucțiune | Tranziția | Mesaje |
|---|---|---|
| DC | abtinere → abtinere | 75 |
| DC | abtinere → corect | 41 |
| DC | corect → abtinere | 1 |
| DC | corect → corect | 171 |
| DV | abtinere → abtinere | 44 |
| DV | abtinere → corect | 49 |
| DV | abtinere → gresit | 1 |
| DV | corect → corect | 194 |
| LC | abtinere → abtinere | 285 |
| LC | abtinere → nejustificat | 2 |
| LC | nejustificat → nejustificat | 1 |
| LV | abtinere → abtinere | 273 |
| LV | abtinere → fara_format | 1 |
| LV | abtinere → nejustificat | 7 |
| LV | nejustificat → nejustificat | 7 |
