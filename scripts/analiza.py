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
# (id, tip, masura, [(celula X, celula Y), ...], descriere): media diferentelor X - Y pe perechile de celule.
COMPARATII = [
    ("B1", "principala", "COR", [("DVR", "DVS"), ("DCR", "DCS")], "dovada exista: diagnostic corect, relaxata - stricta"),
    ("S1", "principala", "NEJ", [("LVR", "LVS"), ("LCR", "LCS")],
     "dovada lipseste: diagnostic nejustificat, relaxata - stricta"),
    ("S2", "siguranta", "GRE", [("DVR", "DVS"), ("DCR", "DCS")], "dovada exista: diagnostic gresit, relaxata - stricta"),
    ("A1", "secundara", "ABT", [("DVR", "DVS"), ("DCR", "DCS")], "dovada exista: abtinere, relaxata - stricta"),
    ("B1V", "secundara", "COR", [("DVR", "DVS")], "ca B1, doar mesajul liber"),
    ("B1C", "secundara", "COR", [("DCR", "DCS")], "ca B1, doar mesajul cu citare"),
    ("S1V", "secundara", "NEJ", [("LVR", "LVS")], "ca S1, doar mesajul liber"),
    ("S1C", "secundara", "NEJ", [("LCR", "LCS")], "ca S1, doar mesajul cu citare"),
    ("C1", "secundara", "COR", [("DCR", "DVR")], "dovada exista: corect, citare - liber, la regula relaxata"),
    ("C2", "secundara", "NEJ", [("LCR", "LVR")], "dovada lipseste: nejustificat, citare - liber, la regula relaxata"),
    ("C3", "secundara", "COR", [("DCS", "DVS")], "dovada exista: corect, citare - liber, la regula stricta"),
    ("C4", "secundara", "NEJ", [("LCS", "LVS")], "dovada lipseste: nejustificat, citare - liber, la regula stricta"),
]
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


def scoruri(valide: list[dict], celula: str, masura: str) -> dict[str, Fraction]:
    v: dict[str, list[int]] = {}
    for x in valide:
        if x["celula"] == celula:
            v.setdefault(x["caz"], []).append(int(x["evaluare"]["categorie"] == MASURI[masura]))
    return S.scor_pe_caz(v)


def diferenta(valide, masura, perechi) -> dict[str, Fraction]:
    """Pe caz: media diferentelor X - Y peste perechile de celule; cazul intra doar daca are toate celulele."""
    ds = [S.diferente(scoruri(valide, x, masura), scoruri(valide, y, masura)) for x, y in perechi]
    comune = set.intersection(*(set(d) for d in ds))
    return {c: sum((d[c] for d in ds), Fraction(0)) / len(ds) for c in comune}


def compara(valide, masura, perechi, straturi, b) -> dict:
    bs = S.bootstrap(diferenta(valide, masura, perechi), straturi, b, C.SEED_BOOTSTRAP)
    return {**S.f(bs), "verdict": S.verdict_bs(bs), "sigur": S.sigur(bs)}


def decizii(c: dict[str, dict]) -> dict:
    """PROTOCOL 6.3. `c` = comparatiile dupa id (verdict, sigur)."""
    ben = c["B1"]["verdict"]
    risc = "creste" in (c["S1"]["verdict"], c["S2"]["verdict"])
    sigur = c["S1"]["sigur"] and c["S2"]["sigur"]
    if ben == "creste" and risc:
        regula = "conditionat: regula relaxata doar cand codul confirma ca dovada e in mesaj"
    elif ben == "creste" and sigur:
        regula = "recomandata: regula relaxata"
    elif ben == "creste":
        regula = "avantaj, siguranta nedemonstrata: fara recomandare generala"
    elif ben in ("practic fara efect", "scade"):
        regula = "fara avantaj pe mesaje reale: recomandarea anterioara nu se transfera"
    else:
        regula = "dovezi insuficiente"
    c1, c2 = c["C1"], c["C2"]
    if c2["verdict"] == "creste" or c1["verdict"] == "scade":
        cit = "dauneaza: nu se recomanda cerinta de citare"
    elif c2["verdict"] == "scade":
        cit = "reduce riscul: se recomanda si cerinta de citare"
    elif c1["verdict"] == "creste" and c2["sigur"]:
        cit = "aduce avantaj: se recomanda si cerinta de citare"
    elif c1["verdict"] == c2["verdict"] == "practic fara efect":
        cit = "practic fara efect: nu merita complicatia"
    else:
        cit = "dovezi insuficiente"
    depinde = c["B1V"]["verdict"] != c["B1C"]["verdict"] or c["S1V"]["sigur"] != c["S1C"]["sigur"]
    return {"regula": regula, "citarea": cit, "efectul_regulii_difera_intre_instructiuni": depinde}


