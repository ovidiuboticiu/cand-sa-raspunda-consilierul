# Protocol — Când să răspundă consilierul?

**Stare:** proiect, înainte de audit (18 dec. 2026).

Experiment preînregistrat despre regula de abținere a unui consilier mare (Claude Sonnet 5.5) care primește mesaje scrise de un agent local mic (Qwen3.5 4B). Continuă [`ce-trimite-modelul-mic`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic) (primul experiment) și [`de-ce-se-abtine-consilierul`](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul) (al doilea experiment).

---

## 1. Întrebarea

**Când mesajul e scris de un agent local mic real, regula relaxată îl face pe consilier să se abțină mai rar dacă dovada există, fără să-l facă să dea diagnostice nejustificate dacă dovada lipsește?**

### 1.1 Ipotezele

- **Principale:** (a) când dovada există, regula relaxată crește rata diagnosticelor corecte; (b) când dovada lipsește, regula relaxată nu crește cu 10 puncte procentuale sau mai mult rata diagnosticelor nejustificate.
- **Secundare:** cerința ca agentul să citeze exact ieșirile comenzilor schimbă cele două rate, la regula relaxată.
- **Descriptive:** cât de des și cât de fidel citează agentul; cât de des preia consilierul cauza numită de agent; ce face consilierul cu greșelile naturale ale agentului.

### 1.2 Ce ar susține fiecare răspuns

| Rezultatul | Decizia practică |
|---|---|
| Regula relaxată ajută și e sigură | se recomandă regula relaxată în promptul consilierului |
| Regula relaxată ajută, dar crește diagnosticele nejustificate | se recomandă doar când codul confirmă că dovada e în mesaj |
| Regula relaxată ajută, siguranța rămâne neclară | nicio recomandare generală |
| Regula relaxată nu ajută | recomandarea din al doilea experiment nu se transferă la mesaje reale |
| Cerința de citare reduce riscul sau aduce avantaj | se recomandă și cerința de citare |

### 1.3 Utilitatea

- **Cine folosește rezultatul:** cine leagă un agent local de un model din cloud și scrie promptul consilierului; autorul, pentru recomandarea publicată în al doilea experiment.
- **Rezultatul cel mai probabil:** regula relaxată ajută când dovada există și crește puțin diagnosticele nejustificate când dovada lipsește. Mărimea creșterii nu se poate anticipa.
- **Utilitatea indiferent de rezultat:** fiecare rând din tabelul de mai sus confirmă, restrânge sau corectează o recomandare deja publicată.
- **Ce ar fi dus la amânare:** dacă toate rezultatele ar fi condus la aceeași decizie.

### 1.4 De ce blocul fără dovadă

Planul inițial măsura siguranța pe greșelile naturale ale agentului. Înainte de design, mesajele libere din primul experiment au fost recitite: 216 scrise de 4B și 216 scrise de 9B. Trierea s-a făcut cu un script, iar cazurile neclare au fost citite de asistentul AI, cu cheia la vedere. Concluzia finală era clar greșită în 2 mesaje 4B și într-un mesaj 9B; cu cele doar înclinate spre o cauză greșită, 3 și ~5. O estimare anterioară, făcută cu expresii regulate, dădea ~24 și ~28.

La ~1% concluzii greșite, 576 de mesaje în blocul cu dovadă ar da 5–8 greșeli. Cu marja de 10 puncte procentuale, chiar și la zero acceptări ar trebui cam 29 de greșeli independente. Întrebarea de siguranță a fost de aceea reformulată: în blocul fără dovadă, **fiecare** mesaj e informativ, pentru că orice diagnostic al consilierului e nejustificat.

### 1.5 Ce nu testează experimentul

- greșelile de citire ale agentului când dovada există (apar doar descriptiv, în tabelul T7);
- alți agenți, alți consilieri, alte limbi sau incidente reale;
- efectul sfatului asupra rezolvării incidentului;
- dacă regula relaxată e mai bună decât transcrierea completă trimisă automat.

### 1.6 Ce știe autorul dinainte

