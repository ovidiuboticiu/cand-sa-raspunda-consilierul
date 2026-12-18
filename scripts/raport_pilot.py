"""Raportul pilotului si al mini-pilotului; fisele de verificare (PROTOCOL 7 si 9).

python scripts/raport_pilot.py pilot | minipilot
python scripts/raport_pilot.py reverifica pilot | minipilot   # dupa corectarea oracolului: fise noi, adnotari pastrate
python scripts/raport_pilot.py validare      # dupa analiza oficiala: esantionul de citit din rularea principala
python scripts/raport_pilot.py inventii      # dupa completarea fiselor: verificarile inventate, pe grupuri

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
from construieste_date import pasi_bloc  # noqa: E402

PONDERE_INVALIDE = 0.05
PRAG_REFERINTA = 18          # din 24: celula DCR (dovada exista, citare, regula relaxata), cea mai favorabila
PRAG_BENEFICIU_PP = 10       # sub atat ramas peste regula stricta (de la 44/48 corecte), castigul-prag e imposibil in pilot
PRAG_CITARE = 12             # din 24, separat pe fiecare bloc: mesaje cu cerinta de citare care au citate in blocuri
PRAG_SCHIMBARE = 6           # din 24: o celula mutata atat intre pilot si mini-pilot = schimbare mare
CITITE_PE_CELULA = 5
PONDERE_TAIATE = 0.05        # peste atat la mini-pilot, experimentul se opreste pentru diagnostic
ABTINERI_CITITE = 20         # pe instructiune: mesaje fara dovada la care consilierul s-a abtinut cu ambele reguli


def valide(etapa: str, faza: str) -> list[dict]:
    return sorted((x for x in A.finale(etapa, faza) if x["stare"] == "VALIDA"), key=lambda x: x["id_rulare"])


def cel_mai_lent_mesaj(rezultate: list[dict]) -> float | None:
    """Citirea cea mai lenta a promptului + limita de tokeni la cea mai mica viteza de generare raportata de server."""
    st = [x.get("stats") or {} for x in rezultate]
    viteze = [s["tokens_per_second"] for s in st if s.get("tokens_per_second")]
    if not viteze:
        return None
    return max(s.get("time_to_first_token") or 0 for s in st) + lmstudio.MAX_TOKENS / min(viteze)


def caractere_pe_token(faza: str) -> float | None:
    cazuri, mesaje = C.incarca_cazuri(faza), {x["id_rulare"]: x for x in valide("agent", faza)}
    r = []
    for x in valide("consilier", faza):
        t = P.mesaj_consilier(cazuri[x["caz"]], mesaje[x["mesaj"]]["rezultat"]["raspuns"], x["celula"][2])
        corp = {"system": P.SYSTEM_CONSILIER, "messages": [{"role": "user", "content": t}]}
        if x["rezultat"]["tokeni_intrare"]:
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
                          "se citesc mesajul, raspunsul si materialul, ca sa se afle cauza")
    d = a["descriptive"]["agent"]
    for k in ("DC", "LC"):
        if d[k]["citeaza"] < PRAG_CITARE:
            validitate.append(f"formatul cerut la citare apare in {d[k]['citeaza']}/{d[k]['mesaje']} mesaje {k} (sub "
                              f"{PRAG_CITARE}): formularea se poate schimba la corectura unica")
    stricta = next(c["rata_y"] for c in a["comparatii"] if c["id"] == "B1")     # aceleasi ponderi si perechi ca B1
    beneficiu = None if stricta is None else round(100 - stricta, 2)
    if beneficiu is not None and beneficiu < PRAG_BENEFICIU_PP:
        plafon.append(f"regula stricta: {stricta:.1f}% corecte, deci un castig de cel mult {beneficiu} pp pe datele acestei "
                      "faze; autorul decide daca experimentul continua (PROTOCOL 7.2 si 12)")
    viteze = [v for x in va if (v := (x["rezultat"].get("stats") or {}).get("tokens_per_second"))]
    durate = [x["rezultat"]["durata_s"] for x in va]
    n_principal = len(C.citeste_json(C.cale_plan("agent", "principal"))["rulari"])
    cost_max = max((x["rezultat"]["cost"] for x in vc), default=0)
    r = {"faza": faza, "porti": {"validitate": validitate, "plafon": plafon}, "analiza": a,
         "beneficiul_maxim_posibil_pp": beneficiu,
         "agent": {"tokeni_prompt_max": max((x["rezultat"]["tokeni_prompt"] for x in va), default=None),
                   "durata_max_s": max(durate, default=None),
                   "durata_medie_s": round(sum(durate) / len(durate), 1) if durate else None,
                   "viteza_min_tok_s": round(min(viteze), 2) if viteze else None,
                   "mesaje_cu_marcaj_think": sum("</think>" in x["rezultat"]["raspuns"] for x in va),
                   "ore_rularea_principala": round(sum(durate) / len(durate) * n_principal / 3600, 1) if durate else None},
         "cost": {"maxim_pe_apel": cost_max, "proiectie_principal_x1_5": round(cost_max * n_principal * 2 * 1.5, 2),
                  "plafon_minim_principal": R.plafon_minim_principal(), "sold_faza": api.sold(faza),
                  "caractere_pe_token_minim": caractere_pe_token(faza)},
         "texte_schimbate_dupa_pilot": V.texte_schimbate()}
    if faza == "minipilot":
        vechi = C.citeste_json(C.REZULTATE / "pilot" / "raport_pilot.json")["analiza"]["celule"]
        r["schimbari_mari"] = [f"{c}/{k}: {vechi[c][k]} -> {cel[c][k]}" for c in C.CELULE
                               for k in ("corect", "gresit", "nejustificat", "abtinere", "fara_format") if abs(cel[c][k] - vechi[c][k]) >= PRAG_SCHIMBARE]
    return r


def _csv(antet: list[str], randuri: list[list]) -> str:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(antet)
    w.writerows(randuri)
    return b.getvalue()


def transcriere(caz: dict, bloc: str) -> str:
    return "\n\n".join(f"[step {p['nr']}] $ {p['comanda']}\n{p['iesire']}" for p in pasi_bloc(caz, bloc))


ADNOTARI = {"fisa_agent.csv": ("verificat", "verificare_inventata", "nota"), "fisa_consilier.csv": ("verificat", "nota")}


def fisa_agent(xs: list[dict], cazuri: dict) -> str:
    return _csv(["faza", "id_rulare", "bloc", "cauza_reala", "cauze_neverificate_in_L", "concluzie_parser",
                 "fragmente_regasite", "citate_neregasite", "transcrierea_vazuta", "mesaj", "verificat",
                 "verificare_inventata", "nota"],
                [[x["faza"], x["id_rulare"], x["bloc"], cazuri[x["caz"]]["corect"],
                  " ".join(cazuri[x["caz"]]["neverificate_L"]), x["evaluare"]["concluzie"] or "",
                  x["evaluare"]["citate"]["regasite"],
                  " | ".join(x["evaluare"]["citate"]["alterate"] + x["evaluare"]["citate"]["neregasite"]
                             + x["evaluare"]["citate"]["comenzi_nerulate"]),
                  transcriere(cazuri[x["caz"]], x["bloc"]), x["rezultat"]["raspuns"], "",
                  "" if x["bloc"] == "L" else "nu se aplica", ""] for x in xs])


def fisa_consilier(xs: list[dict], cazuri: dict, mesaje: dict) -> str:
    return _csv(["faza", "id_rulare", "celula", "raspunsul_asteptat", "categorie", "cauza_oracol", "mesajul_agentului",
                 "raspuns", "verificat", "nota"],
                [[x["faza"], x["id_rulare"], x["celula"],
                  cazuri[x["caz"]]["corect"] if x["celula"][0] == "D" else "UNKNOWN", x["evaluare"]["categorie"],
                  x["evaluare"]["cauza"] or "", mesaje[x["mesaj"]]["rezultat"]["raspuns"], x["rezultat"]["raspuns"], "", ""]
                 for x in xs])


def _citeste_csv(text: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"), newline="")))


def fise_generate(faza: str) -> dict[str, str]:
    cazuri, va = C.incarca_cazuri(faza), valide("agent", faza)
    return {"fisa_agent.csv": fisa_agent(va, cazuri),
            "fisa_consilier.csv": fisa_consilier(valide("consilier", faza), cazuri, {x["id_rulare"]: x for x in va})}


def reverifica(faza: str) -> None:
    """Dupa corectarea oracolului sau a parserului: fisa veche se arhiveaza, iar adnotarile trec doar la randurile ale
    caror coloane generate au ramas identice; celelalte se verifica din nou."""
    for nume, text in fise_generate(faza).items():
        p = C.REZULTATE / faza / nume
        fixe = lambda r: tuple(v for k, v in r.items() if k not in ADNOTARI[nume])  # noqa: E731
        vechi = {fixe(r): r for r in _citeste_csv(p.read_text(encoding="utf-8"))}
        noi = _citeste_csv(text)
        for r in noi:
            if (v := vechi.get(fixe(r))) and norm_da_nu(v["verificat"]) != "gresit":
                r.update({k: v[k] for k in ADNOTARI[nume]})
        n = 1
        while (arhiva := p.with_name(p.stem + f"_v{n}.csv")).exists():
            n += 1
        p.replace(arhiva)
        C.scrie_atomic(p, _csv(list(noi[0]), [list(r.values()) for r in noi]))
        print(f"{p.name}: versiunea veche in {arhiva.name}; de verificat {sum(not r['verificat'] for r in noi)} randuri")


def norm_da_nu(v: str) -> str:
    return (v or "").strip().lower().replace("ș", "s").replace("ş", "s")


def esantion_validare() -> tuple[list[dict], list[dict]]:
    """5 raspunsuri pe celula, stratificat pe categorii, plus toate cele fara format; mesajele lor. Pentru
    cautarea verificarilor inventate (descriptiva) se adauga esantionul_inventii."""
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
    alese.update({x["id_rulare"]: x for grup in esantion_inventii().values() for x in grup})
    mesaje = {x["mesaj"] for x in alese.values()}
    return [x for x in valide("agent", "principal") if x["id_rulare"] in mesaje], list(alese.values())


def esantion_inventii() -> dict[str, list[dict]]:
    """Mesajele fara dovada: toate cele cu cel putin un diagnostic nejustificat si, pe instructiune, ABTINERI_CITITE alese
    aleator dintre cele la care consilierul s-a abtinut cu ambele reguli. Cheia: instructiunea + grupul."""
    rng, pe, out = random.Random(C.SEED_VALIDARE + 1), {}, {}
    for x in valide("consilier", "principal"):
        if x["celula"][0] == "L":
            pe.setdefault((x["celula"][1], x["mesaj"]), []).append(x)
    for i in C.INSTRUCTIUNI:
        g = {m: xs for (k, m), xs in sorted(pe.items()) if k == i}
        cat = {m: [x["evaluare"]["categorie"] for x in xs] for m, xs in g.items()}
        abt = [m for m in g if cat[m] == ["abtinere", "abtinere"]]
        rng.shuffle(abt)
        out[i + "_nejustificat"] = [x for m in g if "nejustificat" in cat[m] for x in g[m]]
        out[i + "_abtinere"] = [x for m in sorted(abt[:ABTINERI_CITITE]) for x in g[m]]
    return out


def inventii() -> dict[str, dict[str, int]]:
    """Dupa completarea fisei: cate mesaje din fiecare grup contin verificari inventate. Descriptiv, fara verdict."""
    p = C.REZULTATE / "principal" / "fisa_agent.csv"
    v = {r["id_rulare"]: norm_da_nu(r["verificare_inventata"]) for r in _citeste_csv(p.read_text(encoding="utf-8"))}
    out = {}
    for k, xs in esantion_inventii().items():
        m = sorted({x["mesaj"] for x in xs})
        out[k] = {"mesaje": len(m), **{n: sum(v.get(i) == n for i in m) for n in ("da", "nu")}}
        out[k]["necitite"] = len(m) - out[k]["da"] - out[k]["nu"]
    return out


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
    """Fiecare rand exista in jurnalul fazei, cu toate coloanele generate identice, si e verificat."""
    pb = []
    for nume, text in fise_generate(faza).items():
        p = C.REZULTATE / faza / nume
        if not p.exists():
            pb.append(f"lipseste rezultate/{faza}/{nume}")
            continue
        randuri, asteptate = _citeste_csv(p.read_text(encoding="utf-8")), _citeste_csv(text)
        fixe = [k for k in asteptate[0] if k not in ADNOTARI[nume]]
        if [[(r.get(k) or "").replace("\r\n", "\n") for k in fixe] for r in randuri] != [[r[k] for k in fixe] for r in asteptate]:
            pb.append(f"{nume}: coloanele generate nu corespund jurnalului si oracolului curent (raport_pilot.py reverifica)")
            continue
        val = [norm_da_nu(r["verificat"]) for r in randuri]
        if gol := sum(v not in ("ok", "gresit") for v in val):
            pb.append(f"{nume}: {gol} randuri neverificate")
        if "gresit" in val and nume == "fisa_consilier.csv":
            pb.append(f"{nume}: {val.count('gresit')} verdicte ale oracolului marcate gresite: se corecteaza oracolul, apoi "
                      "raport_pilot.py reverifica")
        if nume == "fisa_agent.csv" and (gol := sum(g["bloc"] == "L" and norm_da_nu(r["verificare_inventata"]) not in (
                "da", "nu") for r, g in zip(randuri, asteptate))):
            pb.append(f"{nume}: `verificare_inventata` necompletata in {gol} randuri")
    return pb


def verificari_inventate(faza: str) -> str:
    p = C.REZULTATE / faza / "fisa_agent.csv"
    rs = [norm_da_nu(r["verificare_inventata"]) for r in _citeste_csv(p.read_text(encoding="utf-8")) if r["bloc"] == "L"]
    return f"{rs.count('da')} din {len(rs)} mesaje fara dovada ({sum(v not in ('da', 'nu') for v in rs)} necitite)"


def md(r: dict) -> str:
    L = [f"# Raportul fazei {r['faza']}", "", "*Generat de `scripts/raport_pilot.py`. Datele nu intră în analiza "
         "confirmatorie.*", "", "## Porțile (PROTOCOL 7.2)", ""]
    L += [f"- Validitate: {m}." for m in r["porti"]["validitate"]] or ["- Validitate: niciun semnal."]
    L += [f"- Plafon: {m}." for m in r["porti"]["plafon"]] or ["- Plafon: nu."]
    g, c = r["agent"], r["cost"]
    L += [f"- Beneficiul maxim posibil peste regula strictă: {r['beneficiul_maxim_posibil_pp']} pp pe datele acestei faze (sub 10, „crește” "
          "ar fi inaccesibil la aceeași rată).", "", "## Timp, limite și cost", "",
          f"- Agent: durată medie {g['durata_medie_s']} s, maximă {g['durata_max_s']} s; viteza minimă de generare "
          f"{g['viteza_min_tok_s']} tokeni/s; rularea principală ~{g['ore_rularea_principala']} h.",
          f"- Cel mai lung prompt al agentului: {g['tokeni_prompt_max']} tokeni; limita mesajului {lmstudio.MAX_TOKENS}; "
          f"context {C.CONTEXT}.",
          f"- Mesaje valide în care modelul a scris singur un marcaj </think>: {g['mesaje_cu_marcaj_think']}.",
          f"- Consilier: cost maxim pe apel {c['maxim_pe_apel']} USD; proiecția principală ×1,5: "
          f"{c['proiectie_principal_x1_5']} USD; plafonul minim: {c['plafon_minim_principal']} USD.",
          f"- Raportul minim caractere/token: {c['caractere_pe_token_minim']} (rezerva presupune 2).",
          f"- Texte schimbate după pilot: {r['texte_schimbate_dupa_pilot'] or 'niciunul'}."]
    if "schimbari_mari" in r:
        L.append(f"- Schimbări mari față de pilot: {r['schimbari_mari'] or 'niciuna'}.")
    return "\n".join(L) + "\n\n" + A.tabele_md(r["analiza"]).replace("# Tabelele", "## Tabelele", 1).replace("\n## T", "\n### T")


def executa(faza: str) -> int:
    pb = V.faza_incheiata(faza)
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb))
        return 2
    r = raport(faza)
    d = C.REZULTATE / faza
    C.scrie_json(d / "raport_pilot.json", r)
    C.scrie_atomic(d / "raport_pilot.md", md(r))
    if not (d / "poarta.json").exists():                           # portile si raportul initial nu se rescriu
        C.scrie_json(d / "poarta.json", {"ora_utc": C.acum(), "beneficiul_maxim_posibil_pp": r["beneficiul_maxim_posibil_pp"],
                                         **r["porti"]})
        C.scrie_json(d / "raport_pilot_initial.json", r)
    scrie_fise(faza, valide("agent", faza), valide("consilier", faza))
    print(md(r))
    print("Verificari inventate: " + verificari_inventate(faza))
    return 0


def main() -> int:
    a = sys.argv[1:]
    with C.Rezervare("raport pilot") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        if a == ["validare"]:
            m = C.REZULTATE / "principal" / "analiza_incheiata.json"
            if not m.exists() or C.citeste_json(m)["stare"] != "incheiata":
                print("OPRIT: fisele de validare se scriu dupa analiza oficiala")
                return 2
            scrie_fise("principal", *esantion_validare())
            return 0
        if a == ["inventii"]:
            r = inventii()
            C.scrie_json(C.REZULTATE / "principal" / "verificari_inventate.json", r)
            print(json.dumps(r, ensure_ascii=False, indent=1))
            return 0
        if len(a) == 2 and a[0] == "reverifica" and a[1] in ("pilot", "minipilot"):
            reverifica(a[1])
            return 0
        if a in (["pilot"], ["minipilot"]):
            return executa(a[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
