"""Apelurile catre API-ul Anthropic: consilierul Sonnet 5.5 (PROTOCOL 4). Cod preluat din experimentul
de-ce-se-abtine-consilierul, unde a facut 3.456 de apeluri principale valide.

- ID-ul modelului se trimite explicit; un model diferit in raspuns = rulare INVALIDA.
- Sonnet 5.5 respinge parametrii de esantionare (temperature, top_p, top_k): nu se trimit.
- Rationamentul: Sonnet 5.5 nu accepta oprirea lui; setarea cea mai mica este `between_tools` (fara rationament
  inainte de raspuns; fara unelte in cerere, raspunsul e doar text). Blocurile de rationament se numara la fiecare
  apel; prezenta lor face rularea invalida.
- Fiecare apel platit se inregistreaza „trimis” inainte (cu rezerva lui maxima) si „primit” dupa, cu costul calculat
  din `usage`; un apel fara „primit” (conexiune pierduta, raspuns fara `usage`) ramane cu rezerva lui maxima in
  sold, pana la reconcilierea din Consola. Rezerva = tokenii de intrare estimati acoperitor (caracterele cererii / 2; in
  ce-trimite-modelul-mic, raportul real a fost intre 2,2 si 3,0 caractere pe token)
  la pretul de intrare + limita de tokeni de iesire la pretul de iesire: e o estimare prudenta, verificata pe pilot, nu o garantie.
- Inaintea FIECAREI transmisii (inclusiv reincercarile) garda verifica: sold + rezerva <= plafon. Altfel EroarePlafon, iar sesiunea se opreste curat.
- Fiecare incercare HTTP se consemneaza in registru (codul, corpul fara cheie), si cele reusite dupa o eroare.
- Orice eroare de infrastructura pastreaza etapa, mesajul, corpul raspunsului HTTP si calea jurnalului.
"""
from __future__ import annotations

import http.client
import json
import os
import time
import urllib.error
import urllib.request
import uuid

import comun as C

URL = "https://api.anthropic.com/v1/messages"
VERSIUNE_API = "2023-06-01"
PARAMETRI_MODEL = {
    "claude-sonnet-5-5": {"thinking": {"type": "between_tools"}, "output_config": {"effort": "medium"}},
}
# Limita PROVIZORIE la pilot: in de-ce-se-abtine-consilierul, cel mai lung raspuns a avut 489 de tokeni din 500,
# din cauza autocorecturilor. Cea finala se fixeaza dupa pilot; LIMITA_FINALA devine True la corectura unica.
MAX_TOKENS = {"claude-sonnet-5-5": 1000}
LIMITA_FINALA = False
# Preturile se reverifica inainte de inghetare (USD pe milion de tokeni), iar
# PRETURI_REVERIFICATE se trece pe data verificarii (inghetarea refuza fara ea).
PRETURI_REVERIFICATE = ""
PRETURI = {
    "claude-sonnet-5-5": {"in": 2.0, "out": 10.0, "cache_citire": 0.10, "cache_scriere": 2.5},
}
CODURI_REINCERCARE = (429,) + tuple(range(500, 600))  # 429 si toate 5xx
TIMEOUT_S = 300
OPRIRI_ACCEPTATE = ("end_turn", "max_tokens", "refusal")   # max_tokens si refusal = raspunsuri ale modelului


class EroareInfrastructura(Exception):
    """Rulare INVALIDA: nu tine de model. `detalii`: diagnosticul complet."""

    def __init__(self, mesaj: str, etapa: str, corp_http: str | None = None, cost: float = 0.0):
        super().__init__(mesaj)
        self.detalii = {"ruta": URL, "etapa": etapa, "mesaj": mesaj, "corp_http": corp_http,
                        "fisier_iesire": str(C.cale_apeluri_api())}
        self.cost = cost


class EroareConfigurare(Exception):
    """Cheie gresita sau cerere respinsa (400/401/403/404): opreste sesiunea (inchisa curat), nu doar rularea."""


class EroarePlafon(Exception):
    """Transmisia urmatoare ar putea depasi plafonul fazei: sesiunea se opreste curat (cod 4)."""


