# Audit înainte de pilot · 408c69d

**Verdict — amânați pilotul.** Cele 34 de teste și repetiția trec, dar am reprodus pierderea unui răspuns urmată de retrimitere, acceptarea unui mini-pilot fără propriul registru de costuri și schimbarea scorului printr-un obiect JSON imbricat. Plafonul financiar nu este garantat. Aceste probleme afectează chiar datele pe care se vor baza porțile pilotului.

Am auditat [commitul 408c69d7b5798af3d5424277b6da6290fa9b8207](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/tree/408c69d7b5798af3d5424277b6da6290fa9b8207). Am citit protocolul, README, toate scripturile, testele, unealta, cazurile, planurile și rezultatele, inclusiv sursele locale ale materialului și scheletul raportului. Am lucrat în copii, fără modificări în repo-ul sursă, fără apeluri reale la modele și fără registrul privat de credite. Probele de avarie au folosit exclusiv date simulate. Nu am verificat un server LM Studio activ, autentificarea, tarifele furnizorului sau soldul real.

## Execuție pe Windows, Python 3.12.14

- `python -m unittest discover -s teste` — **34/34**, 14,524 s.
- `python scripts/repetitie.py` — **TRECUTĂ**, cod 0. Traseul principal simulat a produs 1.152 de mesaje și 2.304 răspunsuri, 288 în fiecare celulă. A doua analiză oficială a fost refuzată, iar reproducerea în alt dosar a fost identică. În scenariul advers, codurile au fost 4 și 0, cu 96 de răspunsuri fără format din 192 finale valide.
- Față de commit s-au schimbat în copie doar ora repetiției și hashul manifestului simulat. Am izolat cauza la finalurile de linie, mai jos. Cifrele coincid. Acestea sunt rezultate ale simulării.
- În continuare, fișierele Python fără director sunt în `scripts/`. Liniile sunt cele ale commitului. Exemplele cu intrări sintetice descriu ce acceptă implementarea, fără a estima cât de des se va întâmpla la modele.

## Constatări blocante

### B1 · Oracolul poate înlocui răspunsul final cu un obiect dintr-o listă

**Dovadă.** `PROTOCOL.md:133–143`, `oracol.py:24–49`. Pentru W01, `{"cause":"UNKNOWN"} [{"cause":"C1"}]` produce „corect” în D și două obiecte cu cauză. În L ar deveni „nejustificat”. Singurul obiect de nivel superior cere abținere. Scanarea caută direct acolada. În plus, decodorul implicit acceptă `NaN` în JSON, iar textul suplimentar nu împiedică marcarea schemei obiectului drept exactă.

**Corectură.** Consumați integral valorile JSON valide din text, inclusiv listele, și rețineți numai obiectele de la rădăcină cu `cause`. Respingeți constantele nepermise în JSON. Separați conformitatea obiectului de cerința de a răspunde exclusiv cu acel obiect. Testați lista singură, lista după răspuns, obiectul în obiect și două corecturi succesive.

### B2 · Întreruperea poate pierde răspunsul și dubla apelul

**Dovadă.** `api.py:180–206,229–250`, `ruleaza.py:190–196,254–270,307–328`, `comun.py:160–178`. Am injectat `KeyboardInterrupt` la prima scriere în jurnalul consilierului, după înregistrarea costului. La reluare am obținut două trimiteri `PW4-DC-r1-S#i1`, un singur rezultat, integritate OK. Corpul HTTP 200 nu fusese păstrat. Și agentul poate pierde rezultatul între generare și scriere. Separat, o ultimă linie JSON completă `{"id":1}` fără LF a fost mutată în `.fragment` și jurnalul a rămas gol.

