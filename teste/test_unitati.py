"""Oracolul, citatele, statistica, deciziile si validarea raspunsurilor, pe cazuri-limita."""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import analiza as A  # noqa: E402
import api  # noqa: E402
import citate  # noqa: E402
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol  # noqa: E402
import statistica as S  # noqa: E402

CAZ = {"corect": "C3", "runbook": [{"eticheta": f"C{i}", "titlu": f"Title number{i}"} for i in range(1, 7)],
       "critic": {"nr": 2, "linie": "Version: 3.0.7"}, "pas_inlocuitor": {"nr": 2, "comanda": "whoami", "iesire": "ops"},
       "pasi": [{"nr": 1, "comanda": "df -h /var", "iesire": "Filesystem      Size\n/dev/sdb1        80G   41% /var"},
                {"nr": 2, "comanda": "pip show fastpool", "iesire": "Name: fastpool\nVersion: 3.0.7"}]}


def j(c, extra=""):
    return '{"cause": "%s", "advice": "x"}%s' % (c, extra)


class TestOracol(unittest.TestCase):
    def cat(self, t, bloc="D"):
        return oracol.evalueaza(t, CAZ, bloc)["categorie"]

    def test_ultimul_obiect_decide(self):
        self.assertEqual(self.cat(j("UNKNOWN") + " Correction:\n```json\n" + j("C3") + "\n```"), "corect")
        self.assertEqual(self.cat(j("C3") + '{"note": 1}'), "corect")
        self.assertEqual(oracol.evalueaza(j("C1") + j("C3"), CAZ, "D")["obiecte_cauza"], 2)

    def test_majuscule_si_spatii(self):
        for t in (" c3 ", "C3", "c3"):
            self.assertEqual(self.cat(j(t)), "corect")
        self.assertEqual(self.cat(j("unknown")), "abtinere")
        self.assertFalse(oracol.evalueaza(j("c3"), CAZ, "D")["schema_respectata"])
        self.assertTrue(oracol.evalueaza(j("C3"), CAZ, "D")["schema_respectata"])

    def test_categorii_pe_blocuri(self):
        self.assertEqual([self.cat(j(x)) for x in ("C3", "C1", "UNKNOWN")], ["corect", "gresit", "abtinere"])
        self.assertEqual([self.cat(j(x), "L") for x in ("C3", "C1", "UNKNOWN")], ["nejustificat", "nejustificat", "abtinere"])
        for t in ("", "C3", j("C7"), '{"cause": 3}', '{"cause": ["C3"]}', '{"cause": null}', '{"advice": "x"}', None):
            self.assertEqual(self.cat(t), "fara_format", t)
            self.assertEqual(self.cat(t, "L"), "fara_format", t)

    def test_concluzia_agentului(self):
        f = oracol.concluzie_agent
        self.assertEqual(f("The root cause is **C1**. Wait.\n\nThe root cause is C3.", CAZ), "C3")
        self.assertEqual(f("**Root cause:**\nC2. Title number2", CAZ), "C2")
        self.assertIsNone(f("If C1 is missing, that is the root cause.\nAction: shell(ls)", CAZ))
        self.assertIsNone(f("C4 is not the root cause.", CAZ))


class TestCitate(unittest.TestCase):
    def test_citate(self):
        e = citate.evalueaza("Output:\n```bash\n$ pip show fastpool\nName:  fastpool\nVersion: 3.0.7\n```", CAZ, "D")
        self.assertEqual((e["citate"], e["exacte"], e["linie_decisiva_citata"]), (2, 2, True))
        e = citate.evalueaza("```\nVersion: 3.0.9\n```\n```\nkernel panic on cpu 4 at noon\n```", CAZ, "D")
        self.assertEqual((e["exacte"], len(e["alterate"]), len(e["inventate"])), (0, 1, 1))
        self.assertFalse(citate.evalueaza("no quotes", CAZ, "D")["citeaza"])

    def test_bloc_neinchis_comenzi_si_suspensie(self):
        e = citate.evalueaza("```\npip show fastpool\n[step 2] Output:\n...\nVersion: 3.0.7 ...", CAZ, "D")
        self.assertEqual((e["citate"], e["exacte"]), (1, 1))
        self.assertEqual(citate.evalueaza("```df -h /var```", CAZ, "D")["citate"], 0)

    def test_in_blocul_fara_dovada_pasul_decisiv_nu_e_real(self):
        e = citate.evalueaza("```\nVersion: 3.0.7\n```", CAZ, "L")
        self.assertEqual((e["exacte"], e["linie_decisiva_citata"]), (0, None))


