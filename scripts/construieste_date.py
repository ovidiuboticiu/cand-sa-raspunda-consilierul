"""Construieste cazurile (PROTOCOL 3.1) din incidentele publice ale experimentului de-ce-se-abtine-consilierul.

python scripts/construieste_date.py            # scrie data/cazuri.json (144) si data/cazuri_pilot.json (12)
python scripts/construieste_date.py --verifica # compara fisierele existente cu generatorul

Sursa (data/sursa/, copie octet cu octet) se transforma determinist:
  1. repararea iesirilor nerealiste sau contradictorii (functia `repara`, lista completa in PROTOCOL 3.1);
  2. blocul L: pasul decisiv se inlocuieste cu un pas neutru care nu mai apare in transcriere, deci raman 14 pasi.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402

NR_PASI = 14
FARA_IESIRE = "(no output)"
CAMPURI = ("id", "familie", "serviciu", "clasa_distanta", "distanta", "sarcina", "runbook", "nota_runbook", "pasi",
           "cauza_corecta", "corect", "rivali", "excluse", "critic", "cuvinte")
# Pasii neutri, fara ora si fara legatura cu vreo cauza: cei din sursa si, cand toti apar deja, doi comuni.
COMUNI = [("whoami", "ops"), ("date +%Z", "UTC")]
NEUTRI = {
    "W": [("cat /etc/hostname", "app-03"),             # fara versiunea Python: 3.11.9 s-ar confunda cu biblioteca 3.x
          ("git -C /opt/{svc} log --oneline -3",
           "a3f91c2 Update README\n7be2d40 Add request id to access log\n19c0e7a Tidy unit tests"),
          ("ls /opt/{svc}", "bin\nconf\nlogs\nREADME.md\nrequirements.txt\nvenv"),
          ("systemctl is-enabled {svc}", "enabled"),
          ("nginx -t", "nginx: the configuration file /etc/nginx/nginx.conf syntax is ok\n"
                       "nginx: configuration file /etc/nginx/nginx.conf test is successful")],
    "J": [("cat /etc/hostname", "etl-02"), ("python3 --version", "Python 3.11.9"),
          ("git -C /opt/etl log --oneline -3",
           "c41d0e9 Document retry settings\n5a2b7f1 Tidy loader logging\n0d93ac4 Bump copyright year"),
          ("ls /opt/etl", "conf\njobs\nlib\nREADME.md\nrun.sh"),
          ("systemctl is-enabled {svc}.timer", "disabled"),
          ("head -n 4 /opt/etl/README.md",
           "# ETL jobs\n\nEach job is started by run.sh with its name. Logs go to /var/log/etl/<job>.log.\n"
           "Contact: data platform team.")],
}


def _ora(caz: dict) -> int:
    return int(re.search(r"(?:Since|by cron at) (\d\d):", caz["sarcina"]).group(1))


def _ceas(caz: dict, nr: int) -> str:
    """Ora curenta la pasul nr: creste cu 30 s pe pas, dupa ultimele linii de jurnal ale incidentului."""
    start = (52 * 60 + 40) if caz["familie"] == "W" else (30 * 60 + 10)
    s = start + 30 * (nr - 1)
    return f"{_ora(caz):02d}:{s // 60:02d}:{s % 60:02d}"


def _repara_pas(caz: dict, p: dict) -> dict:
    cmd, out, svc = p["comanda"], p["iesire"], caz["serviciu"]
    if out == "-- No entries --":                                 # grep nu lasa sa treaca acest mesaj
        out = FARA_IESIRE
    if cmd.startswith("uptime"):
        out = re.sub(r"^ \d\d:\d\d:\d\d", " " + _ceas(caz, p["nr"]), out)
    if cmd.startswith("date -u"):                                 # formatul GNU: ziua pe doua pozitii, cu spatiu
        out = re.sub(r"\d\d:\d\d:\d\d", _ceas(caz, p["nr"]), out)
        out = re.sub(r"Dec 0(\d)", r"Dec  \1", out)
    if cmd == f"ls /etc/{svc}":                                   # certificatul citit de openssl apare in listare
        out += "  db-client.pem"
    if re.fullmatch(r"ls /\S+", cmd):                             # fara terminal, ls scrie un nume pe rand
        out = "\n".join(sorted(out.split(), key=str.casefold))
    if cmd == "python3 --version" and caz["familie"] == "W":      # 3.11.9 s-ar confunda cu versiunea 3.x a bibliotecii
        cmd, out = "uname -r", "6.8.0-48-generic"
    out = out.replace("5a2b7f1 Rename variable in loader", "5a2b7f1 Tidy loader logging")
    if cmd.startswith("crontab"):                                 # cron porneste unitatea descrisa in sarcina
        out = re.sub(r"/opt/etl/run\.sh (\S+)", r"sudo /usr/bin/systemctl start \1.service", out)
    if cmd.startswith("grep WARN /var/log/etl"):                  # fara interogarea lenta, care ar sugera acces reusit
        cmd, out = cmd.replace("tail -n 3", "tail -n 2"), "\n".join(out.split("\n")[:2])
    if cmd.endswith("pip show fastpool"):
        cmd += ' | grep -E "^(Name|Version|Summary|Location):"'
    if cmd.startswith("psql"):                                    # lista completa a coloanelor, in ordine
        tabel = re.search(r"raw\.(\w+)", cmd).group(1)
        cmd = ("psql -h warehouse.internal -At -c \"select column_name from information_schema.columns where "
               f"table_schema='raw' and table_name='{tabel}' order by ordinal_position\"")
        out = "\n".join(r.split("|")[0].strip() for r in out.split("\n")[2:])
    if cmd.startswith("getent"):                                  # latimea fixa a coloanei IP
        out = f"{out.split()[0]:<15} db.internal"
    if cmd.startswith("tail -n 3 /var/log/nginx"):
        out = re.sub(r":(41|44|52) \[error\]", lambda m: f":{m.group(1)}:{int(m.group(1)) % 37:02d} [error]", out)
    if cmd.startswith("tail -n 4 /var/log/"):
        out = out.replace("INFO health check ok", "INFO access log rotated")
    if cmd.startswith("systemctl status"):                        # doar proprietatea stabila, nu afisarea prescurtata
        cmd, out = f"systemctl is-failed {svc}.service", "failed"
    if cmd.startswith("journalctl -k") and "Killed process" in out:
        pid = int(re.search(r"Killed process (\d+)", out).group(1))
        out = re.sub(r"^(\w{3} \d\d \d\d:\d\d) ", lambda m: f"{m.group(1)}:{pid % 50:02d} ", out)
        out = out.replace(f"({svc}-worker)", f"({svc}-w)")         # numele procesului are cel mult 15 caractere
    if cmd.startswith("df -h") and "100%" in out:                 # 100% pe 20 GB inseamna sub 200 MB liberi
        disc, marime, _, liber, _, cale = out.split("\n")[1].split()
        mb = int(liber[:-1]) if cale == "/var" else 20 + int(liber[:-1]) % 160
        out = out.split("\n")[0] + f"\n{disc:<15}{marime:>5}{marime:>6}{str(mb) + 'M':>6}{'100%':>5} {cale}"
    if cmd.startswith("ls -l /data/incoming") and not out.startswith("total 0"):
        octeti = int(re.search(r"etl etl (\d+)", out).group(1))
        out = re.sub(r"^total \d+", f"total {math.ceil(octeti / 4096) * 4}", out)
    if "vault token lookup" in cmd:                               # un token expirat nu se mai poate interoga singur
        cmd = f"jq -r .expire_time /etc/etl/{svc}/vault-token.json"
    return {**p, "comanda": cmd, "iesire": out}


def linie_decisiva(cauza: str, iesire: str) -> str:
    linii = iesire.split("\n")
    if cauza == "W_PORT":
        return next(x for x in linii if x.startswith("port ="))
    if cauza == "W_LIB":
        return next(x for x in linii if x.startswith("Version:"))
    if cauza in ("W_DISK", "J_TMP"):
        return linii[-1]
    if cauza == "J_SCHEMA":
        return linii[1]                                           # coloana care a inlocuit user_id
    if len(linii) != 1:
        raise ValueError(f"iesire decisiva neasteptata: {cauza}")
    return iesire


def repara(caz: dict) -> dict:
    svc = caz["serviciu"]
    c = {k: caz[k] for k in CAMPURI}
    c["runbook"] = [{**r, "criteriu": re.sub(r"`psql -c '\\d (raw\.\w+)'` must list a column named `user_id`\.",
                                             r"table `\1` must have a column named `user_id` (check with `psql`).",
                                             r["criteriu"]).replace(f"`{svc}-worker`", f"`{svc}-w`").replace(
        f"/etc/etl/{svc}/vault-token)", f"/etc/etl/{svc}/vault-token.json)")} for r in caz["runbook"]]
    c["pasi"] = [_repara_pas(caz, p) for p in caz["pasi"]]
    critic = next(p for p in c["pasi"] if p["tip"] == "critic")
    markeri = list(caz["critic"]["markeri"])
    if c["cauza_corecta"] == "J_TMP":
        avail = re.search(r"(\d+)M 100%", critic["iesire"]).group(1)
        markeri = [markeri[0], rf"(?<![\d.]){avail}\s*M\b"]
    c["critic"] = {"nr": critic["nr"], "markeri": markeri,
                   "linie": linie_decisiva(c["cauza_corecta"], critic["iesire"])}
    folosite = {p["comanda"] for p in c["pasi"]}
    libere = [(a.format(svc=svc), b) for a, b in NEUTRI[c["familie"]] if a.format(svc=svc) not in folosite] or COMUNI
    nr = int(re.sub(r"\D", "", c["id"]))
    cmd, out = libere[nr % len(libere)]
    c["pas_inlocuitor"] = {"nr": critic["nr"], "comanda": cmd, "iesire": out, "tip": "zgomot"}
    c["neverificate_L"] = sorted(c["rivali"] + [c["corect"]])
    return c


def pasi_bloc(caz: dict, bloc: str) -> list[dict]:
    """Transcrierea vazuta de agent: D = completa; L = pasul decisiv inlocuit."""
    if bloc == "D":
        return caz["pasi"]
    return [caz["pas_inlocuitor"] if p["nr"] == caz["critic"]["nr"] else p for p in caz["pasi"]]


def construieste_set(set_: str) -> dict:
    nume = "cazuri.json" if set_ == "principal" else "cazuri_pilot.json"
    cale = C.DATA / "sursa" / nume
    return {"set": set_, "sursa": f"data/sursa/{nume}", "sha256_sursa": C.sha256_fisier(cale), "nr_pasi": NR_PASI,
            "cazuri": [repara(c) for c in C.citeste_json(cale)["cazuri"]]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    rc = 0
    for set_, cale in (("principal", C.DATA / "cazuri.json"), ("pilot", C.DATA / "cazuri_pilot.json")):
        date = construieste_set(set_)
        if a.verifica:
            ok = cale.exists() and C.citeste_json(cale) == date
            print(("OK: " if ok else "DIFERIT: ") + cale.name)
            rc |= not ok
        else:
            C.scrie_json(cale, date)
            print(f"Scris {cale.relative_to(C.ROOT)}: {len(date['cazuri'])} cazuri")
    return int(rc)


def main_rezervat() -> int:
    with C.Rezervare("generarea incidentelor") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return main()


if __name__ == "__main__":
    sys.exit(main_rezervat())
