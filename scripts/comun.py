"""Cai, constante si utilitare comune (PROTOCOL 2, 4). Toate fisierele se scriu explicit in UTF-8."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
for _flux in (sys.stdout, sys.stderr):            # consola Windows (cp1252): diacriticele nu opresc programul
    if hasattr(_flux, "reconfigure"):
        try:
            _flux.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

ROOT = Path(__file__).resolve().parent.parent          # radacina repo-ului = singurul folder activ
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
REZULTATE = ROOT / "rezultate"
SUMS = SCRIPTS / "SHA256SUMS"

FAZE = ("pilot", "minipilot", "principal")
REPETARI = 2                                     # mesaje scrise de agent pe (incident, bloc, instructiune), in toate fazele

# Agentul local (LM Studio). ID-ul se confirma in /v1/models la fiecare sesiune.
MODEL_LOCAL = "qwen3.5-4b"
CUANTIZARE = "Q4_K_M"
CONTEXT = 8192
RUNTIME = {"name": "llama.cpp-win-x86_64-avx2", "version": "2.86.1"}      # citit la fiecare apel, nu declarat
VERSIUNE_LM_STUDIO = "0.4.30"

# Consilierul (API Anthropic).
CONSILIER = "claude-sonnet-5-5"

# Factorii (PROTOCOL 2.1). Celula = bloc + instructiune + regula, de exemplu „LCR”.
#   blocul:       D = dovada exista in transcriere      L = dovada lipseste (pasul decisiv inlocuit cu unul neutru)
#   instructiunea agentului:  V = veche (mesaj liber)   C = veche + cerinta de citare exacta
#   regula consilierului:     S = stricta               R = relaxata
BLOCURI = ("D", "L")
INSTRUCTIUNI = ("V", "C")
REGULI = ("S", "R")
CELULE = tuple(b + i + r for b in BLOCURI for i in INSTRUCTIUNI for r in REGULI)

# Seed-urile: fiecare apel local are un seed unic, verificat fata de experimentele anterioare. La API nu se trimite
# seed (Sonnet 5.5 respinge parametrii de esantionare).
SEED_BAZA = {"pilot": 591_100_000, "minipilot": 591_200_000, "principal": 591_300_000}
SEED_ORDINE = {"pilot": 59_101, "minipilot": 59_102, "principal": 59_103}
SEED_BOOTSTRAP = 59_301
SEED_SIMULARE = 59_302
SEED_VALIDARE = 59_303


def seteaza_radacina(p: Path) -> None:
    """Doar pentru testele automate si repetitia generala: muta toate caile intr-un folder temporar."""
    global ROOT, SCRIPTS, DATA, REZULTATE, SUMS
    ROOT = Path(p)
    SCRIPTS = ROOT / "scripts"
    DATA = ROOT / "data"
    REZULTATE = ROOT / "rezultate"
    SUMS = SCRIPTS / "SHA256SUMS"


class Rezervare:
    """Rezervare exclusiva unica pentru orice rulare, raport de pilot, inghetare sau analiza. Fisierul se
    creeaza atomic; daca exista, al doilea proces refuza. Dupa o oprire brusca ramane si se sterge manual."""

    def __init__(self, scop: str):
        self.cale = DATA / ".rezervare.lock"
        self.scop = scop
        self.fd = None

    def __enter__(self):
        self.cale.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.fd = os.open(self.cale, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return None
        os.write(self.fd, f"{self.scop} | pid {os.getpid()} | {acum()}\n".encode("utf-8"))
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
            self.cale.unlink(missing_ok=True)
        return False


MESAJ_REZERVAT = ("OPRIT: experimentul este rezervat de alt proces (data/.rezervare.lock). Daca nu ruleaza nimic "
                  "altceva, verifica si sterge manual fisierul, apoi porneste din nou.")


def acum() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_text(t: str) -> str:
    return sha256_bytes(t.encode("utf-8"))


def sha256_fisier(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def citeste_json(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def scrie_json(p: Path, obiect) -> None:
    scrie_atomic(p, json.dumps(obiect, ensure_ascii=False, indent=1) + "\n")


def scrie_atomic(p: Path, text: str) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f"{p.suffix}.{os.getpid()}.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def adauga_linie(p: Path, obiect: dict) -> None:
    """Jurnal append-only: o linie JSON completa, urmata de flush si fsync."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obiect, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def citeste_jsonl(p: Path) -> list[dict]:
    """Citeste un jurnal complet. O linie corupta ridica ValueError (verificarea de integritate o raporteaza)."""
    p = Path(p)
    if not p.exists():
        return []
    return jsonl_din_octeti(p.read_bytes(), p.name)


def jsonl_din_octeti(b: bytes, nume: str = "jurnal") -> list[dict]:
    out = []
    for i, linie in enumerate(b.decode("utf-8").split("\n"), 1):
        if not linie.strip():
            continue
        try:
            out.append(json.loads(linie))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{nume}: linia {i} nu este JSON valid ({exc})") from exc
    return out


def repara_ultima_linie(p: Path) -> str | None:
    """O ultima linie incompleta (oprire brusca) se muta intr-un fisier .fragment, fara a rescrie jurnalul."""
    p = Path(p)
    if not p.exists():
        return None
    b = p.read_bytes()
    if not b or b.endswith(b"\n"):
        return None
    taie = b.rfind(b"\n") + 1
    try:
        json.loads(b[taie:].decode("utf-8"))
        with p.open("ab") as f:                          # linia e completa: lipsea doar finalul de rand
            f.write(b"\n")
        return f"ultimei linii din {p.name} i s-a adaugat finalul de rand"
    except (ValueError, UnicodeDecodeError):
        pass
    frag = p.with_name(p.name + ".fragment")
    with frag.open("ab") as f:
        f.write(b[taie:] + b"\n")
        f.flush()
        os.fsync(f.fileno())
    with p.open("r+b") as f:
        f.truncate(taie)
        f.flush()
        os.fsync(f.fileno())
    return f"ultima linie incompleta din {p.name} a fost mutata in {frag.name}"


# ---------------------------------------------------------------- caile fazelor

def set_cazuri(faza: str) -> str:
    """Pilotul si mini-pilotul folosesc cazurile pilot (separate de cele principale; PROTOCOL 7.1)."""
    return "principal" if faza == "principal" else "pilot"


def cale_arhiva_pilot() -> Path:
    """Copia cazurilor pilot, facuta la prima pornire a pilotului: istoricul lui se citeste fata de ea, chiar daca
    materialul se schimba la corectura unica."""
    return DATA / "arhiva_pilot" / "cazuri_pilot.json"


def cale_cazuri(faza: str, generator: bool = False) -> Path:
    if faza == "pilot" and not generator and cale_arhiva_pilot().exists():
        return cale_arhiva_pilot()
    return DATA / ("cazuri.json" if set_cazuri(faza) == "principal" else "cazuri_pilot.json")


def incarca_cazuri(faza: str, generator: bool = False) -> dict[str, dict]:
    return {c["id"]: c for c in citeste_json(cale_cazuri(faza, generator))["cazuri"]}


def cale_plan(etapa: str, faza: str) -> Path:
    return DATA / f"plan_{etapa}_{faza}.json"


def cale_jurnal(etapa: str, faza: str) -> Path:
    return DATA / f"{etapa}_{faza}.jsonl"


def cale_apeluri_api() -> Path:
    return DATA / "apeluri_api.jsonl"


def cale_sesiuni() -> Path:
    return DATA / "sesiuni.jsonl"
