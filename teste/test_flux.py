"""Fluxul, cu modele simulate, intr-un folder gol: intreruperi, reluari, erori, lansare dubla, plafon, inghetare."""
import json
import os
import shutil
import signal
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import analiza as A  # noqa: E402
import comun as C  # noqa: E402
import credite  # noqa: E402
import ingheata as I  # noqa: E402
import prompturi as P  # noqa: E402
import repetitie as RG  # noqa: E402
import ruleaza as R  # noqa: E402
import simulare as SIM  # noqa: E402
import raport_pilot as RP  # noqa: E402
import verifica as V  # noqa: E402


class TestFlux(unittest.TestCase):
    def setUp(self):
        os.environ.pop("CREDITE_API", None)
        self.t = tempfile.TemporaryDirectory()
        RG.copie(Path(self.t.name))
        C.seteaza_radacina(Path(self.t.name))
        self.out, sys.stdout = sys.stdout, open(os.devnull, "w", encoding="utf-8")

    def tearDown(self):
        sys.stdout.close()
        sys.stdout = self.out
        C.seteaza_radacina(RG.SRC)
        self.t.cleanup()

    def stare(self, e, faza="pilot"):
        return V.integritate(faza)[2][e]

    def test_intrerupere_si_reluare(self):
        self.assertEqual(RG.agent("pilot", SIM.Agent(intrerupe_la=30)), 0)
        self.assertEqual(self.stare("agent")["valide"], 28)
        with C.cale_jurnal("agent", "pilot").open("ab") as f:
            f.write(b'{"id_rulare": "rupt')
        self.assertEqual(RG.consilier("pilot", SIM.Transport()), 2)            # etapa agent neincheiata
        self.assertEqual(RG.agent("pilot"), 0)
        self.assertEqual(self.stare("agent"), {"planificate": 96, "valide": 96, "invalide_definitiv": 0, "in_asteptare": 0})
        ids = [x["id_rulare"] for x in C.citeste_jsonl(C.cale_jurnal("agent", "pilot"))]
        self.assertEqual(len(ids), len(set(ids)))

    def test_invalide_reluate_o_data(self):
        self.assertEqual(RG.agent("pilot", SIM.Agent(erori_la=[5, 20, 98])), 0)      # 98 = prima reluare
        self.assertEqual(self.stare("agent"), {"planificate": 96, "valide": 95, "invalide_definitiv": 1, "in_asteptare": 0})
        self.assertEqual(RG.consilier("pilot", SIM.Transport()), 0)
        self.assertEqual(self.stare("consilier")["planificate"], 190)

    def test_oprire_la_runtime_si_rationament(self):
        self.assertEqual(RG.agent("pilot", SIM.Agent(runtime_la=10)), 3)
        self.assertEqual(self.stare("agent")["valide"], 8)
        self.assertEqual(RG.agent("pilot", SIM.Agent(rationament_la=[4, 5])), 3)

    def test_lansare_dubla(self):
        with C.Rezervare("test"):
            self.assertEqual(RG.agent("pilot"), 2)

    def test_jurnal_rescris_detectat(self):
        RG.agent("pilot", max_rulari=5)
        p = C.cale_jurnal("agent", "pilot")
        p.write_bytes(b"".join(p.read_bytes().splitlines(True)[1:]))
        self.assertEqual(RG.agent("pilot"), 2)

    def test_plafon_si_credite(self):
        RG.agent("pilot")
        vechi = R.PLAFON_USD["pilot"]
        try:
            R.PLAFON_USD["pilot"] = 0.5
            self.assertEqual(RG.consilier("pilot", SIM.Transport()), 4)
        finally:
            R.PLAFON_USD["pilot"] = vechi
        self.assertEqual(RG.consilier("pilot", SIM.Transport(), intrare=lambda _: "1"), 4)
        self.assertEqual(RG.consilier("pilot", SIM.Transport(), intrare=lambda _: ""), 4)
        self.assertFalse(C.cale_jurnal("consilier", "pilot").exists())
        self.assertEqual(RG.consilier("pilot", SIM.Transport()), 0)

    def test_registrul_de_credite(self):
        p = Path(self.t.name) / "credite.jsonl"
        C.adauga_linie(p, {"data": C.acum()[:10], "experiment": "x", "etapa": "y", "cost_usd": 97.0})
        os.environ["CREDITE_API"] = str(p)
        try:
            self.assertEqual(credite.verifica(5.0, lambda _: "")["verdict"], "NO-GO")
            self.assertEqual(credite.verifica(2.0, lambda _: "")["verdict"], "GO")
            self.assertEqual(credite.verifica(5.0, lambda _: "40,5")["verdict"], "GO")
            RG.agent("pilot")
            RG.consilier("pilot", SIM.Transport())
            linii = C.citeste_jsonl(p)
            self.assertEqual(linii[-1]["experiment"], credite.EXPERIMENT)
            self.assertNotIn("97", (C.cale_sesiuni()).read_text(encoding="utf-8").split('"verificarea_bugetului"')[1][:120])
        finally:
            del os.environ["CREDITE_API"]

    def test_sold_insuficient_nu_e_rulare_invalida(self):
        RG.agent("pilot")
        eroare = lambda corp, antete: (400, '{"error":{"message":"Your credit balance is too low"}}')  # noqa: E731
        self.assertEqual(RG.consilier("pilot", eroare), 3)
        self.assertFalse(C.cale_jurnal("consilier", "pilot").exists())
        self.assertEqual(RG.consilier("pilot", SIM.Transport()), 0)
        self.assertNotIn(RG.CHEIE, C.cale_apeluri_api().read_text(encoding="utf-8"))

    def test_ordinea_fazelor_si_inghetarea(self):
        self.assertEqual(RG.agent("minipilot"), 2)
        self.assertEqual(RG.agent("principal"), 2)
        self.assertTrue(any("pilot" in x for x in I.probleme_inghetare()))
        self.assertEqual(A.executa(), 2)

    def test_raspuns_platit_recuperat(self):
        RG.agent("pilot")
        o, stare = C.adauga_linie, {"n": 0}

        def rupe(p, x):
            if Path(p) == C.cale_jurnal("consilier", "pilot") and (stare.update(n=stare["n"] + 1) or stare["n"] == 3):
                raise KeyboardInterrupt
            o(p, x)
        C.adauga_linie = rupe
        try:
            self.assertEqual(RG.consilier("pilot", SIM.Transport()), 0)
        finally:
            C.adauga_linie = o
        self.assertEqual(self.stare("consilier")["valide"], 2)
        t = SIM.Transport()
        self.assertEqual(RG.consilier("pilot", t), 0)
        self.assertEqual((t.n, self.stare("consilier")["valide"]), (189, 192))        # al treilea nu se mai cere
        self.assertEqual(len(C.citeste_jsonl(C.cale_jurnal("consilier", "pilot"))), 192)

    def test_oprire_in_timpul_apelului(self):
        RG.agent("pilot")
        t = SIM.Transport()

        def ctrl_c(corp, antete):
            if t.n == 4:
                t.n += 1
                raise KeyboardInterrupt
            return t(corp, antete)
        self.assertEqual(RG.consilier("pilot", ctrl_c), 0)
        self.assertEqual(RG.consilier("pilot", t), 0)
        self.assertEqual(self.stare("consilier")["valide"], 192)
        stari = [x["stare"] for x in C.citeste_jsonl(C.cale_jurnal("consilier", "pilot"))]
        self.assertEqual(stari.count("INVALIDA"), 1)                                 # transmisia cu stare incerta

    def test_primul_ctrl_c_se_amana(self):
        sim = SIM.Agent()

        def semnal(*a):
            if sim.n == 6:
                signal.raise_signal(signal.SIGINT)
            return sim(*a)
        self.assertEqual(RG.agent("pilot", semnal), 0)
        self.assertEqual(self.stare("agent")["valide"], 6)

    def test_ultima_linie_completa_se_pastreaza(self):
        p = Path(self.t.name) / "x.jsonl"
        p.write_bytes(b'{"id": 1}')
        C.repara_ultima_linie(p)
        self.assertEqual(p.read_bytes(), b'{"id": 1}\n')

    def test_registrul_si_jurnalul_legate_de_faza_si_plan(self):
        RG.pilot("pilot", 3)
        n = len(C.cale_apeluri_api().read_bytes())
        self.assertTrue(RG.pilot("minipilot", 4))
        p = C.cale_apeluri_api()
        b = p.read_bytes()
        p.write_bytes(b[:n])
        self.assertFalse(V.integritate("minipilot")[0])
        p.write_bytes(b)
        self.assertTrue(V.integritate("minipilot")[0])
        j = C.cale_jurnal("consilier", "minipilot")
        linii = j.read_text(encoding="utf-8").split("\n")
        x = json.loads(linii[0])
        x["celula"] = x["celula"][:2] + ("S" if x["celula"][2] == "R" else "R")
        j.write_text("\n".join([json.dumps(x, ensure_ascii=False)] + linii[1:]), encoding="utf-8")
        self.assertTrue(any("identificare" in m for m in V.integritate("minipilot")[1]))

    def test_fisele_altei_faze_refuzate(self):
        RG.pilot("pilot", 3)
        RG.pilot("minipilot", 4)
        self.assertEqual(RP.probleme_fise("minipilot"), [])
        for f in ("fisa_agent.csv", "fisa_consilier.csv"):
            shutil.copy(C.REZULTATE / "pilot" / f, C.REZULTATE / "minipilot" / f)
        self.assertEqual(len(RP.probleme_fise("minipilot")), 2)

    def test_reverificarea_fiselor(self):
        RG.pilot("pilot", 3)
        p = C.REZULTATE / "pilot" / "fisa_consilier.csv"
        rs = RP._citeste_csv(p.read_text(encoding="utf-8"))
        rs[0]["verificat"] = "greșit"
        C.scrie_atomic(p, RP._csv(list(rs[0]), [list(r.values()) for r in rs]))
        self.assertTrue(any("gresite" in x for x in RP.probleme_fise("pilot")))
        RP.reverifica("pilot")
        self.assertTrue(p.with_name("fisa_consilier_v1.csv").exists())
        self.assertIn("fisa_consilier.csv: 1 randuri neverificate", RP.probleme_fise("pilot"))

    def test_configuratia_nu_se_schimba_intre_sesiuni(self):
        import api
        RG.agent("pilot")
        RG.consilier("pilot", SIM.Transport(), max_rulari=5)
        vechi = api.MAX_TOKENS[C.CONSILIER]
        try:
            api.MAX_TOKENS[C.CONSILIER] = 900
            self.assertEqual(RG.consilier("pilot", SIM.Transport()), 2)
        finally:
            api.MAX_TOKENS[C.CONSILIER] = vechi

    def test_pregatirea_go_obligatorie(self):
        go = RG.scrie_go
        try:
            RG.scrie_go = lambda: None
            self.assertEqual(RG.agent("pilot"), 2)
        finally:
            RG.scrie_go = go

    def test_portile_pilotului(self):
        vechi = P.CERINTA_CITARE
        try:
            P.CERINTA_CITARE = "Quote outputs."
            sim = SIM.Agent()

            def fara_citate_in_L(m, *a):
                r = sim(m, *a)
                if len(m) > 1 and "root cause is" in r["raspuns"] and not any(
                        c["critic"]["linie"] in str([x["content"] for x in m]) .replace("\\n", "\n")
                        for c in C.incarca_cazuri("pilot").values() if c["sarcina"] in m[1]["content"]):
                    r["raspuns"] = r["raspuns"].split("```")[0]
                return r
            RG.agent("pilot", fara_citate_in_L)
            RG.consilier("pilot", SIM.Transport(seed=3))
            v = RP.raport("pilot")["porti"]["validitate"]
            self.assertTrue(any("LC" in x for x in v))
            self.assertFalse(any("DC mesaje" in x or " DC " in x for x in v))        # blocurile nu se compenseaza
        finally:
            P.CERINTA_CITARE = vechi

    def test_poarta_de_plafon_si_deciziile(self):
        for corecte, activ in ((43, False), (44, True)):
            self.assertEqual(round(100 - 100 * corecte / 48, 2) < RP.PRAG_BENEFICIU_PP, activ)
        prot = C.ROOT / "PROTOCOL.md"
        text = "\n".join(r for r in prot.read_text(encoding="utf-8").split("\n") if not r.startswith("- Decizia la semnalele"))
        prot.write_text(text.replace("## 13.", "- Decizia la poarta de plafon: oprim.\n\n## 13."), encoding="utf-8")
        self.assertEqual(V.decizie("Decizia la poarta de plafon"), "oprim")
        self.assertIsNone(V.decizie("Decizia la semnalele ramase"))

    def test_credite_nefinite(self):
        for v in ("inf", "nan", "-5", "x"):
            self.assertEqual(credite.verifica(5.0, lambda _, v=v: v)["verdict"], "NO-GO")

    def test_toate_abtinerile(self):
        RG.agent("pilot")
        RG.consilier("pilot", SIM.Transport("abtinere"))
        a = A.analizeaza("pilot", 100)
        c = {x["id"]: x for x in a["comparatii"]}
        self.assertEqual((c["B1"]["estimare"], c["S1"]["estimare"]), (0.0, 0.0))
        self.assertIn("dovezi insuficiente", a["decizii"]["mesajul liber"])          # 12 incidente: limita e ~26 pp


if __name__ == "__main__":
    unittest.main()