**Corectură.** Înregistrați durabil intenția și apoi răspunsul brut cu identificatorul transmisiei, înainte de evaluare. Reconstruiți din el rândul lipsă. La stare incertă opriți pentru reconciliere înaintea retrimiterii. Amânați Ctrl+C până la salvarea apelului curent. Validați ultima linie și adăugați LF dacă JSON-ul este complet. Izolați numai fragmentele realmente incomplete.

### B3 · Registrul pilotului poate valida mini-pilotul și poate ascunde cheltuieli

**Dovadă.** `plan.py:32–35,63–66`, `verifica.py:103–108,144–145,158–166`, `api.py:130–139`. Pilotul și mini-pilotul refolosesc ID-urile. După două faze simulate complete am păstrat doar primele 576 de evenimente API, cele ale pilotului. Mini-pilotul a rămas „OK”, 192 valide, iar soldul lui a coborât de la 0,438878 USD la zero. Chiar și un singur `trimis` fără `primit` a validat un răspuns reușit în proba B2. Hashurile de închidere protejează doar cele două jurnale de rezultate.

**Corectură.** Legați fiecare încercare de fază, etapă, sesiune, ID, număr și UUID-ul transmisiei. Verificați ordinea, unicitatea, corespondența inversă, costul și existența unui `primit` pentru fiecare succes. Protejați și prefixul registrului API la închidere. Refuzați reluarea cu sold nereconciliat.

### B4 · Plafonul este bazat pe o estimare, iar reluările HTTP ies din regula unică

**Dovadă.** `PROTOCOL.md:194–209`, `api.py:42–45,81–85,175–200`, `ruleaza.py:278–296`. Pentru sistem `s` și 2.000 de caractere `a` am obținut o rezervă de 0,012062 USD. Cu contoare sintetice de 1.500 la intrare și 1.000 la ieșire costul acceptat este 0,013 USD. Aceasta testează garda, nu tokenizarea reală a șirului. Raportul istoric caractere/token nu impune o limită. Un transport care întoarce mereu 500 a fost chemat de patru ori imediat pentru aceeași rezervă, deci până la opt transmisii cu reluarea finală. Ultimul HTTP nereușit decontează zero. La pornire se compară suma rotunjită la cenți, iar la reluare nu se adună soldul deja consumat cu maximul apelurilor rămase.

**Corectură.** Folosiți o limită superioară demonstrabilă pentru intrarea completă, cu marja de formatare, sau refuzați transmiterea dacă nu poate fi garantată. Calculați în unități monetare întregi, rotunjind rezerva în sus. Comparați soldul plus restul planului înainte de pornire. Tratați erorile HTTP conform secțiunea 4.4, cu o singură reluare la final și rezervă proprie. Păstrați costul incert până la reconciliere. Separați explicit erorile de configurare care opresc sesiunea.

### B5 · Se pot combina sesiuni cu cereri și versiuni diferite

**Dovadă.** `ruleaza.py:62–84,137–140,169–175,305–317`, `verifica.py:19–20,78–84,108–152`, `analiza.py:49–59,64–69`. Schimbați limita sau eșantionarea între două sesiuni de pilot. Verificarea urmărește doar trei fișiere pentru schimbări de text. La consilier, hashul acoperă doar mesajul user. Un `integritate_ok=false` anterior nu blochează automat continuarea. Într-o sesiune fără închidere, modificați doar `celula` din DVS în DVR. Verificatorul reconstruiește cererea și evaluarea după plan, dar analiza grupează după rândul modificat. Nici etapa sesiunii, faza rândului, cazul, repetarea și legătura `mesaj` nu sunt toate confruntate cu planul.

**Corectură.** Fixați la prima sesiune a fiecărei faze configurația efectivă și amprenta cererii complete, inclusiv sistem, model, limite și parametri. Comparați toate câmpurile de identificare cu planul și derivați grupările din el. Blocați sesiunile nereconciliate și schimbările neautorizate. Pentru majorarea permisă a plafonului acceptați explicit numai acea diferență.

