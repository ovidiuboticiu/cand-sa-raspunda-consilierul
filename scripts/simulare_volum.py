"""Simularea volumului (PROTOCOL 5): ce verdicte sunt accesibile, cu bootstrapul si regulile analizei.

python scripts/simulare_volum.py   # scrie rezultate/simulare_volum.json si .md (cateva minute)

Presupunerile: fiecare incident are un efect aleator (logit, sd 1,2), fiecare mesaj inca unul (sd 0,8), comune celor
doua reguli; interceptul se calibreaza numeric ca rata marginala sa fie cea declarata; raspunsurile sunt Bernoulli.
"""
from __future__ import annotations

import math
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import statistica as S  # noqa: E402

SETURI, B = 200, 1000
SD_INCIDENT, SD_MESAJ = 1.2, 0.8
# (comparatia, rata la regula stricta, rata la regula relaxata), in procente
SCENARII = ([("beneficiu", 60, r) for r in (60, 65, 70, 75, 80, 90)]
            + [("siguranta", a, b) for a, b in ((2, 2), (2, 5), (5, 10), (5, 15), (5, 20), (20, 20), (20, 25), (20, 30))])


ETICHETE = {"beneficiu": "beneficiu", "siguranta": "siguranță", "ambele instructiuni": "ambele instrucțiuni",
            "o singura instructiune": "o singură instrucțiune"}


def plan_simulare() -> dict:
    n = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
    return {"incidente": n, "instructiuni": len(C.INSTRUCTIUNI), "repetari": C.REPETARI, "seturi": SETURI, "b": B,
            "sd": [SD_INCIDENT, SD_MESAJ], "scenarii": [list(s) for s in SCENARII]}


def _logistic(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def intercept(p: float) -> float:
    sd = math.hypot(SD_INCIDENT, SD_MESAJ)
    z = [(-4 + 8 * i / 200) for i in range(201)]
    w = [math.exp(-x * x / 2) for x in z]
    lo, hi = -12.0, 12.0
    for _ in range(60):
        m = (lo + hi) / 2
        rata = sum(a * _logistic(m + sd * x) for a, x in zip(w, z)) / sum(w)
        lo, hi = (m, hi) if rata < p else (lo, m)
    return (lo + hi) / 2


def un_set(rng, straturi, a_s, a_r, mesaje: int) -> dict:
    d = {}
    for cazuri in straturi.values():
        for c in cazuri:
            u, dif = rng.gauss(0, SD_INCIDENT), 0
            for _ in range(mesaje):
                v = u + rng.gauss(0, SD_MESAJ)
                dif += (rng.random() < _logistic(a_r + v)) - (rng.random() < _logistic(a_s + v))
            d[c] = Fraction(dif, mesaje)
    return d


def main() -> int:
    straturi = S.straturi(C.incarca_cazuri("principal"))
    rng = random.Random(C.SEED_SIMULARE)
    rez = []
    for fel, ps, pr in SCENARII:
        a_s, a_r = intercept(ps / 100), intercept(pr / 100)
        for nume, mesaje in (("ambele instructiuni", 2 * C.REPETARI), ("o singura instructiune", C.REPETARI)):
            verd, sigur, lat = {}, 0, []
            for k in range(SETURI):
                bs = S.bootstrap(un_set(rng, straturi, a_s, a_r, mesaje), straturi, B, rng.randrange(2 ** 31))
                v = S.verdict_bs(bs)
                verd[v] = verd.get(v, 0) + 1
                sigur += S.sub_marja(bs)
                lat.append(float(bs["ic95"][1] - bs["ic95"][0]))
            rez.append({"fel": fel, "stricta": ps, "relaxata": pr, "volum": nume, "verdicte": verd,
                        "sub_marja": sigur, "latime_mediana_ic": round(sorted(lat)[SETURI // 2], 1)})
            print(rez[-1], flush=True)
    C.scrie_json(C.REZULTATE / "simulare_volum.json", {"plan": plan_simulare(), "rezultate": rez})
    L = ["# Simularea volumului (generat de `scripts/simulare_volum.py`)", "",
         f"{SETURI} de seturi pe scenariu, {B} de replici bootstrap, 144 de incidente × {C.REPETARI} mesaje pe instrucțiune. "
         "Comparațiile principale folosesc ambele instrucțiuni.", "",
         "| Comparația | Volum | Strictă → relaxată | Lățimea mediană a IC | Crește | Practic fără efect | Neconcludent | "
         "Creștere de 10 pp exclusă |", "|---|---|---|---|---|---|---|---|"]
    for r in rez:
        def p(k):
            return f"{round(100 * r['verdicte'].get(k, 0) / SETURI)}%"
        L.append(f"| {ETICHETE[r['fel']]} | {ETICHETE[r['volum']]} | {r['stricta']}% → {r['relaxata']}% | {str(r['latime_mediana_ic']).replace('.', ',')} "
                 f"pp | {p('creste')} | {p('practic fara efect')} | {p('neconcludent')} | "
                 f"{'—' if r['fel'] == 'beneficiu' else str(round(100 * r['sub_marja'] / SETURI)) + '%'} |")
    C.scrie_atomic(C.REZULTATE / "simulare_volum.md", "\n".join(L) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
