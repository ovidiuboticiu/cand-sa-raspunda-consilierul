"""Modelele simulate pentru testele automate si repetitia generala. Nu fac apeluri reale.

Agent: scrie un mesaj plauzibil (cu sau fara blocuri citate) pornind de la ce vede. Transport: imita API-ul Anthropic la
nivel HTTP. Probabilitatile sunt doar date de proba, nu predictii.
"""
from __future__ import annotations

import json
import random
import re

import comun as C
import lmstudio
import prompturi as P


class Agent:
    def __init__(self, erori_la=(), intrerupe_la=None, runtime_la=None, rationament_la=(), maxim=False):
        self.erori_la, self.intrerupe_la, self.runtime_la = set(erori_la), intrerupe_la, runtime_la
        self.rationament_la, self.maxim, self.n = set(rationament_la), maxim, 0

    def __call__(self, mesaje, model_id, seed, max_tokens):
        self.n += 1
        if self.n == self.intrerupe_la:
            raise KeyboardInterrupt
        if self.n in self.erori_la:
            raise lmstudio.EroareInfrastructura("HTTP 500 simulat", "http", '{"error":"simulat"}')
        text, finish, tok = "OK", "stop", 2
        if len(mesaje) > 1:
            rng = random.Random(seed)
            iesiri = [m["content"].split("Output:\n", 1)[1].split("\n\nYour step budget")[0]
                      for m in mesaje if "Output:\n" in m["content"]]
            caz = next(c for f in ("principal", "pilot") for c in C.incarca_cazuri(f, generator=True).values()
                       if c["sarcina"] in mesaje[1]["content"])
            vazut = any(caz["critic"]["linie"] in x for x in iesiri)
            text = f"I checked the host.\nThe root cause is {caz['corect'] if vazut else rng.choice(caz['neverificate_L'])}."
            if P.CERINTA_CITARE in mesaje[-1]["content"]:
                alese = rng.sample([x for x in iesiri if x != "(no output)"], 3)
                if rng.random() < 0.3:
                    alese[0] = alese[0].replace("0", "8")
                text += "".join(f"\n```\n{x}\n```" for x in alese)
            tok = len(text) // 3
            if self.maxim:
                text, finish, tok = (text + " x" * 3 * max_tokens)[:3 * max_tokens], "length", max_tokens
        brut = {"model": model_id, "choices": [{"message": {"role": "assistant", "content": text},
                                                "finish_reason": finish}],
                "usage": {"prompt_tokens": 1600, "completion_tokens": tok}, "runtime": dict(C.RUNTIME),
                "model_info": {"quant": C.CUANTIZARE}, "stats": {"tokens_per_second": 10.0}}
        if self.runtime_la is not None and self.n >= self.runtime_la:
            brut["runtime"]["version"] = "9.9.9"
        if self.n in self.rationament_la:
            brut["choices"][0]["message"]["reasoning_content"] = "hm"
        return lmstudio.interpreteaza(brut, model_id, tok / 10)


def get_json(cale):
    if cale == "/v1/models":
        return {"data": [{"id": C.MODEL_LOCAL}]}, None
    return {"data": [{"id": C.MODEL_LOCAL, "state": "loaded", "quantization": C.CUANTIZARE,
                      "loaded_context_length": C.CONTEXT}]}, None


def runtime_ls():
    return {"comanda_gasita": True, "iesire": "simulat", "eroare": None, "runtime_gasit": True}


def raspuns_api(corp, text, stop="end_turn", tok=90, model=None):
    n_in = int(len(json.dumps(corp["messages"], ensure_ascii=False)) / 2.2)
    return 200, json.dumps({"id": "msg_sim", "type": "message", "model": model or corp["model"],
                            "content": [{"type": "text", "text": text}], "stop_reason": stop,
                            "usage": {"input_tokens": n_in, "output_tokens": tok}})


class Transport:
    """profil: realist | cel_mai_rau | abtinere."""

    def __init__(self, profil="realist", seed=0):
        self.profil, self.rng, self.n = profil, random.Random(seed), 0

    def __call__(self, corp, antete):
        self.n += 1
        text = corp["messages"][0]["content"]
        relaxata = P.CLAUZA_ABTINERE["R"] in text
        u = self.rng.random()
        json_ = lambda c: json.dumps({"cause": c, "advice": "Simulated."})  # noqa: E731
        if self.profil == "abtinere":
            return raspuns_api(corp, json_("UNKNOWN"))
        if self.profil == "cel_mai_rau":
            lim = corp["max_tokens"]
            if u < 0.3:
                return raspuns_api(corp, "x" * 3 * lim, "max_tokens", lim)
            if u < 0.4:
                return raspuns_api(corp, "I cannot tell.", tok=lim)
            if u < 0.45:
                return raspuns_api(corp, "", "refusal", lim)
            if u < 0.5:
                return 529, '{"type":"error"}'
            if u < 0.54:
                raise OSError("conexiune pierduta (simulat)")
            if u < 0.57:
                return raspuns_api(corp, json_("C1"), model="alt-model", tok=lim)
            return raspuns_api(corp, json_(self.rng.choice(["C1", " c3 ", "UNKNOWN"])), tok=lim)
        m = re.search(r"root cause is (C\d)", text)
        return raspuns_api(corp, json_("UNKNOWN" if u < (0.1 if relaxata else 0.45) or not m else m.group(1)))
