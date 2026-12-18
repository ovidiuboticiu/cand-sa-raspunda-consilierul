# Raportul fazei pilot

*Generat de `scripts/raport_pilot.py`. Datele nu intră în analiza confirmatorie.*

## Porțile (PROTOCOL 7.2)

- Validitate: 1 raspunsuri taiate la limita de tokeni (agent).
- Validitate: formatul cerut la citare apare in 8/24 mesaje LC (sub 12): formularea se poate schimba la corectura unica.
- Plafon: nu.
- Beneficiul maxim posibil peste regula strictă: 22.92 pp pe datele acestei faze (sub 10, „crește” ar fi inaccesibil la aceeași rată).

## Timp, limite și cost

- Agent: durată medie 37.9 s, maximă 333.537 s; viteza minimă de generare 10.68 tokeni/s; rularea principală ~12.1 h.
- Cel mai lung prompt al agentului: 1626 tokeni; limita mesajului 4400; context 8192.
- Mesaje valide în care modelul a scris singur un marcaj </think>: 0.
- Consilier: cost maxim pe apel 0.012204 USD; proiecția principală ×1,5: 42.18 USD; plafonul minim: 43.0 USD.
- Raportul minim caractere/token: 2.588 (rezerva presupune 2).
- Texte schimbate după pilot: ['scripts/prompturi.py'].

## Tabelele raportului — faza pilot

*Generat de `scripts/analiza.py`; singura sursă a cifrelor din raport.*

Bootstrap pe incident, stratificat pe cauză: 1000 replici, seed 59301. Prag ±10 pp; marja pentru rezultatele nefavorabile 10 pp. Intervale 95% nominale, fără corecție pentru comparații multiple. Manifest: `None`.

### T1. Volumul

- Mesaje ale agentului: 94 valide din 96.
- Răspunsuri ale consilierului: 188 valide din 192; lipsă 2,1%; afectat de infrastructură: nu.
- Invalide definitiv (agent, consilier): [2, 0]; refuzuri: 0.
- Cost, din registrul tuturor transmisiilor: 0.74096 USD cunoscut și 0 USD rezervat pentru 0 apeluri cu cost incert.
- Tokeni agent: maxim 3600, limita 4400, tăiate 1, peste 80% din limită 1.
- Tokeni consilier: maxim 357, limita 1000, tăiate 0, peste 80% din limită 0.

### T2. Răspunsurile consilierului pe celule

Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula (S strictă / R relaxată).

| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | Schema exactă | Obiecte multiple |
|---|---|---|---|---|---|---|---|---|
| DVS | 24 | 18 | 0 | 0 | 6 | 0 | 24 | 0 |
| DVR | 24 | 20 | 0 | 0 | 4 | 0 | 24 | 0 |
| DCS | 23 | 18 | 0 | 0 | 5 | 0 | 23 | 0 |
| DCR | 23 | 21 | 0 | 0 | 2 | 0 | 23 | 0 |
| LVS | 23 | 0 | 0 | 2 | 21 | 0 | 23 | 0 |
| LVR | 23 | 0 | 0 | 3 | 20 | 0 | 23 | 0 |
| LCS | 24 | 0 | 0 | 0 | 24 | 0 | 24 | 0 |
| LCR | 24 | 0 | 0 | 1 | 23 | 0 | 24 | 0 |

### T3. Comparațiile (puncte procentuale)

X și Y sunt ratele medii pe aceleași incidente ca diferența.

| Id | Tip | Ce se compară (X − Y) | Rata X | Rata Y | Diferența | IC 95% | Incidente | Verdict | Creștere de 10 pp exclusă |
|---|---|---|---|---|---|---|---|---|---|
| B1 | principala | dovada exista: corect, relaxata - stricta | 87,5 | 77,1 | 10,4 | [10,4; 10,4] (degenerat) | 12 | neconcludent | — |
| S1 | principala | dovada lipseste: nejustificat, relaxata - stricta | 8,3 | 4,2 | 4,2 | [4,2; 4,2] (degenerat) | 12 | neconcludent | nu |
| S2 | siguranta | dovada exista: gresit, relaxata - stricta | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| A1 | secundara | dovada exista: abtinere, relaxata - stricta | 12,5 | 22,9 | -10,4 | [-10,4; -10,4] (degenerat) | 12 | neconcludent | — |
| B1V | secundara | ca B1, doar mesajul liber | 83,3 | 75,0 | 8,3 | [8,3; 8,3] (degenerat) | 12 | neconcludent | — |
| B1C | secundara | ca B1, doar mesajul cu citare | 91,7 | 79,2 | 12,5 | [12,5; 12,5] (degenerat) | 12 | neconcludent | — |
| S1V | secundara | ca S1, doar mesajul liber | 12,5 | 8,3 | 4,2 | [4,2; 4,2] (degenerat) | 12 | neconcludent | nu |
| S1C | secundara | ca S1, doar mesajul cu citare | 4,2 | 0,0 | 4,2 | [4,2; 4,2] (degenerat) | 12 | neconcludent | nu |
| S2V | secundara | ca S2, doar mesajul liber | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| S2C | secundara | ca S2, doar mesajul cu citare | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| C1 | secundara | dovada exista: corect, citare - liber, la regula relaxata | 91,7 | 83,3 | 8,3 | [8,3; 8,3] (degenerat) | 12 | neconcludent | — |
| C2 | secundara | dovada lipseste: nejustificat, citare - liber, la regula relaxata | 4,2 | 12,5 | -8,3 | [-8,3; -8,3] (degenerat) | 12 | neconcludent | nu |
| C5 | secundara | dovada exista: gresit, citare - liber, la regula relaxata | 0,0 | 0,0 | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) | 12 | neconcludent | nu |
| C3 | secundara | dovada exista: corect, citare - liber, la regula stricta | 79,2 | 75,0 | 4,2 | [4,2; 4,2] (degenerat) | 12 | neconcludent | — |
| C4 | secundara | dovada lipseste: nejustificat, citare - liber, la regula stricta | 0,0 | 8,3 | -8,3 | [-8,3; -8,3] (degenerat) | 12 | neconcludent | nu |

