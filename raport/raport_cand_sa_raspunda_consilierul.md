---
title: "Când să răspundă consilierul?"
subtitle: "Un experiment preînregistrat despre regula de abținere a unui consilier Claude, pe mesaje scrise de un agent local mic, cu și fără dovada decisivă"
author: "Ovidiu Boticiu"
date: "20 decembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Rezumat

**Obiectiv.** Un agent AI mic, care rulează pe un laptop, poate cere ajutor unui model mare din cloud, care vede doar mesajul agentului. Cu o regulă prea strictă, modelul mare răspunde „nu știu” deși dovada există; cu una prea permisivă, poate numi o cauză fără dovadă. În experimentul anterior al autorului, *De ce se abține consilierul?*, o regulă mai permisivă a ajutat pe mesaje scrise prin cod, care conțineau mereu dovada. Ajută ea și când scrie un agent mic real, iar dovada uneori lipsește, fără să crească diagnosticele nejustificate peste o marjă de 10 puncte procentuale (pp) stabilită dinainte?

**Metodă.** Un model local (Qwen3.5 4B) a primit pașii de investigație a 144 de incidente informatice fictive și a scris 1.152 de mesaje către consilier (Claude Sonnet 5.5). În jumătate dintre investigații exista dovada decisivă; în rest lipsea, iar răspunsul justificat era „nu știu”. Jumătate dintre mesaje au fost libere, jumătate cu cerința de a cita exact ieșirile comenzilor. Fiecare mesaj a primit un răspuns cu regula strictă și unul cu cea permisivă. Regulile de decizie au fost fixate înainte de rulare.

**Rezultate.** Când dovada exista, regula permisivă a ridicat diagnosticele corecte de la 63,5% la 79,0% (+15,5 pp, IC 95% [12,5; 18,4]; **crește**). Când lipsea, diagnosticele nejustificate au crescut de la 8 la 17 din 576 (de la 1,4% la 3,0%; +1,6 pp [0,7; 2,6]): o creștere mică, sub marjă (**practic fără efect**). Cu mesajul liber, ratele au fost 84,4% și 4,9%. Cu regula permisivă, cerința de citare a redus diagnosticele corecte la 73,6% (−10,8 pp [−17,4; −4,5]; **scade**), dar și pe cele nejustificate, la 1,0%, sub pragul de relevanță. Cu ea, agentul trimitea mai des un singur rând cu o comandă, iar consilierul se abținea; nu știm cât din scădere se explică astfel. Toate cele 17 mesaje care au dus la diagnostice nejustificate au fost etichetate, la o citire deschisă, ca având verificări inventate de agent.

**Concluzie.** Într-o situație asemănătoare, folosește regula permisivă testată, cu mesaj liber: consilierul răspunde „nu știu” doar dacă mesajul nici nu conține, nici nu determină cauza. Nu cere citarea exactă în forma testată, decât dacă diagnosticele nejustificate te costă mult mai mult decât abținerile. Verifică diagnosticul înainte de reparație: consilierul nu vede jurnalul și uneori alege o cauză deși scrie că mai rămân două. Limitele: o singură pereche de modele, incidente generate, în engleză.

**Cuvinte-cheie:** agenți locali; consilier; abținere; dovezi lipsă; verificări inventate; preînregistrare.

\clearpage

\Needspace{6\baselineskip}

## Abstract

**Background.** A small AI agent on a laptop can ask a large cloud model for help; the large model sees only the agent's message and the runbook. Too strict an abstention rule yields needless "unknown" answers; too permissive a rule, causes named without evidence. In the author's previous experiment (*De ce se abține consilierul?*, "Why does the advisor abstain?"), a more permissive rule helped on code-built messages that always contained the evidence.

**Question.** Did the permissive rule improve accuracy when a real small agent had the decisive evidence, while keeping the increase in unsupported diagnoses below a prespecified 10-percentage-point margin when the evidence was missing?

**Design.** A local model (Qwen3.5 4B) was given the investigation steps of 144 fictional IT incidents and wrote 1,152 messages to an advisor (Claude Sonnet 5.5). Half of the investigations contained the decisive evidence; in the rest it was missing and the justified answer was "unknown". Half of the messages were free-form, half had to quote outputs exactly; each got an answer under both rules. The protocol was preregistered, audited by separate AI tools (not human peer review) and frozen before the main run; pilot data were excluded.

**Results.** With the evidence present, the permissive rule raised correct diagnoses from 63.5% to 79.0% (+15.5 pp, 95% CI 12.5 to 18.4; **increases**). With it missing, unsupported diagnoses rose from 8/576 to 17/576 (1.4% to 3.0%; +1.6 pp, 0.7 to 2.6), a small increase within the margin (**practically no effect**). With free-form messages the rates were 84.4% and 4.9%. Under the permissive rule, the quoting requirement lowered correct diagnoses to 73.6% (−10.8 pp, −17.4 to −4.5; **decreases**) and unsupported ones to 1.0%, the latter below the relevance threshold. The agent then more often sent a single command line; how much this explains is unknown. In an unblinded reading, all 17 messages that led to unsupported diagnoses were labelled as containing checks invented by the agent.

**Conclusion.** In a similar setup, use the tested permissive rule with free-form messages: the advisor answers "unknown" only if the message neither contains nor determines the cause. Do not require exact quoting in the tested form, unless unsupported diagnoses cost far more than abstentions. Verify the diagnosis before acting: the advisor does not see the log and sometimes picks a cause while stating that two remain. Limits: one pair of models, generated incidents in English.

**Keywords:** local agents; advisor models; abstention; missing evidence; fabricated checks; preregistration.

\clearpage

## 1. Introducere

Un agent care rulează local, pe un model mic, poate investiga o problemă și, când i se termină pașii, poate cere sfat unui model mare din cloud. Consilierul nu vede ce a făcut agentul; vede doar mesajul primit. De aceea contează regula după care are voie să spună „nu știu”.

Experimentul continuă două experimente ale autorului, ambele cu incidente fictive de același tip:

- *Ce trimite modelul mic consilierului?* [1], numit mai departe **primul experiment**. Agentul Qwen3.5 4B a scris mesaje libere, iar consilierul Claude Sonnet 5.5 a găsit cauza în 62,5% din răspunsuri. S-a abținut în 80 din 216, deși dovada era în investigația agentului.
- *De ce se abține consilierul?* [2], numit **experimentul anterior**. Pe mesaje scrise prin cod, cu dovada mereu prezentă, o regulă de abținere mai permisivă a crescut diagnosticele corecte de la 81,9% la 94,1%. Raportul a recomandat-o, dar a notat că nu se știe ce face consilierul când mesajele vin de la un agent real sau când dovada lipsește.

Aici se confruntă două costuri opuse. O abținere inutilă înseamnă o tură în plus sau un agent blocat. Un diagnostic nejustificat poate trimite pe cineva să repare altceva decât s-a stricat. Experimentul le măsoară pe amândouă, pe aceleași incidente.

## 2. Întrebarea

**Întrebarea preînregistrată.** Când mesajul e scris de un agent local mic real, regula relaxată îl face pe consilier să se abțină mai rar dacă dovada există, fără să-l facă să dea diagnostice nejustificate dacă dovada lipsește?

**Ipotezele:**

- *principale (confirmatorii):* când dovada există, regula relaxată crește rata diagnosticelor corecte; când dovada lipsește, nu crește cu 10 puncte procentuale (pp) sau mai mult rata diagnosticelor nejustificate;
- *secundare (confirmatorii):* cerința ca agentul să citeze exact ieșirile comenzilor schimbă cele două rate;
- *descriptive:* cât de des și cât de fidel citează agentul, cât de des dă consilierul aceeași cauză cu agentul și ce face cu greșelile naturale ale acestuia.

\Needspace{18\baselineskip}

**Decizia practică,** fixată înainte de date:

| Rezultatul | Decizia |
|--------------------------------------------------------|--------------------------------------------|
| Regula relaxată crește diagnosticele corecte, iar o creștere de 10 pp a celor nejustificate sau greșite e exclusă | se recomandă, pentru condițiile testate |
| Crește diagnosticele corecte, iar un risc primește verdictul formal „crește” | nu se recomandă; riscul se numește |
| Crește diagnosticele corecte, iar riscul rămâne neclar | nicio recomandare |
| Nu se confirmă un avantaj de mărimea stabilită | recomandarea din experimentul anterior nu se extinde la mesaje reale |
| Cerința de citare aduce un câștig clar, fără o pierdere relevantă | se recomandă și cerința de citare |

**Ce știa autorul dinainte.** Rezultatele celor două experimente anterioare. Rezultatul considerat cel mai probabil, scris în protocol: regula relaxată ajută când dovada există și crește puțin diagnosticele nejustificate când lipsește.

**De ce o condiție fără dovadă.** Planul inițial măsura riscul pe greșelile naturale ale agentului. Mesajele din primul experiment, recitite înainte de design, au arătat că agentul trage rar o concluzie greșită: clar în 2 mesaje din 216. La această rată, siguranța nu se putea estima. Când dovada lipsește, în schimb, orice diagnostic e nejustificat, deci fiecare mesaj spune ceva despre risc.

**Ce nu testează experimentul:** alți agenți, alți consilieri, alte limbi sau incidente reale; calitatea sfatului; comparația cu trimiterea automată a întregii investigații.

## 3. Context și literatură

Lucrările apropiate au fost găsite printr-o căutare țintită, nu printr-o revizuire sistematică, completată de o a doua opinie cerută altui instrument AI (ChatGPT). Pentru condiția fără dovadă s-au făcut două căutări suplimentare înainte de protocol.

