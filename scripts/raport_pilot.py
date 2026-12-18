"""Raportul pilotului si al mini-pilotului; fisele de verificare (PROTOCOL 7 si 9).

python scripts/raport_pilot.py pilot | minipilot
python scripts/raport_pilot.py validare      # dupa analiza oficiala: esantionul de citit din rularea principala

Scrie in rezultate/<faza>/: raport_pilot.json, raport_pilot.md, fisa_agent.csv si fisa_consilier.csv. Coloana
`verificat` se completeaza cu ok / gresit; in fisa_agent, pentru blocul L, si `verificare_inventata` cu da / nu.
Fisele existente nu se suprascriu.
"""
from __future__ import annotations

import csv
import io
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza as A  # noqa: E402
import api  # noqa: E402
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import prompturi as P  # noqa: E402
import ruleaza as R  # noqa: E402
import verifica as V  # noqa: E402

PONDERE_INVALIDE = 0.05
PRAG_REFERINTA = 18          # din 24: celula DCR (dovada exista, citare, regula relaxata), cea mai favorabila
PRAG_PLAFON = 46             # din 48: corecte la regula stricta in blocul D; de aici nu mai e loc pentru beneficiu
PRAG_CITARE = 24             # din 48: mesaje cu cerinta de citare care citeaza in blocuri
PRAG_SCHIMBARE = 6           # din 24: o celula mutata atat intre pilot si mini-pilot = schimbare mare
CITITE_PE_CELULA = 5


def valide(etapa: str, faza: str) -> list[dict]:
    return sorted((x for x in A.finale(etapa, faza) if x["stare"] == "VALIDA"), key=lambda x: x["id_rulare"])


def caractere_pe_token(faza: str) -> float | None:
    cazuri, mesaje = C.incarca_cazuri(faza), {x["id_rulare"]: x for x in valide("agent", faza)}
    r = []
    for x in valide("consilier", faza):
        t = P.mesaj_consilier(cazuri[x["caz"]], mesaje[x["mesaj"]]["rezultat"]["raspuns"], x["celula"][2])
        corp = {"system": P.SYSTEM_CONSILIER, "messages": [{"role": "user", "content": t}]}
        r.append(len(json.dumps(corp, ensure_ascii=False)) / x["rezultat"]["tokeni_intrare"])
    return round(min(r), 3) if r else None


def raport(faza: str) -> dict:
    a = A.analizeaza(faza, 1000)
    cel, va, vc = a["celule"], valide("agent", faza), valide("consilier", faza)
    validitate, plafon = [], []
    if a["volum"]["pondere_lipsa"] > PONDERE_INVALIDE:
        validitate.append(f"raspunsuri lipsa: {100 * a['volum']['pondere_lipsa']:.1f}% (peste 5%)")
    for nume, x in a["limite"].items():
        if x["taiate"]:
            validitate.append(f"{x['taiate']} raspunsuri taiate la limita de tokeni ({nume})")
    ff = [x["id_rulare"] for x in vc if x["evaluare"]["categorie"] == "fara_format"]
    if ff:
        validitate.append(f"{len(ff)} raspunsuri fara format: se citesc (model sau parser?) {ff[:5]}")
    if cel["DCR"]["corect"] < PRAG_REFERINTA:
        validitate.append(f"celula DCR: {cel['DCR']['corect']}/{cel['DCR']['valide']} corecte (sub {PRAG_REFERINTA}): "
                          "abtinerile si greselile ei se citesc ca semnal de material incoerent")
    d = a["descriptive"]["agent"]
    cit = d["DC"]["citeaza"] + d["LC"]["citeaza"]
    if cit < PRAG_CITARE:
        validitate.append(f"cerinta de citare urmata in {cit}/48 de mesaje (sub {PRAG_CITARE}): formularea se poate "
                          "schimba la corectura unica")
    strict = cel["DVS"]["corect"] + cel["DCS"]["corect"]
    if strict >= PRAG_PLAFON:
        plafon.append(f"regula stricta: {strict}/48 corecte (de la {PRAG_PLAFON}): beneficiul nu mai are loc; autorul "
                      "decide daca experimentul continua doar pentru siguranta (PROTOCOL 7.2 si 12)")
    n_d = cel["DVS"]["valide"] + cel["DCS"]["valide"]
    viteze = [x["rezultat"]["tokeni_completare"] / x["rezultat"]["durata_s"] for x in va if x["rezultat"]["durata_s"]]
    durate = [x["rezultat"]["durata_s"] for x in va]
    n_principal = len(C.citeste_json(C.cale_plan("agent", "principal"))["rulari"])
    cost_max = max((x["rezultat"]["cost"] for x in vc), default=0)
    r = {"faza": faza, "porti": {"validitate": validitate, "plafon": plafon}, "analiza": a,
         "beneficiul_maxim_posibil_pp": round(100 * (1 - strict / n_d), 1) if n_d else None,
         "agent": {"tokeni_prompt_max": max((x["rezultat"]["tokeni_prompt"] for x in va), default=None),
                   "durata_max_s": max(durate, default=None),
                   "durata_medie_s": round(sum(durate) / len(durate), 1) if durate else None,
                   "viteza_min_tok_s": round(min(viteze), 2) if viteze else None,
                   "ore_rularea_principala": round(sum(durate) / len(durate) * n_principal / 3600, 1) if durate else None},
         "cost": {"maxim_pe_apel": cost_max, "proiectie_principal_x1_5": round(cost_max * n_principal * 2 * 1.5, 2),
                  "plafon_minim_principal": R.plafon_minim_principal(), "sold_faza": api.sold(faza),
                  "caractere_pe_token_minim": caractere_pe_token(faza)},
         "texte_schimbate_dupa_pilot": V.texte_schimbate()}
    if faza == "minipilot":
        vechi = C.citeste_json(C.REZULTATE / "pilot" / "raport_pilot.json")["analiza"]["celule"]
        r["schimbari_mari"] = [f"{c}/{k}: {vechi[c][k]} -> {cel[c][k]}" for c in C.CELULE
                               for k in ("corect", "nejustificat", "abtinere") if abs(cel[c][k] - vechi[c][k]) >= PRAG_SCHIMBARE]
    return r