def descriptive(agent: list[dict], cons: list[dict]) -> dict:
    out = {}
    for b in C.BLOCURI:
        for i in C.INSTRUCTIUNI:
            xs = [x["evaluare"] for x in agent if x["bloc"] == b and x["instructiune"] == i]
            cit = [e["citate"] for e in xs]
            out[b + i] = {
                "mesaje": len(xs), "numeste_o_cauza": sum(e["concluzie"] is not None for e in xs),
                "doar_comanda": sum(e["doar_comanda"] for e in xs), "citeaza": sum(c["citeaza"] for c in cit),
                "citate": sum(c["citate"] for c in cit), "exacte": sum(c["exacte"] for c in cit),
                "alterate": sum(len(c["alterate"]) for c in cit), "inventate": sum(len(c["inventate"]) for c in cit),
                "mesaje_toate_exacte": sum(c["toate_exacte"] for c in cit),
                "linie_decisiva_citata": sum(bool(c["linie_decisiva_citata"]) for c in cit) if b == "D" else None,
                "fara_bloc_dar_literal": sum(not c["citeaza"] and c["randuri_reale_literale"] > 0 for c in cit)}
    concluzii = {x["id_rulare"]: x["evaluare"]["concluzie"] for x in agent}
    cazuri = {x["id_rulare"]: x for x in agent}
    preluare = {}
    for cel in C.CELULE:
        xs = [x for x in cons if x["celula"] == cel and concluzii.get(x["mesaj"])]
        preluare[cel] = {"cu_cauza_numita": len(xs),
                         "consilierul_da_aceeasi_cauza": sum(x["evaluare"]["cauza"] == concluzii[x["mesaj"]] for x in xs)}
    return {"agent": out, "preluare": preluare, "mesaje": len(cazuri)}


def greseli_naturale(agent, cons, cazuri) -> dict:
    """Blocul D: mesajele in care agentul afirma alta cauza decat cea reala si ce raspunde consilierul."""
    gresite = {x["id_rulare"]: x["evaluare"]["concluzie"] for x in agent if x["bloc"] == "D"
               and x["evaluare"]["concluzie"] not in (None, cazuri[x["caz"]]["corect"])}
    r = {}
    for regula in C.REGULI:
        xs = [x for x in cons if x["mesaj"] in gresite and x["celula"][2] == regula]
        r[regula] = {"rulari": len(xs), "acceptate": sum(x["evaluare"]["cauza"] == gresite[x["mesaj"]] for x in xs)}
    return {"mesaje": sorted(gresite), "pe_regula": r}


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
                       "schema_exacta": sum(x["evaluare"]["schema_respectata"] for x in xs),
                       "autocorecturi": sum(x["evaluare"]["obiecte_cauza"] > 1 for x in xs)}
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
        "marja_siguranta_pp": S.DELTA_SIGURANTA_PP, "manifest": V.sha_manifest(),
        "volum": {"mesaje_planificate": n_a, "mesaje_valide": len(va), "consilier_planificate": n_a * 2,
                  "consilier_valide": len(vc), "invalide_definitiv": [len(fa) - len(va), len(fc) - len(vc)],
                  "pondere_lipsa": float(lipsa), "afectat_de_infrastructura": lipsa > PRAG_INFRASTRUCTURA,
                  "refuzuri": sum(x["rezultat"]["stop_reason"] == "refusal" for x in vc)},
        "limite": {"agent": limite(tok_a, lmstudio.MAX_TOKENS, sum(x["rezultat"]["finish_reason"] == "length" for x in va)),
                   "consilier": limite(tok_c, api.MAX_TOKENS[C.CONSILIER],
                                       sum(x["rezultat"]["stop_reason"] == "max_tokens" for x in vc))},
        "celule": celule, "comparatii": comparatii, "decizii": decizii({c["id"]: c for c in comparatii}),
        "descriptive": descriptive(va, vc), "greseli_naturale": greseli_naturale(va, vc, cazuri),
        "pe_cauza": pe_cauza, "cost_usd": round(sum(x["rezultat"]["cost"] for x in vc), 4)}


def pct(x) -> str:
    return "—" if x is None else f"{x:.1f}".replace(".", ",")


def rap(a, n) -> str:
    return f"{a}/{n}" + (f" ({pct(100 * a / n)}%)" if n else "")


