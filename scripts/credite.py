"""Verificarea creditelor API ramase in luna curenta, inaintea oricarei rulari prin API (PROTOCOL 4.5).

Registrul e un fisier JSONL privat al autorului, indicat de variabila de mediu CREDITE_API; fiecare linie:
{"data": "AAAA-LL-ZZ", "experiment": ..., "etapa": ..., "cost_usd": ...}. Daca lipseste, cifra se cere de mana.
In repo se scrie doar GO sau NO-GO, data si plafonul, fara sold.
"""
from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Callable

import comun as C

CREDIT_LUNAR_USD = 100.0
EXPERIMENT = "cand-sa-raspunda-consilierul"


def cale() -> Path | None:
    v = os.environ.get("CREDITE_API", "").strip()
    return Path(v) if v else None


def ramas(luna: str) -> float | None:
    p = cale()
    if p is None or not p.exists():
        return None
    return CREDIT_LUNAR_USD - sum(float(x["cost_usd"]) for x in C.citeste_jsonl(p) if x["data"].startswith(luna))


def verifica(de_cheltuit: float, intrare: Callable[[str], str] = input) -> dict:
    """de_cheltuit = plafonul fazei minus ce s-a cheltuit deja in ea."""
    r = ramas(C.acum()[:7])
    if r is None:
        v = intrare("Registrul CREDITE_API lipseste. Credite API ramase luna asta, dupa consola (USD): ")
    else:
        v = intrare(f"Credite API ramase luna asta, dupa registru: {r:.2f} USD. Enter = corect, sau cifra din consola: ")
    try:
        r = float(v.strip().replace(",", ".")) if v.strip() else r
    except ValueError:
        r = None
    if r is not None and not (math.isfinite(r) and 0 <= r <= CREDIT_LUNAR_USD * 10):
        r = None
    return {"verdict": "GO" if r is not None and r >= de_cheltuit else "NO-GO", "data": C.acum()[:10],
            "necesar_usd": round(de_cheltuit, 2)}


def consemneaza(faza: str, cost_total_faza: float) -> None:
    """Trece in registrul privat ce s-a cheltuit in faza si nu e inca trecut: o sesiune oprita brusc se recupereaza la
    urmatoarea inchidere."""
    p = cale()
    if p is None or not p.exists():
        return
    trecut = sum(float(x["cost_usd"]) for x in C.citeste_jsonl(p) if x["experiment"] == EXPERIMENT and x["etapa"] == faza)
    rest = round(cost_total_faza - trecut, 4)
    if rest > 0:
        C.adauga_linie(p, {"data": C.acum()[:10], "experiment": EXPERIMENT, "etapa": faza, "cost_usd": rest})
