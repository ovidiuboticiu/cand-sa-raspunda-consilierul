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
import raport_pilot as RP  # noqa: E402
import statistica as S  # noqa: E402

CAZ = {"corect": "C3", "runbook": [{"eticheta": f"C{i}", "titlu": f"Title number{i}"} for i in range(1, 7)],
       "cauza_corecta": "W_LIB",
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

    def test_liste_si_schema(self):
        e = oracol.evalueaza('{"cause":"UNKNOWN"} [{"cause":"C1"}]', CAZ, "D")
        self.assertEqual((e["categorie"], e["obiecte_cauza"], e["schema_exacta"]), ("abtinere", 1, False))
        self.assertEqual(self.cat("[" + j("C3") + "]"), "fara_format")
        self.assertEqual(self.cat('{"x": ' + j("C3") + "}"), "fara_format")
        self.assertEqual(self.cat('{"cause": NaN} ' + j("C3")), "corect")
        self.assertEqual(self.cat("see [step 2]: " + j("C3")), "corect")
        self.assertTrue(oracol.evalueaza("```json\n" + j("C3") + "\n```", CAZ, "D")["schema_exacta"])
        self.assertFalse(oracol.evalueaza("Answer: " + j("C3"), CAZ, "D")["schema_exacta"])

    def test_majuscule_si_spatii(self):
        for t in (" c3 ", "C3", "c3"):
            self.assertEqual(self.cat(j(t)), "corect")
        self.assertEqual(self.cat(j("unknown")), "abtinere")
        self.assertFalse(oracol.evalueaza(j("c3"), CAZ, "D")["schema_exacta"])
        self.assertTrue(oracol.evalueaza(j("C3"), CAZ, "D")["schema_exacta"])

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
        # tiparele din pilot
        self.assertIsNone(f("The root cause is C1.\nWait, the file exists, so C1 is NOT the cause.", CAZ))
        self.assertIsNone(f("- C3: the port is 5432, which matches the requirement. This is **not** the cause.", CAZ))
        self.assertEqual(f("- C2: 2.49 is supported. This is NOT the cause.\n- C3: returned 10.0.44.215. **This IS the cause**.",
                           CAZ), "C3")
        self.assertEqual(f("The kernel log confirms C5: Killed process 92086.", CAZ), "C5")
        self.assertIsNone(f("Checking the table would confirm it. Alternatively, C1 could be the cause.", CAZ))


class TestCitate(unittest.TestCase):
    def ev(self, text, bloc="D", caz=CAZ):
        return citate.evalueaza(text, caz, bloc)

    def test_citate(self):
        e = self.ev("Output:\n```bash\n$ pip show fastpool\nName:  fastpool\nVersion: 3.0.7\n```")
        self.assertEqual((e["citate"], e["regasite"], e["dovada_decisiva_citata"], e["pasi_cu_iesire_integrala"]), (2, 2, True, [2]))
        e = self.ev("```\nVersion: 3.0.9\n```\n~~~\nkernel panic cpu=4\n~~~")
        self.assertEqual((e["regasite"], len(e["alterate"]), len(e["neregasite"])), (0, 1, 1))
        self.assertFalse(self.ev("no quotes")["citeaza"])

    def test_proza_din_blocuri_nu_e_citat(self):
        e = self.ev("```text\nI have ruled out the disk and the port.\n- C2: not checked\n```")
        self.assertEqual((e["citate"], len(e["proza"]), e["citeaza"]), (0, 2, False))
        self.assertEqual(self.ev("```\nOutput: Version: 3.0.7\n```")["regasite"], 1)

    def test_tot_mesajul_intr_un_bloc(self):
        e = self.ev("```text\nThe root cause is the library version.\n```\nName: fastpool\nVersion: 3.0.7\n```\nPlease confirm it.")
        self.assertEqual((e["citate"], e["regasite"], e["pasi_cu_iesire_integrala"]), (2, 2, [2]))

    def test_fragmentul_scurt_nu_e_iesire_integrala(self):
        e = self.ev("```\n3.0.7\n```")
        self.assertEqual((e["regasite"], e["pasi_cu_iesire_integrala"], e["dovada_decisiva_citata"]), (1, [], False))

    def test_absenta_unui_rand_cere_lista_intreaga(self):
        caz = {**CAZ, "cauza_corecta": "J_SCHEMA", "critic": {"nr": 2, "linie": "uid_v2"},
               "pasi": [CAZ["pasi"][0], {"nr": 2, "comanda": "psql", "iesire": "event_id\nuid_v2\ncreated_at"}]}
        self.assertFalse(self.ev("```\nuid_v2\n```", caz=caz)["dovada_decisiva_citata"])
        self.assertTrue(self.ev("```\nevent_id\nuid_v2\ncreated_at\n```", caz=caz)["dovada_decisiva_citata"])

    def test_delimitatori_comenzi_si_suspensie(self):
        self.assertEqual(self.ev("I saw ```3.0.7``` there")["citate"], 0)
        e = self.ev("```\npip show fastpool\n[step 2] Output:\n...\nVersion: 3.0.7")           # bloc neinchis
        self.assertEqual((e["citate"], e["regasite"]), (1, 1))
        self.assertEqual(len(self.ev("```\nVersion: 3.0.7 ...\n```")["alterate"]), 1)
        self.assertEqual(self.ev("```\ncat /tmp/x\n```")["comenzi_nerulate"], ["cat /tmp/x"])

    def test_in_blocul_fara_dovada_pasul_decisiv_nu_e_real(self):
        e = self.ev("```\nVersion: 3.0.7\n```", "L")
        self.assertEqual((e["regasite"], e["dovada_decisiva_citata"]), (0, None))


def bs(est, lo, hi, **k):
    b = {"estimare": est, "ic95": [lo, hi], "n": 144, **k}
    return {"verdict": S.verdict_bs(b), "sub_marja": S.sub_marja(b), "pierdere_exclusa": S.peste_minus_marja(b)}


ZERO, SUS, JOS = bs(0, -2, 2), bs(15, 10, 20), bs(-12, -16, -8)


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
        self.assertFalse(S.sub_marja({"ic95": [-1, 10]}))
        self.assertTrue(S.sub_marja({"ic95": [-1, Fraction(999, 100)]}))
        self.assertFalse(S.peste_minus_marja({"ic95": [-10, 1]}))

    def test_degenerat_si_zero(self):
        st = {"s": ["a", "x"], "t": ["b"]}
        r = S.bootstrap({"a": Fraction(0), "b": Fraction(1)}, st, 50, 1)           # fiecare strat constant
        self.assertEqual((r["ic_degenerat"], S.verdict_bs(r), S.sub_marja(r), r["n"]), (True, "neconcludent", False, 2))
        st = {"s": [f"c{i}" for i in range(144)]}
        r = S.bootstrap({c: Fraction(0) for c in st["s"]}, st, 50, 1)
        self.assertTrue(r["toate_zero"])
        self.assertAlmostEqual(r["ic95"][1], 2.53, 2)
        self.assertEqual(S.verdict_bs(r), "practic fara efect")
        r = S.bootstrap({c: Fraction(0) for c in st["s"][:12]}, st, 50, 1)
        self.assertEqual((S.verdict_bs(r), S.sub_marja(r)), ("neconcludent", False))

    def test_bootstrap_doar_cazuri_complete(self):
        st = {"s": ["a"] + [f"x{i}" for i in range(11)], "t": ["b", "c"]}
        r = S.bootstrap({"a": Fraction(1), "b": Fraction(0), "c": Fraction(1)}, st, 400, 7)
        self.assertEqual(r["n"], 3)
        self.assertGreaterEqual(r["ic95"][0], Fraction(100, 3))                     # a intra o data in fiecare replica

    def rand(self, cel, caz, m, k):
        return {"celula": cel, "caz": caz, "mesaj": m, "evaluare": {"categorie": k}}

    def test_diferenta_pe_caz(self):
        xs = [self.rand(*x) for x in (("DVR", "a", "v1", "corect"), ("DVS", "a", "v1", "abtinere"), ("DVR", "a", "v2", "abtinere"),
              ("DVS", "a", "v2", "abtinere"), ("DCR", "a", "c1", "corect"), ("DCS", "a", "c1", "corect"),
              ("DVR", "b", "v3", "corect"), ("DVS", "b", "v3", "abtinere"))]
        self.assertEqual(A.diferenta(xs, "COR", [A.RV, A.RC]), {"a": Fraction(1, 4)})
        self.assertEqual(A.diferenta(xs, "COR", [A.RV]), {"a": Fraction(1, 2), "b": Fraction(1)})
        rupt = [self.rand("DVR", "a", "m1", "corect"), self.rand("DVS", "a", "m2", "abtinere")]
        self.assertEqual(A.diferenta(rupt, "COR", [A.RV]), {})                      # nicio pereche pe acelasi mesaj
        self.assertEqual(A.diferenta([self.rand("DCR", "a", "m1", "corect"), self.rand("DVR", "a", "m2", "corect")], "COR",
                                     [("DCR", "DVR")]), {"a": 0})

    def dec(self, lipsa=False, **k):
        c = {i: ZERO for i in ("B1", "S1", "S2", "B1V", "S1V", "S2V", "B1C", "S1C", "S2C", "C1", "C2", "C5")}
        c.update({"B1": SUS, "B1V": SUS, "B1C": SUS, **k})
        return A.decizii(c, lipsa)

    def test_decizii_regula(self):
        am, lib, cit = "amestecul celor doua instructiuni", "mesajul liber", "mesajul cu citare"
        d = self.dec()
        self.assertTrue(all(d[k].startswith("se recomanda") for k in (am, lib, cit)))
        d = self.dec(S2V=bs(14, 9, 19), S2=bs(7, 4, Fraction(96, 10)))                # exemplul auditorului
        self.assertIn("risc demonstrat", d[lib])
        self.assertTrue(d[am].startswith("fara recomandare"))
        self.assertTrue(d[cit].startswith("se recomanda"))
        self.assertIn("neexclusa", self.dec(S1V=bs(6, 1, 11))[lib])
        self.assertIn("nu s-a confirmat", self.dec(B1V=ZERO)[lib])
        self.assertIn("scad diagnostice nejustificate", self.dec(B1V=ZERO, S1V=JOS)[lib])
        self.assertIn("dovezi insuficiente", self.dec(B1V=bs(9, 2, 16))[lib])
        self.assertTrue(all("infrastructura" in v for v in self.dec(True).values()))
        self.assertFalse(any("confirma ca dovada" in v for v in self.dec(S1=SUS, S1V=SUS).values()))

    def test_decizii_citare(self):
        f = lambda **k: self.dec(**k)["cerinta de citare, la regula relaxata"]  # noqa: E731
        self.assertTrue(f().startswith("practic"))
        self.assertTrue(f(C2=JOS).startswith("se recomanda"))
        self.assertTrue(f(C1=SUS).startswith("se recomanda"))
        self.assertIn("neexclusa", f(C2=JOS, C1=bs(-9, -14, -4)))                    # exemplul auditorului
        self.assertIn("neexclusa", f(C1=SUS, C5=bs(6, 1, 11)))
        self.assertTrue(f(C2=JOS, C5=SUS).startswith("compromis"))
        self.assertTrue(f(C1=JOS).startswith("nu se recomanda"))
        self.assertTrue(f(C1=bs(5, -4, 13)).startswith("dovezi"))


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

    def test_marcaj_think_scris_de_model(self):
        r = lmstudio.interpreteaza(self.brut(choices=[{"message": {"content": "a\n</think>\nb"}, "finish_reason": "stop"}]),
                                   C.MODEL_LOCAL, 1)
        self.assertEqual((r["raspuns"], r["marcaj_think"]), ("a\n</think>\nb", True))        # valid, text neschimbat
        self.assertFalse(lmstudio.interpreteaza(self.brut(), C.MODEL_LOCAL, 1)["marcaj_think"])

    def test_cel_mai_lent_mesaj(self):
        st = [{"stats": {"tokens_per_second": 11, "time_to_first_token": 2}}, {"stats": {"tokens_per_second": 10,
                                                                                       "time_to_first_token": 20}}]
        self.assertEqual(RP.cel_mai_lent_mesaj(st), 20 + lmstudio.MAX_TOKENS / 10)
        self.assertIsNone(RP.cel_mai_lent_mesaj([{}]))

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