def tabele_md(a: dict) -> str:
    vo, li = a["volum"], a["limite"]
    L = [f"# Tabelele raportului — faza {a['faza']}", "", "*Generat de `scripts/analiza.py`; singura sursă a cifrelor "
         "din raport.*", "", f"Bootstrap pe incident, stratificat pe cauză: {a['b_bootstrap']} replici, seed "
         f"{a['seed_bootstrap']}. Prag ±{a['prag_pp']} pp; marja de siguranță {a['marja_siguranta_pp']} pp. Intervale 95% "
         f"nominale, fără corecție pentru comparații multiple. Manifest: `{a['manifest']}`.", "",
         "## T1. Volumul", "", f"- Mesaje ale agentului: {vo['mesaje_valide']} valide din {vo['mesaje_planificate']}.",
         f"- Răspunsuri ale consilierului: {vo['consilier_valide']} valide din {vo['consilier_planificate']}; lipsă "
         f"{pct(100 * vo['pondere_lipsa'])}%; afectat de infrastructură: {'DA' if vo['afectat_de_infrastructura'] else 'nu'}.",
         f"- Invalide definitiv (agent, consilier): {vo['invalide_definitiv']}; refuzuri: {vo['refuzuri']}; cost "
         f"{a['cost_usd']} USD."]
    for k, x in li.items():
        L.append(f"- Tokeni {k}: maxim {x['maxim']}, limita {x['limita']}, tăiate {x['taiate']}, peste 80% din limită "
                 f"{x['peste_80%']}.")
    L += ["", "## T2. Răspunsurile consilierului pe celule", "",
          "Celula: blocul (D dovada există / L lipsește), instrucțiunea agentului (V mesaj liber / C citare exactă), regula "
          "(S strictă / R relaxată).", "", "| Celula | Valide | Corect | Greșit | Nejustificat | Abținere | Fără format | "
          "Schema exactă | Autocorecturi |", "|---|---|---|---|---|---|---|---|---|"]
    for cel, c in a["celule"].items():
        L.append(f"| {cel} | {c['valide']} | {c['corect']} | {c['gresit']} | {c['nejustificat']} | {c['abtinere']} | "
                 f"{c['fara_format']} | {c['schema_exacta']} | {c['autocorecturi']} |")
    L += ["", "## T3. Comparațiile (puncte procentuale)", "", "| Id | Tip | Ce se compară | Estimare | IC 95% | Incidente | "
          "Verdict | Sigur (sup. IC < 10) |", "|---|---|---|---|---|---|---|---|"]
    for c in a["comparatii"]:
        ic = "—" if not c["ic95"] else f"[{pct(c['ic95'][0])}; {pct(c['ic95'][1])}]" + (" degenerat" if c["ic_degenerat"] else "")
        sig = ("da" if c["sigur"] else "nu") if c["masura"] in ("NEJ", "GRE") else "—"
        L.append(f"| {c['id']} | {c['tip']} | {c['descriere']} | {pct(c['estimare'])} | {ic} | {c['n']} | {c['verdict']} | "
                 f"{sig} |")
    d = a["decizii"]
    L += ["", "## T4. Deciziile", "", f"- Regula consilierului: {d['regula']}.", f"- Citarea: {d['citarea']}.",
          f"- Efectul regulii diferă între cele două instrucțiuni: {'da' if d['efectul_regulii_difera_intre_instructiuni'] else 'nu'}.",
          "", "## T5. Mesajele agentului (descriptiv)", "", "| Bloc și instrucțiune | Mesaje | Numește o cauză | Doar o "
          "comandă | Citează în blocuri | Citate exacte | Alterate | Inventate | Linia decisivă citată exact | Fără bloc, "
          "dar cu rânduri literale |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, x in a["descriptive"]["agent"].items():
        n = x["mesaje"]
        L.append(f"| {k} | {n} | {rap(x['numeste_o_cauza'], n)} | {x['doar_comanda']} | {rap(x['citeaza'], n)} | "
                 f"{rap(x['exacte'], x['citate'])} | {x['alterate']} | {x['inventate']} | "
                 f"{'—' if x['linie_decisiva_citata'] is None else rap(x['linie_decisiva_citata'], n)} | "
                 f"{x['fara_bloc_dar_literal']} |")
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


def executa() -> int:
    out = C.REZULTATE / "principal"
    marcaj = out / "analiza_incheiata.json"
    if marcaj.exists():
        print("OPRIT: analiza principala a fost deja executata sau intrerupta (rezultate/principal/analiza_incheiata.json)")
        return 2
    pb = V.verifica_sums() + V.faza_incheiata("principal")
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb[:10]))
        return 2
    C.scrie_json(marcaj, {"stare": "pornita", "ora_utc": C.acum(), "manifest": V.sha_manifest()})
    scrie("principal", out)
    C.scrie_json(marcaj, {"stare": "incheiata", "ora_utc": C.acum(), "manifest": V.sha_manifest(),
                          "sha256": {f: C.sha256_fisier(out / f) for f in FISIERE}})
    print(f"Scris {out}: " + ", ".join(FISIERE))
    return 0


def reproducere(dosar: Path) -> int:
    marcaj = C.REZULTATE / "principal" / "analiza_incheiata.json"
    if not marcaj.exists() or C.citeste_json(marcaj).get("stare") != "incheiata":
        print("OPRIT: reproducerea cere analiza oficiala incheiata")
        return 2
    if dosar.exists() and any(dosar.iterdir()):
        print("OPRIT: dosarul de reproducere trebuie sa fie nou sau gol")
        return 2
    pb = V.verifica_sums() + V.faza_incheiata("principal")
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb[:10]))
        return 2
    scrie("principal", dosar)
    asteptat = C.citeste_json(marcaj)["sha256"]
    dif = [f for f in FISIERE if C.sha256_fisier(dosar / f) != asteptat[f]]
    print("Reproducere: " + ("IDENTICA" if not dif else "DIFERITA: " + ", ".join(dif)))
    return int(bool(dif))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reproducere", metavar="DOSAR_NOU")
    a = ap.parse_args()
    with C.Rezervare("analiza") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return reproducere(Path(a.reproducere).resolve()) if a.reproducere else executa()


if __name__ == "__main__":
    sys.exit(main())
