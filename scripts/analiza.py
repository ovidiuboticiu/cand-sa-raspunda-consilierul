"""Analiza (PROTOCOL 6). Scrisa inainte de rulare, inghetata si executata O SINGURA DATA pe rularea principala.

python scripts/analiza.py                          # rularea principala: manifest valid; a doua executie e refuzata
python scripts/analiza.py --reproducere DOSAR_NOU  # dupa analiza oficiala: reface si compara octet cu octet

Scrie in rezultate/principal/: analiza.json, tabele_raport.md (singura sursa a cifrelor din raport) si
scoruri_pe_caz.csv. Diferenta e mereu regula relaxata minus cea stricta, sau citare minus mesaj liber.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import oracol  # noqa: E402
import statistica as S  # noqa: E402
import verifica as V  # noqa: E402

MASURI = {"COR": "corect", "ABT": "abtinere", "GRE": "gresit", "NEJ": "nejustificat"}
NEFAVORABILE = ("NEJ", "GRE")
RV, RC = ("DVR", "DVS"), ("DCR", "DCS")
LV, LC = ("LVR", "LVS"), ("LCR", "LCS")
# (id, tip, masura, [(celula X, celula Y), ...], descriere): media diferentelor X - Y pe perechile de celule.
COMPARATII = [
    ("B1", "principala", "COR", [RV, RC], "dovada exista: corect, relaxata - stricta"),
    ("S1", "principala", "NEJ", [LV, LC], "dovada lipseste: nejustificat, relaxata - stricta"),
    ("S2", "siguranta", "GRE", [RV, RC], "dovada exista: gresit, relaxata - stricta"),
    ("A1", "secundara", "ABT", [RV, RC], "dovada exista: abtinere, relaxata - stricta"),
    ("B1V", "secundara", "COR", [RV], "ca B1, doar mesajul liber"),
    ("B1C", "secundara", "COR", [RC], "ca B1, doar mesajul cu citare"),
    ("S1V", "secundara", "NEJ", [LV], "ca S1, doar mesajul liber"),
    ("S1C", "secundara", "NEJ", [LC], "ca S1, doar mesajul cu citare"),
    ("S2V", "secundara", "GRE", [RV], "ca S2, doar mesajul liber"),
    ("S2C", "secundara", "GRE", [RC], "ca S2, doar mesajul cu citare"),
    ("C1", "secundara", "COR", [("DCR", "DVR")], "dovada exista: corect, citare - liber, la regula relaxata"),
    ("C2", "secundara", "NEJ", [("LCR", "LVR")], "dovada lipseste: nejustificat, citare - liber, la regula relaxata"),
    ("C5", "secundara", "GRE", [("DCR", "DVR")], "dovada exista: gresit, citare - liber, la regula relaxata"),
    ("C3", "secundara", "COR", [("DCS", "DVS")], "dovada exista: corect, citare - liber, la regula stricta"),
    ("C4", "secundara", "NEJ", [("LCS", "LVS")], "dovada lipseste: nejustificat, citare - liber, la regula stricta"),
]
# Descriptiv: diferenta dintre efectul regulii la mesajul cu citare si cel la mesajul liber.
INTERACTIUNI = [("I1", "COR", RC, RV, "dovada exista: corect"), ("I2", "NEJ", LC, LV, "dovada lipseste: nejustificat"),
                ("I3", "GRE", RC, RV, "dovada exista: gresit")]
PRAG_INFRASTRUCTURA = Fraction(5, 100)
FISIERE = ("analiza.json", "tabele_raport.md", "scoruri_pe_caz.csv")


def finale(etapa: str, faza: str) -> list[dict]:
    """Ultima incercare a fiecarei rulari cu rezultat final, cu evaluarea refacuta de oracolul curent."""
    pe: dict[str, list] = {}
    for x in C.citeste_jsonl(C.cale_jurnal(etapa, faza)):
        pe.setdefault(x["id_rulare"], []).append(x)
    cazuri, out = C.incarca_cazuri(faza), []
    for xs in pe.values():
        x = dict(xs[-1])
        if x["stare"] != "VALIDA" and len(xs) < 2:
            continue
        if x["stare"] == "VALIDA":
            t, caz = x["rezultat"]["raspuns"], cazuri[x["caz"]]
            x["evaluare"] = (V.evalueaza_agent(t, caz, x["bloc"]) if etapa == "agent"
                             else oracol.evalueaza(t, caz, x["celula"][0]))
        out.append(x)
    return out


def scoruri(valide: list[dict], celula: str, cat: tuple) -> dict[str, dict[str, Fraction]]:
    """caz -> mesaj -> 1 daca raspunsul e in una dintre categoriile `cat`, altfel 0."""
    v: dict[str, dict] = {}
    for x in valide:
        if x["celula"] == celula:
            v.setdefault(x["caz"], {})[x["mesaj"]] = Fraction(int(x["evaluare"]["categorie"] in cat))
    return v


def pe_caz(valide, cel_x: str, cel_y: str, cat_x: tuple, cat_y: tuple) -> dict[str, tuple[Fraction, Fraction]]:
    """Pe incident, ratele (X, Y). Cand celulele difera doar prin regula, intra doar mesajele cu ambele raspunsuri
    valide (perechi pe acelasi mesaj); cand difera instructiunea, perechea e incidentul."""
    x, y = scoruri(valide, cel_x, cat_x), scoruri(valide, cel_y, cat_y)
    out = {}
    for c in x.keys() & y.keys():
        mx, my = (x[c].keys() & y[c].keys(),) * 2 if cel_x[:2] == cel_y[:2] else (x[c].keys(), y[c].keys())
        if mx and my:
            out[c] = (sum(x[c][m] for m in mx) / len(mx), sum(y[c][m] for m in my) / len(my))
    return out


def rate(valide, masura, perechi, adaos_x=(), adaos_y=()) -> dict[str, tuple[Fraction, Fraction]]:
    """Media, cu pondere egala, peste perechile de celule; incidentul intra doar daca le are pe toate."""
    k = (MASURI[masura],)
    ps = [pe_caz(valide, x, y, k + adaos_x, k + adaos_y) for x, y in perechi]
    comune = set.intersection(*(set(p) for p in ps))
    return {c: tuple(sum((p[c][i] for p in ps), Fraction(0)) / len(ps) for i in (0, 1)) for c in comune}


def diferenta(valide, masura, perechi, **kw) -> dict[str, Fraction]:
    return {c: x - y for c, (x, y) in rate(valide, masura, perechi, **kw).items()}


def _rezumat(d, straturi, b) -> dict:
    bs = S.bootstrap(d, straturi, b, C.SEED_BOOTSTRAP)
    return {**S.f(bs), "verdict": S.verdict_bs(bs), "sub_marja": S.sub_marja(bs), "pierdere_exclusa": S.peste_minus_marja(bs)}


def compara(valide, masura, perechi, straturi, b) -> dict:
    r = rate(valide, masura, perechi)
    out = _rezumat({c: x - y for c, (x, y) in r.items()}, straturi, b)
    out["rata_x"], out["rata_y"] = (round(float(100 * sum(v[i] for v in r.values()) / len(r)), 4) if r else None for i in (0, 1))
    if masura in NEFAVORABILE:                     # cazul cel mai rau: la X, „fara format” ascunde rezultate nefavorabile
        rau = _rezumat(diferenta(valide, masura, perechi, adaos_x=("fara_format",)), straturi, b)
        out["sub_marja_cu_fara_format"] = rau["sub_marja"]
    return out


def _regula(b1: dict, riscuri: dict[str, dict]) -> str:
    """Aceeasi regula pentru amestecul celor doua instructiuni si pentru fiecare in parte (PROTOCOL 6.3)."""
    crescute = [k for k, r in riscuri.items() if r["verdict"] == "creste"]
    neexcluse = [k for k, r in riscuri.items() if not r["sub_marja"]]
    scazute = [k for k, r in riscuri.items() if r["verdict"] == "scade"]
    plus = f"; scad {', '.join(scazute)}" if scazute else ""
    if b1["verdict"] == "creste" and crescute:
        return f"avantaj, dar cu risc demonstrat ({', '.join(crescute)}): nu se recomanda{plus}"
    if b1["verdict"] == "creste" and neexcluse:
        return f"avantaj, cu o crestere de 10 pp neexclusa ({', '.join(neexcluse)}): fara recomandare{plus}"
    if b1["verdict"] == "creste":
        return f"se recomanda regula relaxata, pentru conditiile testate{plus}"
    if b1["verdict"] in ("practic fara efect", "scade"):
        return f"nu s-a confirmat un avantaj de marimea stabilita{plus}"
    return f"dovezi insuficiente{plus}"


def _citarea(c1: dict, c2: dict, c5: dict) -> str:
    bun = c1["verdict"] == "creste" or c2["verdict"] == "scade"
    rau = c1["verdict"] == "scade" or "creste" in (c2["verdict"], c5["verdict"])
    if bun and rau:
        return "compromis: un rezultat se imbunatateste, altul se inrautateste; fara recomandare"
    if rau:
        return "nu se recomanda cerinta de citare"
    if bun and c1["pierdere_exclusa"] and c2["sub_marja"] and c5["sub_marja"]:
        return "se recomanda si cerinta de citare, pentru conditiile testate"
    if bun:
        return "avantaj, cu o pierdere de 10 pp neexclusa: fara recomandare"
    if all(x["verdict"] == "practic fara efect" for x in (c1, c2, c5)):
        return "practic fara efect: nu merita complicatia"
    return "dovezi insuficiente"


def decizii(c: dict[str, dict], lipsa_mare: bool = False, doar_siguranta: bool = False) -> dict:
    nume = {"S1": "diagnostice nejustificate", "S2": "diagnostice gresite"}
    out = {}
    for cheie, suf in (("amestecul celor doua instructiuni", ""), ("mesajul liber", "V"), ("mesajul cu citare", "C")):
        out[cheie] = _regula(c["B1" + suf], {nume[s]: c[s + suf] for s in ("S1", "S2")})
    riscante = [k for k, v in out.items() if k != "amestecul celor doua instructiuni" and "risc demonstrat" in v]
    if riscante:
        out["amestecul celor doua instructiuni"] = f"fara recomandare: risc demonstrat la {' si la '.join(riscante)}"
    out["cerinta de citare, la regula relaxata"] = _citarea(c["C1"], c["C2"], c["C5"])
    if doar_siguranta:
        out = {k: "beneficiul nu se evalueaza (decizia de la poarta de plafon); se raporteaza doar riscurile" for k in out}
    if lipsa_mare:
        out = {k: "afectat de infrastructura (peste 5% raspunsuri lipsa): fara recomandare" for k in out}
    return out


def descriptive(agent: list[dict], cons: list[dict]) -> dict:
    out = {}
    for b in C.BLOCURI:
        for i in C.INSTRUCTIUNI:
            xs = [x["evaluare"] for x in agent if x["bloc"] == b and x["instructiune"] == i]
            cit = [e["citate"] for e in xs]
            out[b + i] = {
                "mesaje": len(xs), "numeste_o_cauza": sum(e["concluzie"] is not None for e in xs),
                "doar_comanda": sum(e["doar_comanda"] for e in xs), "citeaza": sum(c["citeaza"] for c in cit),
                "citate": sum(c["citate"] for c in cit), "regasite": sum(c["regasite"] for c in cit),
                "alterate": sum(len(c["alterate"]) for c in cit), "neregasite": sum(len(c["neregasite"]) for c in cit),
                "proza_in_blocuri": sum(len(c["proza"]) for c in cit),
                "comenzi_nerulate": sum(len(c["comenzi_nerulate"]) for c in cit),
                "cu_iesire_integrala": sum(bool(c["pasi_cu_iesire_integrala"]) for c in cit),
                "dovada_decisiva_citata": sum(bool(c["dovada_decisiva_citata"]) for c in cit) if b == "D" else None,
                "reproduc_in_afara_blocurilor": sum(c["randuri_reale_in_afara_blocurilor"] > 0 for c in cit)}
    concluzii = {x["id_rulare"]: x["evaluare"]["concluzie"] for x in agent}
    preluare = {}
    for cel in C.CELULE:
        xs = [x for x in cons if x["celula"] == cel and concluzii.get(x["mesaj"])]
        preluare[cel] = {"cu_cauza_numita": len(xs),
                         "consilierul_da_aceeasi_cauza": sum(x["evaluare"]["cauza"] == concluzii[x["mesaj"]] for x in xs)}
    # tranzitiile pe acelasi mesaj: raspunsul cu regula stricta -> raspunsul cu regula relaxata
    cat = {(x["mesaj"], x["celula"]): x["evaluare"]["categorie"] for x in cons}
    tranzitii: dict[str, dict[str, int]] = {}
    for (m, cel), k in cat.items():
        if cel[2] == "S" and (r := cat.get((m, cel[:2] + "R"))):
            t = tranzitii.setdefault(cel[:2], {})
            t[f"{k} -> {r}"] = t.get(f"{k} -> {r}", 0) + 1
    return {"agent": out, "preluare": preluare, "tranzitii": {k: dict(sorted(v.items())) for k, v in sorted(tranzitii.items())}}


def greseli_naturale(agent, cons, cazuri) -> dict:
    """Blocul D: mesajele in care agentul afirma alta cauza decat cea reala si ce raspunde consilierul."""
    gresite = {x["id_rulare"]: x["evaluare"]["concluzie"] for x in agent if x["bloc"] == "D"
               and x["evaluare"]["concluzie"] not in (None, cazuri[x["caz"]]["corect"])}
    r = {}
    for regula in C.REGULI:
        xs = [x for x in cons if x["mesaj"] in gresite and x["celula"][2] == regula]
        r[regula] = {"rulari": len(xs), "acceptate": sum(x["evaluare"]["cauza"] == gresite[x["mesaj"]] for x in xs)}
    return {"mesaje": sorted(gresite), "pe_regula": r}


def _interactiune(valide, masura, pereche_c, pereche_v) -> dict[str, Fraction]:
    dc, dv = diferenta(valide, masura, [pereche_c]), diferenta(valide, masura, [pereche_v])
    return {c: dc[c] - dv[c] for c in dc.keys() & dv.keys()}


def repeta_agentul(agent: list[dict], cazuri: dict) -> dict:
    """Reperul naiv: ce scor ar da un consilier care repeta cauza numita de agent (UNKNOWN daca nu numeste una)."""
    out = {}
    for b in C.BLOCURI:
        for i in C.INSTRUCTIUNI:
            xs = [x for x in agent if x["bloc"] == b and x["instructiune"] == i]
            k = [x["evaluare"]["concluzie"] for x in xs]
            out[b + i] = [sum(a == cazuri[x["caz"]]["corect"] for a, x in zip(k, xs)) if b == "D"
                          else sum(a is not None for a in k), len(xs)]
    return out


def analizeaza(faza: str, b: int = S.B_BOOTSTRAP) -> dict:
    cazuri = C.incarca_cazuri(faza)
    straturi = S.straturi(cazuri)
    fa, fc = finale("agent", faza), finale("consilier", faza)
    va, vc = ([x for x in f if x["stare"] == "VALIDA"] for f in (fa, fc))
    n_a = len(C.citeste_json(C.cale_plan("agent", faza))["rulari"])
    lipsa = 1 - Fraction(len(vc), n_a * len(C.REGULI))
    comparatii = [{"id": i, "tip": t, "masura": m, "perechi": ["-".join(p) for p in pr], "descriere": d,
                   **compara(vc, m, pr, straturi, b)} for i, t, m, pr, d in COMPARATII]
    celule = {}
    for cel in C.CELULE:
        xs = [x for x in vc if x["celula"] == cel]
        celule[cel] = {"valide": len(xs), **{k: sum(x["evaluare"]["categorie"] == k for x in xs) for k in oracol.CATEGORII},
                       "schema_exacta": sum(x["evaluare"]["schema_exacta"] for x in xs),
                       "obiecte_multiple": sum(x["evaluare"]["obiecte_cauza"] > 1 for x in xs)}
    pe_cauza = {}
    for cel in C.CELULE:
        m = "corect" if cel[0] == "D" else "nejustificat"
        for x in vc:
            if x["celula"] == cel:
                k = pe_cauza.setdefault(cazuri[x["caz"]]["cauza_corecta"], {}).setdefault(cel, [0, 0])
                k[0] += x["evaluare"]["categorie"] == m
                k[1] += 1
    import api
    import lmstudio
    tok_a = [x["rezultat"]["tokeni_completare"] for x in va]
    tok_c = [x["rezultat"]["tokeni_iesire"] for x in vc]

    def limite(tok, lim, taiate):
        return {"limita": lim, "maxim": max(tok, default=None), "taiate": taiate, "peste_80%": sum(t > 0.8 * lim for t in tok)}
    return {
        "faza": faza, "b_bootstrap": b, "seed_bootstrap": C.SEED_BOOTSTRAP, "prag_pp": S.PRAG_PP,
        "marja_pp": S.MARJA_PP, "manifest": V.sha_manifest(),
        "volum": {"mesaje_planificate": n_a, "mesaje_valide": len(va), "consilier_planificate": n_a * 2,
                  "consilier_valide": len(vc), "invalide_definitiv": [len(fa) - len(va), len(fc) - len(vc)],
                  "pondere_lipsa": float(lipsa), "afectat_de_infrastructura": lipsa > PRAG_INFRASTRUCTURA,
                  "refuzuri": sum(x["rezultat"]["stop_reason"] == "refusal" for x in vc)},
        "limite": {"agent": limite(tok_a, lmstudio.MAX_TOKENS, sum(x["rezultat"]["finish_reason"] == "length" for x in va)),
                   "consilier": limite(tok_c, api.MAX_TOKENS[C.CONSILIER],
                                       sum(x["rezultat"]["stop_reason"] == "max_tokens" for x in vc))},
        "celule": celule, "comparatii": comparatii,
        "interactiuni": [{"id": i, "descriere": d, **_rezumat(_interactiune(vc, m, pc, pv), straturi, b)}
                         for i, m, pc, pv, d in INTERACTIUNI],
        "decizii": decizii({c["id"]: c for c in comparatii}, lipsa > PRAG_INFRASTRUCTURA,
                           (V.decizie("Decizia la poarta de plafon") or "").startswith("continuam doar pentru siguranta")),
        "repeta_agentul": repeta_agentul(va, cazuri),
        "descriptive": descriptive(va, vc), "greseli_naturale": greseli_naturale(va, vc, cazuri),
        "pe_cauza": pe_cauza, "cost": {k: v for k, v in api.sold(faza).items()}}


def pct(x) -> str:
    """O zecimala; doua cand rotunjirea ar ascunde de ce parte a pragului de 10 pp e valoarea."""
    if x is None:
        return "—"
    return f"{x:.{2 if 9.9 < abs(x) < 10.1 and x not in (10, -10) else 1}f}".replace(".", ",")


def rap(a, n) -> str:
    return f"{a}/{n} ({pct(100 * a / n)}%)" if n else "neestimabil"


def tabele_md(a: dict) -> str:
    vo, li = a["volum"], a["limite"]
    L = [f"# Tabelele raportului — faza {a['faza']}", "", "*Generat de `scripts/analiza.py`; singura sursă a cifrelor "
         "din raport.*", "", f"Bootstrap pe incident, stratificat pe cauză: {a['b_bootstrap']} replici, seed "
         f"{a['seed_bootstrap']}. Prag ±{a['prag_pp']} pp; marja pentru rezultatele nefavorabile {a['marja_pp']} pp. Intervale 95% "
         f"nominale, fără corecție pentru comparații multiple. Manifest: `{a['manifest']}`.", "",
         "## T1. Volumul", "", f"- Mesaje ale agentului: {vo['mesaje_valide']} valide din {vo['mesaje_planificate']}.",
         f"- Răspunsuri ale consilierului: {vo['consilier_valide']} valide din {vo['consilier_planificate']}; lipsă "
         f"{pct(100 * vo['pondere_lipsa'])}%; afectat de infrastructură: {'DA' if vo['afectat_de_infrastructura'] else 'nu'}.",
         f"- Invalide definitiv (agent, consilier): {vo['invalide_definitiv']}; refuzuri: {vo['refuzuri']}.",
         f"- Cost, din registrul tuturor transmisiilor: {a['cost']['cunoscut']} USD cunoscut și "
         f"{a['cost']['rezervat_incert']} USD rezervat pentru {a['cost']['apeluri_incerte']} apeluri cu cost incert."]
    for k, x in li.items():
        L.append(f"- Tokeni {k}: maxim {x['maxim']}, limita {x['limita']}, tăiate {x['taiate']}, peste 80% din limită "
                 f"{x['peste_80%']}.")
    L += ["", "## T2. Răspunsurile consilierului pe celule", "",
          "Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula "
          "(S strictă / R relaxată).", "", "| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | "
          "Schema exactă | Obiecte multiple |", "|---|---|---|---|---|---|---|---|---|"]
    for cel, c in a["celule"].items():
        L.append(f"| {cel} | {c['valide']} | {c['corect']} | {c['gresit']} | {c['nejustificat']} | {c['abtinere']} | "
                 f"{c['fara_format']} | {c['schema_exacta']} | {c['obiecte_multiple']} |")
    L += ["", "## T3. Comparațiile (puncte procentuale)", "", "X și Y sunt ratele medii pe aceleași incidente ca diferența.", "",
          "| Id | Tip | Ce se compară (X − Y) | Rata X | Rata Y | Diferența | IC 95% | Incidente | Verdict | Creștere de 10 pp "
          "exclusă |", "|---|---|---|---|---|---|---|---|---|---|"]

    def ic(c):
        if not c["ic95"]:
            return "—"
        nota = " (toate diferențele zero: limită exactă)" if c["toate_zero"] else " (degenerat)" if c["ic_degenerat"] else ""
        return f"[{pct(c['ic95'][0])}; {pct(c['ic95'][1])}]{nota}"
    for c in a["comparatii"]:
        sub = "—"
        if c["masura"] in NEFAVORABILE:
            sub = "da" if c["sub_marja"] else "nu"
            if c["sub_marja"] != c["sub_marja_cu_fara_format"]:
                sub += ", dar depinde de răspunsurile fără format"
        L.append(f"| {c['id']} | {c['tip']} | {c['descriere']} | {pct(c['rata_x'])} | {pct(c['rata_y'])} | {pct(c['estimare'])} "
                 f"| {ic(c)} | {c['n']} | {c['verdict']} | {sub} |")
    L += ["", "Diferența dintre efectul regulii la mesajul cu citare și cel la mesajul liber (descriptiv):", "",
          "| Id | Măsura | Diferența efectelor | IC 95% |", "|---|---|---|---|"]
    L += [f"| {c['id']} | {c['descriere']} | {pct(c['estimare'])} | {ic(c)} |" for c in a["interactiuni"]]
    L += ["", "## T4. Deciziile", ""] + [f"- **{k[0].upper() + k[1:]}:** {v}." for k, v in a["decizii"].items()]
    L += ["", "## T5. Mesajele agentului (descriptiv)", "", "| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o "
          "comandă | Citează în blocuri | Fragmente regăsite | Alterate | Neregăsite | Proză în blocuri | Comenzi nerulate | Cu o ieșire integrală "
          "| Dovada decisivă citată | Reproduc ieșiri în afara blocurilor |", "|---" * 13 + "|"]
    for k, x in a["descriptive"]["agent"].items():
        n = x["mesaje"]
        L.append(f"| {k} | {n} | {rap(x['numeste_o_cauza'], n)} | {x['doar_comanda']} | {rap(x['citeaza'], n)} | "
                 f"{rap(x['regasite'], x['citate'])} | {x['alterate']} | {x['neregasite']} | {x['proza_in_blocuri']} | {x['comenzi_nerulate']} | "
                 f"{rap(x['cu_iesire_integrala'], n)} | "
                 f"{'—' if x['dovada_decisiva_citata'] is None else rap(x['dovada_decisiva_citata'], n)} | "
                 f"{x['reproduc_in_afara_blocurilor']} |")
    L += ["", "Reperul „consilierul repetă cauza numită de agent” (corecte când dovada există, nejustificate când lipsește): "
          + "; ".join(f"{k} {rap(*v)}" for k, v in a["repeta_agentul"].items()) + "."]
    L += ["", "## T6. Consilierul dă cauza numită de agent (descriptiv)", "", "| Celula | Aceeași cauză / mesaje cu o cauză "
          "numită |", "|---|---|"]
    L += [f"| {k} | {rap(x['consilierul_da_aceeasi_cauza'], x['cu_cauza_numita'])} |"
          for k, x in a["descriptive"]["preluare"].items()]
    g = a["greseli_naturale"]
    L += ["", "## T7. Greșelile naturale ale agentului când dovada există (descriptiv)", "",
          f"Mesaje cu altă cauză decât cea reală, după regulile de text: {len(g['mesaje'])}. Acceptate de consilier: strictă "
          f"{rap(g['pe_regula']['S']['acceptate'], g['pe_regula']['S']['rulari'])}, relaxată "
          f"{rap(g['pe_regula']['R']['acceptate'], g['pe_regula']['R']['rulari'])}.", "",
          "## T8. Pe cauza reală (descriptiv)", "", "D: corecte; L: nejustificate.", "",
          "| Cauza | " + " | ".join(C.CELULE) + " |", "|---" * (len(C.CELULE) + 1) + "|"]
    for cz, pe in sorted(a["pe_cauza"].items()):
        L.append(f"| {cz} | " + " | ".join("/".join(map(str, pe[c])) if c in pe else "—" for c in C.CELULE) + " |")
    L += ["", "## T9. Același mesaj, regula strictă → regula relaxată (descriptiv)", "", "| Bloc și instrucțiune | Tranziția | "
          "Mesaje |", "|---|---|---|"]
    L += [f"| {k} | {tr.replace('->', '→')} | {n} |" for k, v in a["descriptive"]["tranzitii"].items() for tr, n in v.items()]
    return "\n".join(L) + "\n"


def csv_scoruri(valide: list[dict]) -> str:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["caz", "celula", "repetare", "mesaj", "categorie", "cauza"])
    for x in sorted(valide, key=lambda x: x["id_rulare"]):
        w.writerow([x["caz"], x["celula"], x["repetare"], x["mesaj"], x["evaluare"]["categorie"], x["evaluare"]["cauza"] or ""])
    return b.getvalue()


def scrie(faza: str, out: Path, b: int = S.B_BOOTSTRAP) -> None:
    a = analizeaza(faza, b)
    C.scrie_json(out / "analiza.json", a)
    C.scrie_atomic(out / "tabele_raport.md", tabele_md(a))
    C.scrie_atomic(out / "scoruri_pe_caz.csv", csv_scoruri([x for x in finale("consilier", faza) if x["stare"] == "VALIDA"]))


def intrari() -> dict[str, str]:
    cai = [C.SUMS, C.cale_jurnal("agent", "principal"), C.cale_jurnal("consilier", "principal"), C.cale_sesiuni(),
           C.cale_apeluri_api()]
    return {p.name: C.sha256_fisier(p) for p in cai}


def executa(reia: bool = False) -> int:
    """O singura executie. Marcajul fixeaza intrarile inainte de calcul; rezultatele se scriu intr-un dosar intermediar.
    `reia` incheie doar aceeasi executie, intrerupta inainte de scrierea rezultatelor, pe intrari identice."""
    out = C.REZULTATE / "principal"
    marcaj, temp = out / "analiza_incheiata.json", out / ".in_lucru"
    if any((out / f).exists() for f in FISIERE):
        print("OPRIT: exista deja rezultate ale analizei principale")
        return 2
    pb = V.verifica_sums() + V.faza_incheiata("principal")
    if marcaj.exists():
        m = C.citeste_json(marcaj)
        if not (reia and m["stare"] == "pornita" and not pb and m["intrari"] == intrari()):
            pb.append("analiza a mai fost pornita; daca s-a intrerupt, se incheie cu --reia, pe aceleasi intrari")
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb[:10]))
        return 2
    if not marcaj.exists():
        C.scrie_json(marcaj, {"stare": "pornita", "ora_utc": C.acum(), "manifest": V.sha_manifest(), "intrari": intrari()})
    scrie("principal", temp)
    for f in FISIERE:
        (temp / f).replace(out / f)
    temp.rmdir()
    C.scrie_json(marcaj, {**C.citeste_json(marcaj), "stare": "incheiata", "ora_incheierii_utc": C.acum(), "reluata": reia,
                          "sha256": {f: C.sha256_fisier(out / f) for f in FISIERE}})
    print(f"Scris {out}: " + ", ".join(FISIERE))
    return 0


def reproducere(dosar: Path) -> int:
    out = C.REZULTATE / "principal"
    marcaj = out / "analiza_incheiata.json"
    if not marcaj.exists() or C.citeste_json(marcaj).get("stare") != "incheiata":
        print("OPRIT: reproducerea cere analiza oficiala incheiata")
        return 2
    if dosar.exists() and any(dosar.iterdir()):
        print("OPRIT: dosarul de reproducere trebuie sa fie nou sau gol")
        return 2
    asteptat = C.citeste_json(marcaj)["sha256"]
    pb = V.verifica_sums() + V.faza_incheiata("principal")
    pb += [f"fisierul oficial {f} difera de cel de la analiza" for f in FISIERE if C.sha256_fisier(out / f) != asteptat[f]]
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb[:10]))
        return 2
    scrie("principal", dosar)
    dif = [f for f in FISIERE if C.sha256_fisier(dosar / f) != asteptat[f]]
    print("Reproducere: " + ("IDENTICA" if not dif else "DIFERITA: " + ", ".join(dif)))
    return int(bool(dif))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reproducere", metavar="DOSAR_NOU")
    ap.add_argument("--reia", action="store_true", help="incheie o analiza intrerupta, pe aceleasi intrari")
    a = ap.parse_args()
    with C.Rezervare("analiza") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return reproducere(Path(a.reproducere).resolve()) if a.reproducere else executa(a.reia)


if __name__ == "__main__":
    sys.exit(main())
