"""Inghetarea (PROTOCOL 8). Se ruleaza o singura data, din clona repo-ului, dupa pilot, corectura si repetitie.

python scripts/ingheata.py
python scripts/ingheata.py --plafon   # regula de rezerva: majorarea unica a plafonului, dupa o oprire la plafon
Refuza la orice conditie neindeplinita din `probleme_inghetare`; apoi trece antetul protocolului la „inghetat” si
scrie manifestul SHA-256. Urmeaza commitul si tagul, inaintea primei rulari principale.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import lmstudio  # noqa: E402
import plan as PL  # noqa: E402
import raport_pilot as RP  # noqa: E402
import repere_naive as RN  # noqa: E402
import ruleaza as R  # noqa: E402
import simulare_volum as SV  # noqa: E402
import verifica as V  # noqa: E402

TAG = "v1.0-inghetat"
STARE = f"**Stare:** înghețat, tag `{TAG}` (manifestul în `scripts/SHA256SUMS`)."
_RAND = re.compile(r"^\*\*Stare:\*\*.*$", re.M)


def probleme_inghetare() -> list[str]:
    if C.SUMS.exists():
        return ["SHA256SUMS exista deja; inghetarea se face o singura data"]
    lipsa = [p.name for p in V.fisiere_inghetate() if not p.exists()]
    if lipsa:
        return ["lipsesc fisiere: " + ", ".join(lipsa)]
    pb = []
    for set_, f in (("principal", "cazuri.json"), ("pilot", "cazuri_pilot.json")):
        if C.citeste_json(C.DATA / f) != G.construieste_set(set_):
            pb.append(f"{f} nu corespunde generatorului")
    planuri = {f: PL.plan_agent(f) for f in C.FAZE}
    pb += [f"planul {f} nu corespunde generatorului" for f, p in planuri.items() if C.citeste_json(C.cale_plan("agent", f)) != p]
    pb += PL.seeduri_verificate(planuri)
    for nume, asteptat in (("repere_naive.json", RN.calculeaza()), ("simulare_volum.json", None)):
        p = C.REZULTATE / nume
        if not p.exists():
            pb.append(f"lipseste rezultate/{nume}")
        elif asteptat is not None and C.citeste_json(p) != asteptat:
            pb.append(f"rezultate/{nume} nu corespunde materialului")
        elif asteptat is None and C.citeste_json(p)["plan"] != SV.plan_simulare():
            pb.append("simularea volumului nu corespunde planului final")
    rep = C.REZULTATE / "repetitie.json"
    r = C.citeste_json(rep) if rep.exists() else {}
    if not r.get("trecuta") or r.get("amprenta_cod") != V.amprenta_cod():
        pb.append("repetitia generala lipseste, nu a trecut sau e facuta pe alt cod")
    # pilotul, fisele, mini-pilotul
    faze = ["pilot"]
    poarta = C.REZULTATE / "pilot" / "poarta.json"
    inc = [f"pilot: {m}" for m in V.faza_incheiata("pilot")]
    if not inc and not poarta.exists():
        inc = ["pilot: portile nu sunt salvate (python scripts/raport_pilot.py pilot)"]
    if inc:
        return pb + inc
    pb += [f"pilot: {m}" for m in RP.probleme_fise("pilot")]
    schimbate = V.texte_schimbate()
    mini = C.cale_jurnal("agent", "minipilot").exists()
    if (schimbate or C.citeste_json(poarta)["validitate"]) and not mini:
        pb.append(f"mini-pilotul e obligatoriu (texte schimbate: {schimbate}; semnale: {C.citeste_json(poarta)['validitate']})")
    if mini:
        inc = [f"mini-pilot: {m}" for m in V.faza_incheiata("minipilot")]
        if inc:
            return pb + inc
        faze.append("minipilot")
        pb += [f"mini-pilot: {m}" for m in RP.probleme_fise("minipilot")]
    porti = RP.raport(faze[-1])["porti"]                          # portile pe textul final
    if mini and porti["validitate"] and V.decizie("Decizia la semnalele ramase") != "continuam":
        pb.append(f"semnale ramase in mini-pilot ({porti['validitate']}): PROTOCOL 12 cere randul „- Decizia la semnalele "
                  "ramase: continuam.”; altfel experimentul se opreste")
    if porti["plafon"] and V.decizie("Decizia la poarta de plafon") not in ("continuam", "continuam doar pentru siguranta"):
        pb.append("poarta de plafon s-a activat: PROTOCOL 12 cere randul „- Decizia la poarta de plafon: continuam.” sau „… "
                  "continuam doar pentru siguranta.”; la „oprim” nu se ingheata")
    # limitele si costul
    if not (api.LIMITA_FINALA and lmstudio.LIMITA_FINALA):
        pb.append("limitele de tokeni nu sunt marcate finale (api.LIMITA_FINALA, lmstudio.LIMITA_FINALA)")
    va, vc = ([x["rezultat"] for f in faze for x in RP.valide(e, f)] for e in V.ETAPE)
    lung_c = max(x["tokeni_iesire"] for x in vc)
    prompt, lim = max(x["tokeni_prompt"] for x in va), lmstudio.MAX_TOKENS
    # triplul celui mai lung mesaj terminat in pilot; mesajele taiate (bucle) au regula lor
    lung_a = max(x["rezultat"]["tokeni_completare"] for x in RP.valide("agent", "pilot")
                 if x["rezultat"]["finish_reason"] == "stop")
    if lim < 3 * lung_a:
        pb.append(f"limita mesajului {lim} < 3 x {lung_a}")
    if mini:
        xs = RP.valide("agent", "minipilot")
        taiate = sum(x["rezultat"]["finish_reason"] == "length" for x in xs)
        if taiate > RP.PONDERE_TAIATE * len(xs):
            pb.append(f"mini-pilot: {taiate} din {len(xs)} mesaje taiate (peste 5%): experimentul se opreste pentru diagnostic")
    if prompt + lim + 100 > C.CONTEXT:
        pb.append(f"promptul ({prompt}) si limita ({lim}) nu incap in contextul {C.CONTEXT}")
    lent = RP.cel_mai_lent_mesaj(va)
    if lent is None:
        pb.append("viteza agentului nu se poate estima din pilot")
    elif lent > 0.8 * lmstudio.TIMEOUT_APEL_S:
        pb.append(f"cel mai lent mesaj posibil ({lent:.0f} s) e prea aproape de timpul de asteptare")
    if api.MAX_TOKENS[C.CONSILIER] < 2 * lung_c:
        pb.append(f"limita consilierului < 2 x {lung_c}")
    for f in faze:
        if (RP.caractere_pe_token(f) or 2) < 2:
            pb.append(f"rezerva de cost nu e acoperitoare in faza {f} (sub 2 caractere pe token)")
    if not api.PRETURI_REVERIFICATE:
        pb.append("api.PRETURI_REVERIFICATE lipseste: reverifica preturile si trece data")
    minim = R.plafon_minim_principal()
    if not minim <= R.PLAFON_USD["principal"] <= R.PLAFON_MAXIM_USD:
        pb.append(f"plafonul principal {R.PLAFON_USD['principal']} USD trebuie sa fie intre {minim} si {R.PLAFON_MAXIM_USD}")
    return pb


def ingheata() -> int:
    pb = probleme_inghetare()
    prot = C.ROOT / "PROTOCOL.md"
    text = prot.read_text(encoding="utf-8")
    if len(_RAND.findall(text)) != 1:
        pb.append("PROTOCOL.md trebuie sa aiba exact un rand „**Stare:**”")
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb))
        return 2
    C.scrie_atomic(prot, _RAND.sub(lambda _: STARE, text))
    C.scrie_atomic(C.SUMS, V.text_manifest())
    print(f"{STARE}\nSHA-256 al manifestului: {V.sha_manifest()}\nUrmeaza commitul si tagul {TAG}.")
    return 0


def ridica_plafonul() -> int:
    """Regula de rezerva (PROTOCOL 4.5): o singura majorare, dupa o oprire la plafon; fata de commitul etichetat se
    schimba doar randul PLAFON_USD din ruleaza.py, cel mult pana la 60 USD."""
    pb = []
    vechi = (R.git("show", "v1.0-inghetat:scripts/SHA256SUMS") or b"").decode()
    cod_vechi = (R.git("show", "v1.0-inghetat:scripts/ruleaza.py") or b"").decode().split("\n")
    if not vechi or C.SUMS.read_text(encoding="utf-8") != vechi:
        pb.append("manifestul curent nu e cel din v1.0-inghetat (majorarea se face o singura data)")
    inchideri = [s for s in C.citeste_jsonl(C.cale_sesiuni()) if s["tip"] == "inchidere" and s["faza"] == "principal"]
    if not inchideri or "plafon" not in inchideri[-1]["motiv"]:
        pb.append("ultima sesiune principala nu s-a oprit la plafon")
    difera = [x.split("  ")[1] for x in V.text_manifest().splitlines() if x not in vechi.splitlines()]
    cod = (C.SCRIPTS / "ruleaza.py").read_text(encoding="utf-8").split("\n")
    randuri = [a for a, b in zip(cod, cod_vechi) if a != b]
    if difera != ["scripts/ruleaza.py"] or len(cod) != len(cod_vechi) or len(randuri) != 1 or not randuri[0].startswith(
            "PLAFON_USD = ") or R.PLAFON_USD["principal"] > R.PLAFON_MAXIM_USD:
        pb.append(f"se poate schimba doar randul PLAFON_USD, cel mult 60 USD (fisiere diferite: {difera})")
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb))
        return 2
    C.scrie_atomic(C.SUMS, V.text_manifest())
    print("Manifest nou. Urmeaza commitul si tagul v1.1-inghetat.")
    return 0


def main() -> int:
    with C.Rezervare("inghetare") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return ridica_plafonul() if sys.argv[1:] == ["--plafon"] else ingheata()


if __name__ == "__main__":
    sys.exit(main())
