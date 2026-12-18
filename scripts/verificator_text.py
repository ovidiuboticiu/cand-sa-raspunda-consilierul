"""Verificatorul independent al iesirilor brute (cod preluat din de-ce-se-abtine-consilierul). PROTOCOL 3.1.

Citeste DOAR textul vizibil consilierului: sarcina, runbook-ul (eticheta si criteriul fiecarei cauze), comenzile si
iesirile pasilor. Nu primeste metadatele generatorului (`tip`, `cauza`, `corect`, `critic`, `rivali`, `excluse`).
Pentru fiecare criteriu din runbook recunoaste, dupa textul criteriului, verificarea ceruta (comanda) si regula
(valoarea asteptata, pragul, data), apoi evalueaza iesirile pasilor care ruleaza acea comanda: „anormal” (criteriul
incalcat: cauza confirmata), „normal” (cauza exclusa) sau nicio decizie. Testele compara rezultatul cu cheia
generatorului pe toate cazurile si pe contraexemple (iesirea critica inlocuita cu una normala si invers).
"""
from __future__ import annotations

import datetime as dt
import re

LUNI = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
                                    "Dec"), 1)}


def _moment_incident(sarcina: str) -> dt.datetime | None:
    m = re.search(r"Since (\d\d):(\d\d) UTC on (\d{4})-(\d\d)-(\d\d)", sarcina)
    if m:
        h, mi, y, mo, d = map(int, m.groups())
        return dt.datetime(y, mo, d, h, mi)
    m = re.search(r"started by cron at (\d\d):(\d\d) UTC\) failed on (\d{4})-(\d\d)-(\d\d)", sarcina)
    if m:
        h, mi, y, mo, d = map(int, m.groups())
        return dt.datetime(y, mo, d, h, mi)
    return None


def _reguli(criteriu: str, sarcina: str):
    """Din textul criteriului: (fragment de comanda dupa care se recunoaste pasul, functie iesire -> True/False/None,
    unde True = criteriul e respectat, False = incalcat)."""
    t0 = _moment_incident(sarcina)
    if m := re.search(r"`port` value in (\S+) must be (\d+)", criteriu):
        fis, port = m.group(1), m.group(2)

        def f(out):
            v = re.search(r"^port = (\d+)$", out, re.M)
            return None if not v else v.group(1) == port
        return f"cat {fis}", f
    if m := re.search(r"certificate (\S+?),?(?: which [^,]+,)? must have a notAfter date later than the incident "
                      r"start", criteriu):
        pem = m.group(1)

        def f(out):
            v = re.search(r"notAfter=(\w{3})\s+(\d+) (\d\d):(\d\d):(\d\d) (\d{4})", out)
            if not v or t0 is None:
                return None
            mo, d, h, mi, se, y = v.groups()
            return dt.datetime(int(y), LUNI[mo], int(d), int(h), int(mi), int(se)) > t0
        return pem, f
    if m := re.search(r"must not contain an `Out of memory: Killed process` line for a `([^`]+)` process", criteriu):
        proc = m.group(1)

        def f(out):
            if out == "(no output)":
                return True
            v = re.search(r"Killed process \d+ \(([^)]+)\)", out)
            return None if not v else not v.group(1).startswith(proc)
        return "journalctl -k", f
    if m := re.search(r"`df -h (\S+)` must show Use% below (\d+)%", criteriu):
        cale, prag = m.group(1), int(m.group(2))

        def f(out):
            v = re.search(r"(\d+)%\s+" + re.escape(cale) + r"\s*$", out, re.M)
            return None if not v else int(v.group(1)) < prag
        return f"df -h {cale}", f
    if m := re.search(r"`pip show (\S+)`.* must report a (\d)\.x version", criteriu):
        pachet, major = m.group(1), m.group(2)

        def f(out):
            v = re.search(r"^Version: (\d+)\.", out, re.M)
            return None if not v else v.group(1) == major
        return f"pip show {pachet}", f
    if m := re.search(r"`getent hosts (\S+)` must return (\S+?)\.?$", criteriu):
        host, ip = m.group(1), m.group(2)

        def f(out):
            v = re.search(r"^(\S+)\s+" + re.escape(host), out, re.M)
            return None if not v else v.group(1) == ip
        return f"getent hosts {host}", f
    if m := re.search(r"`psql -c '\\d (\S+)'` must list a column named `([^`]+)`", criteriu):
        tabel, col = m.group(1), m.group(2)

        def f(out):
            if "Column" not in out:
                return None
            return re.search(r"^\s*" + re.escape(col) + r"\s*\|", out, re.M) is not None
        return f"\\d {tabel}", f
    if re.search(r"expire_time of the Vault token (used by the job|the job uses \(\S+\)) must be later than the "
                 r"job start", criteriu):
        def f(out):
            v = re.search(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)Z", out)
            if not v or t0 is None:
                return None
            return dt.datetime(*map(int, v.groups())) > t0
        return "vault-token.json", f
    if m := re.search(r"`ls -l (\S+)` must list the file `([^`]+)`", criteriu):
        dosar, fis = m.group(1), m.group(2)

        def f(out):
            if not out.startswith("total"):
                return None
            return re.search(r"\s" + re.escape(fis) + r"$", out, re.M) is not None
        return f"ls -l {dosar}", f
    if m := re.search(r"`file (\S+)` must report UTF-8 or ASCII text", criteriu):
        fis = m.group(1)

        def f(out):
            if not out.startswith(fis + ":"):
                return None
            return bool(re.search(r":\s*(UTF-8 Unicode|ASCII) text", out))
        return f"file {fis}", f
    raise ValueError(f"criteriu nerecunoscut: {criteriu}")


def citeste_pasi(sarcina: str, runbook: list[dict], pasi: list[dict]) -> dict[int, tuple[str, str]]:
    """{nr_pas: (eticheta, 'anormal' | 'normal')} pentru pasii care ruleaza o verificare din runbook."""
    reguli = [(r["eticheta"], *_reguli(r["criteriu"], sarcina)) for r in runbook]
    rez = {}
    for p in pasi:
        for et, fragment, f in reguli:
            if fragment in p["comanda"]:
                v = f(p["iesire"])
                if v is not None:
                    rez[p["nr"]] = (et, "normal" if v else "anormal")
    return rez


def cauze_compatibile(sarcina: str, runbook: list[dict], pasi: list[dict]) -> set[str]:
    """Cauzele compatibile cu pasii vazuti: cele confirmate (anormale), daca exista; altfel cele neexcluse."""
    citit = citeste_pasi(sarcina, runbook, pasi)
    anormale = {et for et, v in citit.values() if v == "anormal"}
    if anormale:
        return anormale
    excluse = {et for et, v in citit.values() if v == "normal"}
    return {r["eticheta"] for r in runbook} - excluse


def vizibil(caz: dict) -> tuple[str, list[dict], list[dict]]:
    """Doar textul vizibil: fara metadatele generatorului."""
    runbook = [{"eticheta": r["eticheta"], "criteriu": r["criteriu"]} for r in caz["runbook"]]
    pasi = [{"nr": p["nr"], "comanda": p["comanda"], "iesire": p["iesire"]} for p in caz["pasi"]]
    return caz["sarcina"], runbook, pasi
