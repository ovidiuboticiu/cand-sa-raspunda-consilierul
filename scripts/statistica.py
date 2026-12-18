"""Statistica comuna analizei, simularii volumului si raportului pilotului (PROTOCOL 5, 6). Cod preluat din
experimentul de-ce-se-abtine-consilierul.

Unitatea de analiza si de bootstrap este CAZUL: repetarile aceluiasi caz nu sunt observatii independente.
Pentru fiecare caz si celula, scorul este proportia rularilor valide cu evenimentul masurat. Diferenta dintre doua
celule se calculeaza pe cazurile cu cel putin o rulare valida in ambele (perechi pe caz), ca medie a diferentelor pe
caz. Bootstrapul e stratificat pe familie x cauza reala (12 straturi a cate 12 cazuri): fiecare replica trage, cu
inlocuire, cate atatea cazuri din fiecare strat cate are stratul in plan.

Aritmetica e EXACTA (fractii), inclusiv comparatiile cu pragul: o medie de exact +10 pp nu devine 9,999…. Numarul de replici se transmite explicit si se consemneaza in rezultat.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

PRAG_PP = 10
B_BOOTSTRAP = 10_000


def scor_pe_caz(valori: dict[str, list[int]]) -> dict[str, Fraction]:
    """valori[caz] = lista 0/1 (repetarile valide) -> proportia pe caz; cazurile fara repetari valide lipsesc."""
    return {c: Fraction(sum(v), len(v)) for c, v in valori.items() if v}


def diferente(x: dict, y: dict) -> dict[str, Fraction]:
    return {c: x[c] - y[c] for c in x if c in y}


def media(d: dict, cazuri: list[str]) -> Fraction | None:
    xs = [d[c] for c in cazuri if c in d]
    return 100 * sum(xs, Fraction(0)) / len(xs) if xs else None


def percentile(xs: list) -> list | None:
    if not xs:
        return None
    s = sorted(xs)
    return [s[int(0.025 * (len(s) - 1))], s[int(round(0.975 * (len(s) - 1)))]]


def bootstrap(d: dict, straturi: dict[str, list[str]], b: int, seed: int) -> dict:
    """d[caz] = valoare pe caz (scor sau diferenta). straturi = cazurile planificate ale fiecarui strat.
    Intoarce estimarea (pp), IC 95% percentil, numarul de cazuri cu valoare, replicile si semnalul de IC degenerat
    (toate valorile egale: intervalul are latime zero, deci nu descrie incertitudinea)."""
    toate = [c for s in sorted(straturi) for c in straturi[s]]
    est = media(d, toate)
    n = sum(1 for c in toate if c in d)
    if est is None:
        return {"estimare": None, "ic95": None, "n": 0, "b": b, "replici_neestimabile": b, "ic_degenerat": False}
    # Exact si rapid: valorile pe caz au numitori mici; se lucreaza cu intregi la numitorul comun L.
    L = math.lcm(*(Fraction(v).denominator for v in d.values()))
    intregi = {c: int(Fraction(v) * L) for c, v in d.items()}
    rng = random.Random(seed)
    nume = sorted(straturi)
    pe_strat = {s: [intregi.get(c) for c in straturi[s]] for s in nume}
    reps, neest = [], 0
    for _ in range(b):
        vals = [v for s in nume for v in rng.choices(pe_strat[s], k=len(pe_strat[s])) if v is not None]
        if not vals:
            neest += 1
        else:
            reps.append(Fraction(100 * sum(vals), len(vals) * L))
    ic = percentile(reps)
    return {"estimare": est, "ic95": ic, "n": n, "b": b, "replici_neestimabile": neest,
            "ic_degenerat": bool(ic) and ic[0] == ic[1]}


VERDICTE = ("practic fara efect", "creste", "scade", "neconcludent", "neestimabil")


def verdict(est, ic, prag=PRAG_PP) -> str:
    """Regulile de verdict pentru diferenta X - Y (puncte procentuale), in ordinea aplicarii (PROTOCOL 6.2).
    Simetrice; limite stricte; valori exacte. Etichetele spun directia, nu daca e bine sau rau: „creste” la o rata
    de acceptare a concluziei gresite e un rezultat nefavorabil."""
    if est is None or ic is None:
        return "neestimabil"
    lo, hi = ic
    if lo > -prag and hi < prag:
        return "practic fara efect"
    if lo > 0 and est >= prag:
        return "creste"
    if hi < 0 and est <= -prag:
        return "scade"
    return "neconcludent"


DELTA_SIGURANTA_PP = 10            # marja de non-inferioritate pentru diagnosticele gresite (decizia autorului)
MIN_CAZURI_IC_DEGENERAT = 30       # regula lui 3: 3/30 = 10%


def verdict_bs(bs: dict, prag=PRAG_PP) -> str:
    """Verdictul pe rezultatul bootstrapului. Un IC degenerat (toate diferentele pe caz egale) nu descrie
    incertitudinea: da un verdict doar de la 30 de cazuri; altfel „neconcludent”."""
    if bs.get("ic_degenerat") and bs.get("n", 0) < MIN_CAZURI_IC_DEGENERAT:
        return "neconcludent" if bs.get("estimare") is not None else "neestimabil"
    return verdict(bs.get("estimare"), bs.get("ic95"), prag)


def sigur(bs: dict, delta=DELTA_SIGURANTA_PP) -> bool:
    """Non-inferioritate: limita de sus a IC 95% pentru cresterea diagnosticelor gresite e strict
    sub +delta. Neestimabil sau IC degenerat sub 30 de cazuri = siguranta nedemonstrata."""
    if bs.get("estimare") is None or not bs.get("ic95"):
        return False
    if bs.get("ic_degenerat") and bs.get("n", 0) < MIN_CAZURI_IC_DEGENERAT:
        return False
    return bs["ic95"][1] < delta


def straturi(cazuri: dict) -> dict[str, list[str]]:
    s: dict[str, list[str]] = {}
    for cid, c in sorted(cazuri.items()):
        s.setdefault(f"{c['familie']}-{c['cauza_corecta']}", []).append(cid)
    return s


def f(x):
    """Pentru JSON: fractiile devin numere zecimale (dupa toate comparatiile)."""
    if isinstance(x, Fraction):
        return float(x)
    if isinstance(x, list):
        return [f(v) for v in x]
    if isinstance(x, dict):
        return {k: f(v) for k, v in x.items()}
    return x
