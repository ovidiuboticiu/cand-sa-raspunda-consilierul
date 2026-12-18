"""Repetitia generala (PROTOCOL 8), cu modele simulate, in foldere temporare. Dupa corectura unica, inainte de inghetare.

python scripts/repetitie.py
  0. testele automate;
  1. cel mai rau caz: mesaje la limita de tokeni, raspunsuri taiate, fara format, refuzuri, erori HTTP, conexiuni
     pierdute, model gresit; rularea se opreste curat la plafon, se reia si se incheie;
  2. traseul complet, cu aceleasi functii ca in rularea reala: pilot, corectura, mini-pilot, inghetare, commit si tag
     intr-un repo Git temporar, rulare principala, analiza o singura data, reproducere; si refuzurile asteptate;
  3. scheletul raportului are sectiunile si locul fiecarui tabel;
  4. fiecare promisiune din protocol are o verificare, iar fiecare definitie are functia si testul ei.
Scrie rezultate/repetitie.json (inghetarea refuza fara el), promisiuni.md, definitii.md si repetitie/tabele_raport_simulat.md.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza as A  # noqa: E402
import api  # noqa: E402
import comun as C  # noqa: E402
import ingheata as I  # noqa: E402
import lmstudio  # noqa: E402
import raport_pilot as RP  # noqa: E402
import ruleaza as R  # noqa: E402
import simulare as SIM  # noqa: E402
import verifica as V  # noqa: E402

SRC = C.ROOT
CHEIE = "cheie-simulata"
CUVINTE = ("se verifică", "se reface", "se completează", "se fixează", "se consemnează", "înainte de înghețare")
PROMISIUNI = [
    ("rezultatul se reface din el", "api.recupereaza; test_raspuns_platit_recuperat"),
    ("rândurile schimbate se verifică din nou", "raport_pilot.reverifica; test_reverificarea_fiselor"),
    ("se verifică la fiecare apel", "lmstudio.interpreteaza, api.interpreteaza; teste/test_unitati"),
    ("se verifică la începutul fiecărei sesiuni", "ruleaza._mediu, lmstudio.verifica_model_incarcat"),
    ("se verifică independent", "verificator_text; teste/test_material"),
    ("se verifică pe toate textele", "teste/test_material (reparatiile, coerenta)"),
    ("Limitele finale se fixează după pilot", "ingheata.probleme_inghetare (limitele de tokeni)"),
    ("Plafonul principal se fixează după pilot", "ingheata.probleme_inghetare; ruleaza._pregateste_consilier"),
    ("Creditele rămase se verifică", "credite.verifica, apelata de ruleaza._pregateste_consilier"),
    ("Prețurile se verifică din nou înainte de înghețare", "ingheata: api.PRETURI_REVERIFICATE"),
    ("Simularea se reface", "ingheata: simulare_volum.plan_simulare"),
    ("se completează pentru fiecare rând", "raport_pilot.probleme_fise, apelata de ingheata"),
    ("se consemnează în secțiunea 12", "ingheata: verifica.decizie, randurile structurate"),
    ("se consemnează în raport", "raport/schelet_raport.md, sectiunea 5"),
    ("Repetiția generală se reface", "ingheata: amprenta_cod din repetitie.json"),
]
DEFINITII = [
    ("3.4: decide ultimul obiect JSON de nivel superior cu cheia cause", "oracol.evalueaza", "test_ultimul_obiect_decide"),
    ("3.4: obiectele din liste nu contează; schema exactă pe tot răspunsul", "oracol.evalueaza", "test_liste_si_schema"),
    ("3.4: fără spații la capete, fără diferențe de majuscule", "oracol.evalueaza", "test_majuscule_si_spatii"),
    ("3.4: categoriile, pe blocuri", "oracol.evalueaza", "test_categorii_pe_blocuri"),
    ("3.5: citatul, fragmentul regăsit, ieșirea integrală", "citate.evalueaza", "test_citate"),
    ("3.5: proza din blocuri nu e citat; mesajul pus întreg într-un bloc", "citate.evalueaza", "test_proza_din_blocuri_nu_e_citat"),
    ("3.5: cauza numită de agent", "oracol.concluzie_agent", "test_concluzia_agentului"),
    ("4.1: marcajul </think> scris de model", "lmstudio.interpreteaza", "test_marcaj_think_scris_de_model"),
    ("3.1: o cauză compatibilă în D, trei în L", "verificator_text.cauze_compatibile", "test_suficienta"),
    ("3.1: reparațiile materialului", "construieste_date.repara", "test_reparatii"),
    ("2.1: blocurile diferă printr-un pas, instrucțiunile printr-o cerință, regulile printr-o clauză", "prompturi",
     "test_un_singur_factor"),
    ("4.4: reluarea unică; răspunsul salvat nu se cere din nou", "ruleaza, api.recupereaza", "test_raspuns_platit_recuperat"),
    ("6.1: perechea pe mesaj, media pe incident și pe instrucțiuni", "analiza.rate", "test_diferenta_pe_caz"),
    ("6.2: regulile de verdict, cu limite stricte", "statistica.verdict", "test_verdicte_la_limite"),
    ("6.2: intervalul degenerat și limita exactă la zero", "statistica.bootstrap", "test_degenerat_si_zero"),
    ("6.3: deciziile pe fiecare instrucțiune", "analiza.decizii", "test_decizii_regula"),
    ("6.3: decizia despre citare", "analiza._citarea", "test_decizii_citare"),
    ("7.2: porțile pilotului", "raport_pilot.raport", "test_portile_pilotului"),
]
SECTIUNI = ["## Rezumat", "## Abstract", "## 1. ", "## 2. ", "## 3. ", "## 4. ", "## 5. ", "## 6. ", "## 7. ", "## 8. ",
            "## 9. ", "## 10. ", "## 11. ", "## Bibliografie", "## Anexe"]
TACUT = {"intrare": lambda _: "", "somn": lambda _: None}


def copie(dest: Path) -> None:
    for d in ("scripts", "teste", "raport"):
        shutil.copytree(SRC / d, dest / d, ignore=shutil.ignore_patterns("__pycache__", "SHA256SUMS", "*.pdf"))
    shutil.copytree(SRC / "data" / "sursa", dest / "data" / "sursa")
    for f in ["cazuri.json", "cazuri_pilot.json", "seeduri_anterioare.json"] + [f"plan_agent_{x}.json" for x in C.FAZE]:
        shutil.copy2(SRC / "data" / f, dest / "data" / f)
    shutil.copy2(SRC / "PROTOCOL.md", dest / "PROTOCOL.md")
    for f in ("repere_naive.json", "simulare_volum.json"):
        (dest / "rezultate").mkdir(exist_ok=True)
        shutil.copy2(SRC / "rezultate" / f, dest / "rezultate" / f)


def scrie_go() -> None:
    import datetime as dt
    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    C.scrie_json(C.REZULTATE / "pregatire_lmstudio" / f"pregatire_sim_{ora}.json",
                 {"ora_utc": ora, "model": C.MODEL_LOCAL, "context": C.CONTEXT, "verdict": "GO"})


def agent(faza, sim=None, **kw):
    scrie_go()
    return R.ruleaza(faza, "agent", apel_local=sim or SIM.Agent(), get_json=SIM.get_json, runtime_ls=SIM.runtime_ls,
                     **{**TACUT, **kw})


def consilier(faza, tr, **kw):
    def intrare(_):
        return "100"
    return R.ruleaza(faza, "consilier", transport=tr, cheie_api=CHEIE, **{**TACUT, "intrare": intrare, **kw})


def completeaza_fise(faza: str) -> None:
    for nume in ("fisa_agent.csv", "fisa_consilier.csv"):
        p = C.REZULTATE / faza / nume
        rs = RP._citeste_csv(p.read_text(encoding="utf-8"))
        for r in rs:
            r["verificat"] = "ok"
            if r.get("bloc") == "L":
                r["verificare_inventata"] = "nu"
        C.scrie_atomic(p, RP._csv(list(rs[0]), [list(r.values()) for r in rs]))


def pilot(faza: str, seed: int) -> bool:
    ok = agent(faza) == 0 and consilier(faza, SIM.Transport(seed=seed)) == 0 and RP.executa(faza) == 0
    completeaza_fise(faza)
    return ok


def git_temporar(*a: str) -> None:
    subprocess.run(["git", "-C", str(C.ROOT), "-c", "user.name=sim", "-c", "user.email=sim@example.invalid", "-c",
                    "commit.gpgsign=false", "-c", "core.autocrlf=false", *a], check=True, capture_output=True)


def pas1(rap: dict) -> list[str]:
    pb, vechi = [], R.PLAFON_USD["pilot"]
    if agent("pilot", SIM.Agent(maxim=True)) != 0:
        pb.append("cel mai rau caz: etapa agent nu s-a incheiat")
    maxim = R.maxim_ramas("pilot")
    try:
        R.PLAFON_USD["pilot"] = 1.0
        if consilier("pilot", SIM.Transport("cel_mai_rau", 1)) != 4:
            pb.append("cel mai rau caz: un maxim absolut peste plafon nu a fost refuzat")
        R.PLAFON_USD["pilot"] = round(maxim + 0.01, 2)           # maximul incape, dar reluarile il pot depasi
        coduri, transport = [], SIM.Transport("cel_mai_rau", 2)

        def coboara_plafonul(corp, antete):                        # dupa 40 de apeluri, plafonul ajunge aproape de sold
            if transport.n == 40:
                R.PLAFON_USD["pilot"] = api.sold("pilot")["total"] + 0.05
            return transport(corp, antete)
        for _ in range(200):
            coduri.append(consilier("pilot", coboara_plafonul))
            if coduri[-1] in (0, 4):
                break
        if coduri[-1] != 4:
            pb.append(f"cel mai rau caz: rularea nu s-a oprit la plafon ({coduri[-1]})")
        s = api.sold("pilot")["total"]
        if s > R.PLAFON_USD["pilot"] + 1e-9:
            pb.append(f"cel mai rau caz: soldul {s} a trecut de plafon")
        R.PLAFON_USD["pilot"] = 2 * maxim
        for _ in range(200):
            coduri.append(consilier("pilot", transport))
            if coduri[-1] == 0:
                break
        ok, probleme, stare = V.integritate("pilot")
        if coduri[-1] != 0 or not ok or stare["consilier"]["in_asteptare"]:
            pb.append(f"cel mai rau caz: reluarea nu s-a incheiat curat ({coduri[-3:]}, {probleme[:3]}, {stare})")
        rap["cel_mai_rau_caz"] = {"coduri": sorted(set(coduri)), "stare": stare,
                                  "categorii": {k: sum(x["evaluare"]["categorie"] == k for x in RP.valide("consilier", "pilot"))
                                                for k in ("corect", "gresit", "nejustificat", "abtinere", "fara_format")}}
    finally:
        R.PLAFON_USD["pilot"] = vechi
    return pb


def pas2(rap: dict) -> list[str]:
    pb = []
    vechi = (api.LIMITA_FINALA, lmstudio.LIMITA_FINALA, api.PRETURI_REVERIFICATE, dict(R.PLAFON_USD))

    def cere(cond, mesaj):
        if not cond:
            pb.append("traseu complet: " + mesaj)
    try:
        cere(pilot("pilot", 3), "pilotul nu s-a incheiat")
        initial = C.citeste_json(C.REZULTATE / "pilot" / "poarta.json")
        cere(not initial["validitate"] and not initial["plafon"], f"porti activate pe date care trebuiau sa treaca: {initial}")
        m = C.SCRIPTS / "prompturi.py"
        C.scrie_atomic(m, m.read_text(encoding="utf-8") + "\n# corectura simulata\n")
        cere(agent("pilot") == 2, "pilotul se poate continua cu texte schimbate")
        cere(any("mini-pilotul e obligatoriu" in x for x in I.probleme_inghetare()), "mini-pilotul nu e cerut")
        cere(pilot("minipilot", 4), "mini-pilotul nu s-a incheiat")
        cere(I.ingheata() == 2, "inghetarea trece fara preturi reverificate si fara repetitie")
        api.LIMITA_FINALA = lmstudio.LIMITA_FINALA = True
        api.PRETURI_REVERIFICATE = "simulat"
        # repetitia in curs nu se poate verifica pe sine: in copie, dovada ei se scrie aici
        C.scrie_json(C.REZULTATE / "repetitie.json", {"trecuta": True, "amprenta_cod": V.amprenta_cod()})
        cere(I.ingheata() == 0, f"inghetarea refuza: {I.probleme_inghetare()[:4]}")
        cere(agent("principal") == 2, "rularea principala porneste fara Git")
        git_temporar("init", "-q")
        git_temporar("add", "-A")
        git_temporar("commit", "-q", "-m", "inghetare simulata")
        cere(agent("principal") == 2, "rularea principala porneste fara tag")
        git_temporar("tag", I.TAG)
        cere(agent("principal") == 0, "etapa agent principala nu s-a incheiat")
        cere(consilier("principal", SIM.Transport(seed=5)) == 0, "etapa consilier principala nu s-a incheiat")
        cere(A.executa() == 0, "analiza a esuat")
        cere(A.executa() == 2, "a doua executie a analizei nu e refuzata")
        cere(A.reproducere(C.ROOT / "reproducere") == 0, "reproducerea nu e identica")
        a = C.citeste_json(C.REZULTATE / "principal" / "analiza.json")
        cere(all(c["valide"] == 288 for c in a["celule"].values()), "celule incomplete")
        cere(all(c["verdict"] != "neestimabil" for c in a["comparatii"]), "comparatii neestimabile")
        tab = (C.REZULTATE / "principal" / "tabele_raport.md").read_text(encoding="utf-8")
        cere(all(f"## T{i}." in tab for i in range(1, 10)), "tabele lipsa")
        RP.scrie_fise("principal", *RP.esantion_validare())
        inv = RP.inventii()
        cere(set(inv) == {"V_nejustificat", "V_abtinere", "C_nejustificat", "C_abtinere"}
             and all(x["necitite"] == x["mesaje"] > 0 for x in inv.values()), f"esantionul verificarilor inventate: {inv}")
        (C.REZULTATE / "principal" / "analiza_incheiata.json").unlink()
        cere(A.executa() == 2, "analiza se poate repeta dupa pierderea marcajului")
        C.scrie_atomic(SRC / "rezultate" / "repetitie" / "tabele_raport_simulat.md",
                       tab.replace("# Tabelele raportului", "# DATE SIMULATE, nu rezultate — tabelele raportului", 1))
        rap["traseu_complet"] = {"volum": a["volum"], "decizii_pe_date_simulate": a["decizii"]}
    finally:
        api.LIMITA_FINALA, lmstudio.LIMITA_FINALA, api.PRETURI_REVERIFICATE = vechi[:3]
        R.PLAFON_USD.update(vechi[3])
    return pb


def in_folder_nou(pas, rap: dict) -> list[str]:
    with tempfile.TemporaryDirectory() as t:
        copie(Path(t))
        C.seteaza_radacina(Path(t))
        try:
            return pas(rap)
        finally:
            C.seteaza_radacina(SRC)


def pas3() -> list[str]:
    p = SRC / "raport" / "schelet_raport.md"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    return ([f"scheletul raportului nu are „{s.strip()}”" for s in SECTIUNI if s not in t]
            + [f"scheletul nu indica tabelul T{i}" for i in range(1, 10) if f"T{i}" not in t])


def pas4(rap: dict) -> list[str]:
    pb, L = [], ["# Promisiunile protocolului (generat de `scripts/repetitie.py`)", "", "| Promisiunea | Verificarea |", "|---|---|"]
    lista = [f.strip(" -|*") for r in (SRC / "PROTOCOL.md").read_text(encoding="utf-8").split("\n")
             for f in re.split(r"(?<=[.;])\s+", r) if any(k in f.lower() for k in CUVINTE)]
    for f in lista:
        v = next((v for frag, v in PROMISIUNI if frag.lower() in f.lower()), None)
        L.append(f"| {f.replace('|', '/')} | {v or '**LIPSĂ**'} |")
        if v is None:
            pb.append(f"promisiune fara verificare: {f}")
    C.scrie_atomic(SRC / "rezultate" / "promisiuni.md", "\n".join(L) + "\n")
    teste = "\n".join(p.read_text(encoding="utf-8") for p in (SRC / "teste").glob("*.py"))
    L = ["# Definițiile din protocol (generat de `scripts/repetitie.py`)", "", "| Definiția | Funcția | Testul |", "|---|---|---|"]
    for d, f, t in DEFINITII:
        L.append(f"| {d} | `{f}` | `{t}` |")
        if f"def {t}(" not in teste:
            pb.append(f"definitie fara test: {t}")
    C.scrie_atomic(SRC / "rezultate" / "definitii.md", "\n".join(L) + "\n")
    rap["promisiuni"] = len(lista)
    return pb


def main() -> int:
    os.environ.pop("CREDITE_API", None)                  # costurile simulate nu ajung in registrul real
    rap: dict = {"ora_utc": C.acum()}
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "teste"], cwd=SRC, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    pb = [] if r.returncode == 0 else ["testele automate au esuat:\n" + r.stderr[-2000:]]
    pb += in_folder_nou(pas1, rap) + in_folder_nou(pas2, rap) + pas3() + pas4(rap)
    rap.update({"trecuta": not pb, "probleme": pb, "amprenta_cod": V.amprenta_cod()})
    C.scrie_json(C.REZULTATE / "repetitie.json", rap)
    print(json.dumps(rap, ensure_ascii=False, indent=1))
    print("REPETITIA GENERALA: " + ("TRECUTA" if not pb else "NETRECUTA"))
    return int(bool(pb))


if __name__ == "__main__":
    sys.exit(main())