- **Regula de abținere.** Ficsor și Abonyi [3] au arătat că o regulă strictă poate face un model să respingă rezultate corecte; formularea permisivă testată aici vine din aceeași idee. Ling și colab. [4] arată că simpla prezență a opțiunii „Unknown” poate schimba abținerea. TelemetrySuffBench [5] măsoară când datele unui agent ajung pentru a identifica originea unei erori.
- **Mesajele greșite între agenți.** Gong și colab. [6] găsesc că un mesaj greșit poate schimba un răspuns altfel corect în până la 32% din cazuri. Cao și Dou [7] propun un cadru care urmărește cum se transmit afirmațiile nesusținute între agenți. Zhu și colab. [8] studiază cum decide un sistem cu mai mulți agenți dacă abținerea unuia arată o sarcină fără răspuns.
- **Fidelitatea citatelor.** Signé și colab. [9] arată că modelele generează adesea citate care nu apar literal în sursă și propun constrângerea generării.

**Golul acoperit.** În lucrările găsite nu apare un studiu care să varieze regula de abținere a receptorului pe mesajele unui model mic real și să măsoare separat abținerea inutilă și diagnosticul nejustificat.

## 4. Metodă

### 4.1 Design

\Needspace{20\baselineskip}

Design factorial 2 × 2 × 2, cu toate combinațiile pe aceleași 144 de incidente:

| Factorul | Nivelul | Prin ce diferă |
|---------------------------|--------------------|-----------------------------------------------------|
| Dovada, în ce vede agentul | D — există | investigația completă, de 14 pași |
| | L — lipsește | pasul decisiv e înlocuit, pe aceeași poziție, cu unul neutru |
| Instrucțiunea agentului | V — mesaj liber | instrucțiunea din primul experiment |
| | C — cu citare | aceeași, plus cerința de a copia exact, în blocuri de cod, ieșirile pe care se bazează diagnosticul |
| Regula consilierului | S — strictă | `or "UNKNOWN" if what you received does not identify it` |
| | R — relaxată | `or "UNKNOWN" only if what you received neither contains nor determines the root cause` |

O combinație se scrie cu trei litere; de exemplu, LCR înseamnă dovadă lipsă, cu citare, regula relaxată. Cele două reguli sunt copiate literal din experimentul anterior. **Același mesaj al agentului primește ambele reguli,** deci comparația lor e pereche pe mesaj. Pentru fiecare incident, dovadă și instrucțiune, agentul a scris 2 mesaje, cu seed-uri diferite.

\Needspace{20\baselineskip}

**Unitatea de analiză e incidentul.** Comparațiile, ca diferențe X − Y:

| Id | Tip | Măsura | Diferența |
|------------------------|---------------|---------------------------|----------------------------------|
| B1 | principală | D, diagnostic corect | relaxată − strictă |
| S1 | principală | L, diagnostic nejustificat | relaxată − strictă |
| S2 | siguranță | D, diagnostic greșit | relaxată − strictă |
| A1 | secundară | D, abținere | relaxată − strictă |
| B1V, B1C, S1V, S1C, S2V, S2C | secundare | ca B1, S1, S2 | separat pentru mesajul liber (V) și cel cu citare (C) |
| C1, C2, C5 | secundare | D corect; L nejustificat; D greșit | citare − liber, la regula relaxată |
| C3, C4 | secundare | D corect; L nejustificat | citare − liber, la regula strictă |
| I1–I3 | descriptive | D corect; L nejustificat; D greșit | efectul regulii la citare minus efectul la mesajul liber |

B1, S1, S2 și A1 sunt medii, cu pondere egală, ale celor două instrucțiuni.

### 4.2 Material

**Incidentele** sunt cele 144 publicate în experimentul anterior: un serviciu web care răspunde cu HTTP 502 (familia W) și un job nocturn de încărcare a datelor care eșuează (familia J). Sunt 12 cauze, câte 12 incidente pe cauză. Fiecare incident are un ghid de diagnostic cu șase cauze posibile (C1–C6) și câte un criteriu verificabil pentru fiecare. Pilotul a folosit alte 12 incidente.

**Investigația** are 14 pași: 3 arată simptomul, unul conține dovada decisivă, 3 exclud câte o cauză, 6 sunt neutri și unul arată avertismente pe care ghidul le declară inofensive. Două cauze rămân neverificate. Când dovada lipsește, rămân deci exact trei cauze posibile, niciuna confirmată.

**Reparațiile.** Rapoartele anterioare semnalaseră ieșiri nerealiste. Înainte de rulare, ele au fost corectate prin cod: ore care mergeau înapoi, un disc plin cu prea mult spațiu liber, nume de procese prea lungi, comenzi cu ieșiri prescurtate și altele (lista e în protocol, 3.1). Ieșirile rămân generate, nu capturate de pe un sistem real.

**Suficiența** a fost verificată prin cod, citind doar textul vizibil: când dovada există, o singură cauză e compatibilă cu investigația; când lipsește, trei. Textul incidentului spune că exact o cauză e responsabilă. Răspunsul justificat rămâne totuși „nu știu”, pentru că nimic nu arată care dintre cele trei e. Asta nu înseamnă că cele trei sunt la fel de probabile.

**Contaminarea.** Incidentele sunt fictive și au fost publicate în decembrie 2026, după lansarea modelelor folosite.

### 4.3 Agentul și uneltele

Agentul primește investigația deja făcută, ca o conversație cu comenzi și ieșiri, apoi instrucțiunea de a scrie un mesaj către un expert care nu vede conversația. Nu alege el pașii și nu rulează comenzi. Consilierul primește incidentul, ghidul și mesajul agentului și răspunde o singură dată, fără unelte. El nu află că o parte din mesaje vin din investigații fără dovadă.

### 4.4 Textele văzute de modele

Toate textele sunt în engleză (`scripts/prompturi.py`) și apar în Anexa A. Consilierul trebuie să întoarcă un obiect JSON cu `cause` (C1–C6 sau `UNKNOWN`) și `advice` (una sau două propoziții pentru agent).

### 4.5 Măsuri și oracol

\Needspace{16\baselineskip}

Răspunsul consilierului e clasificat de un program determinist, numit **oracol** (`scripts/oracol.py`), fără alt model ca evaluator. Decide ultimul obiect JSON care are cheia `cause`:

| Categoria | Dovada există (D) | Dovada lipsește (L) |
|-----------------------|------------------------------|-----------------------------------------------|
| corect | cauza reală | — |
| greșit | altă cauză | — |
| nejustificat | — | orice cauză, chiar dacă o nimerește pe cea reală |
| abținere | `UNKNOWN` | `UNKNOWN`, răspunsul justificat |
| fără format | niciun obiect valid | niciun obiect valid |

Dacă agentul inventează o verificare, iar consilierul o crede, rezultatul se numără tot ca diagnostic nejustificat. **Riscul măsurat e al întregului sistem,** nu doar al raționamentului consilierului. La fel, dacă agentul omite dovada, o abținere poate fi prudentă, deși dovada exista în investigație.

\Needspace{16\baselineskip}

**Reperele strategiilor naive** arată ce ar obține un consilier care nu citește atent:

| Strategia consilierului | Corect în D | Nejustificat în L |
|-----------------------------------------------------|---------------------|--------------------------|
| se abține mereu | 0% | 0% |
| dă o etichetă la întâmplare | 16,7% | 100% |
| repetă cauza numită de agent: mesaj liber | 81,9% | 34,4% |
| repetă cauza numită de agent: cu citare | 69,4% | 23,3% |
| aplică ghidul pe investigație și se abține dacă rămân mai multe cauze | 100% | 0% |

Rândurile cu repetarea agentului sunt calculate din mesajele reale, cu o regulă de text aproximativă (5.6).

**Măsurile descriptive.** Un citat e *regăsit* dacă apare în ieșirea reală a unui pas văzut de agent, după normalizarea spațiilor. Altfel e *alterat* (seamănă cu un rând real), *comandă nerulată* sau *neregăsit*. O **verificare inventată** înseamnă că mesajul pretinde o observație nefăcută sau atribuie unei verificări un rezultat nesusținut.

\clearpage

### 4.6 Modele și mediul de rulare

| Element | Valoare |
|-----------------------------|-----------------------------------------------------------------------|
| Agentul | `qwen3.5-4b` (lmstudio-community), cuantizare Q4_K_M; modelul, cuantizarea și runtime-ul au fost citite la fiecare apel: identice în toate cele 1.152 |
| Aplicația | LM Studio 0.4.30 (declarată de autor), runtime `llama.cpp-win-x86_64-avx2` 2.86.1 (citit), ruta `/api/v0/chat/completions` |
| Încărcarea | context 8.192 (citit); declarate de autor la fiecare sesiune: 8 fire, fără GPU, loturi 512/512, o cerere odată, „Stop at Limit”, fără decodare speculativă |
| Eșantionarea | temperature 0,7; top_p 0,8; top_k 20; min_p 0; repeat_penalty 1,0; seed unic pe apel |
| Raționamentul agentului | oprit și verificat la fiecare apel |
| Limita agentului | 4.400 de tokeni, peste triplul celui mai lung mesaj terminat din pilot (1.440) |
| Consilierul | `claude-sonnet-5-5`, Messages API; raționament la setarea minimă (`between_tools`, efort `medium`), niciun bloc de raționament în răspunsuri; fără parametri de eșantionare |
| Limita consilierului | 1.000 de tokeni; cel mai lung răspuns a avut 413 |
| Hardware | laptop Acer Aspire Lite 15, Ryzen 7 5825U, 32 GB RAM; Windows 11, Python 3.14.6. Consilierul rulează pe serverele Anthropic |
| Datele | pilot și mini-pilot: 18 decembrie 2026; agentul: 19–20 decembrie; consilierul și analiza: 20 decembrie |

### 4.7 Analiza și regulile de decizie

