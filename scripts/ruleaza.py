"""Rularea pe etape si sesiuni, cu reluare automata (PROTOCOL 4). Singurul punct de pornire al rularilor.

python scripts/ruleaza.py pilot agent         # LM Studio: agentul 4B scrie mesajele
python scripts/ruleaza.py pilot consilier     # API: fiecare mesaj merge la consilier, cu ambele reguli

La fel pentru minipilot si principal. Etapa consilier porneste doar dupa ce etapa agent e incheiata. O sesiune se
poate opri oricand cu Ctrl+C si se reia cu aceeasi comanda; rularile invalide se reiau o singura data, la final.
Coduri de iesire: 0 normal; 1 integritate; 2 refuz la pornire; 3 infrastructura; 4 plafonul de cost.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import credite  # noqa: E402
import lmstudio  # noqa: E402
import oracol  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402
import verifica as V  # noqa: E402

MAX_INVALIDE_CONSECUTIVE = 2
MESAJ_INCALZIRE = [{"role": "user", "content": "Reply only with: OK"}]
# Plafonul principal, fixat la corectura unica; inghetarea cere cel putin estimarea prudenta din pilot si mini-pilot
# (percentila 95 x 1,25), cel mult 60 USD, iar etapa consilier il verifica din nou pe mesajele reale.
PLAFON_USD = {"pilot": 5.0, "minipilot": 5.0, "principal": 45.0}
PLAFON_MAXIM_USD = 60.0
MARJA_PLAFON = 1.25
TAGURI = ("v1.0-inghetat", "v1.1-inghetat")
ORE_GO = 12                  # vechimea maxima a dovezii GO din unelte/pregateste_lmstudio.py
MEDIU_PROTOCOL = [
    ("lm_studio", "Versiunea LM Studio", C.VERSIUNE_LM_STUDIO),
    ("cpu_threads", "CPU Thread Pool Size", "8"),
    ("gpu_offload", "GPU Offload", "0"),
    ("loturi", "Evaluation Batch Size / Physical Batch Size", "512/512"),
    ("concurente", "Max Concurrent Predictions", "1"),
    ("thinking_oprit", "„Enable Thinking” este oprit (da/nu)", "da"),
    ("depasire", "Context Overflow", "Stop at Limit"),
    ("decodare_speculativa", "Decodarea speculativa este oprita (da/nu)", "da"),
    ("alte_programe", "Celelalte programe mari sunt inchise (da/nu)", "da"),
]


def git(*a: str) -> bytes | None:
    r = subprocess.run(["git", "-C", str(C.ROOT), *a], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def probleme_git() -> list[str]:
    """Rularea principala cere o clona Git cu tagul de inghetare pe HEAD si cu manifestul identic cu cel etichetat."""
    if not (C.ROOT / ".git").exists():
        return ["folderul nu e o clona Git"]
    taguri = (git("tag", "--points-at", "HEAD") or b"").decode().split()
    if not set(taguri) & set(TAGURI):
        return [f"commitul curent nu are tagul de inghetare ({TAGURI[0]})"]
    if git("show", "HEAD:scripts/SHA256SUMS") != C.SUMS.read_bytes():
        return ["manifestul difera de cel din commitul etichetat"]
    return []


def config_etapa(etapa: str) -> dict:
    """Configuratia care nu se schimba intre sesiunile aceleiasi faze. Plafonul nu face parte din ea."""
    if etapa == "agent":
        return {"model": C.MODEL_LOCAL, "runtime": C.RUNTIME, "cuantizare": C.CUANTIZARE, "context": C.CONTEXT,
                "esantionare": lmstudio.esantionare(C.MODEL_LOCAL), "max_tokens": lmstudio.MAX_TOKENS}
    return {"model": C.CONSILIER, "parametri": api.PARAMETRI_MODEL[C.CONSILIER], "max_tokens": api.MAX_TOKENS[C.CONSILIER],
            "preturi": api.PRETURI[C.CONSILIER], "sha256_sistem": C.sha256_text(P.SYSTEM_CONSILIER)}


def dovada_go() -> tuple[dict | None, str | None]:
    """Ultima dovada a pregatirii LM Studio: trebuie sa fie GO, recenta si pentru configuratia din protocol."""
    import datetime as dt
    fis = sorted((C.REZULTATE / "pregatire_lmstudio").glob("pregatire_*.json"), key=lambda p: p.name[-21:])
    if not fis:
        return None, "lipseste dovada GO: ruleaza intai unelte/pregateste_lmstudio.py"
    d = C.citeste_json(fis[-1])
    ora = dt.datetime.strptime(d["ora_utc"], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
    ore = (dt.datetime.now(dt.timezone.utc) - ora).total_seconds() / 3600
    if d["verdict"] != "GO" or ore > ORE_GO or (d["model"], d["context"]) != (C.MODEL_LOCAL, C.CONTEXT):
        return None, f"ultima pregatire LM Studio nu e un GO recent pentru {C.MODEL_LOCAL} ({fis[-1].name})"
    return {"fisier": fis[-1].name, "sha256": C.sha256_fisier(fis[-1])}, None


def probleme_pornire(faza: str, etapa: str) -> list[str]:
    pb = []
    if C.citeste_json(C.cale_cazuri(faza, generator=True)) != G.construieste_set(C.set_cazuri(faza)):
        pb.append("cazurile nu corespund generatorului (python scripts/construieste_date.py)")
    if C.citeste_json(C.cale_plan("agent", faza)) != PL.plan_agent(faza):
        pb.append("planul agentului nu corespunde generatorului (python scripts/plan.py)")
    if V.texte_schimbate(faza):
        pb.append(f"faza {faza} a inceput cu alte texte sau alt material; nu se amesteca versiuni")
    if faza != "pilot":
        pb += [f"pilot: {m}" for m in V.faza_incheiata("pilot")]
        if not (C.REZULTATE / "pilot" / "poarta.json").exists():
            pb.append("portile pilotului nu sunt salvate (python scripts/raport_pilot.py pilot)")
    if faza == "principal":
        pb += V.verifica_sums() or probleme_git()
    prima = next((s for s in C.citeste_jsonl(C.cale_sesiuni()) if s["tip"] == "pornire" and s["faza"] == faza
                  and s["etapa"] == etapa), None)
    if prima and json.dumps(prima["config"], sort_keys=True) != json.dumps(config_etapa(etapa), sort_keys=True):
        pb.append(f"configuratia etapei {etapa} difera de cea din prima sesiune a fazei")
    ok, probleme, _ = V.integritate(faza)
    if not ok:
        pb += probleme[:20]
    if etapa == "consilier":
        pb += V.etapa_incheiata("agent", faza)
    return pb


def maxim_ramas(faza: str) -> float:
    """Rezerva tuturor rularilor fara rezultat final, pe mesajele reale ale fazei, rotunjita in sus la 0,01 USD."""
    cazuri, mesaje, plan = C.incarca_cazuri(faza), PL.mesaje_valide(faza), PL.plan_consilier(faza)["rulari"]
    st = V.stari("consilier", faza, [x["id"] for x in plan])
    s = sum(api.rezerva_apel(_cerere_api(cazuri[x["caz"]], mesaje[x["mesaj"]], x["celula"][2]))
            for x in plan if not V.finala(st[x["id"]]))
    return math.ceil(s * 100) / 100


def _cerere_api(caz: dict, mesaj: dict, regula: str) -> dict:
    t = P.mesaj_consilier(caz, mesaj["rezultat"]["raspuns"], regula)
    return api.cerere(C.CONSILIER, P.SYSTEM_CONSILIER, [{"role": "user", "content": t}])


def plafon_minim_principal() -> float | None:
    """Estimarea dinaintea rularii principale: cea mai mare rezerva pe apel din pilot si mini-pilot x numarul de
    apeluri planificate x 1,25, rotunjita in sus."""
    rez = []
    for f in ("pilot", "minipilot"):
        if C.cale_jurnal("agent", f).exists():
            cazuri = C.incarca_cazuri(f)
            rez += [api.rezerva_apel(_cerere_api(cazuri[x["caz"]], x, "R")) for x in PL.mesaje_valide(f).values()]
    if not rez:
        return None
    n = len(C.citeste_json(C.cale_plan("agent", "principal"))["rulari"]) * len(C.REGULI)
    medie_sus = sorted(rez)[int(0.95 * (len(rez) - 1))]          # percentila 95: un singur mesaj lung nu dubleaza plafonul
    return float(math.ceil(medie_sus * n * MARJA_PLAFON))


def ruleaza(faza: str, etapa: str, *, apel_local: Callable = lmstudio.apel, get_json: Callable = lmstudio.get_json,
            runtime_ls: Callable = lmstudio.lms_runtime_ls, intrare: Callable[[str], str] = input,
            transport: Callable = api.transport_http, cheie_api: str | None = None, somn: Callable = time.sleep,
            max_rulari: int | None = None) -> int:
    with C.Rezervare(f"rulare {faza} {etapa}") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        print(f"Folder: {C.ROOT} | faza {faza} | etapa {etapa} | jurnal "
              f"{C.cale_jurnal(etapa, faza).relative_to(C.ROOT)}")
        for p in (C.cale_jurnal("agent", faza), C.cale_jurnal("consilier", faza), C.cale_sesiuni(),
                  C.cale_apeluri_api()):
            m = C.repara_ultima_linie(p)
            if m:
                print("ATENTIE: " + m)
        pb = probleme_pornire(faza, etapa)
        if pb:
            print("OPRIT:\n  " + "\n  ".join(pb))
            return 2
        if faza == "pilot" and not C.cale_arhiva_pilot().exists():
            C.scrie_atomic(C.cale_arhiva_pilot(), C.cale_cazuri("pilot", True).read_text(encoding="utf-8"))
        ses = f"S{C.acum()[:19].replace('-', '').replace(':', '')}_{uuid.uuid4().hex[:6]}"
        v0 = V.versiuni()
        pornire = {"tip": "pornire", "sesiune": ses, "faza": faza, "etapa": etapa, "ora_utc": C.acum(),
                   "manifest": V.sha_manifest(), "versiuni": v0, "config": config_etapa(etapa),
                   "commit": (git("rev-parse", "HEAD") or b"").decode().strip() or None, "python": platform.python_version(),
                   "sistem": platform.platform()}
        cod, n, motiv = 1, 0, "eroare neprevazuta"
        pornita = False
        try:
            if etapa == "agent":
                motive = _mediu(faza, pornire, get_json, runtime_ls, intrare)
                if motive:
                    C.adauga_linie(C.cale_sesiuni(), {**pornire, "tip": "refuz", "motiv": motive})
                    print("OPRIT: " + "; ".join(motive))
                    return 2
                C.adauga_linie(C.cale_sesiuni(), pornire)
                pornita = True
                cod, n, motiv = _agent(faza, ses, apel_local, get_json, max_rulari)
            else:
                refuz = _pregateste_consilier(faza, pornire, intrare)
                if refuz:
                    C.adauga_linie(C.cale_sesiuni(), {**pornire, "tip": "refuz", "motiv": refuz})
                    print("OPRIT: " + refuz)
                    return 4
                C.adauga_linie(C.cale_sesiuni(), pornire)
                pornita = True
                cod, n, motiv = _consilier(faza, ses, transport, cheie_api, somn, max_rulari)
        finally:
            if pornita:
                cod = _inchide(faza, etapa, ses, v0, pornire["manifest"], n, motiv, cod)
        return cod


def _inchide(faza, etapa, ses, v0, manifest, n, motiv, cod) -> int:
    ok, pb, rez = V.integritate(faza)
    schimbate = [f for f, h in V.versiuni().items() if v0.get(f) != h]
    if schimbate or V.sha_manifest() != manifest:
        ok, pb = False, pb + [f"fisiere schimbate in timpul sesiunii: {schimbate or 'manifestul'}"]
    linie = {"tip": "inchidere", "sesiune": ses, "faza": faza, "etapa": etapa, "ora_utc": C.acum(), "rulari": n,
             "motiv": motiv, "integritate_ok": ok, "probleme": pb[:50], "stare": rez}
    for e in (*V.ETAPE, "api"):
        p = C.cale_apeluri_api() if e == "api" else C.cale_jurnal(e, faza)
        b = p.read_bytes() if p.exists() else b""
        linie[f"octeti_{e}"], linie[f"sha256_{e}"] = len(b), C.sha256_bytes(b)
    if etapa == "consilier":
        linie["sold"] = api.sold(faza)
        credite.consemneaza(faza, api.sold(faza)["total"])
        print(f"Cost faza {faza}: {linie['sold']['total']:.4f} USD (plafon {PLAFON_USD[faza]} USD)")
    C.adauga_linie(C.cale_sesiuni(), linie)
    print(f"Sesiune inchisa: {n} rulari. Motiv: {motiv}. Stare: {rez}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(pb[:20]))
    return cod if ok else 1


class OprireAmanata:
    """Primul Ctrl+C opreste dupa salvarea apelului curent; al doilea intrerupe imediat."""

    def __enter__(self):
        self.ceruta = False
        self.vechi = None
        try:
            self.vechi = signal.signal(signal.SIGINT, self._semnal)
        except ValueError:                             # nu suntem in firul principal
            pass
        return self

    def _semnal(self, *_):
        if self.ceruta:
            raise KeyboardInterrupt
        self.ceruta = True
        print("  Oprire ceruta: apelul curent se incheie si se salveaza (inca un Ctrl+C intrerupe imediat).")

    def __exit__(self, *_):
        if self.vechi is not None:
            signal.signal(signal.SIGINT, self.vechi)
        return False


def _de_facut(rulari: list[dict], etapa: str, faza: str):
    """Intai rularile neincepute, apoi reluarea unica a celor invalide (starea se reciteste intre treceri)."""
    for incercare, cauta in ((1, []), (2, [(1, "INVALIDA")])):
        st = V.stari(etapa, faza, [x["id"] for x in rulari])
        for x in rulari:
            if st[x["id"]] == cauta:
                yield x, incercare


def _mediu(faza, pornire, get_json, runtime_ls, intrare) -> list[str]:
    declarat, abateri = {}, []
    for cheie, intrebare, implicit in MEDIU_PROTOCOL:
        v = intrare(f"{intrebare} (Enter = {implicit}): ").strip() or implicit
        declarat[cheie] = v
        if v != implicit:
            abateri.append(f"{cheie}: {v!r}, protocolul cere {implicit!r}")
    rt = runtime_ls()
    v1, e1 = get_json("/v1/models")
    pornire["mediu"] = {"declarat": declarat, "abateri": abateri, "lms_runtime_ls": rt, "v1_models": v1,
                        "esantionare": lmstudio.esantionare(C.MODEL_LOCAL), "max_tokens": lmstudio.MAX_TOKENS}
    motive = []
    if abateri:
        motive.append("mediul difera de protocol (" + "; ".join(abateri) + "): autorul decide, apoi se actualizeaza protocolul")
    pornire["dovada_go"], lipsa = dovada_go()
    if lipsa:
        motive.append(lipsa)
    if not rt.get("runtime_gasit"):
        motive.append(f"runtime-ul selectat nu e {C.RUNTIME['name']}@{C.RUNTIME['version']} "
                      f"({rt.get('eroare') or 'vezi lms runtime ls'}): revino cu `lms runtime select`")
    ids = [m.get("id") for m in (v1 or {}).get("data", []) if isinstance(m, dict)]
    if C.MODEL_LOCAL not in ids:
        motive.append(f"modelul {C.MODEL_LOCAL} nu apare in /v1/models ({e1 or ids})")
    return motive


def _linie(x, faza, ses, incercare, ora, sha, rez, ev, det) -> dict:
    return {"id_rulare": x["id"], "faza": faza, "caz": x["caz"], "repetare": x["repetare"], "incercare": incercare,
            "stare": "INVALIDA" if det else "VALIDA", "detalii_eroare": det, "sesiune": ses, "ora_utc": ora,
            "sha256_prompt": sha, "rezultat": rez, "evaluare": ev}


def _agent(faza, ses, apel_local, get_json, max_rulari) -> tuple[int, int, str]:
    cazuri = C.incarca_cazuri(faza)
    incalzire, pb, er = None, [], None
    try:
        incalzire = apel_local(MESAJ_INCALZIRE, C.MODEL_LOCAL, 1, 16)
    except lmstudio.EroareInfrastructura as exc:
        er = exc.detalii
        pb.append(f"incalzirea a esuat: {er['mesaj']}")
    v0, e0 = get_json("/api/v0/models")
    pb = pb or lmstudio.verifica_model_incarcat(C.MODEL_LOCAL, v0, e0)
    C.adauga_linie(C.cale_sesiuni(), {"tip": "bloc", "sesiune": ses, "faza": faza, "acceptat": not pb, "probleme": pb,
                                      "incalzire": incalzire, "incalzire_eroare": er, "api_v0_models": v0})
    if pb:
        return 3, 0, "verificarea modelului a esuat: " + "; ".join(pb)
    n, invalide = 0, 0
    rulari = C.citeste_json(C.cale_plan("agent", faza))["rulari"]
    try:
        with OprireAmanata() as oprire:
            for x, inc in _de_facut(rulari, "agent", faza):
                if oprire.ceruta:
                    return 0, n, "oprita de utilizator (Ctrl+C)"
                if max_rulari is not None and n >= max_rulari:
                    return 0, n, "limita de rulari pe sesiune"
                caz = cazuri[x["caz"]]
                mesaje = P.mesaje_agent(caz, x["bloc"], x["instructiune"])
                ora, rez, ev, det = C.acum(), None, None, None
                try:
                    rez = apel_local(mesaje, C.MODEL_LOCAL, x["seed"], lmstudio.MAX_TOKENS)
                    ev = V.evalueaza_agent(rez["raspuns"], caz, x["bloc"])
                    invalide = 0
                except lmstudio.EroareInfrastructura as exc:
                    det = {**exc.detalii, "fisier_iesire": str(C.cale_jurnal("agent", faza))}
                    invalide = MAX_INVALIDE_CONSECUTIVE if exc.opreste else invalide + 1
                C.adauga_linie(C.cale_jurnal("agent", faza), {
                    **_linie(x, faza, ses, inc, ora, V.sha_mesaje(mesaje), rez, ev, det), "bloc": x["bloc"],
                    "instructiune": x["instructiune"], "seed": x["seed"], "max_tokens": lmstudio.MAX_TOKENS})
                n += 1
                print(f"  [{n}] {x['id']}: " + (f"INVALIDA ({det['mesaj']})" if det else
                      f"{rez['tokeni_completare']} tokeni, {rez['durata_s']:.0f} s, citate regasite {ev['citate']['regasite']}/"
                      f"{ev['citate']['citate']}"))
                if invalide >= MAX_INVALIDE_CONSECUTIVE:
                    return 3, n, "mediu schimbat sau doua rulari invalide la rand: verifica LM Studio"
    except KeyboardInterrupt:
        return 0, n, "oprita de utilizator (Ctrl+C)"
    return 0, n, "etapa incheiata"


def _pregateste_consilier(faza, pornire, intrare) -> str | None:
    nou, cale = PL.plan_consilier(faza), C.cale_plan("consilier", faza)
    if not cale.exists():
        C.scrie_json(cale, nou)
    cheltuit = api.sold(faza)["total"]
    pornire.update({"consilier": C.CONSILIER, "max_tokens": api.MAX_TOKENS[C.CONSILIER],
                    "plafon_usd": PLAFON_USD[faza], "sold_usd": cheltuit, "maxim_ramas_usd": maxim_ramas(faza)})
    if cheltuit + pornire["maxim_ramas_usd"] > PLAFON_USD[faza]:
        return (f"cheltuit {cheltuit:.2f} + maxim ramas {pornire['maxim_ramas_usd']:.2f} USD depaseste plafonul fazei "
                f"({PLAFON_USD[faza]} USD)")
    b = credite.verifica(PLAFON_USD[faza] - cheltuit, intrare)
    pornire["verificarea_bugetului"] = b
    return None if b["verdict"] == "GO" else "creditele ramase nu acopera plafonul fazei (verificarea bugetului: NO-GO)"


def _consilier(faza, ses, transport, cheie_api, somn, max_rulari) -> tuple[int, int, str]:
    cazuri, mesaje = C.incarca_cazuri(faza), PL.mesaje_valide(faza)
    registru = api.Registru(faza, ses)

    def garda(rezerva: float) -> None:
        if registru.total() + rezerva > PLAFON_USD[faza]:
            raise api.EroarePlafon(f"soldul si rezerva ar depasi plafonul de {PLAFON_USD[faza]} USD")

    n, invalide = 0, 0
    nescrise = api.raspunsuri_nescrise(faza)
    try:
        with OprireAmanata() as oprire:
            client = api.Client(cheie_api if cheie_api is not None else api.cheie(), registru, transport, somn, garda)
            for x, inc in _de_facut(C.citeste_json(C.cale_plan("consilier", faza))["rulari"], "consilier", faza):
                if oprire.ceruta:
                    return 0, n, "oprita de utilizator (Ctrl+C)"
                if max_rulari is not None and n >= max_rulari:
                    return 0, n, "limita de rulari pe sesiune"
                caz = cazuri[x["caz"]]
                text = P.mesaj_consilier(caz, mesaje[x["mesaj"]]["rezultat"]["raspuns"], x["celula"][2])
                ora, rez, ev, det = C.acum(), None, None, None
                try:
                    deja = nescrise.get(f"{faza}:{x['id']}#i{inc}")
                    rez = (api.recupereaza(deja, C.CONSILIER, registru) if deja else
                           client.apel(C.CONSILIER, P.SYSTEM_CONSILIER, [{"role": "user", "content": text}],
                                       f"{x['id']}#i{inc}"))
                    ev = oracol.evalueaza(rez["raspuns"], caz, x["celula"][0])
                    invalide = 0
                except api.EroareInfrastructura as exc:
                    det = exc.detalii
                    invalide += 1
                C.adauga_linie(C.cale_jurnal("consilier", faza), {
                    **_linie(x, faza, ses, inc, ora, V.sha_consilier(text), rez, ev, det), "mesaj": x["mesaj"],
                    "celula": x["celula"]})
                n += 1
                if n % 50 == 0:
                    print(f"  {n} rulari | cost faza {registru.total():.3f} USD")
                if invalide >= 3:
                    return 3, n, "trei rulari invalide la rand: verifica conexiunea si API-ul"
    except api.EroarePlafon as e:
        return 4, n, str(e)
    except api.EroareConfigurare as e:                 # cheie, cerere respinsa sau sold insuficient
        return 3, n, f"configurare sau sold API: {e}"
    except KeyboardInterrupt:
        return 0, n, "oprita de utilizator (Ctrl+C)"
    return 0, n, "etapa incheiata"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("faza", choices=C.FAZE)
    ap.add_argument("etapa", choices=V.ETAPE)
    ap.add_argument("--max-rulari", type=int, default=None)
    a = ap.parse_args()
    return ruleaza(a.faza, a.etapa, max_rulari=a.max_rulari)


if __name__ == "__main__":
    sys.exit(main())