### B6 · Fișele altei faze trec de înghețare, iar corectarea oracolului poate bloca definitiv fluxul normal

**Dovadă.** `raport_pilot.py:146–178,214–224`, `ingheata.py:64–81`. Am înlocuit ambele fișe completate ale mini-pilotului cu cele ale pilotului. `probleme_fise("minipilot")` a întors `[]`. Se verifică ID-urile și câteva coloane editabile, inclusiv blocul citit chiar din CSV. Invers, un verdict marcat `gresit` în fișa consilierului continuă să blocheze înghețarea după repararea parserului, fiindcă fișa veche nu se regenerează. Raportul JSON se poate rescrie, în timp ce poarta inițială rămâne veche.

**Corectură.** Includeți faza și hashul rândului sursă, verificați toate coloanele fixe față de jurnal și determinați blocul din plan. Arhivați împreună raportul, poarta și fișele inițiale. După corectură generați o versiune distinctă, cu reverificarea diferențelor și păstrarea adnotărilor inițiale. Numărați explicit răspunsurile „da” din `verificare_inventata` pentru L.

## Constatări importante

### I1 · Citatele nu urmează exact secțiunea 3.5 și pot modifica poarta pilotului

**Dovadă.** `PROTOCOL.md:149,293`, `citate.py:16–21,28–46,60–71`, `analiza.py:127`, `raport_pilot.py:66–70`. În W01, trei backtick-uri de fiecare parte a lui `502` pe aceeași linie dau un citat exact, deși este cod în linie. Un bloc delimitat cu `~~~` este ignorat. Rândul `502 ...` devine exact prin eliminarea punctelor. Comanda `cat /tmp/x` fără prompt devine citat inventat. În afara blocurilor se omit `502` și toate rândurile sub 12 caractere, precum și mesajele care citează și în bloc. Un singur fals pozitiv poate muta poarta de la 23 la 24.

**Corectură.** Delimitați blocurile pe linii, separați textul exterior, excludeți comenzile și antetele înainte de scorare. Normalizați numai spațiile pentru exactitate și ignorați liniile alcătuite exclusiv din suspensie. Numărați separat reproducerile exterioare inclusiv în mesajele mixte, fără prag nedeclarat. Adăugați exemplele la teste și verificați poarta la 23/24.

### I2 · Bootstrapul nu aplică literal filtrul de completitudine și definiția degenerării

**Dovadă.** `PROTOCOL.md:240–251`, `statistica.py:47–67,93–108`. Un strat cu un caz complet și 11 incomplete este eșantionat de 12 ori, apoi se elimină valorile lipsă. Numărul de observații valide variază între replici. Două straturi cu câte un caz și diferențe 0 și 1 au produs IC [50, 50] și `ic_degenerat=True`, deși diferențele nu sunt egale. În pilot există exact un incident pe cauză. Separat, `sigur` adaugă excepția sub 30 și pentru siguranță, deși definiția textuală a siguranței menționează numai limita superioară.

**Corectură.** Pentru fiecare comparație filtrați cazurile complete înainte de extragere și păstrați efectivul eligibil al fiecărui strat. Distingeți „toate diferențele egale” de „IC de lățime zero”. Precizați explicit aplicarea excepției la siguranță înainte de înghețare. În pilot marcați intervalele fără variație în straturi ca insuficiente pentru interpretare inferențială.

### I3 · Recomandarea rămâne generală când efectul diferă între instrucțiuni

**Dovadă.** `PROTOCOL.md:251–267,275`, `analiza.py:84–111,198–199,216–250`. Cu B1 „crește”, S1 și S2 sigure, B1V „crește” și B1C „neconcludent”, codul emite „recomandată” și separat un indicator de diferență. T3 nu conține ratele absolute comparate. T2 dă numărători brute care pot pondera diferit incidentele cu răspunsuri lipsă. T5 și T7 afișează `0/0` în loc de „neestimabil”. `rezultate/repetitie/tabele_raport_simulat.md:57,59` ilustrează deja cazul T5.

