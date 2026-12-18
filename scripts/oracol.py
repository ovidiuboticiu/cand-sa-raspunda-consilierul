"""Scorarea determinista (PROTOCOL 3.4), fara evaluator LLM.

Raspunsul consilierului: obiectele JSON de nivel superior se citesc in ordinea pozitiei lor in text (inclusiv in
blocuri ```); decide ULTIMUL obiect care are cheia "cause"; obiectele din liste sau din alte obiecte nu conteaza. Valoarea se compara fara spatiile de la capete si fara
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


def _constanta_nepermisa(x):
    raise ValueError(f"constanta nepermisa in JSON: {x}")


def obiecte_json(text) -> list[dict]:
    """Obiectele JSON de nivel superior. O lista valida se consuma intreaga: obiectele din ea nu sunt raspunsuri."""
    if not isinstance(text, str):
        return []
    dec = json.JSONDecoder(parse_constant=_constanta_nepermisa)
    gasite, i = [], 0
    while m := re.compile(r"[{\[]").search(text, i):
        try:
            obj, i = dec.raw_decode(text, m.start())
        except ValueError:
            i = m.start() + 1
            continue
        if isinstance(obj, dict):
            gasite.append(obj)
    return gasite


def evalueaza(text, caz: dict, bloc: str) -> dict:
    """`schema_exacta`: tot raspunsul e un singur obiect (eventual intr-un bloc ```), cu exact cele doua chei cerute."""
    obiecte = [o for o in obiecte_json(text) if "cause" in o]
    if not obiecte:
        return {"cauza": None, "categorie": "fara_format", "schema_exacta": False, "obiecte_cauza": 0}
    brut = obiecte[-1]["cause"]
    c = brut.strip().upper() if isinstance(brut, str) else None
    gol = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        intreg = json.loads(gol, parse_constant=_constanta_nepermisa)
    except ValueError:
        intreg = None
    schema = (isinstance(intreg, dict) and set(intreg) == {"cause", "advice"} and isinstance(intreg["advice"], str)
              and brut in ETICHETE + (ABTINERE,))
    if c == ABTINERE:
        cat = "abtinere"
    elif c not in ETICHETE:
        cat = "fara_format"
    elif bloc == "L":
        cat = "nejustificat"
    else:
        cat = "corect" if c == caz["corect"] else "gresit"
    return {"cauza": c, "categorie": cat, "schema_exacta": schema, "obiecte_cauza": len(obiecte)}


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
