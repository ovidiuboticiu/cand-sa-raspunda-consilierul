"""Pregatirea LM Studio inaintea unei sesiuni locale de experiment.

Incarca modelul de mana, cu contextul cerut si fara GPU, verifica prin API ce s-a incarcat efectiv, face un apel
de proba care tinde sa declanseze gandirea si spune GO sau NO-GO. Cererea si raspunsul brute ale probei se
salveaza ca dovada. Unealta nu atinge codul experimentului si nu trimite nimic in afara calculatorului.

Exemplu (PowerShell, din folderul experimentului):
    python unelte\\pregateste_lmstudio.py --model qwen3.5-4b --context 8192 `
        --runtime llama.cpp-win-x86_64-avx2@2.86.1 --cuantizare Q4_K_M

Ce NU poate face (documentatia LM Studio, 10 dec. 2026): sa impuna gandirea oprita sau numarul de fire la
incarcare; nici `lms load`, nici POST /api/v1/models/load nu au asemenea parametri. Ele raman setari salvate pe
model. Gandirea se verifica aici pe raspunsul probei; firele ti le cere de confirmat.

Doar biblioteca standard. Iesire: cod 0 = GO, 1 = NO-GO, 2 = eroare de folosire.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import comun as C  # noqa: E402  (fixeaza si consola pe UTF-8)
import lmstudio  # noqa: E402

GAZDA = "http://127.0.0.1:1234"
RUTA_CHAT = "/api/v0/chat/completions"   # aceeasi familie de ruta ca experimentele anterioare ale autorului
PROMPT_PROBA = ("A train leaves at 09:40 and arrives at 11:15. A second train leaves 25 minutes later and the trip "
                "takes 10 minutes less. When does the second train arrive? Think carefully, then give the answer.")
# Raport tokeni/caractere: in ce-trimite-modelul-mic (fara gandire), cel mult ~0,42 tokeni pe caracter. Peste prag, tokenii generati
# nu se pot explica prin textul vizibil: posibila gandire ascunsa (verificare neconcludenta -> NO-GO).
PRAG_TOKENI_PE_CARACTER = 0.6
MARJA_TOKENI = 20


def ruleaza_lms(argumente: list[str]) -> tuple[int, str]:
    exe = shutil.which("lms")
    if exe is None:
        return 127, "comanda lms nu a fost gasita (LM Studio CLI)"
    p = subprocess.run([exe, *argumente], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=600)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def http_json(metoda: str, url: str, corp: dict | None = None, timeout: float = 600) -> dict:
    date = None if corp is None else json.dumps(corp).encode("utf-8")
    cerere = urllib.request.Request(url, data=date, method=metoda, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(cerere, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def verifica_incarcat(v0: dict, model: str, context: int, cuantizare: str | None) -> list[str]:
    pb = []
    incarcate = [m for m in v0.get("data", []) if m.get("state") == "loaded"]
    if [m.get("id") for m in incarcate] != [model]:
        pb.append(f"modele incarcate: {[m.get('id') for m in incarcate]} (trebuie doar {model})")
    for m in incarcate:
        if m.get("id") != model:
            continue
        if m.get("loaded_context_length") != context:
            pb.append(f"contextul incarcat e {m.get('loaded_context_length')}, nu {context}")
        if cuantizare and m.get("quantization") != cuantizare:
            pb.append(f"cuantizarea e {m.get('quantization')}, nu {cuantizare}")
    return pb


def verifica_runtime(iesire_ls: str, runtime: str | None) -> list[str]:
    if not runtime:
        return []
    selectat = [l.split()[0] for l in iesire_ls.splitlines() if "✓" in l and l.split()]
    if not selectat:
        return ["nu am gasit runtime-ul selectat in `lms runtime ls`"]
    return [] if runtime in selectat else [f"runtime selectat {selectat}, nu {runtime}"]


def verifica_proba(raspuns, model: str) -> tuple[list[str], dict]:
    """Acelasi validator ca la rulari (modelul, runtime-ul, cuantizarea, contoarele, rationamentul), plus: text nevid,
    oprire normala si un raport tokeni/text care nu ascunde rationament."""
    try:
        r = lmstudio.interpreteaza(raspuns, model, 0.0)
    except lmstudio.EroareInfrastructura as e:
        return [e.detalii["mesaj"]], {}
    pb, text, tok = [], r["raspuns"], r["tokeni_completare"]
    if not text.strip():
        pb.append("proba a dat un raspuns gol")
    if r["finish_reason"] != "stop":
        pb.append("proba a fost taiata la limita: neconcludenta")
    if tok > PRAG_TOKENI_PE_CARACTER * len(text) + MARJA_TOKENI:
        pb.append(f"{tok} tokeni pentru {len(text)} caractere vizibile: posibil rationament ascuns")
    return pb, r


def main(argv=None, *, lms=ruleaza_lms, http=http_json) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--model", required=True, help="ID-ul LM Studio, de ex. qwen3.5-9b")
    ap.add_argument("--context", type=int, default=8192)
    ap.add_argument("--runtime", default=None, help="de ex. llama.cpp-win-x86_64-avx2@2.86.1")
    ap.add_argument("--cuantizare", default=None, help="de ex. Q4_K_M")
    ap.add_argument("--max-tokens", type=int, default=2000)   # 600 a taiat proba la 4B (10 dec. 2026)
    ap.add_argument("--gazda", default=GAZDA)
    ap.add_argument("--dosar", default=str(C.REZULTATE / "pregatire_lmstudio"), help="unde se salveaza dovada")
    ap.add_argument("--fara-reincarcare", action="store_true", help="nu descarca/incarca; doar verifica si proba")
    a = ap.parse_args(argv)
    if (C.DATA / ".rezervare.lock").exists():
        print(C.MESAJ_REZERVAT)
        return 1
    if a.runtime and a.runtime != f"{C.RUNTIME['name']}@{C.RUNTIME['version']}":
        print("Runtime-ul cerut difera de cel din scripts/comun.py")
        return 2

    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dovada = {"ora_utc": ora, "model": a.model, "context": a.context, "pasi": []}
    pb: list[str] = []

    def pas(nume, rezultat):
        dovada["pasi"].append({"pas": nume, "rezultat": rezultat})
        print(f"- {nume}: {rezultat if isinstance(rezultat, str) else 'ok'}")

    if not a.fara_reincarcare:
        cod, out = lms(["unload", "--all"])
        pas("lms unload --all", out.strip() or f"cod {cod}")
        if cod not in (0,):
            pb.append(f"lms unload --all a esuat (cod {cod})")
        cod, out = lms(["load", a.model, "--context-length", str(a.context), "--gpu", "off"])
        pas(f"lms load {a.model} --context-length {a.context} --gpu off", out.strip()[-500:] or f"cod {cod}")
        if cod != 0:
            pb.append(f"lms load a esuat (cod {cod})")
    cod, out = lms(["runtime", "ls"])
    pas("lms runtime ls", out.strip())
    pb += ([f"lms runtime ls a esuat (cod {cod})"] if cod else []) + verifica_runtime(out, a.runtime)
    try:
        v0 = http("GET", a.gazda + "/api/v0/models", timeout=30)
        dovada["api_v0_models"] = v0
        pb += verifica_incarcat(v0, a.model, a.context, a.cuantizare)
        pas("GET /api/v0/models", "ok")
    except (urllib.error.URLError, OSError, ValueError) as e:
        pb.append(f"/api/v0/models inaccesibil: {e}")
    corp = {"model": a.model, "messages": [{"role": "user", "content": PROMPT_PROBA}], "max_tokens": a.max_tokens,
            "seed": 1, "stream": False, **lmstudio.esantionare(a.model)}
    dovada["cerere_proba"] = {"ruta": RUTA_CHAT, "corp": corp}
    try:
        raspuns = http("POST", a.gazda + RUTA_CHAT, corp)
        dovada["raspuns_proba_brut"] = raspuns
        pb_proba, rez = verifica_proba(raspuns, a.model)
        dovada["proba"] = rez
        pb += pb_proba
        pas("apel de proba", f"{rez.get('tokeni_completare')} tokeni")
    except (urllib.error.URLError, OSError, ValueError) as e:
        pb.append(f"apelul de proba a esuat: {e}")
    dovada["verdict"] = "NO-GO" if pb else "GO"
    dovada["probleme"] = pb
    dovada["de_confirmat_de_mana"] = ["CPU Threads = cel din protocol (nu se poate citi prin API)",
                                      "Max Concurrent Predictions = 1", "decodarea speculativa: oprita sau notata"]
    d = Path(a.dosar)
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"pregatire_{a.model.replace('/', '_')}_{ora}.json"
    f.write_text(json.dumps(dovada, ensure_ascii=False, indent=1), encoding="utf-8")
    print()
    if pb:
        print("NO-GO:\n  " + "\n  ".join(pb))
    else:
        print(f"GO: {a.model} incarcat cu context {a.context}, fara GPU; proba fara gandire.")
    print("De confirmat de mana: " + "; ".join(dovada["de_confirmat_de_mana"]))
    print(f"Dovada: {f}")
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main())