**Corectură.** Restrângeți explicit textul recomandării când indicatorul este adevărat, fără a declara sigură o instrucțiune neverificată. Afișați lângă fiecare verdict cele două rate pe aceleași incidente complete și cu aceleași ponderi. Pentru numitor zero scrieți „neestimabil”.

### I4 · T1 subestimează costul și ascunde cheltuielile apelurilor excluse

**Dovadă.** `analiza.py:152–155,191,211–212`, `api.py:226–241`, `raport_pilot.py:79–89`. În B2, registrul a arătat 0,004556 USD, analiza 0,0023 USD. Un model greșit cu contoare este și el decontat înainte de invalidare, apoi omis din T1.

**Corectură.** Citiți costul cunoscut și rezerva incertă separat din registrul reconciliat al fazei. Dacă se păstrează suma răspunsurilor valide, etichetați-o ca subtotal.

### I5 · Verificarea creditelor depinde de un registru local care poate fi incomplet

**Dovadă.** `PROTOCOL.md:209`, `credite.py:15–49`, `ruleaza.py:141,180–184,285–287`. Se scad din 100 USD costurile lunare locale sau se cere cifra din consolă. Nu există interogare automată a soldului furnizorului. `verifica(5, lambda _: "inf")` a dat GO. O cale configurată, dar inexistentă, poate fi creată la închidere numai cu ultimul cost. Dacă se confirmă manual un sold mai mic, corecția nu persistă. O oprire înainte de închidere pierde debitul privat, iar sesiunea următoare pornește cu el inclus în `cost0`.

**Corectură.** Respingeți valori nefinite și negative. Cereți cifra actuală confirmată din consolă când istoricul e incomplet. Reconciliați privat pe UUID, inclusiv sesiunile întrerupte, și păstrați baza confirmată. Precizați în secțiunea 4.5 dacă „prin API” descrie etapa sau sursa soldului. În primul sens, confirmarea manuală este deja prevăzută de README. Nu publicați soldul.

### I6 · Tagul și manifestul nu autentifică întotdeauna versiunea rulată

**Dovadă.** `PROTOCOL.md:207–208,305–311`, `ruleaza.py:38–41,55–59,74–78`, `verifica.py:24–47,58–66`, `ingheata.py:31–33,119–120`. Fără `.git`, funcția întoarce `None` și controlul tagului este sărit. Chiar așa rulează repetiția. Într-o clonă cu tag, fișierele și manifestul pot fi schimbate împreună în directorul de lucru. Unealta LM Studio lipsește din manifest. `v1.1` este admis fără controlul diferenței sau al unei singure majorări, iar înghețarea refuză manifestul existent.

**Corectură.** Cereți Git și tag valid pentru rularea reală, verificați manifestul față de obiectul Git etichetat și salvați commitul în sesiune. Includeți unealta și amprentele documentelor care justifică porțile. Izolați explicit simularea. Implementați tranziția unică de plafon, verificând vechiul manifest, motivul opririi, diferența permisă și limita de 60 USD.

### I7 · Analiza se poate repeta după pierderea marcajului sau bloca după o pană

**Dovadă.** `analiza.py:267–308`, `README.md:69–72`. Dacă lipsește doar `analiza_incheiata.json`, `executa` poate suprascrie toate cele trei rezultate. Dacă procesul moare după scrierea stării `pornita`, atât execuția, cât și reproducerea refuză. Modificați doar tabelul oficial după finalizare. Reproducerea compară copia nouă numai cu hashul din marcaj și poate afișa „IDENTICA” deși fișierul oficial diferă.

**Corectură.** Refuzați o analiză nouă dacă există oricare dintre rezultate. Rezervați atomic o execuție identificată prin hashurile intrărilor și scrieți într-un dosar intermediar. Recuperați explicit aceeași execuție, cu păstrarea urmelor întreruperii. Verificați atât originalele publicate, cât și reproducerea față de marcaj și manifest.