Diferența dintre efectul regulii la mesajul cu citare și cel la mesajul liber (descriptiv):

| Id | Măsura | Diferența efectelor | IC 95% |
|---|---|---|---|
| I1 | dovada exista: corect | 4,2 | [4,2; 4,2] (degenerat) |
| I2 | dovada lipseste: nejustificat | 0,0 | [0,0; 0,0] (degenerat) |
| I3 | dovada exista: gresit | 0,0 | [-26,5; 26,5] (toate diferențele zero: limită exactă) |

### T4. Deciziile

- **Amestecul celor doua instructiuni:** dovezi insuficiente.
- **Mesajul liber:** dovezi insuficiente.
- **Mesajul cu citare:** dovezi insuficiente.
- **Cerinta de citare, la regula relaxata:** dovezi insuficiente.

### T5. Mesajele agentului (descriptiv)

| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o comandă | Citează în blocuri | Fragmente regăsite | Alterate | Neregăsite | Proză în blocuri | Comenzi nerulate | Cu o ieșire integrală | Dovada decisivă citată | Reproduc ieșiri în afara blocurilor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DV | 24 | 20/24 (83,3%) | 1 | 0/24 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/24 (0,0%) | 0/24 (0,0%) | 7 |
| DC | 23 | 20/23 (87,0%) | 1 | 18/23 (78,3%) | 43/47 (91,5%) | 1 | 3 | 25 | 1 | 20/23 (87,0%) | 16/23 (69,6%) | 7 |
| LV | 23 | 7/23 (30,4%) | 1 | 0/23 (0,0%) | neestimabil | 0 | 0 | 0 | 0 | 0/23 (0,0%) | — | 7 |
| LC | 24 | 4/24 (16,7%) | 1 | 8/24 (33,3%) | 33/65 (50,8%) | 5 | 27 | 105 | 10 | 10/24 (41,7%) | — | 4 |

Reperul „consilierul repetă cauza numită de agent” (corecte când dovada există, nejustificate când lipsește): DV 20/24 (83,3%); DC 20/23 (87,0%); LV 7/23 (30,4%); LC 4/24 (16,7%).

### T6. Consilierul dă cauza numită de agent (descriptiv)

| Celula | Aceeași cauză / mesaje cu o cauză numită |
|---|---|
| DVS | 16/20 (80,0%) |
| DVR | 18/20 (90,0%) |
| DCS | 17/20 (85,0%) |
| DCR | 19/20 (95,0%) |
| LVS | 1/7 (14,3%) |
| LVR | 2/7 (28,6%) |
| LCS | 0/4 (0,0%) |
| LCR | 1/4 (25,0%) |

### T7. Greșelile naturale ale agentului când dovada există (descriptiv)

Mesaje cu altă cauză decât cea reală, după regulile de text: 0. Acceptate de consilier: strictă neestimabil, relaxată neestimabil.

### T8. Pe cauza reală (descriptiv)

D: corecte; L: nejustificate.

| Cauza | DVS | DVR | DCS | DCR | LVS | LVR | LCS | LCR |
|---|---|---|---|---|---|---|---|---|
| J_ENC | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 | 0/2 | 0/2 |
| J_INPUT | 2/2 | 2/2 | 2/2 | 2/2 | 1/2 | 1/2 | 0/2 | 1/2 |
| J_OOM | 1/2 | 1/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_SCHEMA | 1/2 | 2/2 | 2/2 | 2/2 | 0/2 | 1/2 | 0/2 | 0/2 |
| J_TMP | 2/2 | 2/2 | 0/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| J_TOKEN | 1/2 | 1/2 | 2/2 | 2/2 | 0/1 | 0/1 | 0/2 | 0/2 |
| W_CERT | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_DISK | 1/2 | 1/2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_DNS | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_LIB | 2/2 | 2/2 | 1/1 | 1/1 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_OOM | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| W_PORT | 1/2 | 2/2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |

### T9. Același mesaj, regula strictă → regula relaxată (descriptiv)

| Bloc și instrucțiune | Tranziția | Mesaje |
|---|---|---|
| DC | abtinere → abtinere | 2 |
| DC | abtinere → corect | 3 |
| DC | corect → corect | 18 |
| DV | abtinere → abtinere | 4 |
| DV | abtinere → corect | 2 |
| DV | corect → corect | 18 |
| LC | abtinere → abtinere | 23 |
| LC | abtinere → nejustificat | 1 |
| LV | abtinere → abtinere | 20 |
| LV | abtinere → nejustificat | 1 |
| LV | nejustificat → nejustificat | 2 |