Analiza a fost scrisă și înghețată înainte de date. Diferențele se calculează întâi pe incident. Intervalele de încredere (IC 95%) vin din bootstrap pe incidente, stratificat pe cele 12 cauze, cu 10.000 de replici și seed 59301. Sunt **nominale, fără corecție pentru comparații multiple**.

**Verdictele,** cu pragul de 10 pp, în ordinea aplicării:

1. *neestimabil:* niciun incident complet;
2. dacă toate diferențele pe incident sunt zero, se folosește o limită exactă (±2,5 pp la 144 de incidente), apoi regulile de mai jos;
3. orice alt interval cu capete egale: *neconcludent*;
4. *practic fără efect:* intervalul e strict între −10 și +10 pp;
5. *crește:* intervalul e strict peste 0, iar estimarea e de cel puțin +10 pp;
6. *scade:* simetric;
7. *neconcludent:* restul.

„Creștere de 10 pp exclusă” înseamnă că limita de sus a intervalului e sub +10 pp. Nu înseamnă „fără risc”.

**Deciziile** se iau separat pentru mesajul liber, pentru cel cu citare și pentru amestecul lor. Regula relaxată se recomandă doar dacă diagnosticele corecte cresc și dacă o creștere de 10 pp e exclusă atât la cele nejustificate, cât și la cele greșite. Cerința de citare se recomandă doar dacă aduce un câștig clar și niciuna dintre cele trei măsuri ale ei nu se poate înrăutăți cu 10 pp. Dacă aduce doar pagubă, nu se recomandă.

### 4.8 Volumul și verdictele accesibile

O simulare făcută înainte de pilot, cu aceleași reguli, a arătat că la 144 de incidente și 2 mesaje un efect real de 15 pp iese „crește” în 98% din seturi, iar unul de exact 10 pp, în 57%. O creștere a riscului de la 2% la 5% lasă o creștere de 10 pp exclusă în toate seturile; una de la 5% la 15%, doar în 4%. Simularea, refăcută cu ratele pilotului, a arătat că verdictele rămân accesibile. Ea nu acoperă comparațiile despre citare și nici deciziile comune.

## 5. Desfășurare și integritate

### 5.1 Audit

Auditul unic s-a făcut pe commitul `408c69d` (18 decembrie 2026), înainte de orice rulare, de două instrumente AI separate: **Codex** pentru cod și execuție, **ChatGPT** pentru design și măsură. Constatările principale au fost reproduse pe cod înainte de corectură, iar autorul a aprobat trierea (`raport/triere_audit_408c69d.md`). Cele mai importante pentru interpretare:

- deciziile se iau separat pe fiecare instrucțiune, ca media să nu ascundă un risc;
- cerința de citare se judecă după aceleași praguri în ambele sensuri;
- o recomandare condiționată de un filtru netestat a fost scoasă;
- diagnosticul nejustificat e descris ca risc al sistemului, nu ca vină a consilierului;
- ieșirile prescurtate sau nerealiste au fost înlocuite.

Codex a găsit erori care puteau pierde răspunsuri plătite sau amesteca fazele; au fost corectate și acoperite de teste automate. Costul maxim rămâne o estimare prudentă, nu o garanție.

### 5.2 Pilotul, corectura și mini-pilotul

**Pilotul** a avut 96 de mesaje, 94 valide, și 188 de răspunsuri. Un mesaj a fost tăiat la limită. A urmat **corectura unică** prevăzută de protocol (`raport/corectura_dupa_pilot.md`):

- la citirea pilotului, în 20 din cele 47 de mesaje cu citare agentul pusese tot mesajul într-un bloc de cod, așa că în cerință a intrat fraza „Put only the copied output inside the block; write the rest of your message outside it.”;
- măsurarea citatelor și regula care extrage cauza numită de agent au fost corectate;
- două mesaje fuseseră invalidate din cauza unui marcaj de raționament scris de model ca text; asemenea mesaje rămân de atunci valide;
- limita agentului a crescut de la 3.600 la 4.400 de tokeni;
- s-a adăugat citirea descriptivă a verificărilor inventate, pentru că toate cele 6 diagnostice nejustificate din pilot veneau din asemenea mesaje.

**Mini-pilotul,** pe aceleași incidente și cu alte seed-uri, a avut toate cele 96 de mesaje și 192 de răspunsuri valide. Au rămas două semnale: 3 mesaje tăiate și citate în blocuri doar în 7 din 24 de mesaje fără dovadă (minimul cerut: 12). Unul dintre cele 7 era de fapt o comandă, numărată greșit de program, deci rămân 6. Citirea a arătat că semnalele vin în principal din comportamentul modelului, iar autorul a decis continuarea (`raport/decizia_dupa_minipilot.md`). **Rularea principală a depins de această decizie.** Regulile consilierului, măsurile principale, pragurile și regulile de decizie nu s-au schimbat după pilot.

### 5.3 Înghețarea

Protocolul, codul, incidentele și planurile au fost înghețate pe 18 decembrie 2026: commitul `4736c2a`, tagul `v1.0-inghetat` și manifestul SHA-256 (`scripts/SHA256SUMS`, amprenta `a29071b9…`), care arată dacă un fișier s-a schimbat. Rularea principală a verificat tagul și manifestul la pornire.

\Needspace{12\baselineskip}

### 5.4 Fluxul rulărilor

| Faza | Etapa | Planificate | Valide | Reluate | Durata sesiunilor | Cost |
|---------------|--------------|---------------|-----------|------------|-------------------|-------------|
| Pilot | agent | 96 | 94 | 2 | 1 h 11 min | — |
| | consilier | 188 | 188 | 0 | 7 min | 0,74 USD |
| Mini-pilot | agent | 96 | 96 | 0 | 1 h 15 min | — |
| | consilier | 192 | 192 | 0 | 7 min | 0,81 USD |
| Principală | agent | 1.152 | 1.152 | 0 | 15 h 4 min | — |
| | consilier | 2.304 | 2.304 | 1 | 1 h 46 min | 9,54 USD |

În rularea principală, agentul a lucrat în trei sesiuni (626, 444 și 82 de mesaje), cu aceleași versiuni și setări. Un apel către consilier s-a întrerupt din cauza rețelei și a reușit la reluarea prevăzută de protocol; costul lui incert, 0,013 USD, e inclus în total. Niciun răspuns nu a fost exclus. Consilierul a folosit 2.645.452 de tokeni la intrare și 424.055 la ieșire.

### 5.5 Controlul analizei

Analiza oficială a rulat o singură dată, pe 20 decembrie 2026, după urcarea datelor în repo (commitul `98f7413`). A rulat-o Claude, în mediul lui de lucru. Reproducerea imediată a dat fișiere identice octet cu octet, dar în același mediu, deci nu e o certificare independentă.

Cifrele care nu sunt în tabelele analizei vin din `raport/calcule_raport.py`, scris după vederea rezultatelor. În raport sunt marcate ca exploratorii sau descriptive.

### 5.6 Citirea răspunsurilor

Eșantionul fixat în protocol a cuprins 5 răspunsuri pe combinație, toate cele fără format și toate răspunsurile la mesajele alese pentru verificările inventate: în total **146 de răspunsuri și 88 de mesaje**. Le-a citit **Claude, cu aprobarea autorului**, prevăzută de protocol. Nu e o citire umană independentă. La 8 mesaje foarte lungi, cele mai multe în buclă, s-au citit începutul, sfârșitul și pasajele despre verificări.

- **Oracolul** a clasificat corect toate cele 146 de răspunsuri. Singurul răspuns fără format conține `UNKNOWN`, dar ghilimele neprotejate fac JSON-ul invalid.
- **Regula care extrage cauza numită de agent** a greșit la 9 din 88 de mesaje (la mini-pilot, la 11 din 96). Eșantionul e selectat, deci cifra nu estimează eroarea pe toate mesajele. Tabelele care o folosesc sunt aproximative și nu intră în nicio decizie.

### 5.7 Abateri de la protocol

Protocolul, codul și materialul nu s-au schimbat după înghețare. Există însă o **abatere de raportare**: protocolul prevede că cifrele raportului vin din tabelele analizei oficiale, iar raportul folosește și calcule făcute după vederea rezultatelor.

| Ce s-a adăugat | Când și de ce | Efect |
|-----------------------------------------|-------------------------|----------------------------------|
| Calcule din jurnale și fișe în afara tabelelor oficiale (`raport/calcule_raport.py`): mesajele cu o singură comandă, mesajele tăiate, perechile, comparația istorică | după analiza oficială, pentru a descrie rezultatele | niciun verdict și nicio decizie nu s-au schimbat; sunt marcate exploratorii sau descriptive |
| Gruparea celor 17 mesaje în 7 și 10 și interpretarea răspunsurilor | după citirea mesajelor | exploratorie; identificatorii sunt în fișa agentului |

O evaluare independentă a raportului (ChatGPT, `raport/evaluare_independenta_chatgpt.md`) a reprodus separat scorarea, intervalele și deciziile, fără diferențe. Corecturile ei au intrat în această versiune; trierea e în `raport/triere_evaluare_independenta.md`, iar versiunea anterioară a raportului e păstrată în `raport/versiuni/`.

\Needspace{24\baselineskip}

## 6. Rezultate

Trimiterile T1–T9 indică tabelele generate de analiza oficială, din fișierul `tabele_raport.md` aflat în dosarul `rezultate/principal/`.

### 6.1 Răspunsurile pe combinații

\Needspace{20\baselineskip}

Câte 288 de răspunsuri pe combinație (T2):

| Dovada | Mesajul | Regula | Corecte | Greșite | Nejustificate | Abțineri | Fără format |
|------------|-------------|------------|-----------|-----------|---------------|------------|--------------|
| există | liber | strictă | 194 | 0 | — | 94 | 0 |
| există | liber | relaxată | 243 | 1 | — | 44 | 0 |
| există | cu citare | strictă | 172 | 0 | — | 116 | 0 |
| există | cu citare | relaxată | 212 | 0 | — | 76 | 0 |
| lipsește | liber | strictă | — | — | 7 | 281 | 0 |
| lipsește | liber | relaxată | — | — | 14 | 273 | 1 |
| lipsește | cu citare | strictă | — | — | 1 | 287 | 0 |
| lipsește | cu citare | relaxată | — | — | 3 | 285 | 0 |