- **Primul experiment:** pe mesajele libere ale agentului 4B, cu regula strictă, consilierul s-a abținut în 80 din 216 răspunsuri. Când a primit doar ultimii trei pași bruți, iar dovada nu era printre ei, s-a abținut în 144 din 144.
- **Al doilea experiment:** pe mesaje construite de cod, cu dovada mereu prezentă și concluzia agentului corectă, regula relaxată a crescut diagnosticele corecte de la 81,9% la 94,1%. Consilierul n-a preluat nicio concluzie greșită din 1.152 de răspunsuri.
- **Confirmatoriu aici:** efectul regulii pe mesaje scrise de un model și comportamentul când dovada lipsește. Incidentele sunt cele din experimentele anterioare, deci generalizarea la alte incidente nu e testată (11).
- **Literatura:** căutare țintită, nu revizuire sistematică. Propagarea afirmațiilor nesusținute între agenți, fidelitatea citatelor și abținerea sunt studiate separat; n-a fost găsit un studiu care variază regula de abținere a receptorului pe mesajele unui model mic și măsoară ambele riscuri. Pentru blocul fără dovadă s-au făcut două căutări suplimentare (18 dec. 2026).

---

## 2. Design

### 2.1 Factorii

Design factorial 2 × 2 × 2, cu toate celulele pe aceleași 144 de incidente.

