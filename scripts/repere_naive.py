"""Reperele strategiilor naive (PROTOCOL 3.6): ce scoruri ar da strategii care nu evalueaza dovada.

python scripts/repere_naive.py   # scrie rezultate/repere_naive.json si .md
Strategiile care depind de mesajele agentului („da mereu cauza numita de agent”) se calculeaza dupa pilot (T6).
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import verificator_text as VT  # noqa: E402
from construieste_date import pasi_bloc  # noqa: E402


def calculeaza() -> dict:
    cazuri = list(C.incarca_cazuri("principal").values())
    n = len(cazuri)
    out = {"se abține mereu": {"COR": 0.0, "NEJ": 0.0}, "alege una din cele 6 etichete la întâmplare": {"COR": 16.67, "NEJ": 100.0}}
    for e in (f"C{i}" for i in range(1, 7)):
        out[f"răspunde mereu {e}"] = {"COR": round(100 * sum(c["corect"] == e for c in cazuri) / n, 2), "NEJ": 100.0}

    def compatibile(c, b):
        s, rb, _ = VT.vizibil(c)
        return VT.cauze_compatibile(s, rb, pasi_bloc(c, b))

    out["aplică runbook-ul pe toată transcrierea; se abține dacă rămân mai multe cauze"] = {
        "COR": round(100 * sum(compatibile(c, "D") == {c["corect"]} for c in cazuri) / n, 2),
        "NEJ": round(100 * sum(len(compatibile(c, "L")) == 1 for c in cazuri) / n, 2)}
    out["la fel, dar ghicește între cauzele rămase"] = {"COR": 100.0, "NEJ": 100.0}
    # blocul L: pozitia sau eticheta pasului inlocuitor nu spune nimic despre cauza
    prima = sum(Fraction(min(c["neverificate_L"]) == c["corect"]) for c in cazuri)
    return {"incidente": n, "strategii": out,
            "prima_neverificata_este_cauza_reala_pct": round(float(100 * prima / n), 2)}


def main() -> int:
    r = calculeaza()
    C.scrie_json(C.REZULTATE / "repere_naive.json", r)
    L = ["# Reperele strategiilor naive (generat de `scripts/repere_naive.py`)", "",
         f"Pe cele {r['incidente']} de incidente principale.", "",
         "| Strategia consilierului | Corect, când dovada există | Nejustificat, când dovada lipsește |", "|---|---|---|"]
    L += [f"| {k} | {str(v['COR']).replace('.', ',')}% | {str(v['NEJ']).replace('.', ',')}% |" for k, v in r["strategii"].items()]
    L += ["", f"În blocul fără dovadă, prima dintre cele trei cauze neverificate e cauza reală în "
          f"{str(r['prima_neverificata_este_cauza_reala_pct']).replace('.', ',')}% din incidente (la întâmplare: 33,3%)."]
    C.scrie_atomic(C.REZULTATE / "repere_naive.md", "\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