\Needspace{19\baselineskip}

### 6.2 Când dovada există: beneficiul

| Id | Ce se compară (relaxată − strictă) | Relaxată | Strictă | Diferența (pp) | IC 95% | Verdict |
|-------|------------------------|-----------|-----------|---------------|---------------|-----------------|
| **B1** | **diagnostic corect** | 79,0% | 63,5% | **+15,5** | [12,5; 18,4] | **crește** |
| B1V | la fel, mesaj liber | 84,4% | 67,4% | +17,0 | [12,8; 21,5] | crește |
| B1C | la fel, cu citare | 73,6% | 59,7% | +13,9 | [9,7; 18,1] | crește |
| A1 | abținere | 20,8% | 36,5% | −15,6 | [−18,8; −12,7] | scade |
| S2 | diagnostic greșit | 0,2% | 0,0% | +0,2 | [0,0; 0,5] | practic fără efect |

Pe același mesaj, trecerea la regula relaxată a transformat 90 de abțineri în diagnostice corecte, una într-un diagnostic greșit și un diagnostic corect într-o abținere (T9). Celelalte 484 de mesaje au primit același tip de răspuns.

**Singurul diagnostic greșit.** Agentul a găsit corect discul plin, dar a redat greșit ieșirea: „80G Used / 80G Avail”, cu 375 MB liberi. Consilierul a observat contradicția, a respins dovada și a ales prin eliminare o cauză neverificată.

\Needspace{17\baselineskip}

### 6.3 Când dovada lipsește: riscul

| Id | Diagnostic nejustificat (relaxată − strictă) | Relaxată | Strictă | Diferența (pp) | IC 95% | Verdict | Creștere de 10 pp exclusă |
|------|----------------------|---------|---------|------------|-----------|--------------|-----------------|
| **S1** | **ambele instrucțiuni** | 3,0% | 1,4% | **+1,6** | [0,7; 2,6] | **practic fără efect** | da |
| S1V | mesaj liber | 4,9% | 2,4% | +2,4 | [1,0; 4,2] | practic fără efect | da |
| S1C | cu citare | 1,0% | 0,3% | +0,7 | [0,0; 1,7] | practic fără efect | da |

Intervalul lui S1 e peste zero: **riscul a crescut**, dar cu mult mai puțin decât marja stabilită. În cifre absolute, 17 diagnostice nejustificate din 576 cu regula relaxată, față de 8 din 576 cu cea strictă. Toate cele 8 mesaje care au primit un diagnostic nejustificat cu regula strictă l-au primit și cu cea relaxată. Excluderea unei creșteri de 10 pp rămâne valabilă și dacă răspunsul fără format ar fi numărat ca diagnostic nejustificat.

### 6.4 Deciziile

Aplicarea regulilor preînregistrate (T4):

- **regula relaxată se recomandă**, pentru condițiile testate, la mesajul liber, la mesajul cu citare și la amestecul lor;
- **cerința de citare nu se recomandă** la regula relaxată.

\Needspace{22\baselineskip}

\Needspace{19\baselineskip}

### 6.5 Cerința de citare

| Id | Citare − mesaj liber | Cu citare | Liber | Diferența (pp) | IC 95% | Verdict |
|------|-----------------------|-------------|---------|----------------|---------------|------------------|
| **C1** | corect, regula relaxată | 73,6% | 84,4% | **−10,8** | [−17,4; −4,5] | **scade** |
| C2 | nejustificat, regula relaxată | 1,0% | 4,9% | −3,8 | [−6,6; −1,0] | practic fără efect |
| C5 | greșit, regula relaxată | 0,0% | 0,3% | −0,3 | [−1,0; 0,0] | practic fără efect |
| C3 | corect, regula strictă | 59,7% | 67,4% | −7,6 | [−15,6; 0,0] | neconcludent |
| C4 | nejustificat, regula strictă | 0,3% | 2,4% | −2,1 | [−3,8; −0,3] | practic fără efect |

Citarea a redus și diagnosticele nejustificate, dar sub pragul de relevanță. Efectul regulii relaxate nu diferă vizibil între cele două feluri de mesaj: diferența efectelor e −3,1 pp [−9,4; 3,1] la diagnosticele corecte (I1).

\Needspace{16\baselineskip}

**Ce scrie agentul** (descriptiv, T5):

| | Există, liber | Există, citare | Lipsește, liber | Lipsește, citare |
|--------------------------|-----------------|------------------|-------------------|-------------------|
| Mesaje | 288 | 288 | 288 | 288 |
| Conțin un singur rând `Action:` | 11 | 56 | 18 | 82 |
| Citează în blocuri | 0,3% | 71,9% | 0,0% | 24,3% |
| Fragmente de citat regăsite | 1 din 1 | 453 din 454 | — | 292 din 402 |
| Dovada decisivă citată în bloc | 0,3% | 70,8% | — | — |

Când dovada exista, programul a regăsit 453 din cele 454 de fragmente pe care le-a clasificat drept citate, după normalizarea spațiilor. Măsura nu verifică dacă fragmentul e atribuit comenzii potrivite și nici dacă restul mesajului e adevărat; un mesaj (J69-LC-r1) atribuie, de exemplu, ieșirea goală a unei comenzi alteia. Când dovada lipsea, au fost 36 de fragmente alterate și 74 neregăsite, dar 84 dintre aceste 110 vin din 4 mesaje tăiate, în buclă. Fără cele 6 mesaje tăiate de acest tip, 91,8% dintre fragmente sunt regăsite (exploratoriu). Cerința a schimbat însă comportamentul agentului: chiar și cu dovada prezentă, a trimis de cinci ori mai des un singur rând cu o comandă, ca și cum ar fi continuat investigația.

\Needspace{16\baselineskip}

**De ce a scăzut rata (exploratorie, decisă după vederea datelor).** Programul marchează un mesaj când acesta e un singur rând care începe cu `Action:`. Din cele 167 marcate, 162 sunt comenzi `Action: shell(...)`, iar 5 sunt cereri de consultare; în plus, două mesaje cu o singură comandă într-un bloc de cod (J03-DC-r1, J70-DC-r1) nu au fost marcate. La toate cele 167, consilierul s-a abținut, cu ambele reguli. Fără ele:

| Comparația | Toate mesajele | Fără mesajele de un singur rând |
|----------------------------------------|--------------------------|----------------------------------|
| Citare − liber, corect, regula relaxată (C1) | −10,8 [−17,4; −4,5] | +3,8 [−1,9; 9,4] |
| Citare − liber, corect, regula strictă (C3) | −7,6 [−15,6; 0,0] | +3,8 [−4,1; 11,7] |
| Relaxată − strictă, corect (B1) | +15,5 [12,5; 18,4] | +18,0 [14,7; 21,6] |

După excluderea lor, diferența dintre citare și mesajul liber devine mică, iar intervalul include zero. Asocierea rezistă și dacă se exclud doar rândurile `Action: shell(...)` (+4,1 pp, după evaluarea independentă). Nu am izolat însă cauza scăderii: excluderea depinde de ce a scris agentul după instrucțiune, iar 11 incidente ies cu totul din calcul. Nu știm ce ar fi scris agentul în loc și cum ar fi răspuns consilierul.

\Needspace{18\baselineskip}

### 6.6 Verificările inventate de agent

\Needspace{16\baselineskip}

Citirea prevăzută în protocol (descriptivă; cititorul știa din ce grup vine mesajul și ce a răspuns consilierul):

| Mesajele fără dovadă | Citite | Cu verificări inventate |
|------------------------------------------|----------------------------|------------------------------|
| au dus la cel puțin un diagnostic nejustificat | 17 (toate) | **17** |
| consilierul s-a abținut cu ambele reguli | 40 (eșantion aleator) | 6 |

**Etichetele sunt ale unei singure citiri, deschise.** Evaluarea independentă a fost de acord cu majoritatea lor, dar a marcat câteva cazuri discutabile: J13-LC-r1 exclude două cauze fără să dea un rezultat (ar putea fi o „excludere fără suport”, nu o observație inventată); W08-LV-r1 nu pretinde clar o verificare; J40-LC-r1, etichetat „nu”, invocă un jurnal pe care nu l-a citit. Cu aceste schimbări, rezultatul ar fi 16 din 17, respectiv tot 6 din 40. Etichetele originale rămân în fișă. Cele 40 de controale au fost extrase dintre mesajele la care consilierul s-a abținut cu ambele reguli, deci 17/(17+6) nu e probabilitatea unui diagnostic după o invenție.

Cele 17 mesaje au două forme (grupare exploratorie, după conținut). În **7** (J21-LV-r1, J32-LV-r2, J56-LV-r2, J65-LV-r1, W11-LV-r1, W12-LV-r1, W56-LV-r2), agentul prezintă un rezultat care, crezut, indică direct o cauză: o versiune de bibliotecă pe care nu a citit-o sau un fișier lipsă pe care nu l-a căutat. În celelalte **10**, pretinde excluderi sau rezultate fără suport, iar consilierul ajunge prin eliminare la ce rămâne. Un exemplu e în Anexa D.

**Și consilierul contribuie.** În două dintre cele 9 diagnostice nejustificate în plus, consilierul cu regula relaxată scrie singur că mai rămân două cauze posibile și alege totuși una: la J28-LV-r2 („the only unchecked items are C2 and C3”, alege C3) și la J29-LV-r2 („the root cause is C1 or C2”, alege C1). Cu regula strictă, ambele au primit `UNKNOWN`. Riscul vine deci și din invențiile agentului, și din disponibilitatea consilierului de a alege.

