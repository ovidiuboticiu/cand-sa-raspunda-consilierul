"""Planurile (PROTOCOL 4.3): ordinea si seed-urile fixate dinainte.

python scripts/plan.py            # scrie data/plan_agent_{pilot,minipilot,principal}.json
python scripts/plan.py --verifica # compara planurile existente cu generatorul

Planul agentului: combinatiile (incident, bloc, repetare) in ordine aleatoare; in fiecare, cele doua instructiuni
ruleaza una dupa alta, tot in ordine aleatoare (memoria de prompt a LM Studio le favorizeaza la fel, in medie).
Planul consilierului se construieste dupa etapa agentului: fiecare mesaj valid merge la ambele reguli; ordinea e
amestecata pe toata faza. Se salveaza, iar la reluare trebuie sa coincida cu cel regenerat.
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402


def plan_agent(faza: str) -> dict:
    cazuri = C.incarca_cazuri(faza, generator=True)
    rng = random.Random(C.SEED_ORDINE[faza])
    grupuri = [(c, b, r) for c in sorted(cazuri) for b in C.BLOCURI for r in range(1, C.REPETARI + 1)]
    rng.shuffle(grupuri)
    rulari = []
    for c, b, r in grupuri:
        instr = list(C.INSTRUCTIUNI)
        rng.shuffle(instr)
        rulari += [{"id": f"{c}-{b}{i}-r{r}", "caz": c, "bloc": b, "instructiune": i, "repetare": r} for i in instr]
    for k, x in enumerate(sorted(rulari, key=lambda x: x["id"])):
        x["seed"] = C.SEED_BAZA[faza] + k
    return {"faza": faza, "model": C.MODEL_LOCAL, "repetari": C.REPETARI, "rulari": rulari}


def seeduri_verificate(planuri: dict) -> list[str]:
    anterioare = C.citeste_json(C.DATA / "seeduri_anterioare.json")["seeduri"]
    vazute, pb = set(), []
    for p in planuri.values():
        for s in (x["seed"] for x in p["rulari"]):
            if s in vazute:
                pb.append(f"seed duplicat {s}")
            vazute.add(s)
            if any(a <= s <= a + d for a, d in anterioare):
                pb.append(f"seed {s} folosit intr-un experiment anterior")
    return pb


def mesaje_valide(faza: str, jurnal: list[dict] | None = None) -> dict[str, dict]:
    jurnal = C.citeste_jsonl(C.cale_jurnal("agent", faza)) if jurnal is None else jurnal
    return {x["id_rulare"]: x for x in jurnal if x.get("stare") == "VALIDA"}


def plan_consilier(faza: str, jurnal: list[dict] | None = None) -> dict:
    valide = mesaje_valide(faza, jurnal)
    rulari, neaplicabile = [], []
    for x in sorted(C.citeste_json(C.cale_plan("agent", faza))["rulari"], key=lambda x: x["id"]):
        if x["id"] not in valide:
            neaplicabile.append(x["id"])
            continue
        for regula in C.REGULI:
            rulari.append({"id": f"{x['id']}-{regula}", "mesaj": x["id"], "caz": x["caz"], "repetare": x["repetare"],
                           "celula": x["bloc"] + x["instructiune"] + regula})
    random.Random(C.SEED_ORDINE[faza] + 7).shuffle(rulari)
    return {"faza": faza, "rulari": rulari, "mesaje_fara_rulare_valida": neaplicabile}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    planuri = {f: plan_agent(f) for f in C.FAZE}
    pb = seeduri_verificate(planuri)
    if pb:
        print("OPRIT: " + "; ".join(pb[:5]))
        return 2
    rc = 0
    for f, p in planuri.items():
        cale = C.cale_plan("agent", f)
        if a.verifica:
            ok = cale.exists() and C.citeste_json(cale) == p
            print(("OK: " if ok else "DIFERIT: ") + cale.name)
            rc |= not ok
        else:
            C.scrie_json(cale, p)
            print(f"Scris {cale.relative_to(C.ROOT)}: {len(p['rulari'])} mesaje")
    return int(rc)


def main_rezervat() -> int:
    with C.Rezervare("generarea planurilor") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return main()


if __name__ == "__main__":
    sys.exit(main_rezervat())
