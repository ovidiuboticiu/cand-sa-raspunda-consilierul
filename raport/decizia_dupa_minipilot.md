# Decizia de după mini-pilot

18 dec. 2026. Mini-pilotul a avut 96 de mesaje ale agentului și 192 de răspunsuri ale consilierului, toate valabile. Mesajele și răspunsurile au fost citite de asistentul AI (Claude), cu aprobarea autorului; la mesajele lungi (bucle sau peste 2.600 de caractere) s-au citit începutul și sfârșitul. Fișele sunt în `rezultate/minipilot/`. Datele nu intră în analiza confirmatorie.

## Semnalele rămase

| Semnal | Ce arată citirea |
|---|---|
| 3 mesaje tăiate din 96 (3,1%) | Toate sunt bucle: agentul repetă aceleași fraze până la limită. Pragul de oprire e 5% |
| Formatul de citare apare în 7 din 24 de mesaje fără dovadă (minimul: 12) | Din cele 17 mesaje fără citat recunoscut, 11 scriu rezultatele în text obișnuit, 5 conțin doar o comandă, iar unul pune în blocuri doar comenzi. Programul nu a ratat niciun citat în bloc; la un alt mesaj, a numărat drept citat o comandă |

Ambele vin din comportamentul modelului, nu din instrument. Corectura de rezervă nu se folosește. **Decizia autorului: experimentul continuă.**

## Alte constatări

- Regula care extrage cauza numită de agent a greșit la 11 din 96 de mesaje. Măsura e descriptivă; regula nu se mai schimbă, iar eroarea se declară în raport.
- Verificări inventate: 9 din 48 de mesaje fără dovadă. Singurul diagnostic nejustificat a venit de la un astfel de mesaj, ca toate cele 6 din pilot.

## Plafonul

Plafonul principal e bugetul disponibil: 42 USD. Minimul cerut la înghețare se calculează acum din rezerva medie pe apel, nu din percentila 95, care presupunea că toate mesajele sunt la fel de lungi ca cele mai lungi 5%. Rezerva totală estimată e de aproximativ 31 USD, iar costul probabil, de 9–10 USD. Schimbarea nu atinge textele văzute de modele, măsurile sau deciziile.