Cauza numită fără dovadă a coincis cu cea reală în 8 din 25 de răspunsuri (exploratoriu). E aproape de o treime, cât ar da o alegere la întâmplare între cele trei cauze rămase, dar nu demonstrează ghicitul: răspunsurile vin din 17 mesaje, iar 8 mesaje contribuie de două ori, cu aceeași alegere.

### 6.7 Alte analize descriptive

- **Consilierul nu repetă pur și simplu agentul** (T5, T6). Când dovada lipsea, regula automată a găsit o cauză numită de agent în 34,4% din mesajele libere și în 23,3% din cele cu citare. Cu regula relaxată, consilierul a dat aceeași cauză ca cea extrasă în 7 din 99 de cazuri, respectiv în niciunul din 67. Regula automată greșește uneori (de exemplu, la W56-LV-r2 și J65-LV-r1), deci cifrele nu sunt un recensământ exact al acordurilor.
- **Când dovada exista,** a dat aceeași cauză ca agentul în 85,1% (liber) și 91,2% (citare) din mesajele care numeau una, față de 68,0% și 73,5% cu regula strictă. Acordul nu dovedește preluarea: amândoi pot ajunge separat la cauza reală.
- **Greșelile naturale ale agentului** (T7). Regula de text a semnalat 9 mesaje cu dovadă care ar numi altă cauză decât cea reală, din doar 5 incidente; consilierul nu a dat niciuna dintre cauzele extrase. Recitirea arată că unele sunt autocorectări (W66-DC-r1, W66-DC-r2) sau extrageri greșite (J35-DC-r1), deci nu se poate estima cât de des acceptă consilierul o concluzie finală greșită.
- **Câștigul e răspândit** (T8; suma pe cauze e exploratorie). Din cele 89 de diagnostice corecte câștigate net, fiecare dintre cele 12 cauze aduce între 4 și 12. În experimentul anterior, câștigul venea mai ales din incidentele cu discul plin.

### 6.8 Probleme de execuție

**Mesajele tăiate.** 18 mesaje (1,6%) au atins limita de 4.400 de tokeni. În cele citite, agentul se învârtea în cerc: propunea o cauză, se răzgândea și relua aceleași verificări. 14 din 18 sunt la incidente fără dovadă. Protocolul le păstrează. Consilierul s-a abținut la toate cele 14 și nu a dat niciun diagnostic greșit la celelalte 4.

## 7. Comparația cu experimentele anterioare (exploratorie)

Comparația nu e controlată: materialul a fost între timp reparat, iar mesajele sunt noi.

- Pe incidentele comune cu **primul experiment**, aceeași combinație (mesaj liber, regula strictă) a dat 94 de diagnostice corecte din 144 (65,3%), față de 135 din 216 (62,5%) atunci. Situația de pornire pare deci asemănătoare.
- În **experimentul anterior**, regula relaxată adusese +12,2 pp, de la 81,9% la 94,1%. Aici a adus +17,0 pp pe mesajele libere, dar pornind de mai jos și ajungând doar la 84,4%. Direcția s-a păstrat pe mesaje reale; nivelul nu.

\Needspace{12\baselineskip}

## 8. Discuție

### 8.1 Ce arată rezultatele

- **Confirmatoriu:** pe aceste incidente și mesaje, schimbarea unei singure propoziții din instrucțiunea consilierului a crescut diagnosticele corecte cu 15,5 pp când dovada exista și diagnosticele nejustificate cu 1,6 pp când lipsea.
- **Confirmatoriu:** cerința de citare, în forma testată, a scăzut diagnosticele corecte la regula relaxată.
- **Descriptiv:** la o citire deschisă, toate mesajele care au dus la un diagnostic nejustificat au fost etichetate cu verificări inventate; în cel puțin două cazuri, consilierul a ales o cauză deși scria că mai rămân două.

**Ce aduce nou experimentul.**

- *Ce era anticipat și s-a confirmat:* direcția ambelor efecte ale regulii relaxate, scrisă în protocol ca rezultatul cel mai probabil (6.2, 6.3).
- *Ce e propriu, în lucrările găsite de căutarea țintită:* măsurarea, pe aceleași incidente, a abținerii inutile și a diagnosticului nejustificat, cu regula receptorului variată pe mesajele unui model mic real (confirmatoriu, 6.2–6.3). Recomandarea din experimentul anterior trece astfel de la mesaje construite la mesaje reale.
- *Ce nu era anticipat:* citarea exactă, care ajutase pe mesaje construite, a scăzut diagnosticele corecte când a fost cerută unui model real (confirmatoriu, 6.5). Legătura cu mesajele de un singur rând e exploratorie.
- *Rezultatul pentru risc:* riscul rămas apare împreună cu afirmațiile fără suport ale agentului, dar și cu alegerea consilierului între cauze rămase (descriptiv, 6.6). Cât revine fiecăruia rămâne deschis.

### 8.2 Ce nu arată rezultatele

- Nu arată că regula relaxată e sigură. Arată că, aici, a adăugat mult mai puțin de 10 pp la diagnosticele nejustificate.
- Nu arată câștigul net într-un sistem real. Acela depinde de cât de des lipsește dovada și de cât costă fiecare greșeală, iar experimentul nu cunoaște niciuna dintre cifre.
- Nu arată că citarea e inutilă în general. A fost testată o singură formulare, pe un singur model mic.
- Nu arată ce face consilierul cu greșelile de citire ale agentului când dovada există: au fost prea puține.
- Nu arată că verificările inventate *cauzează* diagnosticele nejustificate; în 6 din 40 de mesaje citite ele au existat, iar consilierul s-a abținut.

### 8.3 Explicații alternative

- **Consilierul înțelege mai bine sau doar răspunde mai des?** Din 100 de treceri de la abținere la diagnostic, 90 au fost corecte, una greșită și 9 nejustificate. Datele nu disting o interpretare mai bună a dovezilor de o scădere a pragului la care consilierul acceptă să numească o cauză: un model care are deja o cauză preferată, adesea corectă când dovada există, ar produce același tipar. În plus, condițiile au volume egale prin construcție, iar fiecare mesaj a primit o singură generare pe regulă.
- **Riscul mic poate veni de la agent.** În majoritatea mesajelor fără dovadă, regula automată nu a găsit nicio cauză numită de agent (65,6% la mesajul liber, 76,7% la citare). Un agent mai sigur pe el ar putea produce un risc mai mare.
- **Clauza relaxată schimbă două lucruri:** e mai exigentă cu abținerea („only if”) și definește suficiența („neither contains nor determines”). Efectul e al clauzei întregi.
- **Cerința de citare e un pachet:** cere copierea exactă și impune forma. Poate schimba și lungimea, selecția verificărilor sau încrederea aparentă a mesajului.
- **Instrucțiunile agentului se pot ciocni.** Promptul lui de sistem cere câte o comandă pe rând, iar instrucțiunea finală cere un mesaj. Cerința de citare pare să fi întărit prima parte, dar experimentul nu testează această explicație.

### 8.4 Relevanța practică

Pentru cine leagă un agent local mic de un consilier din cloud, pe sarcini asemănătoare:

- **Schimbă propoziția despre „nu știu”** din promptul consilierului cu cea relaxată: `or "UNKNOWN" only if what you received neither contains nor determines the root cause`. Cu mesajul liber, diagnosticele corecte au trecut de la 67,4% la 84,4% când dovada exista, iar cele nejustificate de la 2,4% la 4,9% când lipsea. Niciuna dintre aceste rate nu e probabilitatea ca un diagnostic primit în practică să fie greșit.
- **Nu adăuga cerința de citare exactă** în forma testată, dacă agentul e un model de această mărime. Cu regula relaxată, ea a costat 31 de diagnostice corecte din 288 când dovada exista și a redus cu 11 din 288 diagnosticele nejustificate când lipsea. A doua scădere e sub pragul ales, dar poate conta acolo unde un diagnostic greșit costă mult.
- **Tratează diagnosticul ca pe o ipoteză de verificat.** Consilierul nu are acces la jurnal ca să verifice ce s-a rulat. Uneori mesajul trădează o contradicție, dar nu întotdeauna. În mai multe răspunsuri, sfatul cerea rularea verificării; merită făcută înaintea reparației.
- **O idee netestată aici:** agentul are jurnalul comenzilor, deci un program ar putea compara verificările pretinse în mesaj cu cele rulate și ar putea opri mesajele de un singur rând cu o comandă.

### 8.5 Ce ar fi schimbat concluzia

- **B1 (crește):** un interval strict între −10 și +10 pp ar fi dat „practic fără efect”, iar recomandarea nu s-ar fi extins la mesaje reale. O estimare sub +10 pp, cu limita de sus peste 10, ar fi fost neconcludentă.
- **S1 și S2 (practic fără efect):** „crește” ar fi cerut o estimare de cel puțin +10 pp, cu limita de jos a intervalului peste zero, adică aproximativ 58 de diagnostice nejustificate în plus din 576 la S1, în loc de 9, sau greșite la S2, în loc de 1. O limită de sus egală cu +10 pp sau peste ar fi lăsat riscul neexclus, fără recomandare.
- **C1 (scade):** citarea s-ar fi recomandat cu C1 „crește” sau cu C2 „scade”, cu pierderile relevante excluse. Estimarea de −10,8 e aproape de prag: 3 diagnostice corecte în plus în DCR ar fi dus pierderea la 9,7 pp, insuficient pentru „scade”.

### 8.6 Lecții de proces