### I8 · Blocarea nu acoperă rapoartele și pregătirea LM Studio

**Dovadă.** `comun.py:66–88,119–127`, `raport_pilot.py:202–225`, `unelte/pregateste_lmstudio.py:134–145,173–176`. Două rapoarte pot trece simultan de verificarea existenței și scrie același `.tmp`. Unealta de pregătire execută `lms unload --all` chiar dacă o sesiune locală deține rezervarea. Două clone au lockuri distincte. Și generatoarele `plan.py:79–88` și `construieste_date.py:144–152` pot rescrie intrări în timpul rulării.

**Corectură.** Folosiți aceeași rezervare pentru toate comenzile care scriu în experiment, inclusiv validarea și pregătirea. Pentru LM Studio rezervați și instanța locală, indiferent de clonă. Refuzați descărcarea altor modele fără confirmare. Utilizați fișiere temporare unice și creare exclusivă pentru fișe și poarta inițială.

### I9 · Proba LM Studio poate spune GO fără informațiile necesare

**Dovadă.** `unelte/pregateste_lmstudio.py:87–111,143–166`, `lmstudio.py:178–224`, `ruleaza.py:199–221,233–243`. Cu modelul corect și `choices=[{"finish_reason":"stop"}]`, funcția probei a returnat zero probleme, deși lipsesc mesajul, contoarele, runtime-ul și cuantizarea. Codul de ieșire al `runtime ls` este ignorat de unealtă. Invers, numai proba detectează `</think>` izolat. Rularea nu cere dovada GO și tolerează abaterile declarate la pilot. Încălzirea verifică separat mai multe dintre aceste condiții, deci un GO fals nu garantează admiterea rulării.

**Corectură.** Folosiți același validator pentru probă, încălzire și cereri. Cereți cod CLI zero, proveniență completă, probă nevidă și ambele marcaje de raționament detectate. Legați GO de sesiunea și configurația efective. Opriți la abateri până la decizia documentată a autorului. Protejați și citirea corpului erorii HTTP din `lmstudio.py:113–116,141–145` contra unei conexiuni rupte.

### I10 · Condiția de triplare verifică altă mărime decât cea din protocol

**Dovadă.** `PROTOCOL.md:203–204`, `ingheata.py:85–98`, `raport_pilot.py:41–48`. Cu prompt 1.600, maxim observat 2.000 și limită 5.800, suma 7.400 trece de 90% din 8.192. Testul permite 5.800 deși 6.000 plus prompt și marja de 100 încap. Cu prompt 2.000, maxim 2.200 și limită 4.400, triplul nu încape, dar testul respinge dublul. Un răspuns local gol cu zero tokeni și durată pozitivă poate provoca împărțire la zero, la fel și `input_tokens=0` în raport.

**Corectură.** Comparați direct `prompt + 3 × maxim + marjă` cu contextul și aplicați pragul corespunzător. Tratați valorile zero sau listele goale ca estimări indisponibile, fără a exclude răspunsuri valide pentru conținut. Afișați motivul explicit când timpul nu poate fi verificat.

### I11 · Poarta de plafon verifică o formulare, fără a aplica decizia

**Dovadă.** `PROTOCOL.md:295–301`, `ingheata.py:65–81`, `raport_pilot.py:71–81,91–94`. Textul „Decizia la poarta de plafon — oprim” satisface căutarea de cuvinte. Nu se impune oprirea sau limitarea la siguranță. Beneficiul maxim folosește totalurile valide brute. Cu lipsuri acestea pot diferi de ponderile B1. Un pilot cu 46/48 corecte limitează câștigul pe acele observații, fără a impune prin el însuși aceeași limită celor 144 de incidente principale. Schimbările mari urmăresc doar trei categorii.