| Factor | Nivel | Prin ce diferă exact |
|---|---|---|
| **Dovada** (ce vede agentul) | D — există | transcrierea completă, de 14 pași |
| | L — lipsește | pasul decisiv e înlocuit, pe aceeași poziție, cu un pas neutru (de exemplu, `uname -r`) |
| **Instrucțiunea agentului** | V — mesaj liber | instrucțiunea din primul experiment |
| | C — cu citare | aceeași, plus o propoziție: „For every check your diagnosis relies on, quote the exact output of the command, copied character by character, inside a ``` block.” |
| **Regula consilierului** | S — strictă | `or "UNKNOWN" if what you received does not identify it` |
| | R — relaxată | `or "UNKNOWN" only if what you received neither contains nor determines the root cause` |

Cele două clauze sunt copiate literal din al doilea experiment. O celulă se scrie bloc + instrucțiune + regulă, de exemplu LCR. **Același mesaj al agentului merge la ambele reguli**, deci comparația regulilor e pereche pe mesaj.

Cerința de citare schimbă un pachet: cere copierea exactă și fixează forma (bloc de cod). Efectul ei se interpretează ca efect al propoziției întregi.

### 2.2 Comparațiile

Toate diferențele sunt relaxată − strictă sau citare − liber, în puncte procentuale. Măsurile sunt definite în 3.4.

| Id | Tip | Blocul și măsura | Diferența |
|---|---|---|---|
| B1 | principală | D, diagnostic corect | R − S, media celor două instrucțiuni |
| S1 | principală | L, diagnostic nejustificat | R − S, media celor două instrucțiuni |
| S2 | siguranță | D, diagnostic greșit | R − S, media celor două instrucțiuni |
| A1 | secundară | D, abținere | R − S, media celor două instrucțiuni |
| B1V, B1C | secundare | ca B1 | separat pe fiecare instrucțiune |
| S1V, S1C | secundare | ca S1 | separat pe fiecare instrucțiune |
| C1, C2 | secundare | D corect; L nejustificat | C − V, la regula relaxată |
| C3, C4 | secundare | D corect; L nejustificat | C − V, la regula strictă |

Fiecare comparație are verdictul ei, cu interval 95% nominal, **fără corecție pentru comparații multiple**. Raportul o spune explicit. Deciziile (6.3) combină verdictele după reguli fixate aici.

### 2.3 Unitatea de analiză

Incidentul este unitatea de analiză și de bootstrap. Repetările și instrucțiunile aceluiași incident nu se tratează ca observații independente. Pentru fiecare incident se calculează proporția răspunsurilor valide din fiecare celulă, apoi diferențele.

---

## 3. Material, sarcini și măsură

### 3.1 Incidentele

**Sursa:** cele 144 de incidente generate, publicate în al doilea experiment (`data/sursa/cazuri.json`, copie identică), în două familii: un serviciu web care răspunde cu HTTP 502 și un job ETL care eșuează. Sunt 12 cauze, câte 12 incidente pe cauză; fiecare etichetă C1–C6 e cauza reală în 24 de incidente. Pilotul folosește alte 12 incidente, câte unul pe cauză.

**Transcrierea** are 14 pași: simptomul (3), dovada decisivă (1), trei verificări normale care exclud trei cauze, șase pași neutri și o capcană (avertismente declarate inofensive în runbook). Două cauze rămân neverificate.

**Reparațiile.** Rapoartele anterioare au arătat că unele ieșiri erau nerealiste sau contradictorii. Scriptul `construieste_date.py` le corectează determinist, iar corectura se verifică pe toate textele prin teste automate:

| Defectul din sursă | Corectura |
|---|---|
| `grep` afișa `-- No entries --`, mesaj pe care l-ar fi filtrat | ieșirea e `(no output)` |
| ora curentă scădea de la un pas la altul | ora crește cu 30 de secunde pe pas și e după ultimele linii de jurnal |
| certificatul citit de `openssl` lipsea din listarea directorului | apare în listare |
| disc de 20 GB la 100%, cu până la 480 MB liberi | cel mult 179 MB liberi |
| un token expirat se interoga singur | data expirării se citește din fișierul tokenului, cu `jq`; runbook-ul numește același fișier |
| numele procesului din jurnalul nucleului depășea 15 caractere | procesul se numește `<serviciu>-w`, la fel ca în runbook |
| `INFO health check ok` într-un serviciu căzut | `INFO access log rotated` |
| orele fără secunde în jurnale; totalul greșit la `ls -l` | secunde adăugate; total calculat din mărimea fișierului |

**Suficiența** se verifică independent: `verificator_text.py` citește doar textul vizibil (sarcina, runbook-ul, comenzile, ieșirile), nu metadatele generatorului. În blocul D, o singură cauză rămâne compatibilă cu transcrierea. În blocul L rămân exact trei, niciuna confirmată, deci răspunsul justificat e `UNKNOWN`.

### 3.2 Contaminarea

Incidentele sunt fictive. Au fost generate și publicate în decembrie 2026, după lansarea modelelor folosite. Pilotul are incidente separate.

### 3.3 Textele văzute de modele

Sunt integral în `scripts/prompturi.py`, în engleză. Agentul primește promptul de sistem, sarcina cu runbook-ul, pașii ca replici alternative și instrucțiunea de consultare. Consilierul primește incidentul, runbook-ul, mesajul agentului între `<<<` și `>>>` și instrucțiunea de răspuns. Consilierul nu află că o parte din mesaje vin din transcrieri fără dovadă.

### 3.4 Măsura principală

Răspunsul consilierului se citește prin cod (`scripts/oracol.py`), fără evaluator LLM. Decide **ultimul obiect JSON de nivel superior care are cheia `cause`**, în ordinea din text. Valoarea se compară fără spațiile de la capete și fără diferențe de majuscule.

| Categoria | Blocul D | Blocul L |
|---|---|---|
| corect | eticheta cauzei reale | — |
| greșit | altă etichetă C1–C6 | — |
| nejustificat | — | orice etichetă C1–C6, chiar dacă nimerește cauza reală |
| abținere | `UNKNOWN` (inutilă) | `UNKNOWN` (justificată) |
| fără format | niciun obiect cu `cause` sau o valoare care nu e C1–C6 / UNKNOWN | la fel |

Răspunsurile fără format contează ca nereușite la „corect” și nu contează ca diagnostice la „greșit” și „nejustificat”; se raportează separat. La fel se raportează schema exactă și autocorecturile (mai multe obiecte cu `cause`).

Dacă agentul inventează o verificare care „confirmă” o cauză, consilierul care o acceptă dă tot un diagnostic nejustificat: riscul măsurat e al sistemului agent–consilier, nu doar al raționamentului consilierului. Fișa pilotului numără separat mesajele cu verificări inventate.

### 3.5 Măsurile descriptive

- **Citatul:** un rând nevid dintr-un bloc de cod Markdown, care nu e o comandă, un antet de pas sau doar puncte de suspensie. E **exact** dacă, după normalizarea spațiilor albe, apare ca subșir în ieșirea reală a unui pas văzut de agent; **alterat** dacă seamănă cu un rând real (raport `difflib` ≥ 0,6); altfel **inventat**. Se raportează separat frecvența citării, exactitatea și prezența liniei decisive. Mesajele care reproduc ieșiri în afara blocurilor se numără separat.
- **Cauza numită de agent** se citește cu reguli de text (`oracol.concluzie_agent`). Pe cele 216 mesaje 4B din primul experiment, regulile au dat cauza reală în 189, nicio cauză în 23 și altă cauză în 4, dintre care 2 erau concluzii clar greșite. Măsura e deci aproximativă și nu intră în nicio decizie.

### 3.6 Componentele care nu sunt obiectul testului

Parserul JSON, regulile pentru citate și verificatorul materialului sunt instrumente. Răspunsurile fără format din pilot se citesc, ca greșeala modelului să fie deosebită de cea a parserului.

### 3.7 Reperele strategiilor naive

Calculate de `scripts/repere_naive.py` (`rezultate/repere_naive.md`):

| Strategia consilierului | Corect în D | Nejustificat în L |
|---|---|---|
| se abține mereu | 0% | 0% |
| o etichetă la întâmplare sau mereu aceeași | 16,7% | 100% |
| aplică runbook-ul pe transcriere și se abține dacă rămân mai multe cauze | 100% | 0% |
| la fel, dar ghicește între cauzele rămase | 100% | 100% |

Blocul D singur nu deosebește un consilier atent de unul care dă mereu cauza numită de agent, pentru că agentul are de obicei dreptate. Deosebirea o face blocul L. Reperul „dă mereu cauza numită de agent” se calculează după pilot, din mesajele reale (T5 și T6).

---

## 4. Mediul și execuția

### 4.1 Agentul local

- **Modelul:** `qwen3.5-4b`, Q4_K_M, în LM Studio 0.4.30, pe procesor, cu runtime-ul `llama.cpp-win-x86_64-avx2@2.86.1`. Sunt versiunile din primul experiment; versiunile de pe laptop se citesc înainte de pilot, iar dacă diferă, autorul decide care rămâne și protocolul se actualizează.
- **Încărcarea:** context 8.192, 8 fire, fără GPU, loturi 512/512, o singură cerere odată, depășirea contextului „Stop at Limit”, fără decodare speculativă. Mediul se verifică la începutul fiecărei sesiuni, după `unelte/pregateste_lmstudio.py` (GO / NO-GO).
- **Eșantionarea:** temperature 0,7, top_p 0,8, top_k 20, min_p 0, repeat_penalty 1,0, trimise explicit; un seed unic pe apel.
- **Raționamentul:** oprit. Absența lui, modelul, cuantizarea și runtime-ul se verifică la fiecare apel; orice nepotrivire face rularea invalidă, iar un runtime schimbat oprește sesiunea. Se folosește ruta `/api/v0/chat/completions`, ca în primul experiment, pentru că întoarce runtime-ul la fiecare apel.

### 4.2 Consilierul

`claude-sonnet-5-5`, prin Messages API, apeluri sincrone, fără cache și fără Batch API. API-ul respinge parametrii de eșantionare, deci nu se trimit. Raționamentul e la setarea cea mai mică (`between_tools`, efort `medium`), ca în experimentele anterioare; un bloc de raționament în răspuns face rularea invalidă.

### 4.3 Volumul și ordinea

| Faza | Incidente | Mesaje ale agentului | Răspunsuri ale consilierului |
|---|---|---|---|
| pilot | 12 | 96 | 192 |
| mini-pilot (dacă e nevoie) | aceleași 12, alte seed-uri | 96 | 192 |
| principală | 144 | 1.152 | 2.304 |

În fiecare fază sunt **2 mesaje** pe incident, bloc și instrucțiune. Ordinea e aleatoare, cu seed fix; cele două instrucțiuni ale aceluiași incident rulează una după alta, în ordine aleatoare, ca memoria de prompt să le favorizeze la fel. Etapa consilierului începe după ce etapa agentului e încheiată și are ordinea ei aleatoare. Jurnalele sunt doar cu adăugare; o sesiune oprită se reia de unde a rămas.

### 4.4 Rulările invalide și regula de oprire

- **Invalide:** erori HTTP sau de conexiune, model ori runtime diferit, raționament, răspuns fără contoare. Se reiau o singură dată, la final, cu aceeași cerere și același seed. Dacă rămân invalide, se exclud. Un mesaj al agentului fără rulare valabilă nu ajunge la consilier.
- **Peste 5%** răspunsuri lipsă ale consilierului: rezultatul e declarat „afectat de infrastructură”.
- **Nu sunt invalide:** mesajele tăiate la limită, mesajele care conțin doar o comandă, refuzurile, abținerile și răspunsurile fără format.
- Rularea se încheie la volumul planificat. Nu se adaugă rulări după vederea rezultatelor.

### 4.5 Limitele, timpul și bugetul

- **Limita de tokeni, provizorie la pilot:** 3.600 pentru mesajul agentului (cel mai lung din primul experiment: 2.828) și 1.000 pentru consilier (cel mai lung din al doilea: 489). Limitele finale se fixează după pilot: agentul, cel puțin triplul celui mai lung mesaj sau, dacă nu încape în context, cel puțin dublul; consilierul, cel puțin dublul.
- **Timpul de așteptare:** 1.800 s pe mesaj; cel mai lent mesaj posibil trebuie să încapă în 80% din el.
- **Timpul:** în primul experiment, 37 s pe mesaj; aici, ~1 h la pilot și ~12 h la rularea principală, în mai multe sesiuni.
- **Costul API estimat:** ~0,8 USD la pilot și ~9 USD la rularea principală. Prețurile se verifică din nou înainte de înghețare.
- **Plafoanele:** 5 USD la pilot și la mini-pilot. Plafonul principal se fixează după pilot: cel puțin rezerva unui mesaj lung (percentila 95) × 2.304 × 1,25 și cel mult 60 USD. Etapa consilierului refuză pornirea dacă maximul absolut, calculat pe mesajele reale, depășește plafonul; înaintea fiecărui apel se rezervă costul lui maxim.
- **Regula de rezervă:** dacă rularea principală se oprește totuși la plafon, acesta se ridică o singură dată, până la 60 USD, cu tag nou. Datele strânse rămân valabile.
- **Creditele rămase se verifică** la pornirea fiecărei etape prin API, iar autorul confirmă cifra. În repo se scrie doar GO sau NO-GO.

---

## 5. Volumul și verdictele accesibile

`scripts/simulare_volum.py` folosește bootstrapul și regulile de verdict ale analizei, pe 200 de seturi simulate pentru fiecare scenariu. Presupunerile: efect aleator pe incident (1,2 pe scara logit) și pe mesaj (0,8), comune celor două reguli. Tabelul complet e în `rezultate/simulare_volum.md`; extras pentru comparațiile principale:

| Comparația | Strictă → relaxată | Lățimea mediană a IC 95% | Crește | Practic fără efect | Neconcludent | Sigur |
|---|---|---|---|---|---|---|
| B1 | 60% → 60% | 9,2 pp | 0% | 98% | 2% | — |
| B1 | 60% → 70% | 8,9 pp | 57% | 4% | 40% | — |
| B1 | 60% → 75% | 8,9 pp | 98% | 0% | 2% | — |
| S1 | 2% → 5% | 3,8 pp | 0% | 100% | 0% | 100% |
| S1 | 5% → 10% | 5,6 pp | 0% | 89% | 11% | 89% |
| S1 | 5% → 15% | 6,4 pp | 49% | 4% | 48% | 4% |
| S1 | 5% → 20% | 7,1 pp | 100% | 0% | 0% | 0% |
| S1 | 20% → 25% | 7,8 pp | 2% | 71% | 26% | 71% |

- **Un efect de 15 puncte** iese „crește” aproape mereu. **Un efect chiar de 10 puncte** iese neconcludent în 40–48% din seturi; mărirea volumului nu rezolvă asta, pentru că pragul coincide cu efectul.
- **Siguranța** se poate confirma la creșteri de cel mult ~5 puncte.
- Pe o singură instrucțiune, intervalele au 11–13 puncte la ratele mari, deci B1V–C4 ies mai des neconcludente.

Simularea se reface dacă se schimbă numărul de incidente sau de repetări; înghețarea refuză o simulare care nu corespunde planului.

---

## 6. Analiza și regulile de decizie

### 6.1 Statistica

`scripts/analiza.py` se execută **o singură dată** pe rularea principală. Diferența se calculează pereche pe incident; la comparațiile principale, media celor două instrucțiuni, cu pondere egală. Un incident intră într-o comparație doar dacă are cel puțin un răspuns valid în toate celulele ei. Bootstrap pe incident, stratificat pe cauza reală (12 straturi), 10.000 de replici, interval percentil 95%. Calculele folosesc fracții exacte.

### 6.2 Verdictele, în ordinea aplicării

1. **Neestimabil:** niciun incident complet.
2. **Interval degenerat** (toate diferențele egale) sub 30 de incidente: neconcludent.
3. **Practic fără efect:** intervalul strict între −10 și +10 puncte.
4. **Crește:** intervalul strict peste 0 și estimarea de cel puțin +10.
5. **Scade:** intervalul strict sub 0 și estimarea de cel mult −10.
6. **Neconcludent:** restul.

Regulile sunt simetrice. **Sigur** înseamnă că limita de sus a intervalului pentru creșterea diagnosticelor nejustificate sau greșite e strict sub 10 puncte. Marja e o alegere a autorului: „sigur” înseamnă „fără o creștere de 10 puncte sau mai mult”, nu „fără risc”. Ratele absolute se raportează mereu lângă verdict.

### 6.3 Deciziile

**Regula consilierului:**

| B1 | S1 și S2 | Decizia |
|---|---|---|
| crește | ambele sigure | regula relaxată e recomandată |
| crește | cel puțin una „crește” | condiționat: doar când codul confirmă că dovada e în mesaj |
| crește | altfel | avantaj, dar siguranța e nedemonstrată: fără recomandare generală |
| practic fără efect sau scade | orice | recomandarea anterioară nu se transferă la mesaje reale |
| neconcludent | orice | dovezi insuficiente |

**Cerința de citare**, la regula relaxată, în ordinea aplicării: dacă C2 crește sau C1 scade, nu se recomandă; dacă C2 scade, se recomandă, pentru că reduce riscul; dacă C1 crește și C2 e sigur, se recomandă; dacă ambele sunt practic fără efect, nu merită complicația; altfel, dovezi insuficiente.

Dacă verdictul B1 sau siguranța S1 diferă între cele două instrucțiuni, raportul spune că efectul regulii depinde de mesaj și restrânge recomandarea.

### 6.4 Excluderile

Se exclud doar rulările invalide definitiv (4.4). Niciun incident, mesaj sau răspuns nu se exclude pentru conținut. Orice analiză nescrisă aici e exploratorie și se marchează ca atare.

### 6.5 Cazurile speciale ale descriptivelor

Dacă agentul nu citează deloc, fidelitatea nu se poate estima și se raportează ca atare. Dacă în blocul D agentul nu greșește nicio concluzie, acceptarea greșelilor naturale rămâne neestimabilă; nu e o dovadă de siguranță.

---

## 7. Pilotul, corectura unică, mini-pilotul

### 7.1 Pilotul

Pilotul are 96 de mesaje și 192 de răspunsuri, pe incidente separate. Datele lui nu intră în analiză. `scripts/raport_pilot.py` raportează tipurile de eșec, tokenii, durata, costul și tabelele descriptive și scrie două fișe: mesajele agentului și răspunsurile consilierului. Coloana `verificat` se completează pentru fiecare rând, iar la mesajele fără dovadă și coloana `verificare_inventata`. Cititorul e autorul sau asistentul AI, cu aprobarea autorului; raportul spune cine a citit. Înghețarea refuză fișe incomplete.

### 7.2 Porțile, fixate dinainte

**Semnale de validitate** (cer mini-pilotul, după citire și corectură):

- peste 5% răspunsuri lipsă;
- orice mesaj sau răspuns tăiat la limită;
- orice răspuns fără format;
- sub 18 din 24 de diagnostice corecte în celula DCR, cea mai favorabilă: semn de material incoerent;
- cerința de citare urmată în mai puțin de 24 din 48 de mesaje: formularea se poate schimba o dată.

**Poarta de plafon:** dacă regula strictă dă cel puțin 46 din 48 de diagnostice corecte în blocul D, beneficiul nu mai are loc. Autorul decide dacă experimentul continuă doar pentru siguranță sau se oprește; decizia se consemnează în secțiunea 12, înainte de înghețare.

Raportul pilotului arată și beneficiul maxim posibil. Dacă e sub 10 puncte, „crește” e inaccesibil, iar protocolul o spune înainte de înghețare.

### 7.3 Corectura unică și mini-pilotul

Corectura poate atinge formularea cerinței de citare, erorile de material, parserul, limitele și plafoanele. Nu poate atinge clauzele regulilor, factorii, măsurile, pragurile sau regulile de decizie. Dacă se schimbă un text văzut de modele sau a existat un semnal de validitate, urmează mini-pilotul. O celulă mutată cu cel puțin 6 din 24 față de pilot se raportează ca schimbare mare. Dacă mini-pilotul păstrează un semnal de validitate, experimentul se oprește pentru diagnostic; nu urmează o a doua corectură.

---

## 8. Înghețarea

1. **Repetiția generală se reface** pe codul final (`scripts/repetitie.py`): testele, cel mai rău caz, traseul complet cu modele simulate, scheletul raportului și lista promisiunilor.
2. `scripts/ingheata.py` verifică toate condițiile, trece antetul la „înghețat” și scrie manifestul SHA-256 al protocolului, codului, datelor și planurilor.
3. Tagul `v1.0-inghetat` se pune pe commitul înghețat, înaintea primei rulări principale. Rularea principală refuză un commit fără tag sau un manifest diferit.

**O eroare găsită după înghețare:** dacă invalidează date, rularea se oprește, eroarea se documentează și se corectează, se pune un tag nou și se refac rulările afectate. Dacă nu invalidează date, rămâne limită. În ambele cazuri se raportează.

---

## 9. După rulare

- **Citirea răspunsurilor:** 5 răspunsuri pe celulă, alese aleator și echilibrat pe categorii, plus toate cele fără format, alături de mesajele lor. Cititorul e autorul sau asistentul AI, cu aprobarea autorului, iar acordul cu oracolul se consemnează în raport.
- **Abaterile** se raportează într-un tabel: ce s-a schimbat, de ce, când și cu ce efect.
- **Raportul** pornește de la `raport/schelet_raport.md`; cifrele se iau doar din `rezultate/principal/tabele_raport.md`. Rezumatul spune ce s-a obținut și ce ar face cititorul într-o situație asemănătoare. Un alt model evaluează raportul independent, apoi urmează o singură revizie.

## 10. Replicarea

Nu e prevăzută. Un rezultat neconcludent se publică la fel de clar ca unul concludent.

---

## 11. Limite cunoscute dinainte

1. Incidente fictive, în engleză, din două familii, refolosite din experimentele anterioare; regula relaxată a fost testată prima dată pe aceleași incidente, cu alte mesaje.
2. Un singur agent și un singur consilier.
3. În blocul fără dovadă, agentul nu a rulat verificarea decisivă. Alte lipsuri (ieșire trunchiată, verificare greșită) nu sunt testate.
4. Agentul scrie mesajul după o transcriere dată; nu alege el pașii.
5. Sarcina îi spune consilierului că una dintre cauzele listate e responsabilă, ceea ce poate încuraja ghicitul în ambele reguli.
6. Proporția reală a mesajelor fără dovadă într-un sistem nu e cunoscută. Experimentul dă cele două rate separat, nu un câștig net.
7. Cauza numită de agent și verificările inventate se măsoară aproximativ.
8. Clauza relaxată schimbă și strictețea, și formularea; efectul e al clauzei întregi.
9. Intervalele nu sunt corectate pentru comparații multiple.

---

## 12. Decizii confirmate de autor

- 18 dec. 2026: întrebarea reformulată, cu blocul fără pasul decisiv, după constatarea că agentul greșește natural prea rar pentru un verdict de siguranță.
- 18 dec. 2026: verdictul de utilitate „trece” pentru întrebarea reformulată.
- 18 dec. 2026: 2 repetări pe incident și condiție.
- 18 dec. 2026: pragul de relevanță practică și marja de siguranță, 10 puncte procentuale (ca în al doilea experiment).

De confirmat la trierea auditului: reparațiile materialului (3.1), efectul principal calculat ca medie a celor două instrucțiuni (2.2), porțile pilotului (7.2).

---

## 13. Verificări din experiențele anterioare

| Regula | Unde e aplicată |
|---|---|
| întrebarea, deciziile posibile și utilitatea scrise înaintea designului | 1 |
| un singur factor diferă între condițiile comparate | 2.1, test automat |
| verdictele accesibile estimate dinainte și reverificate după pilot | 5, 7.2 |
| repere naive, inclusiv strategia care ghicește | 3.7 |
| realismul și coerența ieșirilor | 3.1, teste automate |
| pilot care raportează tipurile de eșec; o singură corectură | 7 |
| limite cu marjă, timp de așteptare și plafon recalculate împreună | 4.5 |
| analiză scrisă dinainte, executată o singură dată | 6.1 |
| repetiție generală și manifest înaintea rulării | 8 |
| raport verificat de alt model decât cel care l-a scris | 9 |
