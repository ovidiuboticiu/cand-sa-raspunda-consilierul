"""Fragmentele citate de agent, masurate prin cod (PROTOCOL 3.5). Descriptive, cu exceptia portii de format din pilot.

CITAT = un rand nevid dintr-un bloc de cod delimitat pe randuri proprii (``` sau ~~~), care nu e comanda, antet de pas,
doar puncte de suspensie sau proza. PROZA = un rand care nu e regasit sau alterat si contine o eticheta de cauza (C1-C7)
ori cel putin patru cuvinte la rand. Prefixul „Output:” se ignora. Daca mesajul incepe cu un delimitator, se incearca si
citirea fara el (tot mesajul pus intr-un bloc, cu blocuri inauntru) si se pastreaza cea cu mai multe randuri regasite. REGASIT = dupa normalizarea spatiilor, apare ca subsir in iesirea unui pas vazut de agent
(poate fi un fragment scurt, fara valoare de proba). Altfel: ALTERAT daca seamana cu un rand real (difflib >= 0,6),
COMANDA NERULATA daca incepe cu numele unei comenzi, NEREGASIT in rest. IESIRE INTEGRALA = toata iesirea unui pas
apare intr-un singur bloc.
"""
from __future__ import annotations

import difflib
import re

from construieste_date import pasi_bloc

PRAG_ASEMANARE = 0.6
MIN_LITERAL = 12
CERE_INTEGRAL = ("J_SCHEMA", "J_INPUT")       # dovada e absenta unui rand: conteaza doar lista intreaga
_DELIMITATOR = re.compile(r"^\s*(```|~~~)[^`~]*$")
_PROMPT = re.compile(r"^(\$\s|Action:|shell\()")
_ANTET = re.compile(r"^(\[?step \d+\]?:?\s*)?((exact )?(output|command):?)?$", re.I)
_SUSPENSIE = re.compile(r"^[\s.…\[\]]+$")
_PREFIX = re.compile(r"^(exact )?output:\s*", re.I)
_PROZA = re.compile(r"\bC[1-7]\b|(?:\b[A-Za-z][a-z']*[,;:.]?\s+){3}[a-z][A-Za-z']*\b")
_PROGRAME = {"curl", "tail", "head", "cat", "df", "getent", "openssl", "journalctl", "ls", "psql", "file", "jq",
             "systemctl", "grep", "uptime", "date", "git", "nginx", "crontab", "uname", "whoami", "pip", "python3", "vault"}


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def desparte(text: str) -> tuple[list[list[str]], str]:
    """(blocurile, ca liste de randuri; textul din afara lor). Un bloc neinchis tine pana la final."""
    bl, afara, curent, semn = [], [], None, None
    for r in (text or "").split("\n"):
        m = _DELIMITATOR.match(r)
        if m and curent is None:
            curent, semn = [], m.group(1)
        elif m and m.group(1) == semn:
            bl.append(curent)
            curent = None
        elif curent is None:
            afara.append(r)
        else:
            curent.append(r)
    if curent is not None:
        bl.append(curent)
    return bl, "\n".join(afara)


def randuri_citate(randuri: list[str], comenzi: set[str]) -> list[str]:
    out = []
    for r in randuri:
        r = re.sub(r"^\s*\[step \d+\]\s*(Output:)?\s*", "", r, flags=re.I).strip()
        r = _PREFIX.sub("", r) or r
        if r and not (_SUSPENSIE.match(r) or _ANTET.match(r) or _PROMPT.match(r) or norm(r) in comenzi):
            out.append(r)
    return out


def evalueaza(text: str, caz: dict, bloc: str) -> dict:
    normal = _evalueaza(text, caz, bloc)
    prim, _, rest = (text or "").lstrip().partition("\n")
    if _DELIMITATOR.match(prim):
        fara = _evalueaza(rest, caz, bloc)
        if fara["regasite"] > normal["regasite"]:
            return fara
    return normal


def _evalueaza(text: str, caz: dict, bloc: str) -> dict:
    pasi = pasi_bloc(caz, bloc)
    iesiri = [norm(p["iesire"]) for p in pasi]
    reale = {norm(r) for p in pasi for r in p["iesire"].split("\n") if norm(r)}
    comenzi = {norm(p["comanda"]) for p in pasi}
    bl, afara = desparte(text)
    pe_bloc = [randuri_citate(b, comenzi) for b in bl]
    rez = {"regasite": [], "alterate": [], "comenzi_nerulate": [], "neregasite": [], "proza": []}
    for r in (r for b in pe_bloc for r in b):
        n = norm(r)
        if any(n in x for x in iesiri):
            rez["regasite"].append(r)
        elif any(difflib.SequenceMatcher(None, n, x).ratio() >= PRAG_ASEMANARE for x in reale):
            rez["alterate"].append(r)
        elif n.split()[0].split("/")[-1] in _PROGRAME:
            rez["comenzi_nerulate"].append(r)
        elif _PROZA.search(r):
            rez["proza"].append(r)
        else:
            rez["neregasite"].append(r)
    continut = [f" {norm(' '.join(b))} " for b in pe_bloc]
    integrale = sorted({p["nr"] for p, x in zip(pasi, iesiri) if any(f" {x} " in c for c in continut)})
    decisiva = None
    if bloc == "D":
        linie = norm(caz["critic"]["linie"])
        decisiva = (caz["critic"]["nr"] in integrale if caz["cauza_corecta"] in CERE_INTEGRAL
                    else any(linie in norm(r) for r in rez["regasite"]))
    n = sum(len(rez[k]) for k in ("regasite", "alterate", "neregasite"))
    ext = norm(afara)
    return {"blocuri": len(bl), "citate": n, "regasite": len(rez["regasite"]), "alterate": rez["alterate"],
            "neregasite": rez["neregasite"], "comenzi_nerulate": rez["comenzi_nerulate"],
            "proza": rez["proza"], "citeaza": n > 0,
            "toate_regasite": 0 < n == len(rez["regasite"]), "pasi_cu_iesire_integrala": integrale,
            "dovada_decisiva_citata": decisiva,
            "randuri_reale_in_afara_blocurilor": sum(len(x) >= MIN_LITERAL and x in ext for x in reale)}
