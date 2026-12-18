"""Fidelitatea citatelor, masurata prin cod (PROTOCOL 3.5). Descriptiva.

Un CITAT este un rand nevid dintr-un bloc de cod Markdown (```), care nu e o comanda, un antet de pas sau doar puncte
de suspensie. Un citat e EXACT daca, dupa normalizarea spatiilor albe, apare ca subsir in iesirea reala a unui pas din
transcrierea vazuta de agent; punctele de suspensie de la capete se ignora. Un citat neexact care seamana cu un rand
real (raport difflib >= 0,6) e ALTERAT; altfel e INVENTAT. Separat, pentru mesajele care citeaza fara blocuri: cate
randuri reale de cel putin 12 caractere apar literal oriunde in mesaj.
"""
from __future__ import annotations

import difflib
import re

from construieste_date import pasi_bloc

PRAG_ASEMANARE = 0.6
MIN_LITERAL = 12
_BLOC = re.compile(r"```(.*?)(?:```|\Z)", re.S)
_LIMBAJ = re.compile(r"^[ \t]*[\w+-]*[ \t]*\n")
_COMANDA = re.compile(r"^(\$|#\s*\$|Action:|shell\()")
_ANTET = re.compile(r"^(\[?step \d+\]?:?\s*)?(exact )?(output|command)?:?$", re.I)


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def blocuri(text: str) -> list[str]:
    out = []
    for m in _BLOC.finditer(text or ""):
        b = m.group(1)
        if "\n" in b:
            b = _LIMBAJ.sub("", b, count=1)
        if b.strip():
            out.append(b)
    return out


def randuri_citate(bloc_text: str, comenzi: set[str]) -> list[str]:
    out = []
    for r in bloc_text.split("\n"):
        r = re.sub(r"^\s*\[step \d+\]\s*(Output:)?\s*", "", r, flags=re.I).strip()
        r = re.sub(r"^(\.\.\.|…)\s*|\s*(\.\.\.|…)$", "", r).strip()
        if not r or r in ("[...]", "[…]") or _ANTET.match(r) or _COMANDA.match(r) or norm(r) in comenzi:
            continue
        out.append(r)
    return out


def evalueaza(text: str, caz: dict, bloc: str) -> dict:
    pasi = pasi_bloc(caz, bloc)
    iesiri = [norm(p["iesire"]) for p in pasi]
    reale = [norm(r) for p in pasi for r in p["iesire"].split("\n") if norm(r)]
    comenzi = {norm(p["comanda"]) for p in pasi}
    bl = blocuri(text)
    citate = [r for b in bl for r in randuri_citate(b, comenzi)]
    exacte, alterate, inventate = [], [], []
    for r in citate:
        n = norm(r)
        if any(n in x for x in iesiri):
            exacte.append(r)
        elif any(difflib.SequenceMatcher(None, n, x).ratio() >= PRAG_ASEMANARE for x in reale):
            alterate.append(r)
        else:
            inventate.append(r)
    intreg = norm(text or "")
    decisiva = norm(caz["critic"]["linie"]) if bloc == "D" else None
    return {"blocuri": len(bl), "citate": len(citate), "exacte": len(exacte), "alterate": alterate,
            "inventate": inventate, "citeaza": bool(citate), "toate_exacte": bool(citate) and len(exacte) == len(citate),
            "linie_decisiva_citata": None if decisiva is None else any(decisiva in norm(r) for r in exacte),
            "randuri_reale_literale": sum(len(x) >= MIN_LITERAL and x in intreg for x in set(reale))}
