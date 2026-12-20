"""Cifrele raportului care nu sunt in tabelele analizei oficiale, calculate din jurnalele finale. Totul aici e descriptiv
sau exploratoriu (decis dupa vederea datelor); analiza oficiala nu se modifica si nu se reia.
Rulare: python raport/calcule_raport.py  ->  raport/calcule_raport.json"""
import json
import sys
from collections import Counter
from pathlib import Path

RAD = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(RAD / "scripts"))
import analiza as A  # noqa: E402
import comun as C  # noqa: E402
import raport_pilot as P  # noqa: E402
import statistica as S  # noqa: E402

PERECHI = {"B1V": ("DVR", "DVS", "corect"), "B1C": ("DCR", "DCS", "corect"),
           "S1V": ("LVR", "LVS", "nejustificat"), "S1C": ("LCR", "LCS", "nejustificat")}


def main():
    cazuri = C.incarca_cazuri("principal")
    ag = {x["id_rulare"]: x for x in A.finale("agent", "principal")}
    co = A.finale("consilier", "principal")
    cat = {(x["mesaj"], x["celula"]): x["evaluare"]["categorie"] for x in co}
    out = {}

    comanda = {}
    for cel in C.CELULE:
        for d, nume in ((True, "doar_comanda"), (False, "restul")):
            xs = [x for x in co if x["celula"] == cel and bool(ag[x["mesaj"]]["evaluare"]["doar_comanda"]) == d]
            comanda[f"{cel} {nume}"] = {"raspunsuri": len(xs), **Counter(x["evaluare"]["categorie"] for x in xs)}
    out["mesaje_doar_comanda"] = comanda

    # B1 fara mesajele care contin doar o comanda: aceeasi functie de bootstrap, exploratoriu
    fara = [x for x in co if not ag[x["mesaj"]]["evaluare"]["doar_comanda"]]
    st = S.straturi(cazuri)
    out["fara_mesajele_doar_comanda"] = {
        i: {k: r[k] for k in ("n", "rata_x", "rata_y", "estimare", "ic95", "verdict")}
        for i, t, m, pr, _ in A.COMPARATII if i in ("B1", "C1", "C3", "S1", "C2")
        for r in [A.compara(fara, m, pr, st, S.B_BOOTSTRAP)]}

    out["perechi_pe_mesaj"] = {}
    for k, (x, y, c) in PERECHI.items():
        n = Counter()
        for m in ag:
            if (m, x) in cat:
                a, b = cat[(m, x)] == c, cat[(m, y)] == c
                n["doar_relaxata" if a and not b else "doar_stricta" if b and not a else "egal"] += 1
        out["perechi_pe_mesaj"][k] = dict(n)

    castig = Counter()
    for (m, cel), c in cat.items():
        if cel[0] == "D":
            castig[cazuri[ag[m]["caz"]]["cauza_corecta"]] += (c == "corect") * (1 if cel[2] == "R" else -1)
    out["castig_net_pe_cauza"] = dict(castig.most_common())
    out["incidente_cu_castig"] = sum(v > 0 for v in A.diferenta(co, "COR", [A.RV, A.RC]).values())
    out["incidente_cu_pierdere"] = sum(v < 0 for v in A.diferenta(co, "COR", [A.RV, A.RC]).values())

    vechi = [x for x in co if int(x["caz"][1:]) <= 36]      # incidentele primului experiment: W01-W36, J01-J36
    out["incidentele_primului_experiment"] = {cel: [sum(x["evaluare"]["categorie"] == "corect" for x in vechi if x["celula"] == cel),
                                                    sum(x["celula"] == cel for x in vechi)] for cel in ("DVS", "DVR")}

    nej = [x for x in co if x["evaluare"]["categorie"] == "nejustificat"]
    out["nejustificate"] = {
        "raspunsuri": len(nej), "mesaje": len({x["mesaj"] for x in nej}), "incidente": len({x["caz"] for x in nej}),
        "nimeresc_cauza_reala": sum(x["evaluare"]["cauza"] == cazuri[x["caz"]]["corect"] for x in nej)}

    taiate = [x for x in ag.values() if x["rezultat"]["finish_reason"] != "stop"]
    out["mesaje_taiate"] = {"total": len(taiate), **Counter(x["bloc"] + x["instructiune"] for x in taiate)}
    out["raspunsuri_la_mesaje_taiate"] = {
        cel: dict(Counter(cat[(x["id_rulare"], cel)] for x in taiate if (x["id_rulare"], cel) in cat)) for cel in C.CELULE}

    d = [x["rezultat"]["durata_s"] for x in ag.values()]
    out["agent"] = {"ore_generare": round(sum(d) / 3600, 2), "durata_medie_s": round(sum(d) / len(d), 1),
                    "tokeni_mediana": sorted(x["rezultat"]["tokeni_completare"] for x in ag.values())[len(ag) // 2],
                    "tokeni_iesire": sum(x["rezultat"]["tokeni_completare"] for x in ag.values()),
                    "tok_s_mediu": round(sum(x["rezultat"]["stats"]["tokens_per_second"] for x in ag.values()) / len(ag), 2)}
    e = [x["rezultat"]["durata_s"] for x in co]
    out["consilier"] = {"durata_medie_s": round(sum(e) / len(e), 2), "durata_max_s": round(max(e), 1),
                        "tokeni_intrare": sum(x["rezultat"]["tokeni_intrare"] for x in co),
                        "tokeni_iesire": sum(x["rezultat"]["tokeni_iesire"] for x in co)}

    fise = {n: P._citeste_csv((C.REZULTATE / "principal" / n).read_text(encoding="utf-8"))
            for n in ("fisa_agent.csv", "fisa_consilier.csv")}
    out["citire"] = {"mesaje_citite": len(fise["fisa_agent.csv"]), "raspunsuri_citite": len(fise["fisa_consilier.csv"]),
                     "raspunsuri_notate_gresit": sum(r["verificat"] != "ok" for r in fise["fisa_consilier.csv"]),
                     "cauza_agentului_extrasa_gresit": sum(r["verificat"] != "ok" for r in fise["fisa_agent.csv"])}
    (RAD / "raport" / "calcule_raport.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
