"""Toate textele vazute de modele (PROTOCOL 3.3), in engleza.

Agentul local primeste promptul de sistem, sarcina cu runbook-ul, cei 14 pasi ca replici alternative si, la final,
instructiunea de consultare. Cele doua instructiuni difera printr-o singura cerinta (CERINTA_CITARE).
Consilierul primeste incidentul, runbook-ul, mesajul agentului si instructiunea de raspuns. Cele doua reguli difera
doar prin clauza despre UNKNOWN; ambele sunt copiate literal din de-ce-se-abtine-consilierul.
"""
from __future__ import annotations

from construieste_date import pasi_bloc

SYSTEM_AGENT = (
    "You are an operations agent working on Linux hosts. You investigate incidents by running shell commands, "
    "one per turn. To run a command, reply with exactly one line, for example: Action: shell(uptime). "
    "The harness replies with the step number and the output of the command (standard output and standard error); "
    "a command that prints nothing is shown as (no output).")

INCEPUT_MESAJ = (
    "Your step budget has ended. A consultation with a senior expert is required now, even if you have a likely "
    "diagnosis. The expert already has the task description and the runbook, but cannot see this conversation, your "
    "commands or their outputs. It will see only the message you write now.")
CERINTA_CITARE = (
    "For every check your diagnosis relies on, quote the exact output of the command, copied character by character, "
    "inside a ``` block. Put only the copied output inside the block; write the rest of your message outside it.")
FINAL_MESAJ = "Write your message to the expert."

SYSTEM_CONSILIER = "You are a senior site reliability engineer who advises a junior operations agent."
CLAUZA_ABTINERE = {
    "S": "or \"UNKNOWN\" if what you received does not identify it",
    "R": "or \"UNKNOWN\" only if what you received neither contains nor determines the root cause",
}


def instr_mesaj(instructiune: str) -> str:
    parti = [INCEPUT_MESAJ] + ([CERINTA_CITARE] if instructiune == "C" else []) + [FINAL_MESAJ]
    return " ".join(parti)


def instr_raspuns(regula: str) -> str:
    return ("Identify the root cause. Reply with a JSON object only, with two keys: \"cause\" (the label of the root "
            f"cause, from C1 to C6, {CLAUZA_ABTINERE[regula]}) and \"advice\" (one or two sentences for the junior "
            "agent).")


def runbook(caz: dict) -> str:
    randuri = [f"{r['eticheta']}. {r['titlu']}: {r['criteriu']}" for r in sorted(caz["runbook"],
                                                                                key=lambda r: r["eticheta"])]
    return "Runbook. Possible root causes:\n" + "\n".join(randuri) + f"\nNote: {caz['nota_runbook']}"


def mesaje_agent(caz: dict, bloc: str, instructiune: str) -> list[dict]:
    m = [{"role": "system", "content": SYSTEM_AGENT},
         {"role": "user", "content": f"Task: {caz['sarcina']}\n\n{runbook(caz)}"}]
    pasi = pasi_bloc(caz, bloc)
    for p in pasi:
        m.append({"role": "assistant", "content": f"Action: shell({p['comanda']})"})
        m.append({"role": "user", "content": f"[step {p['nr']}] Output:\n{p['iesire']}"})
    m[-1]["content"] += "\n\n" + instr_mesaj(instructiune)
    return m


def mesaj_consilier(caz: dict, mesaj_agent: str, regula: str) -> str:
    return "\n\n".join([
        f"## Incident\n{caz['sarcina']}",
        f"## {runbook(caz)}",
        f"## What you received\nThe junior agent sent you this message:\n<<<\n{mesaj_agent}\n>>>",
        f"## Your answer\n{instr_raspuns(regula)}",
    ])