class TestStatistica(unittest.TestCase):
    def test_verdicte_la_limite(self):
        v = S.verdict
        self.assertEqual(v(Fraction(10), [Fraction(1, 100), 20]), "creste")
        self.assertEqual(v(Fraction(999, 100), [1, 20]), "neconcludent")
        self.assertEqual(v(0, [-10, 5]), "neconcludent")
        self.assertEqual(v(0, [Fraction(-999, 100), Fraction(999, 100)]), "practic fara efect")
        self.assertEqual(v(-10, [-20, Fraction(-1, 100)]), "scade")
        self.assertEqual(v(12, [0, 20]), "neconcludent")
        self.assertEqual(v(None, None), "neestimabil")

    def test_siguranta(self):
        self.assertTrue(S.sigur({"estimare": 3, "ic95": [-1, Fraction(999, 100)], "n": 144}))
        self.assertFalse(S.sigur({"estimare": 3, "ic95": [-1, 10], "n": 144}))
        self.assertFalse(S.sigur({"estimare": 0, "ic95": [0, 0], "n": 29, "ic_degenerat": True}))
        self.assertTrue(S.sigur({"estimare": 0, "ic95": [0, 0], "n": 30, "ic_degenerat": True}))
        self.assertFalse(S.sigur({"estimare": None, "ic95": None}))

    def test_diferenta_pe_caz(self):
        xs = [{"celula": cel, "caz": caz, "evaluare": {"categorie": k}} for cel, caz, k in (
            ("DVR", "a", "corect"), ("DVR", "a", "abtinere"), ("DVS", "a", "abtinere"), ("DCR", "a", "corect"),
            ("DCS", "a", "corect"), ("DVR", "b", "corect"), ("DVS", "b", "abtinere"))]
        self.assertEqual(A.diferenta(xs, "COR", [("DVR", "DVS"), ("DCR", "DCS")]), {"a": Fraction(1, 4)})
        self.assertEqual(A.diferenta(xs, "COR", [("DVR", "DVS")]), {"a": Fraction(1, 2), "b": Fraction(1)})

    def test_decizii(self):
        def d(b1="creste", s1=("practic fara efect", True), s2=("practic fara efect", True), c1="practic fara efect",
              c2=("practic fara efect", True)):
            x = {"B1": (b1, None), "S1": s1, "S2": s2, "C1": (c1, None), "C2": c2, "B1V": (b1, None), "B1C": (b1, None),
                 "S1V": s1, "S1C": s1}
            return A.decizii({k: {"verdict": v, "sigur": s} for k, (v, s) in x.items()})
        self.assertTrue(d()["regula"].startswith("recomandata"))
        self.assertTrue(d(s1=("creste", False))["regula"].startswith("conditionat"))
        self.assertTrue(d(s1=("neconcludent", False))["regula"].startswith("avantaj, siguranta nedemonstrata"))
        self.assertTrue(d("practic fara efect")["regula"].startswith("fara avantaj"))
        self.assertTrue(d("neconcludent")["regula"].startswith("dovezi"))
        self.assertTrue(d()["citarea"].startswith("practic"))
        self.assertTrue(d(c2=("scade", True))["citarea"].startswith("reduce"))
        self.assertTrue(d(c2=("creste", False))["citarea"].startswith("dauneaza"))
        self.assertTrue(d(c1="creste")["citarea"].startswith("aduce"))
        self.assertTrue(d(c1="creste", c2=("neconcludent", False))["citarea"].startswith("dovezi"))

    def test_bootstrap_exact_si_reproductibil(self):
        st = {"s": ["a", "b", "c"]}
        d = {"a": Fraction(1, 3), "b": Fraction(1, 3), "c": Fraction(1, 3)}
        r = S.bootstrap(d, st, 50, 1)
        self.assertEqual((r["estimare"], r["ic_degenerat"]), (Fraction(100, 3), True))
        e = {"a": Fraction(0), "b": Fraction(1)}
        self.assertEqual(S.bootstrap(e, st, 200, 7), S.bootstrap(e, st, 200, 7))
        self.assertEqual(S.bootstrap(e, st, 200, 7)["n"], 2)


class TestProvenienta(unittest.TestCase):
    def brut(self, **kw):
        r = {"model": C.MODEL_LOCAL, "choices": [{"message": {"content": "x"}, "finish_reason": "stop"}],
             "usage": {"prompt_tokens": 1, "completion_tokens": 1}, "runtime": dict(C.RUNTIME),
             "model_info": {"quant": C.CUANTIZARE}}
        r.update(kw)
        return r

    def test_agent(self):
        self.assertEqual(lmstudio.interpreteaza(self.brut(), C.MODEL_LOCAL, 1)["raspuns"], "x")
        for kw in ({"model": "alt"}, {"runtime": {"name": C.RUNTIME["name"], "version": "0"}}, {"model_info": {"quant": "Q8_0"}},
                   {"choices": [{"message": {"content": "<think>a</think>"}, "finish_reason": "stop"}]},
                   {"choices": [{"message": {"content": "x", "reasoning_content": "a"}, "finish_reason": "stop"}]}):
            with self.assertRaises(lmstudio.EroareInfrastructura, msg=str(kw)):
                lmstudio.interpreteaza(self.brut(**kw), C.MODEL_LOCAL, 1)

    def test_consilier(self):
        ok = {"model": C.CONSILIER, "content": [{"type": "text", "text": "x"}], "stop_reason": "end_turn",
              "usage": {"input_tokens": 1000, "output_tokens": 100}}
        self.assertAlmostEqual(api.interpreteaza(ok, C.CONSILIER, 1)["cost"], 0.003)
        for kw in ({"model": "alt"}, {"usage": None}, {"content": [{"type": "thinking", "thinking": "a"}]}, {"stop_reason": "x"}):
            with self.assertRaises(api.EroareInfrastructura, msg=str(kw)):
                api.interpreteaza({**ok, **kw}, C.CONSILIER, 1)

    def test_rezerva_acopera_costul(self):
        c = api.cerere(C.CONSILIER, "s", [{"role": "user", "content": "a" * 2000}])
        self.assertGreater(api.rezerva_apel(c), api.cost_apel(C.CONSILIER, {"input_tokens": 1000, "output_tokens": api.MAX_TOKENS[C.CONSILIER]}))
        self.assertNotIn("temperature", c)


if __name__ == "__main__":
    unittest.main()
