# Promisiunile protocolului (generat de `scripts/repetitie.py`)

| Promisiunea | Verificarea |
|---|---|
| Scriptul `construieste_date.py` le corectează determinist, iar corectura se verifică pe toate textele prin teste automate: | teste/test_material (reparatiile, coerenta) |
| Suficiența** se verifică independent: `verificator_text.py` citește doar textul vizibil (sarcina, runbook-ul, comenzile, ieșirile), nu metadatele generatorului. | verificator_text; teste/test_material |
| Mediul se verifică la începutul fiecărei sesiuni, care cere o dovadă GO de cel mult 12 ore de la `unelte/pregateste_lmstudio.py`. | ruleaza._mediu, lmstudio.verifica_model_incarcat |
| Absența lui, modelul, cuantizarea și runtime-ul se verifică la fiecare apel; | lmstudio.interpreteaza, api.interpreteaza; teste/test_unitati |
| dacă programul cade între timp, rezultatul se reface din el, fără un apel nou. | api.recupereaza; test_raspuns_platit_recuperat |
| Limitele finale se fixează după pilot: agentul, cel puțin triplul celui mai lung mesaj sau, dacă nu încape în context, cel puțin dublul; | ingheata.probleme_inghetare (limitele de tokeni) |
| Prețurile se verifică din nou înainte de înghețare. | ingheata: api.PRETURI_REVERIFICATE |
| Plafonul principal se fixează după pilot: cel puțin rezerva unui mesaj lung (percentila 95) × 2.304 × 1,25 și cel mult 60 USD. | ingheata.probleme_inghetare; ruleaza._pregateste_consilier |
| Creditele rămase se verifică** la pornirea fiecărei etape prin API, iar autorul confirmă cifra. | credite.verifica, apelata de ruleaza._pregateste_consilier |
| Simularea se reface dacă se schimbă numărul de incidente sau de repetări; | ingheata: simulare_volum.plan_simulare |
| Dacă oracolul se corectează, fișa veche se arhivează, iar rândurile schimbate se verifică din nou. | raport_pilot.reverifica; test_reverificarea_fiselor |
| Coloana `verificat` se completează pentru fiecare rând, iar la mesajele fără dovadă și coloana `verificare_inventata`. | raport_pilot.probleme_fise, apelata de ingheata |
| Decizia se consemnează în secțiunea 12, pe un rând de forma „- Decizia la poarta de plafon: …”; | ingheata: verifica.decizie, randurile structurate |
| Repetiția generală se reface** pe codul final (`scripts/repetitie.py`): testele, cel mai rău caz, traseul complet cu modele simulate, scheletul raportului și lista promisiunilor. | ingheata: amprenta_cod din repetitie.json |
| Cititorul e autorul sau asistentul AI, cu aprobarea autorului, iar acordul cu oracolul se consemnează în raport. | raport/schelet_raport.md, sectiunea 5 |