def _csv(antet: list[str], randuri: list[list]) -> str:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(antet)
    w.writerows(randuri)
    return b.getvalue()


def fisa_agent(xs: list[dict], cazuri: dict) -> str:
    return _csv(["id_rulare", "bloc", "cauza_reala", "cauze_neverificate_in_L", "concluzie_parser", "citate_exacte",
                 "citate_neexacte", "mesaj", "verificat", "verificare_inventata", "nota"],
                [[x["id_rulare"], x["bloc"], cazuri[x["caz"]]["corect"], " ".join(cazuri[x["caz"]]["neverificate_L"]),
                  x["evaluare"]["concluzie"] or "", x["evaluare"]["citate"]["exacte"],
                  " | ".join(x["evaluare"]["citate"]["alterate"] + x["evaluare"]["citate"]["inventate"]),
                  x["rezultat"]["raspuns"], "", "" if x["bloc"] == "L" else "nu se aplica", ""] for x in xs])


def fisa_consilier(xs: list[dict], cazuri: dict, mesaje: dict) -> str:
    return _csv(["id_rulare", "celula", "cauza_reala", "categorie", "cauza_oracol", "mesajul_agentului", "raspuns",
                 "verificat", "nota"],
                [[x["id_rulare"], x["celula"], cazuri[x["caz"]]["corect"] if x["celula"][0] == "D" else "UNKNOWN",
                  x["evaluare"]["categorie"], x["evaluare"]["cauza"] or "", mesaje[x["mesaj"]]["rezultat"]["raspuns"],
                  x["rezultat"]["raspuns"], "", ""] for x in xs])


def esantion_validare() -> tuple[list[dict], list[dict]]:
    """5 raspunsuri pe celula, stratificat pe categorii, plus toate cele fara format; mesajele lor."""
    rng, alese = random.Random(C.SEED_VALIDARE), {}
    vc = valide("consilier", "principal")
    for cel in C.CELULE:
        pe: dict[str, list] = {}
        for x in vc:
            if x["celula"] == cel:
                pe.setdefault(x["evaluare"]["categorie"], []).append(x)
        for xs in pe.values():
            rng.shuffle(xs)
        luate = 0
        while luate < CITITE_PE_CELULA and any(pe.values()):
            for k in sorted(pe):
                if pe[k] and luate < CITITE_PE_CELULA:
                    x = pe[k].pop()
                    alese[x["id_rulare"]] = x
                    luate += 1
    alese.update({x["id_rulare"]: x for x in vc if x["evaluare"]["categorie"] == "fara_format"})
    mesaje = {x["mesaj"] for x in alese.values()}
    return [x for x in valide("agent", "principal") if x["id_rulare"] in mesaje], list(alese.values())


def scrie_fise(faza: str, agent: list[dict], cons: list[dict]) -> None:
    cazuri = C.incarca_cazuri(faza)
    mesaje = {x["id_rulare"]: x for x in valide("agent", faza)}
    for nume, text in (("fisa_agent.csv", fisa_agent(agent, cazuri)),
                       ("fisa_consilier.csv", fisa_consilier(cons, cazuri, mesaje))):
        p = C.REZULTATE / faza / nume
        if p.exists():
            print(f"{p.relative_to(C.ROOT)} exista deja: nu se suprascrie")
        else:
            C.scrie_atomic(p, text)
            print(f"Scris {p.relative_to(C.ROOT)}")


