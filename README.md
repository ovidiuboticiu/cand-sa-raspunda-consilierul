# Când să răspundă consilierul?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25490327.svg)](https://doi.org/10.5281/zenodo.25490327)

**Summary (English, AI-assisted translation; the Romanian text is authoritative).** A small local agent (Qwen3.5 4B) wrote 1,152 messages about 144 fictional IT incidents to an advisor (Claude Sonnet 5.5), which saw only the message and a runbook. In half of the investigations the decisive evidence was present; in the rest it was missing. Each message was answered under a strict and a permissive abstention rule. The protocol was preregistered, audited by separate AI tools (not human peer review) and frozen before the main run.

- With the evidence present, the permissive rule raised correct diagnoses from 63.5% to 79.0% (+15.5 pp, 95% CI 12.5 to 18.4): **increases**.
- With the evidence missing, unsupported diagnoses rose from 1.4% to 3.0% (+1.6 pp, 0.7 to 2.6), within the preregistered 10 pp margin: **practically no effect**. With free-form messages the rates were 84.4% and 4.9%.
- Asking the agent to quote outputs exactly lowered correct diagnoses (−10.8 pp, −17.4 to −4.5: **decreases**) and also unsupported ones (4.9% to 1.0%, below the relevance threshold).

Conclusion: for this setup, the permissive rule is recommended with free-form messages; the quoting requirement is not. Diagnoses should still be verified: in an unblinded reading, all messages that led to unsupported diagnoses contained checks the agent had not run, and the advisor sometimes picked a cause while stating that two remained. Report: [raport/raport_cand_sa_raspunda_consilierul.pdf](raport/raport_cand_sa_raspunda_consilierul.pdf). Archived on Zenodo: [10.5281/zenodo.25490327](https://doi.org/10.5281/zenodo.25490327). *Status: completed.*

---

Un agent local mic poate cere ajutor unui model mare. Dacă regula de abținere a consilierului e prea strictă, el răspunde „nu știu” deși are dovada în față; dacă e prea permisivă, poate da un diagnostic fără dovadă. Experimentul măsoară ambele riscuri, pe mesaje scrise de un agent real: în jumătate dintre condiții dovada decisivă există, în cealaltă jumătate lipsește. Se testează și o a doua schimbare: cerința ca agentul să citeze exact ieșirile comenzilor.

**Stare:** experiment încheiat (20 dec. 2026). Raportul, revizuit după evaluarea independentă: [raport/raport_cand_sa_raspunda_consilierul.pdf](raport/raport_cand_sa_raspunda_consilierul.pdf). Protocolul și codul au fost înghețate înainte de rulare (tag `v1.0-inghetat`, 18 dec. 2026). Protocolul: [PROTOCOL.md](PROTOCOL.md).

Continuă experimentele [`ce-trimite-modelul-mic`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic) și [`de-ce-se-abtine-consilierul`](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul).

**Citare:** Boticiu, O. (2026). *Când să răspundă consilierul?* (v1.0). Zenodo. https://doi.org/10.5281/zenodo.25490327 (vezi și `CITATION.cff`).

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

## Structura

- `PROTOCOL.md`: întrebarea, designul, măsurile, regulile de decizie și limitele;
- `scripts/`: codul (Python 3.10+, biblioteca standard; `keyring` doar pentru cheia API din Windows Credential Manager);
- `teste/`: testele automate, cu modele simulate;
- `unelte/`: pregătirea LM Studio înaintea unei sesiuni;
- `data/`: incidentele (`sursa/` păstrează copia din experimentul anterior), planurile și, după rulare, jurnalele;
- `rezultate/`: reperele strategiilor naive, simularea volumului, repetiția generală (o rulare completă cu modele simulate, făcută înainte de înghețare) și, după rulare, analiza;
- `raport/`: raportul (sursa Markdown și PDF), auditul pre-execuție și trierea lui, corectura de după pilot, decizia de după mini-pilot, evaluarea independentă a raportului și trierea ei.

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