def cheie() -> str:
    """Din variabila ANTHROPIC_API_KEY sau din Windows Credential Manager (serviciul folosit in
    stabilitatea-noveltygate). Cheia nu se scrie niciodata in fisiere, jurnale sau mesaje."""
    v = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if v:
        return v
    try:
        import keyring
        return (keyring.get_password("ExploratorConexiuni", "anthropic") or "").strip()
    except Exception:
        return ""


def rezerva_apel(corp: dict) -> float:
    """Costul maxim posibil al unei cereri: intrarea estimata acoperitor + toata limita de iesire."""
    p = PRETURI[corp["model"]]
    caractere = len(json.dumps({"system": corp.get("system"), "messages": corp.get("messages")}, ensure_ascii=False))
    return (caractere / 2 * p["in"] + corp["max_tokens"] * p["out"]) / 1e6


def cost_apel(model: str, usage: dict) -> float:
    p = PRETURI[model]
    return ((usage.get("input_tokens") or 0) * p["in"] + (usage.get("output_tokens") or 0) * p["out"]
            + (usage.get("cache_read_input_tokens") or 0) * p["cache_citire"]
            + (usage.get("cache_creation_input_tokens") or 0) * p["cache_scriere"]) / 1e6


class Registru:
    """Registrul apelurilor platite (data/apeluri_api.jsonl), append-only."""

    def __init__(self, faza: str, sesiune: str):
        self.faza, self.sesiune = faza, sesiune
        C.repara_ultima_linie(C.cale_apeluri_api())
        # Soldul fazei, tinut la zi in memorie (fara recitirea registrului la fiecare apel): soldul de la pornire
        # + costurile cunoscute din sesiune + rezervele apelurilor din sesiune fara raspuns.
        self.sold_initial = sold(faza)["total"]
        self.cunoscut_sesiune = 0.0
        self.in_asteptare: dict[str, float] = {}

    def total(self) -> float:
        return self.sold_initial + self.cunoscut_sesiune + sum(self.in_asteptare.values())

    def trimis(self, model: str, id_rulare: str, rezerva: float) -> str:
        aid = uuid.uuid4().hex
        id_rulare = f"{self.faza}:{id_rulare}"                 # aceleasi ID-uri apar in pilot si in mini-pilot
        C.adauga_linie(C.cale_apeluri_api(), {"tip": "trimis", "id": aid, "faza": self.faza, "sesiune": self.sesiune,
                                              "model": model, "id_rulare": id_rulare, "rezerva": round(rezerva, 6),
                                              "ora_utc": C.acum()})
        self.in_asteptare[aid] = rezerva
        return aid

    def incercare(self, aid: str, nr: int, cod: int | None, corp: str | None) -> None:
        C.adauga_linie(C.cale_apeluri_api(), {"tip": "incercare", "id": aid, "nr": nr, "cod_http": cod,
                                              "corp": corp or "", "ora_utc": C.acum()})

    def primit(self, aid: str, cost: float, **detalii) -> None:
        if aid in self.in_asteptare:
            del self.in_asteptare[aid]
            self.cunoscut_sesiune += float(cost)
        C.adauga_linie(C.cale_apeluri_api(), {"tip": "primit", "id": aid, "cost": round(float(cost), 6),
                                              "ora_utc": C.acum(), **detalii})


def neexecutate(registru: list[dict]) -> set[str]:
    """Transmisiile respinse ca eroare de configurare (cheie, sold, cerere): nu sunt incercari si se pot relua."""
    return {a["id"] for a in registru if a["tip"] == "primit" and a.get("eroare") in
            ("HTTP 400", "HTTP 401", "HTTP 403", "HTTP 404")}


def raspunsuri_nescrise(faza: str) -> dict[str, dict]:
    """Raspunsurile HTTP 200 din registru, dupa „faza:rulare#incercare”: {aid, text, primit}. Cu ele se reface un rand
    lipsa din jurnal (oprire brusca dupa raspuns), fara o a doua transmisie."""
    out, ids, primite = {}, {}, set()
    registru = C.citeste_jsonl(C.cale_apeluri_api())
    respinse = neexecutate(registru)
    for a in registru:
        if a["tip"] == "trimis" and a["faza"] == faza and a["id"] not in respinse:
            ids[a["id"]] = a["id_rulare"]
            out[a["id_rulare"]] = {"aid": a["id"], "text": None}
        elif a["tip"] == "incercare" and a["id"] in ids and a.get("cod_http") == 200:
            out[ids[a["id"]]]["text"] = a["corp"]
        elif a["tip"] == "primit":
            primite.add(a["id"])
    return {k: {**v, "primit": v["aid"] in primite} for k, v in out.items()}