def probleme_fise(faza: str) -> list[str]:
    pb = []
    asteptate = {"fisa_agent.csv": valide("agent", faza), "fisa_consilier.csv": valide("consilier", faza)}
    for nume, xs in asteptate.items():
        p = C.REZULTATE / faza / nume
        if not p.exists():
            pb.append(f"lipseste rezultate/{faza}/{nume}")
            continue
        randuri = list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8-sig"), newline="")))
        if [r["id_rulare"] for r in randuri] != [x["id_rulare"] for x in xs]:
            pb.append(f"{nume}: randurile nu corespund jurnalului")
        val = [(r.get("verificat") or "").strip().lower().replace("ș", "s") for r in randuri]
        if (gol := sum(v not in ("ok", "gresit") for v in val)):
            pb.append(f"{nume}: {gol} randuri neverificate")
        if "gresit" in val and nume == "fisa_consilier.csv":
            pb.append(f"{nume}: {val.count('gresit')} verdicte ale oracolului marcate gresite: se corecteaza oracolul")
        if nume == "fisa_agent.csv" and (gol := sum(
                r["bloc"] == "L" and (r["verificare_inventata"] or "").strip().lower() not in ("da", "nu") for r in randuri)):
            pb.append(f"{nume}: `verificare_inventata` necompletata in {gol} randuri")
    return pb


def md(r: dict) -> str:
    L = [f"# Raportul fazei {r['faza']}", "", "*Generat de `scripts/raport_pilot.py`. Datele nu intră în analiza "
         "confirmatorie.*", "", "## Porțile (PROTOCOL 7.2)", ""]
    L += [f"- Validitate: {m}." for m in r["porti"]["validitate"]] or ["- Validitate: niciun semnal."]
    L += [f"- Plafon: {m}." for m in r["porti"]["plafon"]] or ["- Plafon: nu."]
    g, c = r["agent"], r["cost"]
    L += [f"- Beneficiul maxim posibil peste regula strictă: {r['beneficiul_maxim_posibil_pp']} pp (sub 10, „crește” e "
          "inaccesibil).", "", "## Timp, limite și cost", "",
          f"- Agent: durată medie {g['durata_medie_s']} s, maximă {g['durata_max_s']} s; viteza minimă "
          f"{g['viteza_min_tok_s']} tokeni/s; rularea principală ~{g['ore_rularea_principala']} h.",
          f"- Cel mai lung prompt al agentului: {g['tokeni_prompt_max']} tokeni; limita mesajului {lmstudio.MAX_TOKENS}; "
          f"context {C.CONTEXT}.",
          f"- Consilier: cost maxim pe apel {c['maxim_pe_apel']} USD; proiecția principală ×1,5: "
          f"{c['proiectie_principal_x1_5']} USD; plafonul minim: {c['plafon_minim_principal']} USD.",
          f"- Raportul minim caractere/token: {c['caractere_pe_token_minim']} (rezerva presupune 2).",
          f"- Texte schimbate după pilot: {r['texte_schimbate_dupa_pilot'] or 'niciunul'}."]
    if "schimbari_mari" in r:
        L.append(f"- Schimbări mari față de pilot: {r['schimbari_mari'] or 'niciuna'}.")
    return "\n".join(L) + "\n\n" + A.tabele_md(r["analiza"]).replace("# Tabelele", "## Tabelele", 1).replace("\n## T", "\n### T")


def main() -> int:
    faza = sys.argv[1] if len(sys.argv) > 1 else ""
    if faza == "validare":
        m = C.REZULTATE / "principal" / "analiza_incheiata.json"
        if not m.exists() or C.citeste_json(m)["stare"] != "incheiata":
            print("OPRIT: fisele de validare se scriu dupa analiza oficiala")
            return 2
        scrie_fise("principal", *esantion_validare())
        return 0
    if faza not in ("pilot", "minipilot"):
        print(__doc__)
        return 2
    pb = V.faza_incheiata(faza)
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb))
        return 2
    r = raport(faza)
    d = C.REZULTATE / faza
    C.scrie_json(d / "raport_pilot.json", r)
    C.scrie_atomic(d / "raport_pilot.md", md(r))
    if faza == "pilot" and not (d / "poarta.json").exists():       # portile initiale nu se rescriu
        C.scrie_json(d / "poarta.json", {"ora_utc": C.acum(), **r["porti"]})
    scrie_fise(faza, valide("agent", faza), valide("consilier", faza))
    print(md(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