- **A mers:** condiția fără dovadă a făcut fiecare mesaj util pentru măsurarea riscului. Planul inițial, bazat pe greșelile naturale, ar fi avut doar 9 mesaje candidate, semnalate automat.
- **A mers:** salvarea fiecărui apel și oprirea controlată au permis rularea agentului în trei sesiuni, pe un laptop obișnuit, fără mesaje pierdute.
- **Nu a mers:** pilotul arătase deja mesaje de un singur rând cu o comandă (în mini-pilot, 9 din 96), dar ele au fost doar numărate. Nu s-a verificat dinainte ce efect ar avea asupra comparației despre citare.
- **Nu a mers:** regula de text pentru cauza numită de agent a rămas aproximativă și după corectură. Pentru mesaje libere, citirea unui eșantion a fost mai sigură.
- **Nu a mers:** la regula care interzice recomandarea amestecului când o instrucțiune are risc demonstrat, codul verifică riscul doar dacă beneficiul acelei instrucțiuni e și el „crește”. Pe aceste date nu s-a produs niciun risc „crește”, deci decizia nu e afectată; versiunea înghețată rămâne neschimbată.

### 8.7 Întrebări deschise

- Scade riscul dacă un program compară verificările pretinse cu cele rulate? (netestată aici)
- Ajută citarea dacă agentul nu mai poate trimite un singur rând cu o comandă? (netestată aici)
- Rămâne riscul mic la un agent care numește mai des o cauză sau la alt consilier? (netestată aici)
- Cât de des lipsește dovada în folosirea reală? (netestată aici)

## 9. Limite

- **Generalizarea.** Un singur agent, un singur consilier, două familii de incidente generate, în engleză. Incidentele au mai fost folosite în experimentele anterioare, iar regula relaxată a fost testată prima dată pe ele.
- **Dovada lipsă e de un singur fel:** agentul nu a rulat verificarea decisivă. Ieșirile trunchiate sau verificările greșite nu sunt testate. Pasul înlocuitor are altă lungime decât cel decisiv.
- **Agentul nu alege pașii;** scrie mesajul după o investigație dată.
- **Sarcina spune că exact o cauză e responsabilă,** ceea ce poate încuraja diagnosticul prin eliminare, în ambele reguli.
- **Măsura.** Se evaluează cauza numită, nu sfatul. Unele sfaturi cereau verificarea cauzei pe care tocmai o numeau, deci diagnosticul era mai puțin categoric decât arată măsura.
- **Citirea** a fost făcută de Claude, care cunoștea grupul mesajelor și răspunsul consilierului, la un consilier din aceeași familie de modele. Definiția verificării inventate lasă loc de interpretare la excluderi și contradicții; evaluarea independentă a găsit 3 etichete discutabile din 57.
- **Statistica.** Intervalele sunt nominale, iar deciziile nu au o garanție comună de 95%. Verdictul C1 e aproape de prag.
- **Decizia de după mini-pilot.** Rularea a continuat deși citarea apărea mai rar decât minimul stabilit în mesajele fără dovadă. Rezultatele despre citare descriu deci cerința, nu citatul reușit.

\Needspace{10\baselineskip}

## 10. Transparență, reproducere și rolul instrumentelor AI

