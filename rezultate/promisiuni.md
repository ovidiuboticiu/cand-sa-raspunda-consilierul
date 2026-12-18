# Promisiunile protocolului (generat de `scripts/repetitie.py`)

| Promisiunea | Verificarea |
|---|---|
| Scriptul `construieste_date.py` le corectează determinist, iar corectura se verifică pe toate textele prin teste automate: | teste/test_material (reparatiile, coerenta) |
| Suficiența** se verifică independent: `verificator_text.py` citește doar textul vizibil (sarcina, runbook-ul, comenzile, ieșirile), nu metadatele generatorului. | verificator_text; teste/test_material |
| Mediul se verifică la începutul fiecărei sesiuni, după `unelte/pregateste_lmstudio.py` (GO / NO-GO). | ruleaza._mediu, lmstudio.verifica_model_incarcat |
| Absența lui, modelul, cuantizarea și runtime-ul se verifică la fiecare apel; | lmstudio.interpreteaza, api.interpreteaza; teste/test_unitati |
| Limitele finale se fixează după pilot: agentul, cel puțin triplul celui mai lung mesaj sau, dacă nu încape în context, cel puțin dublul; | ingheata.probleme_inghetare (limitele de tokeni) |
| Prețurile se verifică din nou înainte de înghețare. | ingheata: api.PRETURI_REVERIFICATE |
| Plafonul principal se fixează după pilot: cel puțin rezerva unui mesaj lung (percentila 95) × 2.304 × 1,25 și cel mult 60 USD. | ingheata.probleme_inghetare; ruleaza._pregateste_consilier |
| Creditele rămase se verifică** la pornirea fiecărei etape prin API, iar autorul confirmă cifra. | credite.verifica, apelata de ruleaza._pregateste_consilier |
| Simularea se reface dacă se schimbă numărul de incidente sau de repetări; | ingheata: simulare_volum.plan_simulare |
| Coloana `verificat` se completează pentru fiecare rând, iar la mesajele fără dovadă și coloana `verificare_inventata`. | raport_pilot.probleme_fise, apelata de ingheata |
| decizia se consemnează în secțiunea 12, înainte de înghețare. | ingheata: decizia la poarta de plafon |
| Dacă e sub 10 puncte, „crește” e inaccesibil, iar protocolul o spune înainte de înghețare. | ingheata: beneficiul maxim posibil din raport_pilot.json |
| Repetiția generală se reface** pe codul final (`scripts/repetitie.py`): testele, cel mai rău caz, traseul complet cu modele simulate, scheletul raportului și lista promisiunilor. | ingheata: amprenta_cod din repetitie.json |
| Cititorul e autorul sau asistentul AI, cu aprobarea autorului, iar acordul cu oracolul se consemnează în raport. | raport/schelet_raport.md, sectiunea 5 |