**Corectură.** Validați o decizie structurată strict în secțiunea 12 și aplicați-o la înghețare și raportare. Calculați maximul pilotului pe aceleași ponderi ca B1, delimitați explicit populația la care se referă și păstrați pragul fix de 46/48. Verificați și deplasările de cel puțin șase răspunsuri greșite sau fără format.

### I12 · Repetiția ocolește o parte din fluxul pe care pretinde că îl verifică

**Dovadă.** `repetitie.py:114–121,173–194,227–245`, `simulare.py:64–68`. Se scriu manual rapoarte, un rezultat de repetiție favorabil și manifestul. Corectura este un comentariu pe disc, fără reîncărcarea modulului. Se ignoră semnalele rămase la mini-pilot. Nu se execută efectiv `ingheata()` sau verificarea unui tag real. Cele 14 promisiuni sunt potriviri textuale, iar testele sunt căutate după nume. Simulatorul estimează intrarea din caractere împărțite la 2,6, favorabil rezervei evaluate.

**Corectură.** În copia temporară executați aceleași puncte de intrare și aceleași porți ca în producție, cu transport simulat, date de probă care trec legitim și un caz negativ care trebuie refuzat. Testați separat că fluxul refuză lipsa tagului, un semnal persistent și o rezervă insuficientă. Separați dovada repetiției în curs de precondiția finală.

## Constatări minore

### M1 · Inconsecvență între cron și systemd în materialul ETL

**Dovadă.** `data/cazuri.json:8629,8673,8704`, `construieste_date.py:72–73`. În J06, cron execută direct `/opt/etl/run.sh stock-snapshot`, iar statusul prezentat este al unei unități systemd cu același ExecStart. Am găsit comanda crontab în 44 de cazuri principale și două de pilot. Fără un mecanism suplimentar descris, legătura dintre cele două execuții este ambiguă. Nu am găsit aici o a patra cauză din runbook.

**Corectură.** În transcrierile cu crontab, faceți cron să pornească unitatea descrisă și păstrați scriptul în ExecStart. Testați concordanța numelui unității, orei și serviciului.

### M2 · Ieșirea redirecționată pe Windows poate opri pregătirea

**Dovadă.** `unelte/pregateste_lmstudio.py:130–145`, `comun.py:11–17`. Cu `PYTHONIOENCODING=cp1252:strict` și ieșirea CLI simulată `x@1 ✓ GGUF`, am reprodus `UnicodeEncodeError` la linia 132 înainte de salvarea dovezii. Aceasta privește fluxurile cu această codare, nu orice consolă Windows.

**Corectură.** Configurați stdout și stderr în UTF-8 cu tratarea erorilor, la fel ca în `comun.py`. Salvați dovada chiar dacă afișarea eșuează.

### M3 · Repetiția produce manifeste simulate diferite pe Windows

**Dovadă.** `repetitie.py:175–176,186–188`, `comun.py:119–127`, `rezultate/repetitie/tabele_raport_simulat.md:5`. Într-o copie am variat numai finalurile de linie din `prompturi.py` după comentariul simulat. LF a reprodus `9eba8c3d…` din commit, CRLF a reprodus `ba92e425…` local. Amprenta codului repetiției a rămas `d4a9ff84…`.

**Corectură.** Folosiți `C.scrie_atomic` și pentru comentariul simulat sau specificați `newline="\n"`. Păstrați comparația octet cu octet la reproducerea oficială.

### M4 · README omite pașii Git obligatorii

**Dovadă.** `README.md:47–55`, `PROTOCOL.md:307–309`, `ruleaza.py:75–78`. Urmând comenzile PowerShell într-o clonă fără tag după înghețare, etapa principală refuză pornirea. În plus, `README.md:60–66` sugerează aceeași comandă locală pe alte sisteme, deși `comun.py:32` fixează runtime-ul Windows.