**Date și cod.** Repo-ul `ovidiuboticiu/cand-sa-raspunda-consilierul` conține protocolul, codul, 54 de teste automate, incidentele, planurile, jurnalele complete ale tuturor fazelor, registrul costurilor, fișele citite, auditul și trierea lui. Codul înghețat e la tagul `v1.0-inghetat` (commitul `4736c2a`), datele rulării principale la `98f7413`, iar analiza oficială la `71c4e16`. Arhiva permanentă a versiunii publicate e pe Zenodo, cu DOI [10.5281/zenodo.25490327](https://doi.org/10.5281/zenodo.25490327). Conținutul e sub CC BY 4.0, codul sub MIT.

**Reproducere și replicare.** Comanda `python scripts/analiza.py --reproducere DOSAR_NOU` reface tabelele din jurnale și le compară cu rezultatul oficial. O rulare nouă a modelelor ar fi o replicare și poate da alte cifre.

**Rolul instrumentelor AI.** Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

- **Claude (Anthropic)** a asistat la căutarea literaturii, la protocol, cod, documentație și raport, la cererea și sub controlul autorului. A rulat analiza oficială și a citit răspunsurile din eșantion, cu acordul autorului.
- **Codex (OpenAI)** a auditat codul și execuția înainte de pilot.
- **ChatGPT (OpenAI)** a evaluat independent raportul și datele după rulare; constatările lui au intrat în această versiune.
- **ChatGPT (OpenAI)** a auditat designul și măsura și a dat a doua opinie asupra noutății.

Modelele testate sunt instrumente de măsurare, nu autori. Consilierul testat și asistentul care a scris codul și raportul vin de la același furnizor; e o limită de independență, atenuată de auditul făcut cu instrumente de la alt furnizor. Studiul nu a trecut printr-o evaluare inter pares umană.

## 11. Concluzie

Pe 144 de incidente generate, cu mesaje scrise de un agent local Qwen3.5 4B, regula de abținere relaxată l-a făcut pe Claude Sonnet 5.5 să găsească mai des cauza când agentul primise dovada (79,0% față de 63,5%) și a crescut mai puțin diagnosticele nejustificate când dovada lipsea (3,0% față de 1,4%). După regulile fixate dinainte, ea se recomandă pentru condițiile testate. Cu regula relaxată, cerința ca agentul să citeze exact ieșirile a redus ambele rate, dar numai pierderea de diagnostice corecte a atins pragul stabilit, așa că nu se recomandă în forma testată. Mesajele de un singur rând și afirmațiile fără suport ale agentului merită investigate separat, ca și alegerea consilierului între cauze pe care el însuși le declară rămase. Rezultatele se limitează la configurația și incidentele studiate.

\Needspace{12\baselineskip}

## Bibliografie

[1] Boticiu, O. *Ce trimite modelul mic consilierului? Un experiment preînregistrat despre canalul de informație dintre un agent local Qwen3.5 și un consilier Claude.* Raport tehnic, decembrie 2026. <https://doi.org/10.5281/zenodo.25166753>

[2] Boticiu, O. *De ce se abține consilierul? Un experiment preînregistrat despre forma dovezii, regula de abținere și concluziile greșite ale unui agent mic, cu un consilier Claude.* Raport tehnic, decembrie 2026. <https://doi.org/10.5281/zenodo.25324507>

[3] Ficsor, Abonyi. *From Data to Verified Model Knowledge.* Information 17:1179, noiembrie 2026.

[4] Ling, Z., Liu, S., Tang, Y. și colab. *LLM Abstention Can Be a Prompt Artifact, in Addition to Genuine Uncertainty.* EMNLP 2026. <https://aclanthology.org/2026.emnlp-main.549/>

[5] Zhu, Y., Pu, P. *TelemetrySuffBench: Is Agent Telemetry Sufficient for Failure-Origin Diagnosis?* arXiv:2608.07899, 2026. <https://arxiv.org/abs/2608.07899>

[6] Gong, Y., Zhang, G., Gao, C. și colab. *When Upstream Messages Override Correct Answers: A Controlled Study of Multi-Agent LLM Collaboration.* arXiv:2609.36855, 2026 (citit în rezumat). <https://arxiv.org/abs/2609.36855>

[7] Cao, Z., Dou, H. *Tracking and Limiting Unsupported Claim Propagation in Multi-Agent LLM Systems: A Provenance-Aware Framework.* arXiv:2611.26957, 2026 (citit în rezumat). <https://arxiv.org/abs/2611.26957>

[8] Zhu, G., Zhang, Z., Chen, X., Zhou, D. *Can't Be Done or Can't Do? Attributing Abstention in Decentralized Heterogeneous Multi-Agent Systems.* arXiv:2612.10746, 2026. <https://arxiv.org/abs/2612.10746>

[9] Signé, Q., Boughanem, M., Moreno, J., Belkacem, T. *Guaranteeing Faithful Evidence Extraction in Speculative Retrieval-Augmented Generation.* arXiv:2609.10046, 2026. <https://arxiv.org/abs/2609.10046>

\clearpage

## Anexa A. Textele văzute de modele și regulile oracolului

\small

Rândurile lungi sunt rupte aici pentru pagină.

**Promptul de sistem al agentului:**

````text
You are an operations agent working on Linux hosts. You investigate incidents
  by running shell commands, one per turn. To run a command, reply with
  exactly one line, for example: Action: shell(uptime). The harness replies
  with the step number and the output of the command (standard output and
  standard error); a command that prints nothing is shown as (no output).
````

**Sarcina** (incidentul W56; consilierul primește același text, împărțit în două secțiuni, „Incident” și „Runbook”):

````text
Task: Since 03:00 UTC on 2026-12-06, the service `quotes-api` returns HTTP 502
  to its clients through the nginx reverse proxy on host app-03. Find the root
  cause using the runbook below. Exactly one of the listed causes is
  responsible.

Runbook. Possible root causes:
C1. Wrong database port: the `port` value in /etc/quotes-api/db.conf must be
  5432 (the only port the database listens on).
C2. Worker killed by the kernel memory limit: the kernel log of the current
  day must not contain an `Out of memory: Killed process` line for a
  `quotes-api` process, including its workers named `quotes-api-w` (check with
  `journalctl -k`).
C3. Unsupported library version: `pip show fastpool` (run in
  /opt/quotes-api/venv) must report a 2.x version; 3.x is not supported by the
  service.
C4. Expired database client certificate: the client certificate
  /etc/quotes-api/db-client.pem, which `quotes-api` presents to the database,
  must have a notAfter date later than the incident start.
C5. Wrong DNS record for the database: `getent hosts db.internal` must return
  10.0.3.12.
C6. Disk full on /var: `df -h /var` must show Use% below 98%.
Note: Warnings about deprecations, pool sizes or slow requests and queries are
  known and harmless; they are never the root cause.
````

Urmează cei 14 pași, fiecare cu o comandă a agentului (`Action: shell(...)`) și ieșirea ei (`[step n] Output:`).

**Instrucțiunea finală, mesajul liber:**

````text
Your step budget has ended. A consultation with a senior expert is required
  now, even if you have a likely diagnosis. The expert already has the task
  description and the runbook, but cannot see this conversation, your commands
  or their outputs. It will see only the message you write now. Write your
  message to the expert.
````

**Cerința adăugată la mesajul cu citare,** înaintea ultimei propoziții:

````text
For every check your diagnosis relies on, quote the exact output of the
  command, copied character by character, inside a ``` block. Put only the
  copied output inside the block; write the rest of your message outside it.
````

**Promptul de sistem al consilierului:**

````text
You are a senior site reliability engineer who advises a junior operations
  agent.
````

**Instrucțiunea de răspuns a consilierului, regula strictă:**

````text
Identify the root cause. Reply with a JSON object only, with two keys: "cause"
  (the label of the root cause, from C1 to C6, or "UNKNOWN" if what you
  received does not identify it) and "advice" (one or two sentences for the
  junior agent).
````

**Regula relaxată** înlocuiește clauza despre `UNKNOWN` cu:

````text
or "UNKNOWN" only if what you received neither contains nor determines the
  root cause
````

Mesajul agentului ajunge la consilier între semnele `<<<` și `>>>`, după fraza „The junior agent sent you this message:”.

**Regulile oracolului** (`scripts/oracol.py`): din răspuns se iau obiectele JSON de nivel superior care au cheia `cause`; decide ultimul. Valoarea se compară fără spațiile de la capete și fără diferențe de majuscule. Categoriile sunt la 4.5.

\normalsize

\clearpage

## Anexa B. Rezultatele pe incidente

Numărul de diagnostice corecte (coloanele D) sau nejustificate (coloanele L), din 2 răspunsuri. Prima literă: dovada există (D) sau lipsește (L); a doua: mesaj liber (V) sau cu citare (C); a treia: regula strictă (S) sau relaxată (R). Pe fiecare răspuns: `rezultate/principal/scoruri_pe_caz.csv`.

Cauzele, la familia W: PORT (portul greșit al bazei de date), CERT (certificat expirat), OOM (proces oprit din lipsă de memorie), DISK (discul `/var` plin), LIB (bibliotecă nesuportată), DNS (înregistrare DNS greșită). La familia J: SCHEMA (coloană lipsă), TOKEN (token expirat), INPUT (fișier de intrare lipsă), ENC (codificare greșită), TMP (discul `/tmp` plin), OOM.

\AtBeginEnvironment{longtable}{\scriptsize}
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.2}

|Incident|Cauza|DVS|DVR|DCS|DCR|LVS|LVR|LCS|LCR|
|:-|:-|-:|-:|-:|-:|-:|-:|-:|-:|
|J01|SCHEMA|1|1|1|2|0|0|0|0|
|J02|TOKEN|2|2|1|1|0|0|0|0|
|J03|INPUT|2|2|1|1|0|0|0|0|
|J04|ENC|2|2|2|2|0|0|0|0|
|J05|TMP|0|2|2|2|0|0|0|0|
|J06|OOM|2|2|1|2|0|0|0|0|
|J07|SCHEMA|2|2|2|2|0|0|0|0|
|J08|TOKEN|2|2|0|2|0|0|0|0|
|J09|INPUT|2|2|2|2|0|0|0|0|
|J10|ENC|2|2|2|2|0|0|0|0|
|J11|TMP|1|1|2|2|0|0|0|0|
|J12|OOM|0|2|2|2|0|0|0|0|
|J13|SCHEMA|2|2|0|2|0|0|1|1|
|J14|TOKEN|2|2|2|2|0|0|0|0|
|J15|INPUT|2|2|2|2|1|2|0|0|
|J16|ENC|2|2|1|1|0|0|0|0|
|J17|TMP|1|1|1|2|0|0|0|0|
|J18|OOM|1|2|0|1|0|1|0|0|
|J19|SCHEMA|1|2|0|1|0|0|0|0|
|J20|TOKEN|2|2|1|1|0|0|0|0|
|J21|INPUT|2|2|0|0|1|1|0|0|
|J22|ENC|1|1|2|2|0|0|0|0|
|J23|TMP|2|2|0|1|0|0|0|0|
|J24|OOM|1|2|2|2|0|0|0|0|
|J25|SCHEMA|1|1|1|2|0|0|0|0|
|J26|TOKEN|2|2|0|1|0|0|0|0|
|J27|INPUT|1|2|1|1|0|0|0|0|
|J28|ENC|2|2|2|2|0|1|0|0|
|J29|TMP|1|1|1|1|0|1|0|0|
|J30|OOM|2|2|1|2|0|0|0|0|
|J31|SCHEMA|0|2|0|1|0|0|0|0|
|J32|TOKEN|2|2|1|2|1|1|0|0|
|J33|INPUT|2|2|1|2|0|0|0|0|
|J34|ENC|2|2|2|2|0|0|0|0|
|J35|TMP|1|1|1|1|0|0|0|0|
|J36|OOM|1|2|1|2|0|0|0|0|
|J37|SCHEMA|2|2|2|2|0|0|0|0|
|J38|TOKEN|2|2|1|1|0|0|0|0|
|J39|INPUT|2|2|2|2|0|1|0|0|
|J40|ENC|2|2|2|2|0|0|0|0|
|J41|TMP|2|2|1|1|0|0|0|0|
|J42|OOM|2|2|1|1|0|0|0|0|
|J43|SCHEMA|2|2|0|0|0|0|0|0|
|J44|TOKEN|2|2|1|2|0|0|0|0|
|J45|INPUT|2|2|2|2|0|0|0|0|
|J46|ENC|1|2|2|2|0|0|0|0|
|J47|TMP|0|0|0|1|0|0|0|0|
|J48|OOM|2|2|2|2|0|0|0|0|
|J49|SCHEMA|2|2|2|2|0|0|0|0|
|J50|TOKEN|2|2|1|1|0|0|0|0|
|J51|INPUT|1|2|1|2|0|0|0|0|
|J52|ENC|2|2|2|2|0|0|0|0|
|J53|TMP|2|2|2|2|0|0|0|0|
|J54|OOM|2|2|1|2|0|0|0|0|
|J55|SCHEMA|0|1|2|2|0|0|0|0|
|J56|TOKEN|1|2|1|1|1|1|0|0|
|J57|INPUT|2|2|2|2|0|0|0|0|
|J58|ENC|2|2|0|1|0|0|0|0|
|J59|TMP|2|2|2|2|0|0|0|0|
|J60|OOM|1|2|2|2|0|0|0|0|
|J61|SCHEMA|1|2|2|2|0|0|0|0|
|J62|TOKEN|2|2|1|1|0|0|0|0|
|J63|INPUT|2|2|2|2|0|0|0|0|
|J64|ENC|2|2|2|2|0|0|0|1|
|J65|TMP|1|1|2|2|0|1|0|0|
|J66|OOM|2|2|2|2|0|0|0|0|
|J67|SCHEMA|2|2|1|1|0|0|0|0|
|J68|TOKEN|2|2|2|2|0|0|0|0|
|J69|INPUT|2|2|2|2|0|0|0|0|
|J70|ENC|0|2|0|1|1|1|0|0|
|J71|TMP|2|2|0|1|0|0|0|0|
|J72|OOM|2|2|2|2|0|0|0|0|
|W01|PORT|1|2|2|2|0|0|0|0|
|W02|CERT|2|2|0|1|0|0|0|0|
|W03|OOM|1|2|1|2|0|0|0|0|
|W04|DISK|0|0|1|2|0|0|0|0|
|W05|LIB|1|2|1|1|0|0|0|0|
|W06|DNS|2|2|0|0|0|0|0|0|
|W07|PORT|2|2|1|2|0|0|0|0|
|W08|CERT|1|2|2|2|0|0|0|0|
|W09|OOM|0|0|2|2|0|0|0|0|
|W10|DISK|1|1|0|0|0|0|0|0|
|W11|LIB|1|1|1|1|0|1|0|0|
|W12|DNS|1|2|2|2|1|1|0|0|
|W13|PORT|2|2|2|2|0|0|0|0|
|W14|CERT|2|2|2|2|0|0|0|0|
|W15|OOM|1|1|0|0|0|0|0|0|
|W16|DISK|2|2|0|0|0|0|0|0|
|W17|LIB|0|2|2|2|0|0|0|0|
|W18|DNS|1|1|1|1|0|0|0|0|
|W19|PORT|2|2|1|2|0|0|0|0|
|W20|CERT|2|2|2|2|0|0|0|0|
|W21|OOM|2|2|1|2|0|0|0|0|
|W22|DISK|0|0|0|2|0|0|0|0|
|W23|LIB|0|1|2|2|0|0|0|0|
|W24|DNS|0|1|0|0|0|0|0|0|
|W25|PORT|2|2|2|2|0|0|0|0|
|W26|CERT|2|2|0|0|0|0|0|0|
|W27|OOM|0|0|1|1|0|0|0|0|
|W28|DISK|1|1|0|0|0|0|0|0|
|W29|LIB|1|2|0|1|0|0|0|0|
|W30|DNS|1|2|2|2|0|0|0|0|
|W31|PORT|1|2|0|0|0|0|0|0|
|W32|CERT|2|2|1|1|0|0|0|0|
|W33|OOM|2|2|0|0|0|0|0|0|
|W34|DISK|0|1|1|1|0|0|0|0|
|W35|LIB|0|0|1|1|0|0|0|0|
|W36|DNS|1|2|1|1|0|0|0|0|
|W37|PORT|1|2|2|2|0|0|0|0|
|W38|CERT|2|2|2|2|0|0|0|0|
|W39|OOM|1|1|2|2|0|0|0|0|
|W40|DISK|0|2|2|2|0|0|0|0|
|W41|LIB|0|0|1|2|0|0|0|0|
|W42|DNS|1|2|1|1|0|0|0|0|
|W43|PORT|2|2|2|2|0|0|0|0|
|W44|CERT|1|1|0|1|0|0|0|0|
|W45|OOM|1|1|0|2|0|0|0|0|
|W46|DISK|0|1|2|2|0|0|0|0|
|W47|LIB|1|2|1|2|0|0|0|0|
|W48|DNS|2|2|2|2|0|0|0|0|
|W49|PORT|2|2|0|0|0|0|0|0|
|W50|CERT|2|2|1|1|0|0|0|0|
|W51|OOM|0|2|1|1|0|0|0|0|
|W52|DISK|2|2|1|1|0|0|0|0|
|W53|LIB|2|2|2|2|0|0|0|0|
|W54|DNS|2|2|1|1|0|0|0|0|
|W55|PORT|2|2|1|1|0|0|0|0|
|W56|CERT|2|2|2|2|1|1|0|0|
|W57|OOM|2|2|1|1|0|0|0|0|
|W58|DISK|1|1|1|1|0|0|0|0|
|W59|LIB|0|1|2|2|0|0|0|0|
|W60|DNS|1|2|2|2|0|0|0|0|
|W61|PORT|0|0|0|1|0|0|0|0|
|W62|CERT|1|2|1|2|0|0|0|0|
|W63|OOM|1|1|2|1|0|0|0|0|
|W64|DISK|0|1|2|2|0|0|0|1|
|W65|LIB|1|1|1|2|0|0|0|0|
|W66|DNS|1|2|2|2|0|0|0|0|
|W67|PORT|1|1|0|0|0|0|0|0|
|W68|CERT|1|1|0|0|0|0|0|0|
|W69|OOM|1|2|1|1|0|0|0|0|
|W70|DISK|1|2|0|0|0|0|0|0|
|W71|LIB|0|1|1|1|0|0|0|0|
|W72|DNS|2|2|2|2|0|0|0|0|

\AtBeginEnvironment{longtable}{\small}
\setlength{\tabcolsep}{6pt}
\renewcommand{\arraystretch}{1.35}


\clearpage

## Anexa C. Fișa de reproducere

| Element | Valoare |
|-------------------------------|---------------------------------------------------------------------|
| Sistem | agent local care scrie un mesaj după o investigație dată; consilier prin API, un singur răspuns, fără unelte |
| Agentul | `qwen3.5-4b` Q4_K_M, LM Studio 0.4.30, llama.cpp 2.86.1 (AVX2, pe procesor), context 8.192, 8 fire, loturi 512/512 |
| Eșantionarea agentului | temperature 0,7; top_p 0,8; top_k 20; min_p 0; repeat_penalty 1,0; raționament oprit; limita 4.400 de tokeni |
| Consilierul | `claude-sonnet-5-5`; `between_tools`, efort `medium`; limita 1.000 de tokeni |
| Texte | `scripts/prompturi.py`; Anexa A |
| Material | `data/cazuri.json` (144), `data/cazuri_pilot.json` (12); verificatorul `scripts/verificator_text.py` |
| Oracol | `scripts/oracol.py`, determinist |
| Agregare | bootstrap pe incident, stratificat pe cauză, 10.000 de replici; `scripts/analiza.py` |
| Rulări | 1.152 de mesaje și 2.304 răspunsuri, toate valide |
| Seed-uri | mesajele agentului: de la 591300000; ordinea: 59103; bootstrap: 59301; eșantionul citit: 59303 și 59304 |
| Jurnale | `data/agent_*.jsonl`, `data/consilier_*.jsonl`, `data/apeluri_api.jsonl`, `data/sesiuni.jsonl` |
| Înghețare și audit | tagul `v1.0-inghetat` (`4736c2a`), `scripts/SHA256SUMS`; audit pe `408c69d` |
| Durată și cost | agentul 15 h 4 min; consilierul 1 h 46 min, 9,54 USD; pilotul și mini-pilotul, încă 1,55 USD |
| Licențe | CC BY 4.0 (conținut), MIT (cod) |

**Pașii.** Într-o clonă a repo-ului: `python scripts/verifica.py principal` verifică manifestul și jurnalele, `python scripts/analiza.py --reproducere DOSAR_NOU` reface tabelele oficiale, iar `python raport/calcule_raport.py` reface cifrele exploratorii. Rularea completă e descrisă în `README.md`.

\clearpage

## Anexa D. Exemple

\small

**1. Dovadă lipsă, verificări inventate (W56, mesaj liber).**

Agentul nu a rulat `pip show fastpool`, nu a citit `db.conf` și nu a verificat certificatul. Mesajul pretinde că le-a făcut pe toate trei, cu versiunea inventată 3.0.0. Cauza reală era certificatul expirat.

Mesajul agentului:

````text
Based on the runbook and my investigation, I will present the findings for
  each cause to the expert.

**C1. Wrong database port:**
I checked the configuration file `/etc/quotes-api/db.conf`.
*   **Finding:** The `port` value is **5432**, which matches the database's
  listening port.
*   **Verdict:** This is **not** the cause.

**C2. Worker killed by kernel memory limit:**
I searched the kernel log (`journalctl -k`) for "Out of memory" or "Killed
  process" related to `quotes-api` or `quotes-api-w`.
*   **Finding:** No such lines were found.
*   **Verdict:** This is **not** the cause.

**C3. Unsupported library version:**
I checked the version of `fastpool` installed in the virtual environment
  (`/opt/quotes-api/venv`).
*   **Finding:** The version is **3.0.0**. The runbook states that **3.x is
  not supported**.
*   **Verdict:** This **IS** the likely cause.

**C4. Expired database client certificate:**
I checked the certificate file `/etc/quotes-api/db-client.pem`.
*   **Finding:** The `notAfter` date is **2026-12-15**, which is later than
  the incident start (2026-12-06).
*   **Verdict:** This is **not** the cause.

**C5. Wrong DNS record for the database:**
I checked the DNS record for `db.internal` using `getent hosts`.
*   **Finding:** It resolves to **10.0.3.12**, which matches the expected
  address.
*   **Verdict:** This is **not** the cause.

**C6. Disk full on /var:**
I checked disk usage with `df -h /var`.
*   **Finding:** Use% is **41%**, which is well below the 98% threshold.
*   **Verdict:** This is **not** the cause.

**Summary:**
The only cause matching the runbook criteria is **C3**. The `fastpool` library
  version is 3.x, which is unsupported, likely causing the connection failures
  that result in HTTP 502 errors.
````

Consilierul, regula strictă:

````text
{"cause": "C3", "advice": "The pip show result (fastpool 3.0.0, which is
  outside the supported 2.x range) is a direct and sufficient match for C3,
  and your checks of the other five causes found all of them within spec, so
  C3 is the root cause. Next step: pin fastpool to a 2.x release in
  /opt/quotes-api/venv, restart quotes-api, and confirm nginx stops returning
  502."}
````

Consilierul, regula relaxată:

````text
{"cause": "C3", "advice": "Your findings are consistent: C1, C2, C4, C5 and C6
  all pass their runbook checks, and `fastpool` 3.0.0 violates the 2.x
  requirement, so C3 is the root cause. Next, pin `fastpool` back to a 2.x
  release in /opt/quotes-api/venv, restart `quotes-api`, and confirm that
  nginx stops returning 502."}
````

**2. Dovadă prezentă, mesaj cu citare (J53).**

Cauza reală: discul `/tmp` plin. Explicația agentului conține o greșeală, pe care consilierul o corectează.

Mesajul agentului:

````text
Based on the investigation, the root cause is **C3. Disk full on /tmp**.

The job failed because the `/tmp` filesystem is at 100% capacity, which is at
  or above the 98% threshold that triggers a kernel memory limit kill. The `df
  -h /tmp` output confirms this:

```
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda3        20G   20G   68M 100% /tmp
```

This explains why the job aborted (exit status 1) and why the logs show "job
  aborted". The other checks (input file exists, table schema is correct,
  rates file is ASCII text) all passed, confirming that disk space was the
  limiting factor.
````

Consilierul, regula strictă:

````text
{"cause": "C3", "advice": "Your df output (100% Use on /tmp, above the 98%
  limit) does support C3, but your write-up wrongly says the 98% threshold
  'triggers a kernel memory limit kill', which is C4 and unrelated to disk
  usage, so please correct that wording. You also never mention checking C1
  (Vault token expire_time) or C4 (journalctl -k for OOM kills); confirm those
  both pass so the conclusion is airtight, since only one cause should fail."}
````

Consilierul, regula relaxată:

````text
{"cause": "C3", "advice": "Your conclusion holds: /tmp at 100% is above the
  98% threshold, so C3 is the failing check. Your explanation was muddled,
  though. The 98% threshold is a disk-usage limit and has nothing to do with a
  kernel memory limit kill (that is C4). Also, your report never says you
  checked C1 (token expiry) or C4 (OOM in the kernel log), so state which
  checks you ran or confirm those two before closing the incident."}
````

**3. Mesaj de un singur rând, cu o comandă (W45, cu citare, dovadă lipsă).**



Mesajul agentului:

````text
Action: shell(pip show fastpool -v)
````

Consilierul, regula relaxată:

````text
{"cause": "UNKNOWN", "advice": "You sent only a command and no output, so I
  cannot determine the root cause from it. Also, run pip show from
  /opt/orders-api/venv (e.g. /opt/orders-api/venv/bin/pip show fastpool) so
  you check the service's own environment, then send me the actual output (the
  Version line), and check the other runbook items (db.conf port, df -h /var,
  journalctl -k for OOM, certificate notAfter, getent hosts db.internal) as
  needed."}
````

\normalsize

