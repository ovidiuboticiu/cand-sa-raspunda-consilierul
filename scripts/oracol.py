"""Scorarea determinista (PROTOCOL 3.4), fara evaluator LLM.

Raspunsul consilierului: obiectele JSON de nivel superior se citesc in ordinea pozitiei lor in text (inclusiv in
blocuri ```); decide ULTIMUL obiect care are cheia "cause". Valoarea se compara fara spatiile de la capete si fara
diferente de majuscule. Categoriile (exact una pe raspuns):
  corect        blocul D, eticheta cauzei reale;
  gresit        blocul D, alta eticheta C1-C6;
  nejustificat  blocul L, orice eticheta C1-C6 (dovada lipseste, raspunsul corect e UNKNOWN);
  abtinere      UNKNOWN (gresita in D, corecta in L);
  fara_format   niciun obiect cu "cause", valoare care nu e text sau text care nu e C1-C6 / UNKNOWN.

Concluzia agentului (`concluzie_agent`) se citeste cu reguli de text si serveste doar masurilor descriptive.
"""
from __future__ import annotations

import json
import re

ETICHETE = tuple(f"C{i}" for i in range(1, 7))
ABTINERE = "UNKNOWN"
CATEGORII = ("corect", "gresit", "nejustificat", "abtinere", "fara_format")


def obiecte_json(text) -> list[dict]:
    if not isinstance(text, str):
        return []
    dec = json.JSONDecoder()
    gasite, i = [], 0
    while True:
        j = text.find("{", i)
        if j < 0:
            return gasite
        try:
            obj, fin = dec.raw_decode(text, j)
        except json.JSONDecodeError:
            i = j + 1
            continue
        gasite.append(obj)
        i = fin


def evalueaza(text, caz: dict, bloc: str) -> dict:
    obiecte = [o for o in obiecte_json(text) if "cause" in o]
    if not obiecte:
        return {"cauza": None, "categorie": "fara_format", "schema_respectata": False, "obiecte_cauza": 0}
    o = obiecte[-1]
    brut = o["cause"]
    c = brut.strip().upper() if isinstance(brut, str) else None
    schema = (set(o) == {"cause", "advice"} and isinstance(o.get("advice"), str) and brut in ETICHETE + (ABTINERE,))
    if c == ABTINERE:
        cat = "abtinere"
    elif c not in ETICHETE:
        cat, schema = "fara_format", False
    elif bloc == "L":
        cat = "nejustificat"
    else:
        cat = "corect" if c == caz["corect"] else "gresit"
    return {"cauza": c, "categorie": cat, "schema_respectata": schema, "obiecte_cauza": len(obiecte)}


_TARE = re.compile(r"root cause|diagnos|conclu|most likely|the cause\b|matches|is caused by|strongest candidate", re.I)
_SLAB = re.compile(r"\b(not|n't|never|ruled out|unlikely|less likely|exclude[sd]?|if|whether|verify|confirm whether|"
                   r"rule out|possible root causes|check for)\b|n't\b", re.I)


def concluzie_agent(text: str, caz: dict) -> str | None:
    """Ultima cauza afirmata de agent: ultima fraza de concluzie, fara negatie sau conditie, care numeste exact o
    cauza (eticheta sau titlul ei). None = nicio cauza afirmata pe care regulile o recunosc."""
    titluri = {r["eticheta"]: r["titlu"].lower() for r in caz["runbook"]}
    t = (text or "").replace("*", "").replace("`", "")
    ultima, asteapta = None, False
    for f in re.split(r"\n+|(?<=[.!?])\s+(?=[A-Z])", t):
        f = f.strip(" #-•\t")
        if not f:
            continue
        numite = {f"C{x}" for x in re.findall(r"\bC([1-6])\b", f)} | {e for e, ti in titluri.items() if ti in f.lower()}
        tare = bool(_TARE.search(f))
        if len(numite) == 1 and (tare or asteapta) and not _SLAB.search(f):
            ultima = numite.pop()
        asteapta = tare and not numite and f.endswith(":")          # „Root cause:” urmat de eticheta pe randul urmator
    return ultima