def recupereaza(nescris: dict, model: str, registru: "Registru") -> dict:
    """Rezultatul unei transmisii deja facute; fara raspuns salvat, rularea e invalida, cu costul rezervat."""
    if nescris["text"] is None:
        raise EroareInfrastructura("sesiune intrerupta inaintea raspunsului (cost incert, rezervat)", "intrerupere")
    try:
        r = json.loads(nescris["text"])
    except json.JSONDecodeError:
        raise EroareInfrastructura("raspuns HTTP 200 cu JSON corupt (cost incert, rezervat)", "decodare", nescris["text"])
    return interpreteaza(r, model, 0.0, None if nescris["primit"] else registru, nescris["aid"])


def sold(faza: str | None = None) -> dict:
    """Costul cunoscut + costul incert rezervat (apeluri trimise fara raspuns), pe faza sau total."""
    apeluri = C.citeste_jsonl(C.cale_apeluri_api())
    primite = {a["id"]: a for a in apeluri if a.get("tip") == "primit"}
    trimise = [a for a in apeluri if a.get("tip") == "trimis" and (faza is None or a.get("faza") == faza)]
    cunoscut = sum(float(primite[a["id"]].get("cost") or 0) for a in trimise if a["id"] in primite)
    incerte = [a for a in trimise if a["id"] not in primite]
    rezervat = sum(float(a.get("rezerva") or 0) for a in incerte)
    return {"cunoscut": round(cunoscut, 6), "apeluri_incerte": len(incerte), "rezervat_incert": round(rezervat, 6),
            "total": round(cunoscut + rezervat, 6)}


