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


def limita_zero(n: int) -> float:
    """Daca toate cele n diferente pe incident sunt zero, bootstrapul da un interval fals de ingust. Limita exacta
    bilaterala 95% pentru proportia incidentelor cu diferenta nenula este 1 - 0,025^(1/n); o diferenta are cel mult
    marimea 1, deci aceeasi limita margineste si media diferentelor, in ambele directii."""
    return 100 * (1 - 0.025 ** (1 / n))


def bootstrap(d: dict, straturi: dict[str, list[str]], b: int, seed: int) -> dict:
    """d[caz] = diferenta pe caz. Se extrag doar cazurile complete (prezente in d), cu inlocuire, in interiorul
    fiecarui strat; straturile fara cazuri complete lipsesc. `ic_degenerat` = capete egale. Daca toate diferentele sunt
    zero, intervalul este cel exact din `limita_zero`; orice alt interval degenerat nu permite un verdict."""
    complete = {s: [c for c in straturi[s] if c in d] for s in sorted(straturi)}
    toate = [c for cs in complete.values() for c in cs]
    est, n = media(d, toate), len(toate)
    if est is None:
        return {"estimare": None, "ic95": None, "n": 0, "b": b, "ic_degenerat": False, "toate_zero": False}
    if all(d[c] == 0 for c in toate):
        lim = limita_zero(n)
        return {"estimare": est, "ic95": [-lim, lim], "n": n, "b": 0, "ic_degenerat": False, "toate_zero": True}
    L = math.lcm(*(Fraction(d[c]).denominator for c in toate))
    pe_strat = [[int(Fraction(d[c]) * L) for c in cs] for cs in complete.values() if cs]
    rng = random.Random(seed)
    sume = [sum(v for vs in pe_strat for v in rng.choices(vs, k=len(vs))) for _ in range(b)]
    ic = [Fraction(100 * x, n * L) for x in percentile(sume)]
    return {"estimare": est, "ic95": ic, "n": n, "b": b, "ic_degenerat": ic[0] == ic[1], "toate_zero": False}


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


MARJA_PP = 10                      # cresterea unui rezultat nefavorabil care trebuie exclusa (decizia autorului)


def verdict_bs(bs: dict, prag=PRAG_PP) -> str:
    if bs.get("ic_degenerat"):
        return "neconcludent"
    return verdict(bs.get("estimare"), bs.get("ic95"), prag)


def sub_marja(bs: dict, marja=MARJA_PP) -> bool:
    """Cresterea de cel putin `marja` e exclusa: limita de sus a IC 95% e strict sub ea. Un interval degenerat sau
    lipsa nu exclude nimic."""
    return bool(bs.get("ic95")) and not bs.get("ic_degenerat") and bs["ic95"][1] < marja


def peste_minus_marja(bs: dict, marja=MARJA_PP) -> bool:
    """O pierdere de cel putin `marja` e exclusa: limita de jos a IC 95% e strict peste -marja."""
    return bool(bs.get("ic95")) and not bs.get("ic_degenerat") and bs["ic95"][0] > -marja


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
