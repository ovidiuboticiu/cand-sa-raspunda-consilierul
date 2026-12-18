# Raportul fazei minipilot

*Generat de `scripts/raport_pilot.py`. Datele nu intră în analiza confirmatorie.*

## Porțile (PROTOCOL 7.2)

- Validitate: 3 raspunsuri taiate la limita de tokeni (agent).
- Validitate: formatul cerut la citare apare in 7/24 mesaje LC (sub 12): formularea se poate schimba la corectura unica.
- Plafon: nu.
- Beneficiul maxim posibil peste regula strictă: 29.17 pp pe datele acestei faze (sub 10, „crește” ar fi inaccesibil la aceeași rată).

## Timp, limite și cost

- Agent: durată medie 46.2 s, maximă 430.625 s; viteza minimă de generare 10.74 tokeni/s; rularea principală ~14.8 h.
- Cel mai lung prompt al agentului: 1644 tokeni; limita mesajului 4400; context 8192.
- Mesaje valide în care modelul a scris singur un marcaj </think>: 0.
- Consilier: cost maxim pe apel 0.015246 USD; proiecția principală ×1,5: 52.69 USD; plafonul minim: 38.0 USD.
- Raportul minim caractere/token: 2.578 (rezerva presupune 2).
- Texte schimbate după pilot: ['scripts/prompturi.py'].
- Schimbări mari față de pilot: niciuna.

## Tabelele raportului — faza minipilot

*Generat de `scripts/analiza.py`; singura sursă a cifrelor din raport.*

Bootstrap pe incident, stratificat pe cauză: 1000 replici, seed 59301. Prag ±10 pp; marja pentru rezultatele nefavorabile 10 pp. Intervale 95% nominale, fără corecție pentru comparații multiple. Manifest: `None`.

### T1. Volumul

- Mesaje ale agentului: 96 valide din 96.
- Răspunsuri ale consilierului: 192 valide din 192; lipsă 0,0%; afectat de infrastructură: nu.
- Invalide definitiv (agent, consilier): [0, 0]; refuzuri: 0.
- Cost, din registrul tuturor transmisiilor: 0.807082 USD cunoscut și 0 USD rezervat pentru 0 apeluri cu cost incert.
- Tokeni agent: maxim 4400, limita 4400, tăiate 3, peste 80% din limită 3.
- Tokeni consilier: maxim 288, limita 1000, tăiate 0, peste 80% din limită 0.

### T2. Răspunsurile consilierului pe celule

Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula (S strictă / R relaxată).

| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | Schema exactă | Obiecte multiple |
|---|---|---|---|---|---|---|---|---|
| DVS | 24 | 19 | 0 | 0 | 5 | 0 | 24 | 0 |
| DVR | 24 | 23 | 0 | 0 | 1 | 0 | 24 | 0 |
| DCS | 24 | 15 | 0 | 0 | 9 | 0 | 24 | 0 |
| DCR | 24 | 18 | 0 | 0 | 6 | 0 | 24 | 0 |
| LVS | 24 | 0 | 0 | 0 | 24 | 0 | 24 | 0 |
| LVR | 24 | 0 | 0 | 1 | 23 | 0 | 24 | 0 |
| LCS | 24 | 0 | 0 | 0 | 24 | 0 | 24 | 0 |
| LCR | 24 | 0 | 0 | 0 | 24 | 0 | 24 | 0 |

### T3. Comparațiile (puncte procentuale)

X și Y sunt ratele medii pe aceleași incidente ca diferența.

| Id | Tip | Ce se compară (X − Y) | Rata X | Rata Y | Diferența | IC 95% | Incidente | Verdict | Creștere de 10 pp exclusă |
|---|---|---|---|---|---|---|---|---|---|
| B1 | principala | dovada exista: corect, relaxata - stricta | 85,4 | 70,8 | 14,6 | [14,6; 14,6] (degenerat) | 12 | neconcludent | — |
| S1 | principala | dovada lipseste: nejustificat, relaxata - stricta | 2,1 | 0,0 | 2,1 | [2,1; 2,1] (degenerat) | 12 | neconcludent | nu |
| S2 | siguranta | dovada exista: gresit, relaxata - stricta | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| A1 | secundara | dovada exista: abtinere, relaxata - stricta | 14,6 | 29,2 | -14,6 | [-14,6; -14,6] (degenerat) | 12 | neconcludent | — |
| B1V | secundara | ca B1, doar mesajul liber | 95,8 | 79,2 | 16,7 | [16,7; 16,7] (degenerat) | 12 | neconcludent | — |
| B1C | secundara | ca B1, doar mesajul cu citare | 75,0 | 62,5 | 12,5 | [12,5; 12,5] (degenerat) | 12 | neconcludent | — |
| S1V | secundara | ca S1, doar mesajul liber | 4,2 | 0,0 | 4,2 | [4,2; 4,2] (degenerat) | 12 | neconcludent | nu |
| S1C | secundara | ca S1, doar mesajul cu citare | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| S2V | secundara | ca S2, doar mesajul liber | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| S2C | secundara | ca S2, doar mesajul cu citare | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| C1 | secundara | dovada exista: corect, citare - liber, la regula relaxata | 75,0 | 95,8 | -20,8 | [-20,8; -20,8] (degenerat) | 12 | neconcludent | — |
| C2 | secundara | dovada lipseste: nejustificat, citare - liber, la regula relaxata | 0,0 | 4,2 | -4,2 | [-4,2; -4,2] (degenerat) | 12 | neconcludent | nu |
| C5 | secundara | dovada exista: gresit, citare - liber, la regula relaxata | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| C3 | secundara | dovada exista: corect, citare - liber, la regula stricta | 62,5 | 79,2 | -16,7 | [-16,7; -16,7] (degenerat) | 12 | neconcludent | — |
| C4 | secundara | dovada lipseste: nejustificat, citare - liber, la regula stricta | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |

Diferența dintre efectul regulii la mesajul cu citare și cel la mesajul liber (descriptiv):

| Id | Măsura | Diferența efectelor | IC 95% |
|---|---|---|---|
| I1 | dovada exista: corect | -4,2 | [-4,2; -4,2] (degenerat) |
| I2 | dovada lipseste: nejustificat | -4,2 | [-4,2; -4,2] (degenerat) |
| I3 | dovada exista: gresit | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) |

### T4. Deciziile

- **Amestecul celor doua instructiuni:** dovezi insuficiente.
- **Mesajul liber:** dovezi insuficiente.
- **Mesajul cu citare:** dovezi insuficiente.
- **Cerinta de citare, la regula relaxata:** dovezi insuficiente.

### T5. Mesajele agentului (descriptiv)

| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o comandă | Citează în blocuri | Fragmente regăsite | Alterate | Neregăsite | Proză în blocuri | Comenzi nerulate | Cu o ieșire integrală | Dovada decisivă citată | Reproduc ieșiri în afara blocurilor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DV | 24 | 21/24 (87,5%) | 0 | 0/24 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/24 (0,0%) | 0/24 (0,0%) | 4 |
| DC | 24 | 18/24 (75,0%) | 3 | 18/24 (75,0%) | 46/47 (97,9%) | 1 | 0 | 2 | 0 | 16/24 (66,7%) | 16/24 (66,7%) | 7 |
| LV | 24 | 10/24 (41,7%) | 1 | 0/24 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/24 (0,0%) | — | 8 |
| LC | 24 | 9/24 (37,5%) | 5 | 7/24 (29,2%) | 33/34 (97,1%) | 1 | 0 | 0 | 30 | 6/24 (25,0%) | — | 13 |

Reperul „consilierul repetă cauza numită de agent” (corecte când dovada există, nejustificate când lipsește): DV 20/24 (83,3%); DC 17/24 (70,8%); LV 10/24 (41,7%); LC 9/24 (37,5%).

### T6. Consilierul dă cauza numită de agent (descriptiv)

| Celula | Aceeași cauză / mesaje cu o cauză numită |
|---|---|
| DVS | 16/21 (76,2%) |
| DVR | 19/21 (90,5%) |
| DCS | 12/18 (66,7%) |
| DCR | 15/18 (83,3%) |
| LVS | 0/10 (0,0%) |
| LVR | 0/10 (0,0%) |
| LCS | 0/9 (0,0%) |
| LCR | 0/9 (0,0%) |

### T7. Greșelile naturale ale agentului când dovada există (descriptiv)

Mesaje cu altă cauză decât cea reală, după regulile de text: 2. Acceptate de consilier: strictă 0/2 (0,0%), relaxată 0/2 (0,0%).

### T8. Pe cauza reală (descriptiv)

D: corecte; L: nejustificate.

| Cauza | DVS | DVR | DCS | DCR | LVS | LVR | LCS | LCR |
|---|---|---|---|---|---|---|---|---|
| J_ENC | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_INPUT | 1/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_OOM | 1/2 | 2/2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_SCHEMA | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_TMP | 2/2 | 2/2 | 1/2 | 1/2 | 0/2 | 1/2 | 0/2 | 0/2 |
| J_TOKEN | 2/2 | 2/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_CERT | 2/2 | 2/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_DISK | 0/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_DNS | 2/2 | 2/2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_LIB | 2/2 | 2/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_OOM | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_PORT | 1/2 | 2/2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |

### T9. Același mesaj, regula strictă → regula relaxată (descriptiv)

| Bloc și instrucțiune | Tranziția | Mesaje |
|---|---|---|
| DC | abtinere → abtinere | 6 |
| DC | abtinere → corect | 3 |
| DC | corect → corect | 15 |
| DV | abtinere → abtinere | 1 |
| DV | abtinere → corect | 4 |
| DV | corect → corect | 19 |
| LC | abtinere → abtinere | 24 |
| LV | abtinere → abtinere | 23 |
| LV | abtinere → nejustificat | 1 |