**Corectură.** Introduceți între înghețare și rulare verificarea fișierelor, commitul și tagul prevăzut. Delimitați instrucțiunile portabile pentru teste și reproducere de mediul obligatoriu al rulării locale.

## Ce am verificat fără să găsesc probleme

- **Materialul și suficiența.** Am regenerat prin teste ambele seturi și am verificat independent cele 156 de cazuri, clasificând comenzile și ieșirile în ambele blocuri. În D am găsit de fiecare dată o anomalie corespunzătoare cheii și trei excluderi. În L există exact trei excluderi distincte, zero confirmări și trei cauze compatibile conform runbook-ului. Nu rezultă că acele cauze au probabilități egale. Pasul critic și linia lui dispar, numărul de pași rămâne 14. `construieste_date.py:58–85,103–129`, `verificator_text.py:118–145`, `teste/test_material.py:18–86`.
- **Reparațiile declarate.** Nu am găsit abateri în înlocuirea ieșirii grep, ceasul cu pas de 30 s, listarea certificatului, corecția discului de 20 GB, calea JSON și citirea expirării prin jq, numele proceselor, eliminarea mesajului fals de sănătate, secundele jurnalelor și calculul blocurilor listate. Observația M1 este distinctă.
- **Perechile de cereri.** Pentru toate cele 96 + 96 + 1.152 poziții de agent am construit cereri cu mesaje sintetice distincte. După înlocuirea clauzei S cu R, corpurile API au coincis integral. V și C diferă numai prin propoziția declarată. Planul consilierului are două poziții per mesaj valid. Sursa este același răspuns în ambele cereri. `prompturi.py:21–41,50–67`, `plan.py:51–67`, `ruleaza.py:95–97,290–310`.
- **Planurile.** Toate trei coincid cu generatoarele. Seedurile experimentale sunt distincte și nu intersectează intervalele anterioare consemnate. În principal sunt 12 cauze × 12 incidente și 24 de apariții ale fiecărei etichete. Pilotul are incidente separate. Reperele naive și parametrii simulării corespund verificărilor din repetiție. Nu am rerulat separat simularea de volum.
- **Scorarea și analiza uzuală.** Pentru obiecte JSON succesive valide, ultimul cu `cause` decide corect. Spațiile marginale, majusculele, UNKNOWN, etichetele invalide și diferența D/L sunt tratate conform secțiunea 3.4. Pe citatele delimitate corect, căutarea în ieșirile vizibile, normalizarea spațiilor și pragul difflib de 0,6 funcționează. Cele 12 contraste au sensul declarat. Media pe incident, ponderile egale V/C, intersecția celulelor complete pentru estimare, fracțiile, cele 10.000 de replici principale, pragurile stricte la ±10 și ordinea deciziilor de citare corespund protocolului. Lipsurile includ și mesajele de agent definitiv invalide. `analiza.py:25–81,99–109,149–185`, `statistica.py:18–33,73–86`.
- **Fluxul normal.** Rezervarea exclusivă refuză a doua lansare a rulării în aceeași copie. Jurnalele închise detectează rescrierea prefixului. Încercările invalide deja jurnalizate sunt reluate o dată la final, cu același seed local în configurația neschimbată. Agentul definitiv invalid nu ajunge la consilier. Refuzurile, trunchierile și lipsa formatului rămân în analiză. Testele au confirmat oprirea la schimbarea runtime-ului, refuzul creditelor insuficiente și refuzul unei noi analize cu marcaj intact. `teste/test_flux.py:33–117`, `teste/test_unitati.py`.

**Ordinea remedierii.** Înaintea primului apel, corectați B1–B6, măsura citatelor, verificarea creditelor și pregătirea locală. Înainte de înghețare, închideți diferențele de analiză și de decizie, verificați reluarea după avarie și repetați fluxul complet pe codul final. Toate corecturile păstrează factorii, volumul și pragurile experimentului.