def transport_http(corp: dict, antete: dict, timeout: float = TIMEOUT_S) -> tuple[int, str]:
    cerere = urllib.request.Request(URL, data=json.dumps(corp).encode("utf-8"), headers=antete, method="POST")
    try:
        with urllib.request.urlopen(cerere, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read().decode("utf-8", "replace")
        except (http.client.HTTPException, OSError) as e2:
            return e.code, f"corpul erorii nu s-a putut citi: {e2!r}"
    except http.client.HTTPException as e:  # IncompleteRead, RemoteDisconnected etc.
        raise OSError(f"transport HTTP: {e!r}") from e


def cerere(model: str, system: str, mesaje: list[dict]) -> dict:
    """Cererea exact cum pleaca (fara parametri de esantionare, fara prefill, fara unelte)."""
    return {"model": model, "max_tokens": MAX_TOKENS[model], "system": system, "messages": mesaje,
            **PARAMETRI_MODEL[model]}


class Client:
    """Messages API, fara cache de raspunsuri: fiecare apel e independent."""

    def __init__(self, cheie_api: str, registru: Registru, transport=transport_http, somn=time.sleep,
                 garda=None):
        if not cheie_api:
            raise EroareConfigurare("Lipseste cheia Anthropic (variabila ANTHROPIC_API_KEY sau Credential Manager).")
        self.cheie, self.registru, self.transport, self.somn = cheie_api, registru, transport, somn
        self.garda = garda or (lambda rezerva: None)       # ridica EroarePlafon daca rezerva nu mai incape

    def _fara_cheie(self, text: str) -> str:
        return text.replace(self.cheie, "***") if self.cheie else text

    def apel(self, model: str, system: str, mesaje: list[dict], id_rulare: str) -> dict:
        corp = cerere(model, system, mesaje)
        antete = {"x-api-key": self.cheie, "anthropic-version": VERSIUNE_API, "content-type": "application/json"}
        rezerva = rezerva_apel(corp)
        self.garda(rezerva)
        aid = self.registru.trimis(model, id_rulare, rezerva)
        t0 = time.monotonic()
        for incercare in range(1, 5):
            if incercare > 1:
                self.garda(0.0)               # rezerva acestui apel e deja in sold; nimic nou nu trece de plafon
            try:
                cod, text = self.transport(corp, antete)
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
                self.registru.incercare(aid, incercare, None, f"conexiune: {e!r}")
                raise EroareInfrastructura(f"conexiune: {e!r}", "retea")      # cost incert: ramane rezervat
            text = self._fara_cheie(text)
            self.registru.incercare(aid, incercare, cod, text)          # si corpul reusit, inainte de interpretare
            if cod == 200:
                break
            if cod in CODURI_REINCERCARE and incercare < 4:
                self.somn(10 * incercare)
                continue
            self.registru.primit(aid, 0.0, eroare=f"HTTP {cod}")
            if cod in (400, 401, 403, 404):
                raise EroareConfigurare(f"HTTP {cod} (cerere sau cheie respinsa; oprire). Corp: {text}")
            raise EroareInfrastructura(f"HTTP {cod}", "http", text)
        durata = time.monotonic() - t0
        try:
            r = json.loads(text)
        except json.JSONDecodeError:
            raise EroareInfrastructura("raspuns HTTP 200 cu JSON corupt (cost incert, rezervat)", "decodare", text)
        return interpreteaza(r, model, durata, self.registru, aid)


def interpreteaza(r, model: str, durata: float, registru: Registru | None = None, aid: str | None = None) -> dict:
    """Valideaza raspunsul si provenienta; inregistreaza costul. Separata de `apel` ca sa poata fi testata."""
    corp = json.dumps(r, ensure_ascii=False)
    if not isinstance(r, dict):
        raise EroareInfrastructura("raspunsul nu este un obiect JSON (cost incert, rezervat)", "structura", corp)
    u = r.get("usage")

    def contor(k, obligatoriu):
        v = u.get(k) if isinstance(u, dict) else None
        if v is None and not obligatoriu:
            return True
        return isinstance(v, int) and not isinstance(v, bool) and v >= 0
    if not isinstance(u, dict) or not all(contor(k, True) for k in ("input_tokens", "output_tokens")) or not all(
            contor(k, False) for k in ("cache_read_input_tokens", "cache_creation_input_tokens")):
        # Fara contoare nu se cunoaste costul: rezerva apelului ramane in sold.
        raise EroareInfrastructura("raspuns fara contoare de tokeni valide (cost incert, rezervat)",
                                   "structura", corp)
    cost = cost_apel(model, u)
    blocuri = r.get("content") if isinstance(r.get("content"), list) else []
    rationament = sum(1 for b in blocuri if isinstance(b, dict) and b.get("type") in ("thinking", "redacted_thinking"))
    if registru is not None:
        registru.primit(aid, cost, model_raspuns=r.get("model"), stop_reason=r.get("stop_reason"),
                        tokeni_intrare=u.get("input_tokens"), tokeni_iesire=u.get("output_tokens"),
                        cache_read_input_tokens=u.get("cache_read_input_tokens") or 0,
                        cache_creation_input_tokens=u.get("cache_creation_input_tokens") or 0,
                        batch="nu", blocuri_rationament=rationament)
    if r.get("model") != model:
        raise EroareInfrastructura(f"model diferit sau absent in raspuns: {r.get('model')!r}", "provenienta", corp,
                                   cost)
    if not isinstance(r.get("content"), list):
        raise EroareInfrastructura("raspuns fara lista content", "structura", corp, cost)
    if rationament:
        raise EroareInfrastructura(f"rationament neasteptat: {rationament} blocuri", "rationament", corp, cost)
    if r.get("stop_reason") not in OPRIRI_ACCEPTATE:
        raise EroareInfrastructura(f"oprire neasteptata: {r.get('stop_reason')!r}", "oprire", corp, cost)
    texte = [b.get("text") for b in blocuri if isinstance(b, dict) and b.get("type") == "text"]
    if any(not isinstance(t, str) for t in texte):  # text null
        raise EroareInfrastructura("bloc de text fara text", "structura", corp, cost)
    text = "".join(texte)
    return {"raspuns": text, "stop_reason": r.get("stop_reason"), "model": r.get("model"), "id_mesaj": r.get("id"),
            "tokeni_intrare": u.get("input_tokens"), "tokeni_iesire": u.get("output_tokens"),
            "blocuri_rationament": rationament, "cost": round(cost, 6), "durata_s": round(durata, 3)}
