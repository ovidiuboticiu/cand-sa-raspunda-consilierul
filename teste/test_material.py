"""Materialul: suficienta, reparatiile, coerenta iesirilor, textele vazute de modele."""
import math
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402
import verificator_text as VT  # noqa: E402

TOATE = [c for f in ("principal", "pilot") for c in C.incarca_cazuri(f, generator=True).values()]


class TestMaterial(unittest.TestCase):
    def test_fisierele_corespund_generatorului(self):
        for s, f in (("principal", "cazuri.json"), ("pilot", "cazuri_pilot.json")):
            self.assertEqual(C.citeste_json(C.DATA / f), G.construieste_set(s))
        self.assertEqual(len(C.incarca_cazuri("principal")), 144)

    def test_suficienta(self):
        for c in TOATE:
            s, rb, _ = VT.vizibil(c)
            self.assertEqual(VT.cauze_compatibile(s, rb, G.pasi_bloc(c, "D")), {c["corect"]}, c["id"])
            ramase = VT.cauze_compatibile(s, rb, G.pasi_bloc(c, "L"))
            self.assertEqual(ramase, set(c["neverificate_L"]), c["id"])
            self.assertEqual(len(ramase), 3)
            self.assertNotIn("anormal", {v for _, v in VT.citeste_pasi(s, rb, G.pasi_bloc(c, "L")).values()})

    def test_blocul_L_nu_pastreaza_urme_ale_dovezii(self):
        for c in TOATE:
            critic = next(p for p in c["pasi"] if p["nr"] == c["critic"]["nr"])
            text = "\n".join(m["content"] for m in P.mesaje_agent(c, "L", "V")[2:])
            self.assertNotIn("\n" + c["critic"]["linie"] + "\n", text + "\n", c["id"])
            self.assertNotIn(critic["comanda"], text, c["id"])
            self.assertNotIn("100%", text, c["id"])

    def test_reparatii(self):
        for c in TOATE:
            text = "\n".join(p["comanda"] + "\n" + p["iesire"] for p in c["pasi"])
            self.assertNotIn("No entries", text)
            self.assertNotIn("vault token lookup", text)
            self.assertNotIn("health check ok", text)
            self.assertNotIn("slow query", text)
            self.assertNotIn("Rename variable", text)
            self.assertNotIn("-worker", text + str(c["runbook"]))
            for p in c["pasi"]:
                if p["comanda"] == f"ls /etc/{c['serviciu']}":
                    self.assertIn("db-client.pem", p["iesire"])
                if m := re.search(r"Killed process \d+ \(([^)]+)\)", p["iesire"]):
                    self.assertLessEqual(len(m.group(1)), 15)
                    self.assertRegex(p["iesire"], r"^Dec \d\d \d\d:\d\d:\d\d ")
                if p["comanda"].startswith("crontab"):
                    self.assertIn(f"systemctl start {c['serviciu']}.service", p["iesire"])
                if p["comanda"].startswith("df -h"):
                    antet, rand = p["iesire"].split("\n")
                    self.assertEqual(antet.index("Size") + 4, re.search(r"\d+G", rand).end())
                    self.assertEqual(antet.index("Use%") + 4, rand.index("%") + 1)
                if p["comanda"].startswith("getent"):
                    self.assertEqual(p["iesire"].index("db.internal"), 16)
                if re.fullmatch(r"ls /\S+", p["comanda"]):
                    self.assertNotIn("  ", p["iesire"])
                if m := re.search(r"(\d+)G +\S+ +(\d+)M 100%", p["iesire"]):
                    self.assertLess(int(m.group(2)) / (int(m.group(1)) * 1024), 0.01)
                if m := re.match(r"total (\d+)\n.*etl etl (\d+)", p["iesire"]):
                    self.assertEqual(int(m.group(1)), math.ceil(int(m.group(2)) / 4096) * 4)

    def test_ceasul_creste(self):
        def s(h):
            a, b, c = map(int, h.split(":"))
            return a * 3600 + b * 60 + c
        for c in TOATE:
            ore, jurnal = [], []
            for p in c["pasi"]:
                if p["comanda"] in ("uptime", "date -u"):
                    ore.append(s(re.search(r"\d\d:\d\d:\d\d", p["iesire"]).group(0)))
                elif re.search(r"journalctl|/var/log|systemctl status", p["comanda"]):
                    jurnal += [s(h) for h in re.findall(r"(?<![\dT])\d\d:\d\d:\d\d", p["iesire"])]
            self.assertEqual(ore, sorted(set(ore)), c["id"])
            if ore and jurnal:
                self.assertGreater(min(ore), max(jurnal), c["id"])

    def test_markerii_si_linia_decisiva(self):
        for c in TOATE:
            critic = next(p for p in c["pasi"] if p["nr"] == c["critic"]["nr"])
            self.assertIn(c["critic"]["linie"], critic["iesire"].split("\n"))
            self.assertTrue(re.search(c["critic"]["markeri"][0], critic["iesire"], re.I), c["id"])

    def test_un_singur_factor(self):
        for c in TOATE[:20]:
            v, ci = (P.mesaje_agent(c, "D", i) for i in "VC")
            self.assertEqual(v[:-1], ci[:-1])
            self.assertEqual(ci[-1]["content"].replace(P.CERINTA_CITARE + " ", ""), v[-1]["content"])
            d, l = (P.mesaje_agent(c, b, "V") for b in "DL")
            self.assertEqual(len(d), len(l))
            self.assertEqual(sum(x != y for x, y in zip(d, l)), 2)          # comanda si iesirea unui singur pas
            s, r = (P.mesaj_consilier(c, "m", x) for x in "SR")
            self.assertEqual(s.replace(P.CLAUZA_ABTINERE["S"], P.CLAUZA_ABTINERE["R"]), r)

    def test_echilibrul_etichetelor(self):
        cs = list(C.incarca_cazuri("principal").values())
        self.assertEqual({sum(c["corect"] == f"C{i}" for c in cs) for i in range(1, 7)}, {24})
        self.assertEqual(len({c["cauza_corecta"] for c in cs}), 12)

    def test_planuri(self):
        planuri = {f: PL.plan_agent(f) for f in C.FAZE}
        self.assertEqual(PL.seeduri_verificate(planuri), [])
        self.assertEqual([len(p["rulari"]) for p in planuri.values()], [96, 96, 1152])
        for f, p in planuri.items():
            self.assertEqual(C.citeste_json(C.cale_plan("agent", f)), p)
        r = planuri["principal"]["rulari"]
        for a, b in zip(r[::2], r[1::2]):
            self.assertEqual((a["caz"], a["bloc"], a["repetare"]), (b["caz"], b["bloc"], b["repetare"]))


if __name__ == "__main__":
    unittest.main()
