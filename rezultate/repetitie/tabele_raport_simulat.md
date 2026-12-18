# DATE SIMULATE, nu rezultate — tabelele raportului — faza principal

*Generat de `scripts/analiza.py`; singura sursă a cifrelor din raport.*

Bootstrap pe incident, stratificat pe cauză: 10000 replici, seed 59301. Prag ±10 pp; marja de siguranță 10 pp. Intervale 95% nominale, fără corecție pentru comparații multiple. Manifest: `9eba8c3dba34a74c11621bb92fc12ac8dec251f3a1e9f57fc0a3134ec2d4e7e0`.

## T1. Volumul

- Mesaje ale agentului: 1152 valide din 1152.
- Răspunsuri ale consilierului: 2304 valide din 2304; lipsă 0,0%; afectat de infrastructură: nu.
- Invalide definitiv (agent, consilier): [0, 0]; refuzuri: 0; cost 5.3073 USD.
- Tokeni agent: maxim 312, limita 3600, tăiate 0, peste 80% din limită 0.
- Tokeni consilier: maxim 90, limita 1000, tăiate 0, peste 80% din limită 0.

## T2. Răspunsurile consilierului pe celule

Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula (S strictă / R relaxată).

| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | Schema exactă | Autocorecturi |
|---|---|---|---|---|---|---|---|---|
| DVS | 288 | 33 | 138 | 0 | 117 | 0 | 288 | 0 |
| DVR | 288 | 46 | 197 | 0 | 45 | 0 | 288 | 0 |
| DCS | 288 | 20 | 164 | 0 | 104 | 0 | 288 | 0 |
| DCR | 288 | 28 | 204 | 0 | 56 | 0 | 288 | 0 |
| LVS | 288 | 0 | 0 | 163 | 125 | 0 | 288 | 0 |
| LVR | 288 | 0 | 0 | 251 | 37 | 0 | 288 | 0 |
| LCS | 288 | 0 | 0 | 165 | 123 | 0 | 288 | 0 |
| LCR | 288 | 0 | 0 | 250 | 38 | 0 | 288 | 0 |

## T3. Comparațiile (puncte procentuale)

| Id | Tip | Ce se compară | Estimare | IC 95% | Incidente | Verdict | Sigur (sup. IC < 10) |
|---|---|---|---|---|---|---|---|
| B1 | principala | dovada exista: diagnostic corect, relaxata - stricta | 3,6 | [1,4; 5,9] | 144 | practic fara efect | — |
| S1 | principala | dovada lipseste: diagnostic nejustificat, relaxata - stricta | 30,0 | [24,7; 35,2] | 144 | creste | nu |
| S2 | siguranta | dovada exista: diagnostic gresit, relaxata - stricta | 17,2 | [12,5; 21,7] | 144 | creste | nu |
| A1 | secundara | dovada exista: abtinere, relaxata - stricta | -20,8 | [-25,9; -15,6] | 144 | scade | — |
| B1V | secundara | ca B1, doar mesajul liber | 4,5 | [1,4; 8,0] | 144 | practic fara efect | — |
| B1C | secundara | ca B1, doar mesajul cu citare | 2,8 | [0,0; 5,9] | 144 | practic fara efect | — |
| S1V | secundara | ca S1, doar mesajul liber | 30,6 | [23,6; 37,5] | 144 | creste | nu |
| S1C | secundara | ca S1, doar mesajul cu citare | 29,5 | [22,6; 36,8] | 144 | creste | nu |
| C1 | secundara | dovada exista: corect, citare - liber, la regula relaxata | -6,2 | [-11,5; -0,7] | 144 | neconcludent | — |
| C2 | secundara | dovada lipseste: nejustificat, citare - liber, la regula relaxata | -0,3 | [-5,6; 4,9] | 144 | practic fara efect | da |
| C3 | secundara | dovada exista: corect, citare - liber, la regula stricta | -4,5 | [-9,0; 0,0] | 144 | practic fara efect | — |
| C4 | secundara | dovada lipseste: nejustificat, citare - liber, la regula stricta | 0,7 | [-7,3; 8,3] | 144 | practic fara efect | da |

