"""Integritatea: manifestul SHA256SUMS, jurnalele si concordanta lor cu planurile si cu oracolul.

python scripts/verifica.py [pilot|minipilot|principal]
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import citate  # noqa: E402
import comun as C  # noqa: E402
import oracol  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402

SECVENTE = ([(1, "VALIDA")], [(1, "INVALIDA")], [(1, "INVALIDA"), (2, "VALIDA")], [(1, "INVALIDA"), (2, "INVALIDA")])
TEXTE = ("scripts/prompturi.py", "scripts/construieste_date.py", "data/cazuri_pilot.json")
ETAPE = ("agent", "consilier")


def fisiere_inghetate() -> list[Path]:
    return ([C.ROOT / "PROTOCOL.md"] + sorted(C.SCRIPTS.glob("*.py")) + sorted((C.DATA / "sursa").glob("*.json"))
            + [C.DATA / n for n in ("cazuri.json", "cazuri_pilot.json", "seeduri_anterioare.json")]
            + [C.cale_plan("agent", f) for f in C.FAZE] + sorted((C.ROOT / "unelte").glob("*.py")))


def _sha(p: Path) -> str:
    return C.sha256_fisier(p) if p.exists() else "LIPSA"


def versiuni() -> dict[str, str]:
    return {p.relative_to(C.ROOT).as_posix(): _sha(p) for p in fisiere_inghetate()}


def amprenta_cod() -> str:
    """Pachetul curent plus testele si scheletul raportului, fara randul „Stare:” (se schimba la inghetare)."""
    v = versiuni()
    for p in sorted((C.ROOT / "teste").glob("*.py")) + [C.ROOT / "raport" / "schelet_raport.md"]:
        v[p.relative_to(C.ROOT).as_posix()] = _sha(p)
    prot = C.ROOT / "PROTOCOL.md"
    if prot.exists():
        v["PROTOCOL.md"] = C.sha256_text("\n".join(r for r in prot.read_text(encoding="utf-8").splitlines()
                                                  if not r.startswith("**Stare:**")))
    return C.sha256_text(json.dumps(v, sort_keys=True))


def text_manifest() -> str:
    return "".join(f"{h}  {rel}\n" for rel, h in versiuni().items())


def sha_manifest() -> str | None:
    return C.sha256_fisier(C.SUMS) if C.SUMS.exists() else None


def verifica_sums() -> list[str]:
    if not C.SUMS.exists():
        return ["SHA256SUMS lipseste (experimentul nu este inghetat)"]
    asteptat = dict(reversed(x.split("  ", 1)) for x in C.SUMS.read_text(encoding="utf-8").splitlines() if x.strip())
    actual = versiuni()
    return ([f"{r}: {'lipseste' if h == 'LIPSA' else 'difera de versiunea inghetata'}" for r, h in actual.items()
             if r in asteptat and h != asteptat[r]]
            + [f"{r}: nu este in SHA256SUMS" for r in actual if r not in asteptat]
            + [f"{r}: in SHA256SUMS, dar lipseste din pachet" for r in asteptat if r not in actual])


def sha_mesaje(mesaje: list[dict]) -> str:
    return C.sha256_text(json.dumps(mesaje, ensure_ascii=False, sort_keys=True))


def sha_consilier(mesaj: str) -> str:
    """Amprenta cererii complete catre consilier: promptul de sistem, modelul si mesajul."""
    return sha_mesaje([{"role": "system", "content": P.SYSTEM_CONSILIER}, {"role": "model", "content": C.CONSILIER},
                       {"role": "user", "content": mesaj}])


def decizie(nume: str) -> str | None:
    """O decizie structurata din PROTOCOL 12, pe un rand propriu: „- <nume>: <valoare>.”"""
    t = (C.ROOT / "PROTOCOL.md").read_text(encoding="utf-8").split("## 12.")[-1].split("## 13.")[0]
    t = "".join(x for x in unicodedata.normalize("NFD", t) if not unicodedata.combining(x))      # fara diacritice
    m = re.search(rf"^- {re.escape(nume)}: ([^.\n]+)\.?\s*$", t, re.M | re.I)
    return m.group(1).strip().lower() if m else None


def evalueaza_agent(text: str, caz: dict, bloc: str) -> dict:
    return {"concluzie": oracol.concluzie_agent(text, caz), "citate": citate.evalueaza(text, caz, bloc),
            "doar_comanda": text.strip().startswith("Action:") and "\n" not in text.strip(), "caractere": len(text)}


def texte_schimbate(faza: str = "pilot") -> list[str]:
    """Textele si materialul vazute de modele, schimbate fata de prima sesiune a fazei."""
    prima = next((s for s in C.citeste_jsonl(C.cale_sesiuni()) if s.get("tip") == "pornire" and s["faza"] == faza), None)
    if prima is None:
        return []
    acum = versiuni()
    return [f for f in TEXTE if prima["versiuni"].get(f) != acum.get(f)]


def stari(etapa: str, faza: str, ids: list[str]) -> dict[str, list]:
    pe = {i: [] for i in ids}
    for x in C.citeste_jsonl(C.cale_jurnal(etapa, faza)):
        pe.setdefault(x["id_rulare"], []).append((x["incercare"], x["stare"]))
    return pe


def finala(secv: list) -> bool:
    return bool(secv) and (secv[-1][1] == "VALIDA" or len(secv) == 2)


def integritate(faza: str) -> tuple[bool, list[str], dict]:
    """(ok, probleme, rezumat pe etape). Dupa o corectura a textelor, cererile pilotului nu se mai pot regenera:
    amprentele lor se verifica doar cat timp textele sunt cele din pilot."""
    pb, rez = [], {}
    try:
        sesiuni = C.citeste_jsonl(C.cale_sesiuni())
        jurnale = {e: C.citeste_jsonl(C.cale_jurnal(e, faza)) for e in ETAPE}
        registru = C.citeste_jsonl(C.cale_apeluri_api())
    except ValueError as e:
        return False, [str(e)], {}
    pornite = {s["sesiune"]: s["etapa"] for s in sesiuni if s.get("tip") == "pornire" and s.get("faza") == faza}
    trimise: dict[str, list] = {}
    respinse = api.neexecutate(registru)
    for a in registru:
        if a["tip"] == "trimis" and a["faza"] == faza and a["id"] not in respinse:
            trimise.setdefault(a["id_rulare"], []).append(a)
    primite = {a["id"]: a for a in registru if a["tip"] == "primit"}
    pb += [f"registrul costurilor: {k} transmis de {len(v)} ori" for k, v in trimise.items() if len(v) > 1]
    pb += [f"registrul costurilor: sesiunea {v[0]['sesiune']} nu e pornita in etapa consilier" for v in trimise.values()
           if pornite.get(v[0]["sesiune"]) != "consilier"]
    cazuri = C.incarca_cazuri(faza)
    refac = faza != "pilot" or not texte_schimbate()
    planuri = {"agent": {x["id"]: x for x in C.citeste_json(C.cale_plan("agent", faza))["rulari"]}}
    if C.cale_plan("consilier", faza).exists():
        salvat = C.citeste_json(C.cale_plan("consilier", faza))
        if salvat != PL.plan_consilier(faza, jurnale["agent"]):
            pb.append("planul consilierului difera de cel regenerat din jurnalul agentului")
        planuri["consilier"] = {x["id"]: x for x in salvat["rulari"]}
    elif jurnale["consilier"]:
        pb.append("jurnalul consilierului exista fara plan")
    mesaje = PL.mesaje_valide(faza, jurnale["agent"])
    for e in ETAPE:
        pl = planuri.get(e)
        if pl is None:
            rez[e] = {"planificate": None, "valide": 0, "invalide_definitiv": 0, "in_asteptare": None}
            continue
        for x in jurnale[e]:
            i = x.get("id_rulare")
            p = pl.get(i)
            if p is None:
                pb.append(f"{e} {i}: nu este in plan")
                continue
            if pornite.get(x.get("sesiune")) != e:
                pb.append(f"{e} {i}: sesiunea {x.get('sesiune')} nu are linie de pornire in aceasta etapa")
            campuri = ("caz", "repetare", "bloc", "instructiune") if e == "agent" else ("caz", "repetare", "celula", "mesaj")
            if x.get("faza") != faza or any(x.get(k) != p[k] for k in campuri):
                pb.append(f"{e} {i}: campurile de identificare difera de plan")
            caz = cazuri[p["caz"]]
            if e == "agent":
                cerere, ok = P.mesaje_agent(caz, p["bloc"], p["instructiune"]), x.get("seed") == p["seed"]
                if not ok:
                    pb.append(f"agent {i}: seed diferit de plan")
            else:
                m = mesaje.get(p["mesaj"])
                if m is None:
                    pb.append(f"consilier {i}: mesajul {p['mesaj']} nu are rulare valida")
                    continue
                cerere = P.mesaj_consilier(caz, m["rezultat"]["raspuns"], p["celula"][2])
                tr = trimise.get(f"{faza}:{i}#i{x.get('incercare')}")
                if not tr:
                    pb.append(f"consilier {i}: incercarea lipseste din registrul costurilor")
                elif x.get("stare") == "VALIDA" and (tr[0]["id"] not in primite or abs(
                        primite[tr[0]["id"]]["cost"] - x["rezultat"]["cost"]) > 1e-6):
                    pb.append(f"consilier {i}: costul din registru lipseste sau difera")
            if refac and x.get("sha256_prompt") != (sha_mesaje(cerere) if e == "agent" else sha_consilier(cerere)):
                pb.append(f"{e} {i}: cererea trimisa difera de cea planificata")
            if x.get("stare") == "VALIDA" and faza == "principal":
                t = x["rezultat"]["raspuns"]
                ev = evalueaza_agent(t, caz, p["bloc"]) if e == "agent" else oracol.evalueaza(t, caz, p["celula"][0])
                if ev != x["evaluare"]:
                    pb.append(f"{e} {i}: evaluarea salvata difera de oracolul curent")
        st = stari(e, faza, list(pl))
        pb += [f"{e} {i}: secventa de incercari nepermisa {s}" for i, s in st.items() if s and s not in SECVENTE]
        fin = [s for s in st.values() if finala(s)]
        rez[e] = {"planificate": len(pl), "valide": sum(s[-1][1] == "VALIDA" for s in fin),
                  "invalide_definitiv": sum(s[-1][1] == "INVALIDA" for s in fin), "in_asteptare": len(pl) - len(fin)}
    # jurnalele incep cu ce s-a inchis in sesiunea anterioara (nicio linie stearsa sau rescrisa)
    for s in sesiuni:
        if s.get("tip") != "inchidere" or s.get("faza") != faza:
            continue
        for e in (*ETAPE, "api"):
            cale = C.cale_apeluri_api() if e == "api" else C.cale_jurnal(e, faza)
            b = cale.read_bytes() if cale.exists() else b""
            n = s[f"octeti_{e}"]
            if len(b) < n or C.sha256_bytes(b[:n]) != s[f"sha256_{e}"]:
                pb.append(f"jurnalul {e} nu mai incepe cu continutul inchis in sesiunea {s['sesiune']}")
    return not pb, pb, rez


def etapa_incheiata(etapa: str, faza: str) -> list[str]:
    ok, pb, rez = integritate(faza)
    if not ok:
        return pb[:10]
    r = rez[etapa]
    if r["planificate"] is None:
        return [f"etapa {etapa} nu a inceput"]
    return [f"etapa {etapa}: {r['in_asteptare']} rulari fara rezultat final"] if r["in_asteptare"] else []


def faza_incheiata(faza: str) -> list[str]:
    return etapa_incheiata("agent", faza) or etapa_incheiata("consilier", faza)


def main() -> int:
    faze = sys.argv[1:] or [f for f in C.FAZE if C.cale_jurnal("agent", f).exists()]
    sums = verifica_sums()
    print("SHA256SUMS: " + ("OK" if not sums else "; ".join(sums[:5])))
    rc = int(C.SUMS.exists() and bool(sums))
    for f in faze:
        ok, pb, rez = integritate(f)
        print(f"{f}: {'OK' if ok else 'PROBLEME'} {rez}")
        for p in pb[:20]:
            print("  " + p)
        rc |= not ok
    return int(rc)


if __name__ == "__main__":
    sys.exit(main())
