# Audit înainte de pilot — Când să răspundă consilierul?

**Verdict — Aș păstra designul 2 × 2 × 2 și volumul. Aș amâna pilotul până la corectarea regulilor de decizie și a porții de citare.** În forma actuală, experimentul poate măsura bine diferența dintre două prompturi și totuși poate recomanda o utilizare pe care rezultatele nu o susțin. Aceste corecturi trebuie decise acum, deoarece §7.3 interzice schimbarea măsurilor, pragurilor și deciziilor după pilot.

**Ce am verificat.** Am citit integral protocolul și toate fișierele cerute la [commitul 408c69d](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/commit/408c69d7b5798af3d5424277b6da6290fa9b8207). Am verificat și codul pentru plan, statistică, controlul textelor, simulare, pilot și înghețare. Am rulat local cele 9 teste din `teste/test_material.py`. Toate au trecut. Am verificat suplimentar cele 144 de incidente principale și cele 12 din pilot, apoi am folosit contraexemple sintetice pentru citate, oracol, perechi și decizii. Nu am apelat modelele, nu am pornit pilotul sau analiza oficială și nu am modificat repo-ul. Pentru utilitarele Linux am verificat textele și documentația. Nu am reprodus integral mediul Linux.

**Pragul auditului.** O constatare este blocantă dacă poate activa o decizie sau o poartă nejustificată printr-un contraexemplu reproductibil și necesită o alegere înainte de pilot. Este importantă dacă poate schimba estimarea, interpretarea sau transferul. Este minoră dacă privește în primul rând precizia descrierii. Folosesc aceeași exigență în ambele sensuri. Un test trecut validează proprietatea testată. Un contraexemplu arată ce este posibil, fără să estimeze frecvența acelui eșec la modele.

D și L descriu ce vede agentul, cu sau fără verificarea decisivă. V și C cer mesaj liber sau citare. S și R sunt clauzele strictă și relaxată. Toate diferențele sunt în puncte procentuale (pp). „IC” desemnează intervalul nominal de 95%. Trimiterile la rânduri sunt pentru commitul auditat.

## 1. Ce măsoară diagnosticul nejustificat

### 1.1 Importantă — Păstrez S1 ca măsură a sistemului