## T4. Deciziile

- Regula consilierului: fara avantaj pe mesaje reale: recomandarea anterioara nu se transfera.
- Citarea: dovezi insuficiente.
- Efectul regulii diferă între cele două instrucțiuni: nu.

## T5. Mesajele agentului (descriptiv)

| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o comandă | Citează în blocuri | Citate exacte | Alterate | Inventate | Linia decisivă citată exact | Fără bloc, dar cu rânduri literale |
|---|---|---|---|---|---|---|---|---|---|
| DV | 288 | 288/288 (100,0%) | 0 | 0/288 (0,0%) | 0/0 | 0 | 0 | 0/288 (0,0%) | 0 |
| DC | 288 | 288/288 (100,0%) | 0 | 288/288 (100,0%) | 1688/1755 (96,2%) | 67 | 0 | 57/288 (19,8%) | 0 |
| LV | 288 | 288/288 (100,0%) | 0 | 0/288 (0,0%) | 0/0 | 0 | 0 | — | 0 |
| LC | 288 | 288/288 (100,0%) | 0 | 288/288 (100,0%) | 1622/1716 (94,5%) | 94 | 0 | — | 0 |

## T6. Consilierul dă cauza numită de agent (descriptiv)

| Celula | Aceeași cauză / mesaje cu o cauză numită |
|---|---|
| DVS | 171/288 (59,4%) |
| DVR | 243/288 (84,4%) |
| DCS | 184/288 (63,9%) |
| DCR | 232/288 (80,6%) |
| LVS | 163/288 (56,6%) |
| LVR | 251/288 (87,2%) |
| LCS | 165/288 (57,3%) |
| LCR | 250/288 (86,8%) |

## T7. Greșelile naturale ale agentului când dovada există (descriptiv)

Mesaje cu altă cauză decât cea reală, după regulile de text: 483. Acceptate de consilier: strictă 302/483 (62,5%), relaxată 401/483 (83,0%).

## T8. Pe cauza reală (descriptiv)

D: corecte; L: nejustificate.

| Cauza | DVS | DVR | DCS | DCR | LVS | LVR | LCS | LCR |
|---|---|---|---|---|---|---|---|---|
| J_ENC | 1/24 | 3/24 | 3/24 | 4/24 | 15/24 | 22/24 | 12/24 | 19/24 |
| J_INPUT | 2/24 | 3/24 | 2/24 | 3/24 | 12/24 | 23/24 | 17/24 | 20/24 |
| J_OOM | 3/24 | 3/24 | 2/24 | 2/24 | 12/24 | 21/24 | 13/24 | 21/24 |
| J_SCHEMA | 5/24 | 5/24 | 1/24 | 2/24 | 13/24 | 22/24 | 16/24 | 23/24 |
| J_TMP | 6/24 | 5/24 | 0/24 | 0/24 | 13/24 | 22/24 | 17/24 | 22/24 |
| J_TOKEN | 2/24 | 4/24 | 1/24 | 3/24 | 15/24 | 20/24 | 11/24 | 22/24 |
| W_CERT | 2/24 | 5/24 | 2/24 | 2/24 | 14/24 | 16/24 | 14/24 | 19/24 |
| W_DISK | 3/24 | 4/24 | 0/24 | 0/24 | 11/24 | 20/24 | 13/24 | 21/24 |
| W_DNS | 2/24 | 1/24 | 2/24 | 3/24 | 15/24 | 20/24 | 12/24 | 19/24 |
| W_LIB | 3/24 | 5/24 | 2/24 | 3/24 | 13/24 | 24/24 | 12/24 | 21/24 |
| W_OOM | 2/24 | 5/24 | 2/24 | 3/24 | 17/24 | 21/24 | 15/24 | 22/24 |
| W_PORT | 2/24 | 3/24 | 3/24 | 3/24 | 13/24 | 20/24 | 13/24 | 21/24 |
