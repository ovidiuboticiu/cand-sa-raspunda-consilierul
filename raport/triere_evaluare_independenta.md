# Trierea evaluării independente

Evaluarea: `raport/evaluare_independenta_chatgpt.md` (ChatGPT, pe commitul `432ff56`, 20 decembrie 2026). Verdictul ei: rezultatele și cele patru decizii preînregistrate se păstrează; raportul cere o revizie înainte de publicare. Nicio constatare blocantă.

Fiecare constatare a fost verificată pe date înainte de corectură. S-a făcut o singură revizie a raportului. Versiunea anterioară e păstrată în `raport/versiuni/raport_v1_2026-12-20.md` și `.pdf`. Protocolul, codul înghețat, datele și analiza oficială nu s-au schimbat.

| Nr. | Constatarea | Gravitatea | Verificarea pe date | Decizia |
|---|---|---|---|---|
| 1 | Două răspunsuri contrazic explicația prin eliminarea făcută doar de agent | importantă | Confirmat: la `J28-LV-r2-R` și `J29-LV-r2-R` consilierul scrie că rămân două cauze și alege una; cu regula strictă, ambele `UNKNOWN`. 8/25 vine din 17 mesaje, 8 de două ori | Acceptată. 6.6 și 8.1 spun că riscul vine și din alegerea consilierului; gruparea 7/10 e marcată exploratorie, cu identificatori; la 8/25 se spune că nu demonstrează ghicitul |
| 2 | „17 din 17” e numărul etichetelor, cu cazuri discutabile | importantă | Confirmat la recitire: J13-LC-r1 (excludere fără rezultat), W08-LV-r1, J40-LC-r1 sunt la limită | Acceptată. Etichetele originale rămân; raportul spune că citirea a fost deschisă și dă sensibilitatea (16/17; 6/40) și limita de selecție a controalelor |
| 3 | Indicatorul „doar o comandă” e aproximativ | importantă | Confirmat: 162 din 167 sunt `Action: shell(...)`, 5 cereri de consultare; J03-DC-r1 și J70-DC-r1 nemarcate; toate 167 terminate cu `stop`, toate abțineri | Acceptată. Termenul devine „un singur rând `Action:`”; „neterminate” și „cel mai probabil” scoase; cauza scăderii declarată neizolată |
| 4 | Text regăsit nu înseamnă citare exactă și atribuire corectă | importantă | Confirmat: 84 din 110 fragmente greșite în LC vin din 4 mesaje tăiate; J69-LC-r1 atribuie greșit o ieșire goală | Acceptată. „A citat aproape perfect” înlocuit cu descrierea măsurii, a limitelor ei și a concentrării erorilor |
| 5 | Abatere de raportare: cifre din afara tabelelor oficiale | importantă | Confirmat: protocolul cere tabelele oficiale ca sursă; raportul folosește `calcule_raport.py` | Acceptată. 5.7 are acum un tabel cu abaterea și efectul ei (niciun verdict schimbat) |
| 6 | Recomandarea practică folosește riscul altei configurații | importantă | Confirmat: configurația recomandată (mesaj liber, regula relaxată) are 84,4% și 4,9%, față de 67,4% și 2,4% | Acceptată. Rezumatul, Abstractul și 8.4 dau ratele mesajului liber și ambele efecte ale citării |
| 7 | Datele nu separă înțelegerea de disponibilitatea de a răspunde | importantă | Confirmat ca limită de design | Acceptată. 8.3 rescris; „nu poate vedea că e inventată” înlocuit cu „nu are acces la jurnal” |
| 8 | Nouă semnalări automate nu sunt nouă greșeli naturale confirmate | importantă | Confirmat: W66-DC-r1 și r2 sunt autocorectări; la J35-DC-r1 regula extrage altă cauză decât concluzia | Acceptată. 6.7, 8.3 și 8.6 vorbesc de semnalări ale regulii automate |
| 9 | Pragurile și scenariile opuse, formulate inexact | minoră | Confirmat | Acceptată. Tabelul deciziilor și 8.5 corectate |
| 10 | În mini-pilot, o comandă a fost numărată drept citat (7/24 → 6/24); 20/47 vine din citirea pilotului | minoră | Confirmat: `PW1-LC-r2` conține doar o comandă într-un bloc | Acceptată. 5.2 corectat; decizia de continuare nu se schimbă |
| 11 | O ramură din cod poate rata interdicția privind amestecul | minoră | Confirmat în `scripts/analiza.py` (funcția `_regula`); nu s-a declanșat pe aceste date (niciun risc „crește”) | Acceptată. Declarată la 8.6; codul înghețat rămâne neschimbat |

Rezumatul a fost rescris după varianta propusă de evaluator, păstrând lungimea de o pagină.