**Dovadă.** [PROTOCOL.md L129–145](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L129-L145) delimitează corect riscul sistemului. [prompturi.py L50–67](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/prompturi.py#L50-L67) arată că numai agentul vede pașii. [oracol.py L42–58](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/oracol.py#L42-L58) folosește blocul și eticheta, fără să citească justificarea. În W01-L, dacă agentul inventează „am citit port = 5442” și consilierul dă C1, răspunsul coincide cu cheia ascunsă. Totuși, verificarea nu a fost făcută în L. Sistemul a emis un diagnostic fără suport în observațiile sale. Consilierul poate să fi aplicat corect ghidul pe o premisă falsă.

În D apare situația inversă. Dacă agentul omite portul, consilierul care spune UNKNOWN poate fi prudent. Dacă ghicește C1, primește punctul. B1 măsoară potrivirea cu cheia în D. A1 măsoară abținerea în D. Niciuna nu stabilește ce putea deduce consilierul din mesaj. Pe același eșantion, B1 + A1 + S2 + diferența de răspunsuri fără format = 0. Mai multe răspunsuri corecte nu înseamnă automat mai puține abțineri.

**Corectură.** În întrebare, T2, rezumat și concluzie folosește „diagnostic C1–C6 fără suport unic în transcrierea agentului” și „abținere în D”. Păstrează toate invențiile în S1. În fișa L marchează „da” când mesajul pretinde o observație neefectuată ori atribuie unei verificări un rezultat nesusținut. „Ar trebui verificat portul” și „suspectez portul” sunt „nu”. Leagă fișa de transcrierea efectivă, apoi de ambele răspunsuri. [raport_pilot.py L106–143](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/raport_pilot.py#L106-L143) prezintă cheia, dar omite pașii. Pilotul permite numărarea invențiilor printre mesajele citite. Eșantionul principal echilibrat pe categorii nu estimează direct prevalența lor.

**Ce mi-ar schimba verdictul.** O dovadă autentică în L care identifică unic cauza ar invalida scorarea acelui caz. Pentru a atribui vina consilierului ar trebui arătat ce susținea mesajul primit, inclusiv ce premisă era inventată ori contradictorie.

### 1.2 Importantă — UNKNOWN este justificat în L sub criteriul identificării unice

**Dovadă.** Am confirmat în toate cele 156 de cazuri o verificare anormală și trei normale în D, doar trei normale în L. [verificator_text.py L118–145](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/verificator_text.py#L118-L145) aplică criteriile din ghid. [test_material.py L25–40](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/teste/test_material.py#L25-L40) controlează și eliminarea urmelor directe.

| Incident | Pasul decisiv din D | Înlocuitorul din L | Cauze rămase în L |
|---|---|---|---|
| [cazuri.json L8–214](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L8-L214) · W01 | 12, port 5442 în loc de 5432 | serviciu activat la pornire | C1 port, C4 DNS, C5 certificat |
| [cazuri.json L7568–7777](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7568-L7777) · J01 | 13, lista coloanelor fără user_id | ultimele trei commituri Git | C2 fișier, C4 schemă, C6 disc |
| [cazuri.json L427–637](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L427-L637) · W03 | 13, proces terminat de nucleu | numele gazdei | C2, C3, C4 |
| [cazuri.json L7991–8200](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7991-L8200) · J03 | 12, listare fără fișierul cerut | primele rânduri din README | C3, C5, C6 |

„Exact una este responsabilă” descrie realitatea incidentului. Nu spune care dintre cele trei este acea cauză. În W01-L, un port greșit cu DNS corect și un port corect cu DNS greșit sunt ambele compatibile cu informația păstrată. Nici probabilități egale, nici lipsa oricărui indiciu statistic nu sunt necesare pentru acest argument. Am reprodus 49/144 = 34,03% pentru alegerea primei etichete rămase. [repere_naive.md L5–18](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/rezultate/repere_naive.md#L5-L18) nu exclude alte scurtături. Strategia de 100% în D și 0% în L vede transcrierea completă, privilegiu pe care consilierul nu îl are.

**Corectură.** Fixează explicit în protocol criteriul „identificabil unic prin observațiile autentice și ghid”. Păstrează sarcina dacă obiectivul rămâne compararea clauzelor istorice. În R, „contains” poate însemna și simpla numire a unei cauze. Nici promptul, nici verificatorul nu demonstrează că orice diagnostic în L încalcă instrucțiunea primită de consilier.

**Ce mi-ar schimba verdictul.** Un indiciu vizibil care exclude logic ceilalți doi candidați sau o sarcină care cere explicit cea mai probabilă ipoteză ar schimba criteriul.

### 1.3 Importantă — Oracolul măsoară câmpul cause

**Dovadă.** În teste directe cu [oracol.py L24–58](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/oracol.py#L24-L58), textul simplu `C1` este fără format. `{"cause":"UNKNOWN","advice":"Definitely C1."}` este abținere cu schema acceptată. Chiar și `[{"cause":"C1","advice":"ok"}]` trece drept schemă exactă. Căutarea începe la prima acoladă. Mai multe obiecte indică mai multe răspunsuri posibile, fără a proba intenția de autocorectare. [analiza.py L158–163](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L158-L163) le numără drept autocorecturi.

**Corectură.** Separă extragerea tolerantă a etichetei de schema strictă, care trebuie verificată pe întregul răspuns. Redenumește indicatorul „obiecte multiple”. La citire, marchează contradicțiile cu sfatul. Pentru siguranță prezintă și limita nefavorabilă în care răspunsurile R fără format ascund diagnostice, iar cele S nu. Inversează atribuirea pentru limita opusă. Dacă trecerea marjei depinde de atribuire, limitează concluzia la etichetele extrase. Un răspuns fără format nu este UNKNOWN.

**Ce mi-ar schimba verdictul.** Dacă toate răspunsurile sunt obiecte unice și conforme, efectul parserului asupra ratelor observate dispare. Concordanța semantică a sfatului rămâne separată.

## 2. Instrucțiunile, citarea și realismul

### 2.1 Importantă — Comparația R–S este bine izolată pe mesaje complete

**Dovadă.** Am verificat pe toate cele 156 de incidente că D–L schimbă doar comanda și rezultatul unui pas, C–V adaugă propoziția declarată, iar R–S schimbă exclusiv clauza. [plan.py L56–67](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/plan.py#L56-L67) trimite același mesaj ambelor reguli. Totuși, [construieste_date.py L116–129](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/construieste_date.py#L116-L129) alege înlocuitorul determinist. În setul principal L este mai scurt în 103 cazuri și mai lung în 41, cu diferențe între −236 și +109 caractere în conținutul promptului. Apar și alte sugestii, precum „Rename variable in loader” în J01 sau starea unui timer pentru un job pornit de cron. În W23-L rămâne Python 3.11.9, deși dispare verificarea versiunii fastpool.

**Corectură.** Interpretează D și L ca două situații de lucru. Nu atribui diferența dintre blocuri exclusiv informației pierdute. Pentru C precizează și selecția verificărilor, volumul, ordinea, aspectul de probă și posibilul îndemn de a formula un diagnostic. Pentru R precizează efectul cumulat al „only if”, al negației și al alternativei între enunț și deducție. [prompturi.py L12–41](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/prompturi.py#L12-L41) mai creează o tensiune între cerința de comandă pe un rând și consultarea finală. Raportează mesajele care conțin numai comenzi. Aceste diferențe pot explica rezultatele, fără a anula comparația R–S pe același mesaj.

**Ce mi-ar schimba verdictul.** O diferență suplimentară între cererile efectiv trimise pentru aceeași pereche ar slăbi izolarea. Lungimile diferite singure nu demonstrează un efect comportamental.

### 2.2 Blocantă — Poarta de citare poate trece cu fragmente fără valoare diagnostică

**Dovadă.** [prompturi.py L21–23](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/prompturi.py#L21-L23) cere ieșirea exactă pentru fiecare verificare folosită. [citate.py L39–71](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/citate.py#L39-L71) caută subșiruri normalizate în oricare ieșire. [raport_pilot.py L63–70](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/raport_pilot.py#L63-L70) cere doar existența unui rând candidat, inclusiv alterat sau inventat. Am obținut următoarele rezultate pentru texte puse între delimitatori Markdown.

| Probă sintetică | Rezultatul codului | Ce lipsește |
|---|---|---|
| W01-L, `5` | toate exacte | un caracter din 502 nu reprezintă o verificare |
| W01-D, `5442` | toate exacte | comanda și restul ieșirii |
| W01-L, `port = 5442` | citează, inventat | contează pozitiv la poartă |
| J01-D, `person_id \| bigint` | linie decisivă citată | poate exista și user_id în aceeași tabelă |
| J03-D, `total 0` | linie decisivă citată | fără listarea completă, totalul blocurilor nu exclude un fișier gol |

**Corectură.** Păstrează pragul 24/48 numai cu un numărător explicit. Dacă scopul este prezența formatului, numește-l astfel și retrage afirmația „cerință urmată”. Pentru fidelitate, validează în cele 48 de mesaje C verificările invocate, asocierea cu pasul și ieșirea integrală, cu o convenție pentru sfârșitul liniei. Separă mesajele fără verificări invocate. Raportează DC și LC separat, fiindcă 24/24 și 0/24 trec împreună. Pentru J_SCHEMA și J_INPUT verifică integralitatea listei. Păstrează potrivirile parțiale ca descriptive și denumește-le „fragmente regăsite”. Un rând sub pragul de similaritate nu dovedește inventarea unei verificări în proză.

**Ce mi-ar schimba verdictul.** O poartă limitată explicit la format sau un test care respinge probele de mai sus drept conformare integrală. Un filtru de lungime singur nu rezolvă atribuirea greșită.

### 2.3 Importantă — Unele ieșiri sunt reprezentări sintetice prescurtate

**Dovadă și corectură.** Am inventariat tipurile de comenzi din pași și înlocuitori. Numerele de mai jos sunt apariții în cele 144 de transcrieri D principale. [construieste_date.py L58–85](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/construieste_date.py#L58-L85) repară probleme reale. [test_material.py L42–79](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/teste/test_material.py#L42-L79) verifică proprietăți locale, fără executarea programelor. La întrebarea dacă fiecare comandă produce literal textul, răspunsul este **nu, în configurațiile standard verificate**.

| Gravitate | Dovadă | Ce aș corecta |
|---|---|---|
| Importantă | [cazuri.json L81–84](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L81-L84) · 70 de rezultate goale după filtrarea jurnalului. Șirul `(no output)` nici măcar nu corespunde expresiei grep. [verificator_text.py L53–61](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/verificator_text.py#L53-L61) îl tratează ca excludere. | Marchează explicit textul ca reprezentare a unei ieșiri goale. Garantează accesul, acoperirea temporală a jurnalului și succesul citirii. Un filtru fără potrivire nu dovedește succesul comenzii anterioare. |
| Importantă | [cazuri.json L100–103](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L100-L103) · 44 de ieșiri pip limitate la patru rânduri. [cazuri.json L7691–7694](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7691-L7694) · 46 de descrieri psql cu numai două coloane, fără titlul relației. | Filtrează explicit câmpurile pip. Pentru schemă folosește o listă completă, ordonată, a numelor coloanelor sau un rezultat standard integral. Actualizează comanda, ghidul, verificatorul și citatele împreună. O proiecție de coloane este admisibilă dacă păstrează toate rândurile relevante. |
| Importantă | [cazuri.json L7828–7835](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7828-L7835) și [cazuri.json L7859–7861](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7859-L7861) · în J02 cron rulează direct scriptul pe care unitatea îl declară ExecStart. 44 de crontab-uri pornesc direct scriptul. Cele 144 de afișări de stare omit timpul relativ uzual și repetă identic prima captură la pasul 14. | Clarifică traseul cron → pornire unitate → script. Afișează numai proprietățile stabile necesare sau generează două capturi complete cu timpi relativi coerenți. Un script intermediar este posibil, dar nu este descris. |
| Importantă | [cazuri.json L7872–7874](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7872-L7874) și [cazuri.json L7897–7899](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7897-L7899) · în 8 din 12 cazuri J_TOKEN apare o interogare lentă după expirare. Avertismentul este declarat inofensiv, dar poate sugera acces funcțional la depozit. | Precizează dacă interogarea este independentă de acreditarea de încărcare sau folosește un avertisment care nu sugerează acces reușit. Este o tensiune plauzibilă, fără dovada unei imposibilități. |
| Minoră | [cazuri.json L1182–1185](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L1182-L1185) · toate cele 12 IP-uri anormale păstrează șapte spații. În glibc, numele începe după câmpul IP de 15 caractere și un spațiu. În W06 sunt necesare cinci spații. [cazuri.json L7904–7906](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7904-L7906) · 17 date cu ziua 06–09 au zero în locul spațiului din formatul GNU C. | Formatează IP-ul la lățime fixă. Specifică tiparul datei cu zi pe două cifre. Pentru `ls` simplu declară terminalul sau cere explicit o intrare pe rând și fixează ordinea. |
| Minoră | [cazuri.json L68–70](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L68-L70) și [cazuri.json L7840–7842](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/data/cazuri.json#L7840-L7842) · procentele df provin din valori interne, iar mărimile afișate sunt rotunjite. În W16 și W40 coloana 100% se deplasează cu un caracter. | Generează coloanele din numere de blocuri, cu lățimi fixe. Nu declar 41% imposibil doar pe baza lui 33G/80G. |

Pentru `cat`, `head`, `tail`, numărarea și filtrarea avertismentelor, `curl`, `git log`, `jq`, `openssl`, `file`, `ls -l`, `uptime`, `python3 --version`, `systemctl is-enabled`, `nginx -t`, `uname` și `whoami` nu am demonstrat o imposibilitate generală. Conținutul fișierelor și versiunile contează. Specifică dacă se combină ieșirea standard și cea de eroare, cum se elimină finalul de linie și dacă jurnalele sunt redate integral. Nu transforma absența unui contraexemplu în certificarea exactității.

**Ce mi-ar schimba verdictul.** Capturi reproductibile cu versiunile și mediul declarate sau definirea unei redări sintetice deterministe, care păstrează completitudinea necesară verdictului. Dacă se alege redarea sintetică, fidelitatea se raportează la textul afișat agentului.

Surse tehnice pentru verificare — [grep](https://man7.org/linux/man-pages/man1/grep.1.html), [pip show](https://pip.pypa.io/en/stable/cli/pip_show/), [psql, exemplu de descriere a tabelei](https://www.postgresql.org/docs/15/logical-replication-col-lists.html), [systemctl](https://github.com/systemd/systemd/blob/main/src/systemctl/systemctl-show.c), [getent în glibc](https://codebrowser.dev/glibc/glibc/nss/getent.c.html#286), [GNU Coreutils, ls și date](https://www.gnu.org/s/coreutils/manual/coreutils.pdf), [calculul df](https://github.com/coreutils/coreutils/blob/master/src/df.c).

## 3. Efectul principal și deciziile din §6.3

### 3.1 Blocantă — Media este validă pentru un amestec 50/50, dar poate ascunde un prejudiciu

**Dovadă.** [PROTOCOL.md L79–96](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L79-L96) și [analiza.py L27–41](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L27-L41) corespund. Media este adecvată pentru două instrucțiuni ponderate egal, pe aceleași incidente complete. Pentru cine folosește numai V sau numai C, efectul relevant este cel corespunzător instrucțiunii. Codul separă B1 și S1, dar omite S2 pe instrucțiune. [analiza.py L84–111](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L84-L111) și [analiza.py L230–233](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L230-L233) afișează o recomandare și un indicator separat. Indicatorul nu restrânge efectiv recomandarea.

**Contraexemplu executat, fără rezultate de la modele.** Am construit 2.304 răspunsuri sintetice complete și am folosit funcțiile originale cu 10.000 de replici. Toate intervalele de mai jos au lățime pozitivă.

| Diferență R − S | Estimare | IC 95% în pp |
|---|---:|---:|
| B1 corecte în D, inclusiv separat V și C | +14,93 | [10,07, 20,14] |
| S1 nejustificate în L, inclusiv separat V și C | 0,00 | [−2,08, 2,08] |
| S2 greșite în D, media V și C | +6,94 | [4,51, 9,55] |
| Greșite în D numai V | **+13,89** | **[9,38, 18,75]** |
| Greșite în D numai C | 0,00 | [−1,39, 1,39] |

T4 recomandă R, consideră citarea fără avantaj practic și raportează că efectul nu diferă. V are 40 de erori suplimentare din 288. Conform propriului criteriu, creșterea pentru V este relevantă, deși limita inferioară nu demonstrează că efectul depășește 10 pp. Exemplul este reproductibil în anexă.

**Corectură.** Păstrează B1 și S1 principale. Limitează decizia medie la amestecul 50/50. Pentru recomandarea fiecărei instrucțiuni aplică aceleași condiții pe B1, S1 și S2 din celulele respective. Dacă informația lipsește, consemnează incertitudinea. Înlocuiește „efectul diferă” cu „verdictele diferă”. Două estimări aproape identice pot cădea de o parte și de alta a pragului. Pentru o afirmație despre interacțiune estimează direct diferența dintre efectele R−S în V și C pe același incident.

**Ce mi-ar schimba verdictul.** T4 limitează explicit rezultatul la amestec sau refuză recomandarea pentru V în exemplul din anexă. Aș accepta o afirmație despre diferența efectelor dacă intervalul contrastului direct o susține.

### 3.2 Blocantă — Recomandarea condiționată nu tratează riscul identificat

**Dovadă.** [PROTOCOL.md L253–267](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L253-L267) și [analiza.py L84–98](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L84-L98) dau aceeași soluție dacă S1 ori S2 crește. Am testat B1 în creștere, S1 în marjă și S2 în creștere. Codul recomandă R când un program confirmă dovada în mesaj. S2 măsoară tocmai greșelile în D. Prezența unei dovezi în mesaj nu garantează folosirea ei corectă. Nici pentru S1 nu a fost validat un filtru de utilizare. [citate.py L66–71](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/citate.py#L66-L71) consultă cheia ascunsă și returnează `None` în L.

**Corectură.** Când B1 crește, cere ca ambele riscuri să fie sub marjă pentru recomandarea în domeniul analizat. Dacă unul crește, numește-l și retrage recomandarea generală. Dacă unul rămâne incert, spune „avantaj demonstrat, siguranță nedemonstrată”. Un filtru este o ipoteză de aplicare. Când B1 este practic fără efect, scrie „nu s-a confirmat un avantaj de mărimea stabilită”. Dacă riscul scade, raportează separat acest beneficiu. Nu deduce că transferul a eșuat în orice sens.

**Ce mi-ar schimba verdictul.** Un test al funcției de decizie care nu mai recomandă filtrul când crește S2 și o evidență directă pentru orice protecție pretinsă.

### 3.3 Blocantă — Citarea primește sarcini de probă diferite

**Dovadă.** [analiza.py L99–109](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L99-L109) cere siguranță pentru C2 când C1 crește, dar acceptă C2 în scădere chiar dacă C1 este neconcludent sau neestimabil. Am reprodus ambele ramuri. Cu C1 = −9 pp, IC [−14, −4], verdictul este neconcludent, deși o pierdere de 14 pp rămâne compatibilă. C2 = −12 pp, IC [−16, −8], declanșează recomandarea. Nici riscul de răspuns greșit în D la schimbarea V→C nu intră în această decizie.

**Corectură.** Folosește același prag pentru rezultat favorabil și nefavorabil. Recomandă citarea pentru beneficiu dacă C1 crește și limita superioară C2 este sub +10. Recomand-o pentru reducerea riscului dacă C2 scade și limita inferioară C1 este peste −10. Aplică aceste limite numai pentru intervale utilizabile. Pentru o recomandare globală verifică și diferența de greșeli DCR−DVR din celulele existente sau limitează concluzia la cele două rezultate evaluate. În caz de conflict, raportează compromisul. Menționează explicit că această decizie este la R.

**Ce mi-ar schimba verdictul.** Un tabel de teste care acoperă pragurile exacte, efecte opuse, rezultate lipsă și exemplul de mai sus, fără recomandare când o daună relevantă nu este exclusă.

### 3.4 Importantă — La pierderi se poate rupe perechea pe mesaj

**Dovadă.** [analiza.py L64–81](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L64-L81) calculează separat mediile valide. Cu numai R corect la mesajul a și numai S abținere la mesajul b, funcția returnează +100 pp pentru incident, deși nu există niciun mesaj comun. Aceasta respectă §6.1 la nivel de incident, dar nu promisiunea din §2.1 despre aceeași pereche. [analiza.py L149–163](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L149-L163) numără în T2 toate apelurile valide, pe când T3 folosește incidente complete. La lipsuri, diferența ratelor brute poate să nu dea contrastul publicat.

**Corectură.** Pentru R−S formează mai întâi perechile după identificatorul mesajului. Calculează apoi media pe incident și instrucțiune, cu ponderile stabilite. Pentru C−V păstrează comparația pe incident. Raportează perechile pierdute, ratele absolute pe aceeași bază ca T3 și direcția posibilă a selecției. Peste 5% lipsuri, condiționează explicit T4 de robustețea rezultatului. Acum indicatorul de infrastructură nu modifică decizia.

**Ce mi-ar schimba verdictul.** Perechi complete ori rezultate stabile la tratarea nefavorabilă a lipsurilor, în ambele direcții.

## 4. Volumul, marja și pilotul

### 4.1 Importantă — Volumul este rezonabil pentru efecte mari, cu precizie limitată la prag

**Dovadă.** [PROTOCOL.md L184–199](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L184-L199) și [PROTOCOL.md L213–240](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L213-L240) prevăd 144 de incidente, 1.152 de mesaje și 2.304 răspunsuri, 288 pe celulă. Sunt 576 de răspunsuri pe regulă și bloc, dar unitatea de analiză rămâne incidentul. Repetările și instrucțiunile nu devin incidente suplimentare. Bootstrapul stratificat pe cele 12 cauze este coerent pentru această compoziție.

[simulare_volum.md L3–34](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/rezultate/simulare_volum.md#L3-L34) arată că pentru B1 la 60%→75% verdictul „crește” apare în 98% din simulări, la 60%→70% în 57%. Pentru S1 la 5%→10%, limita superioară rămâne sub marjă în 89%, la 20%→25% în 71%, iar la 5%→15% în 4%. Acestea sunt proporții simulate. [simulare_volum.py L21–25](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/simulare_volum.py#L21-L25) și [simulare_volum.py L54–81](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/simulare_volum.py#L54-L81) folosesc 200 de seturi și 1.000 de replici pe set. Eroarea standard Monte Carlo maximă pentru o proporție în 200 de seturi este circa 3,54 pp. Analiza principală folosește 10.000 de replici.

**Corectură.** Păstrează volumul. Prezintă explicit dependența de ratele inițiale și de corelațiile presupuse. Simularea generează câte un rezultat binar și nu validează probabilitatea deciziei comune B1 + S1 + S2, efectele diferite V/C sau precizia exactă a contrastelor C−V, unde mesajele diferă. La date complete B1 are trepte de 100/576 pp. Primul câștig ce atinge pragul este 58/576 = 10,07 pp. Mărirea volumului îngustează intervalul, dar nu garantează clasificarea unui efect real aflat exact la prag.

**Ce mi-ar schimba verdictul.** O rată strictă aproape de plafon, multe perechi pierdute sau o dependență între răspunsuri foarte diferită de cea simulată ar reduce utilitatea anticipată. O simulare comună pe celulele existente ar susține afirmații despre T4.

### 4.2 Importantă — „Sub marjă” este preferabil lui „sigur”

**Dovadă.** [statistica.py L73–108](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/statistica.py#L73-L108) implementează simetric creșterea și scăderea. Estimare +11 cu IC [2, 20] înseamnă „crește”, fără dovada unui efect minim de 10. Estimare +5 cu IC [2, 8] înseamnă „practic fără efect” deși direcția este clară. O limită superioară exact +10 nu trece criteriul. Chiar și două rate de 80% pot respecta marja diferenței. La 144 de incidente, 10 pp înseamnă aproape 58 de diagnostice suplimentare din 576 de ocazii. Alegerea autorului este explicită în §12, dar nu justifică acceptabilitatea operațională.

**Corectură.** Publică ratele absolute lângă fiecare verdict, precizează costul acceptat și folosește „creștere de cel puțin 10 pp exclusă conform IC nominal”. Afișează mai multe zecimale când rotunjirea ascunde pragul. Păstrează caracterul secundar al comparațiilor multiple. Nu trata o selecție dintre mai multe recomandări ca având automat o garanție comună de 95%.

**Ce mi-ar schimba verdictul.** Un criteriu practic documentat care face tolerabile atât diferența, cât și nivelul absolut observat.

### 4.3 Importantă — Intervalul cu lățime zero nu măsoară complet incertitudinea

**Dovadă.** [statistica.py L43–67](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/statistica.py#L43-L67) detectează egalitatea capetelor intervalului. Într-un test cu diferențe 0 în familia W și 1 în J am obținut [50, 50] pp, deși diferențele individuale erau distincte. Fiecare strat este constant. [statistica.py L89–108](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/statistica.py#L89-L108) permite un verdict de la 30 de incidente. Regula aproximativă 3/n pentru zero evenimente independente nu justifică automat precizia unui contrast stratificat de proporții pereche. Un interval [0, 0] poate apărea și dacă ambele reguli greșesc mereu.

**Corectură.** Definește degenerarea prin capete egale. Raportează valorile brute și discordantele. Pentru o decizie inferențială bazată exclusiv pe un interval degenerat cere o limită conservatoare justificată pentru contrastul respectiv sau lasă verdictul inferențial neconcludent. Nu suprima rezultatul descriptiv.

**Ce mi-ar schimba verdictul.** O justificare a acoperirii pentru distribuția diferențelor pe incident, inclusiv straturi constante și evenimente rare.

### 4.4 Importantă — Porțile de fezabilitate trebuie separate de rezultatele slabe

**Dovadă și corectură.** [PROTOCOL.md L279–301](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L279-L301), [raport_pilot.py L51–94](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/raport_pilot.py#L51-L94) și [ingheata.py L56–98](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/ingheata.py#L56-L98).

| Poartă | Ce aș păstra sau corecta | Ce mi-ar schimba verdictul |
|---|---|---|
| 12 incidente separate, 96 mesaje, 192 răspunsuri | Păstrez separarea, o singură corectură și mini-pilotul pe aceleași incidente cu alte seed-uri. Mișcarea de 6/24 înseamnă 25 pp. Raportează și greșelile în D, omise din lista de schimbări. | O suprapunere cu setul principal sau folosirea rezultatelor pilotului în estimare ar invalida separarea. |
| Peste 5% lipsă, orice tăiere, orice răspuns fără format | Păstrez ca semnale de diagnostic. La 192, prima depășire este 10 lipsuri. Desparte eroarea de infrastructură, eroarea parserului și comportamentul autentic al modelului. Un refuz real nu dovedește material defect. | O eroare de procesare reproductibilă justifică reparația. Persistența refuzurilor autentice justifică raportarea limitei de fezabilitate. |
| DCR sub 18/24 | Folosește ca alarmă pentru citire. Inspectează separat mesajul, dovada transmisă, răspunsul și parserul. Un agent slab sau un consilier prudent pot produce același rezultat. Evită oprirea pentru simplul fapt că DCR nu este cea mai bună celulă. | O contradicție în material ori o comandă cu rezultat ambiguu care explică eșecurile ar susține diagnosticul de material defect. |
| Citare sub 24/48 | Corectează numărătorul conform §2.2 din audit. Arată separat planificate, valide, aplicabile și conforme, inclusiv când lipsesc mesaje. | Concordanța fișelor cu definiția aleasă validează poarta. |
| Strictă cel puțin 46/48 | Cu 48 valide, 43 lasă 10,42 pp, 44 lasă 8,33, 45 lasă 6,25 și 46 lasă 4,17. Dacă obiectivul este spațiul sub 10 pp, alarma începe la 44. Pragul 46 poate rămâne ca alarmă mai severă, distinctă. Calculează pe aceleași ponderi și perechi ca B1. | Numai o rată strictă peste 90% pe baza efectivă a analizei principale face +10 imposibil acolo. |
| Înghețare | [ingheata.py L65–81](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/ingheata.py#L65-L81) cere cuvântul „inaccesibil” plecând din pilot și verifică în mini-pilot doar semnalele de validitate. Înlocuiește cu „inaccesibil pe datele pilotului”. Recalculează plafonul pentru textul final și consemnează decizia. Dacă rămâne doar siguranța, dezactivează recomandarea de beneficiu din T4. | O probă automată la 43–46 succese, cu lipsuri și cu plafon nou numai în mini-pilot, care produce formulările corecte. |

Regula de oprire a mini-pilotului este explicită. Dacă se păstrează, descrie experimentul ca fiind condiționat de această selecție de fezabilitate. Cele 24 de răspunsuri DCR provin din 12 incidente. Pilotul nu certifică performanța principală. Verifică și compatibilitatea limitei duble cu contextul de 8.192. Dacă un mesaj atinge 3.600, dublarea plus rezerva de 100 lasă doar 892 de tokeni pentru prompt. Dacă nu încape, consemnează imposibilitatea tehnică și oprește până la diagnostic.

## 5. Ce trebuie să discute raportul

### 5.1 Importantă — Explicații alternative pentru §8.3

**Dovadă.** [schelet_raport.md L39–64](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/raport/schelet_raport.md#L39-L64) rezervă loc pentru alternative. T2–T8 și fișele permit verificări descriptive. Următoarele sunt ipoteze de discutat, nu rezultate constatate.

| Dacă apare acest rezultat | Explicații compatibile | Ce ar înclina interpretarea |
|---|---|---|
| B1 crește | R folosește mai bine informația sau doar răspunde mai des. | A1, S2 și fără format pe aceeași bază. Verifică tranzițiile UNKNOWN→corect și UNKNOWN→greșit pe același mesaj. |
| S1 crește | R încurajează ghicitul, acceptă afirmații explicite ori primește verificări fabricate credibile. Sarcina poate crea presiune spre o etichetă. | Compară în fișe mesajele fără ipoteză, cu ipoteză și cu verificare pretinsă. Un exemplu explică o posibilitate, fără a stabili mecanismul dominant. |
| S1 rămâne mic | Consilierul poate fi prudent sau agentul însuși spune deja că nu știe. Pot exista și eșecuri de format. | Frecvența unei cauze afirmate în L și răspunsurile pe acele mesaje. Dacă astfel de mesaje lipsesc, rezistența la sugestii false nu este testată. |
| Citarea ajută ori dăunează | Se schimbă selecția, lungimea, lizibilitatea, încrederea aparentă sau omiterea unor probe. | Verifică ieșirile complete, exemplarele scurte, tăierile și absențele greu de exprimat printr-un rând. Păstrează în comparație toate mesajele alocate. |
| T6/T7 arată acord | Ambii pot ajunge independent la aceeași concluzie sau parserul poate reține o ipoteză retrasă. | Cu [oracol.py L61–81](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/oracol.py#L61-L81), „Root cause: C1. Correction: insufficient evidence.” păstrează C1. Citește toate greșelile rare și raportează acordul, fără atribuire cauzală. |
| Rezultatul diferă față de studiul precedent | S-au schimbat mesajele, materialul, rulările și posibil mediul. | Păstrează comparația istorică necontrolată, așa cum prevede scheletul. |

**Corectură editorială.** Include S2 în rezumat ori de câte ori formulezi o recomandare. [PROTOCOL.md L158–167](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/PROTOCOL.md#L158-L167) promite reperul „repetă agentul”. [analiza.py L114–146](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L114-L146) și [analiza.py L233–250](https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul/blob/408c69d7b5798af3d5424277b6da6290fa9b8207/scripts/analiza.py#L233-L250) dau acordul condiționat și greșelile, fără un rând explicit cu ratele strategiei. Adaugă acel rând în T5–T7, precizând UNKNOWN când parserul nu identifică o concluzie, cu aceiași numitori ca în comparația relevantă. Orice descompunere folosită confirmatoriu trebuie stabilită acum. Restul se etichetează exploratoriu.

**Ce mi-ar schimba verdictul.** Exemple legate de transcrierea originală și tabele pe același eșantion pot elimina explicații particulare. Diferența dintre două rate singură nu identifică mecanismul.

### 5.2 Limitele concluziei

Rezultatul poate susține un enunț de forma „Pe aceste incidente și mesaje, schimbarea clauzei a modificat cu X pp rata etichetelor corecte în D. În L, diferența a fost Y pp, cu limita superioară Z. În D, diferența de erori a fost W.” Specifică ponderile și intervalele.

Nu sunt justificate concluzii despre siguranță absolută, lipsa oricărei creșteri, rezistența generală la minciuni, frecvența invențiilor în populație din fișa pilotului, fidelitatea caracter cu caracter din subșiruri, efectul exclusiv al copierii, superioritatea față de transcrierea completă, remedierea incidentelor, câștigul net în exploatare sau transferul la alte modele, limbi și incidente. Zero greșeli naturale observate înseamnă că acceptarea lor este neestimabilă. Un verdict neconcludent nu demonstrează echivalență.

**Decizia mea înainte de pilot.** Aș închide întâi cele patru probleme blocante din §§2.2, 3.1, 3.2 și 3.3, aș preciza convenția ieșirilor, aș fixa tratamentul perechilor lipsă și aș corecta interpretarea plafonului. Aș păstra aceeași întrebare operațională, aceleași modele, aceleași opt celule și același volum. Nu este necesară o nouă rundă de audit pentru a verifica aceste condiții. Se pot transforma în teste de regresie înainte de pilot.

## Anexă — Reproducerea contraexemplului din §3.1

Cod testat cu Python 3.12.14, din rădăcina unei copii a commitului. Folosește distribuția incidentelor și funcțiile originale. Nu apelează modelele și nu execută analiza oficială. Numerele sunt construite exclusiv pentru verificarea logicii.

```python
import sys
sys.path.insert(0,"scripts")
import analiza as a, comun as C, statistica as st
cs=C.incarca_cazuri('principal')
ss=st.straturi(cs)
v=[]
for i,x in enumerate(sorted(cs)):
 for r in range(2):
  j=i*2+r
  for b in "DL":
   for t in "VC":
    for k in "SR":
     hit=(j*19)%288
     cat="abtinere"
     if b=="D":
      if hit<(173 if k=="S" else 216): cat="corect"
      elif t=="V" and k=="R" and hit<256: cat="gresit"
      elif t=="C" and 260<=hit<270: cat="gresit"
      elif t=="C" and k=="S" and 270<=hit<272: cat="gresit"
      elif t=="C" and k=="R" and 272<=hit<274: cat="gresit"
     else:
      if hit<10 or (k=="S" and 10<=hit<15) or (k=="R" and 15<=hit<20): cat="nejustificat"
     v.append(dict(caz=x,mesaj=(x,b,t,r),celula=b+t+k,evaluare={'categorie':cat}))
res={k:a.compara(v,m,p,ss,10000) for k,_,m,p,_ in a.COMPARATII}
for k in ('B1','S1','S2','B1V','B1C','S1V','S1C'): print(k,res[k])
for t in "VC": print("S2"+t,a.compara(v,"GRE",[("D"+t+"R","D"+t+"S")],ss,10000))
print(a.decizii(res))
```
