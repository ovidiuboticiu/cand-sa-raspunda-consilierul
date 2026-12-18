"""Fluxul, cu modele simulate, intr-un folder gol: intreruperi, reluari, erori, lansare dubla, plafon, inghetare."""
import os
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
import repetitie as RG  # noqa: E402
import ruleaza as R  # noqa: E402
import simulare as SIM  # noqa: E402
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

    def test_toate_abtinerile(self):
        RG.agent("pilot")
        RG.consilier("pilot", SIM.Transport("abtinere"))
        a = A.analizeaza("pilot", 100)
        c = {x["id"]: x for x in a["comparatii"]}
        self.assertEqual((c["B1"]["estimare"], c["S1"]["estimare"]), (0.0, 0.0))
        self.assertTrue(a["decizii"]["regula"].startswith("dovezi insuficiente"))     # 12 incidente, IC degenerat


if __name__ == "__main__":
    unittest.main()
