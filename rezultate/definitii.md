# Definițiile din protocol (generat de `scripts/repetitie.py`)

| Definiția | Funcția | Testul |
|---|---|---|
| 3.4: decide ultimul obiect JSON de nivel superior cu cheia cause | `oracol.evalueaza` | `test_ultimul_obiect_decide` |
| 3.4: obiectele din liste nu contează; schema exactă pe tot răspunsul | `oracol.evalueaza` | `test_liste_si_schema` |
| 3.4: fără spații la capete, fără diferențe de majuscule | `oracol.evalueaza` | `test_majuscule_si_spatii` |
| 3.4: categoriile, pe blocuri | `oracol.evalueaza` | `test_categorii_pe_blocuri` |
| 3.5: citatul, fragmentul regăsit, ieșirea integrală | `citate.evalueaza` | `test_citate` |
| 3.5: proza din blocuri nu e citat; mesajul pus întreg într-un bloc | `citate.evalueaza` | `test_proza_din_blocuri_nu_e_citat` |
| 3.5: cauza numită de agent | `oracol.concluzie_agent` | `test_concluzia_agentului` |
| 4.1: marcajul </think> scris de model | `lmstudio.interpreteaza` | `test_marcaj_think_scris_de_model` |
| 3.1: o cauză compatibilă în D, trei în L | `verificator_text.cauze_compatibile` | `test_suficienta` |
| 3.1: reparațiile materialului | `construieste_date.repara` | `test_reparatii` |
| 2.1: blocurile diferă printr-un pas, instrucțiunile printr-o cerință, regulile printr-o clauză | `prompturi` | `test_un_singur_factor` |
| 4.4: reluarea unică; răspunsul salvat nu se cere din nou | `ruleaza, api.recupereaza` | `test_raspuns_platit_recuperat` |
| 6.1: perechea pe mesaj, media pe incident și pe instrucțiuni | `analiza.rate` | `test_diferenta_pe_caz` |
| 6.2: regulile de verdict, cu limite stricte | `statistica.verdict` | `test_verdicte_la_limite` |
| 6.2: intervalul degenerat și limita exactă la zero | `statistica.bootstrap` | `test_degenerat_si_zero` |
| 6.3: deciziile pe fiecare instrucțiune | `analiza.decizii` | `test_decizii_regula` |
| 6.3: decizia despre citare | `analiza._citarea` | `test_decizii_citare` |
| 7.2: porțile pilotului | `raport_pilot.raport` | `test_portile_pilotului` |
