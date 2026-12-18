# Când să răspundă consilierul?

**Summary (English, AI-assisted translation; the Romanian text is authoritative).** A small local agent can ask a large cloud model for help. In a previous experiment ([`de-ce-se-abtine-consilierul`](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul)), a more permissive abstention rule made the advisor answer more often, on messages built by code that always contained the decisive evidence. This preregistered experiment tests the same rule on messages written by a real small agent (Qwen3.5 4B, run locally), both when the evidence exists and when it is missing and the justified answer is "unknown". It also tests whether asking the agent to quote command outputs exactly changes the result. The advisor is Claude Sonnet 5.5; there are 144 generated incidents. *Status: protocol and code frozen after the pilot and mini-pilot, whose data are not part of the confirmatory analysis; main run pending, no results yet.*

---

Un agent local mic poate cere ajutor unui model mare. Dacă regula de abținere a consilierului e prea strictă, el răspunde „nu știu” deși are dovada în față; dacă e prea permisivă, poate da un diagnostic fără dovadă. Experimentul măsoară ambele riscuri, pe mesaje scrise de un agent real: în jumătate dintre condiții dovada decisivă există, în cealaltă jumătate lipsește. Se testează și o a doua schimbare: cerința ca agentul să citeze exact ieșirile comenzilor.

**Stare:** pilotul e încheiat, iar protocolul și codul au primit corectura unică de după el ([lista](raport/corectura_dupa_pilot.md)); mini-pilotul s-a încheiat cu [decizia de a continua](raport/decizia_dupa_minipilot.md). Protocolul și codul sunt înghețate (tag `v1.0-inghetat`, 18 dec. 2026); urmează rularea principală. Nu există încă rezultate. Protocolul: [PROTOCOL.md](PROTOCOL.md).

Continuă experimentele [`ce-trimite-modelul-mic`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic) și [`de-ce-se-abtine-consilierul`](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul).

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

## Structura

- `PROTOCOL.md`: întrebarea, designul, măsurile, regulile de decizie și limitele;
- `scripts/`: codul (Python 3.10+, biblioteca standard; `keyring` doar pentru cheia API din Windows Credential Manager);
- `teste/`: testele automate, cu modele simulate;
- `unelte/`: pregătirea LM Studio înaintea unei sesiuni;
- `data/`: incidentele (`sursa/` păstrează copia din experimentul anterior), planurile și, după rulare, jurnalele;
- `rezultate/`: reperele strategiilor naive, simularea volumului, repetiția generală și, după rulare, analiza;
- `raport/`: auditul pre-execuție, trierea lui, corectura de după pilot și scheletul raportului.

## Cum se rulează

Folderul de lucru e o clonă a repo-ului. Înainte de orice sincronizare (`git pull`, `git reset`), datele noi din `data/` și `rezultate/` se urcă întâi în repo.

### Windows (PowerShell)

```powershell
cd D:\Users\User\Desktop\Experimente
git clone https://github.com/ovidiuboticiu/cand-sa-raspunda-consilierul Cand-Sa-Raspunda-Consilierul
cd Cand-Sa-Raspunda-Consilierul
python -m venv .venv
.venv\Scripts\python.exe -m pip install keyring
.venv\Scripts\python.exe -m unittest discover -s teste

# Pregătirea LM Studio, înaintea fiecărei sesiuni locale (GO sau NO-GO):
.venv\Scripts\python.exe unelte\pregateste_lmstudio.py --model qwen3.5-4b --context 8192 --runtime llama.cpp-win-x86_64-avx2@2.86.1 --cuantizare Q4_K_M

# Pilotul: 96 de mesaje locale (~1 h), apoi 192 de apeluri API (~0,8 USD):
.venv\Scripts\python.exe scripts\ruleaza.py pilot agent
.venv\Scripts\python.exe scripts\ruleaza.py pilot consilier
.venv\Scripts\python.exe scripts\raport_pilot.py pilot

# Mini-pilotul, după corectura unică:
.venv\Scripts\python.exe scripts\ruleaza.py minipilot agent
.venv\Scripts\python.exe scripts\ruleaza.py minipilot consilier
.venv\Scripts\python.exe scripts\raport_pilot.py minipilot

# După mini-pilot:
.venv\Scripts\python.exe scripts\repetitie.py
.venv\Scripts\python.exe scripts\ingheata.py
git add -A; git commit -m "Protocolul și codul înghețate"; git tag v1.0-inghetat; git push --follow-tags origin main v1.0-inghetat

# Rularea principală (~12 h local, în mai multe sesiuni, apoi 2.304 apeluri API), analiza și fișele de citit:
.venv\Scripts\python.exe scripts\ruleaza.py principal agent
.venv\Scripts\python.exe scripts\ruleaza.py principal consilier
.venv\Scripts\python.exe scripts\analiza.py
.venv\Scripts\python.exe scripts\raport_pilot.py validare
# după completarea fișelor:
.venv\Scripts\python.exe scripts\raport_pilot.py inventii
```

Cheia API se citește din Windows Credential Manager (serviciul `ExploratorConexiuni`) sau din variabila `ANTHROPIC_API_KEY` și nu se scrie în fișiere. Variabila opțională `CREDITE_API` indică registrul privat al creditelor; fără ea, programul cere suma rămasă. O sesiune se oprește cu Ctrl+C, după salvarea apelului curent, și se reia cu aceeași comandă. Un clic în fereastra PowerShell poate pune rularea pe pauză; se continuă cu o tastă.

### Linux și macOS

Testele și reproducerea analizei merg pe orice sistem. Rularea agentului e fixată pe runtime-ul Windows din protocol; în alt mediu ar fi o replicare, cu valorile adaptate într-o copie.

```bash
python3 -m venv .venv && .venv/bin/python -m pip install keyring
.venv/bin/python -m unittest discover -s teste
sha256sum -c scripts/SHA256SUMS                    # după înghețare; pe macOS: shasum -a 256 -c
```

## Reproducere și replicare

- **Reproducerea analizei:** după publicarea datelor, `python scripts/analiza.py --reproducere DOSAR_NOU` reface tabelele din jurnalele brute și le compară octet cu octet cu rezultatul oficial.
- **Replicarea:** o rulare nouă cu modelele e o replicare, nu o reproducere. Mediul fixat în `scripts/comun.py` se adaptează într-o copie.

## Licențe

Textele, datele și rezultatele: CC BY 4.0; codul: MIT. Detalii în [LICENSES.md](LICENSES.md).
