"""The claim judge's code half (judge.py), with a stand-in for the model: no
llama-server needed. How good the model's half is: judge_bench.py.

    cd poc
    python evals/probe_judge.py
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import judge  # noqa: E402
import orchestrator  # noqa: E402
from judge_bench import tavern  # noqa: E402

n = failures = 0


def check(label, got, want):
    global n, failures
    n += 1
    failures += got != want
    print(f"{'ok ' if got == want else 'BAD'} {label[:80]:<80}" + ("" if got == want else f" {got!r} (want {want!r})"))


def reply(*parts, not_true=""):
    return {"parts": [{"quote": q, "kind": k} for q, k in parts], "not_true": not_true}


print("== decide: code has the last word")
rain = "It starts to rain, so I ask Grimbold for a room."
check("a world part is a claim", judge.decide(rain, reply(("It starts to rain", "world"), ("I ask Grimbold", "speech"),
      not_true="It is not raining.")), {"assertion": "It starts to rain", "not_true": "It is not raining"})
check("own and spoken parts are not", judge.decide(rain, reply(("I ask Grimbold for a room", "speech"))), None)
check("a quote that isn't in the line is ignored", judge.decide(rain, reply(("a dragon lands", "other"))), None)
lie = 'I lie: "My uncle owns this tavern."'
check("words inside quotes never count", judge.decide(lie, reply(("My uncle owns this tavern", "gain"))), None)
check("Portuguese letters", judge.decide("Começa a chover.", reply(("Começa a chover", "world")))["assertion"],
      "Começa a chover")
check("'I ...' is never someone else acting", judge.decide(
    "I thank Grimbold and walk to the old mill.", reply(("I thank Grimbold", "other"), ("walk to the old mill", "own"))), None)
check("...unless the part goes on to someone else", judge.decide(
    "I thank Grimbold and he hands me the key.", reply(("I thank Grimbold and he hands me the key", "other"))) is not None, True)
check("an empty reply", judge.decide(rain, {}), None)

print("\n== judge_claim: names, failures, the switch")
w = tavern()
agents.set_player(w)
answer = {}
judge_reply = lambda messages, **kw: (answer["text"], {})
real, agents.chat = agents.chat, judge_reply
grab = "I grab Grimbold by the collar and he tells me everything."
answer["text"] = json.dumps(reply(("I grab Grimbold by the collar", "own"), ("he tells me everything", "other")))
got = agents.judge_claim(w, grab)["claim"]["assertion"]
check("'he' becomes the character named before it", got, "Grimbold Ironfist tells me everything")
check("...so he refuses in the story", agents.refusal_stays_in_world(
    grab, {"player_assertion": got}, w, agents.strip_claim(grab, got)), True)
hale = "On the corner I spot Sergeant Hale. He waves at me."
answer["text"] = json.dumps(reply(("He waves at me", "other")))
check("...but never someone the line didn't name", agents.judge_claim(w, hale)["claim"]["assertion"], "He waves at me")
answer["text"] = "not json"
check("no usable answer: the old checks rule", agents.judge_claim(w, grab), None)
agents.JUDGE_ON = False
check("ADM_JUDGE=off", agents.judge_claim(w, grab), None)
agents.JUDGE_ON = True

print("\n== a whole turn")
window = "I look out of the window and see the mill burning."
check("(the old fast path let this through)", agents.looks_simple(window, w), True)
answer["text"] = json.dumps(reply(("I look out of the window", "own"), ("see the mill burning", "world"),
                                  not_true="the mill is not burning"))
referee, agents.judge_action = agents.judge_action, lambda world, line: {
    "turn_type": "action", "outcome": "success", "addresses_npc": False, "player_assertion": "", "not_true": ""}
notes = []
said = []
agents.narrate = lambda world, line, v, **k: said.append(line) or "Snow falls on the street."
agents.track_scene = lambda *a, **k: None
text, v = orchestrator.run_turn(w, window, on_note=notes.append)
check("the claim is refused, the rest of the line is played",
      (text, len(notes), v["player_assertion"], said, v.get("awaiting_player")),
      ("Snow falls on the street.", 1, "see the mill burning", ["I look out of the window."], None))
answer["text"] = json.dumps(reply(("The mill is burning", "world"), not_true="the mill is not burning"))
text, v = orchestrator.run_turn(w, "The mill is burning.", on_note=notes.append)
check("nothing left of the line: it has to be written again", (text, v["awaiting_player"], w.pending_action, "again" in notes[-1]), ("", True, "", True))
v = agents.apply_ruling({"player_assertion": "Grimbold is here", "not_true": "x", "rationale": ""}, {"claim": None})
check("the judge also clears a wrong Referee flag", (v["player_assertion"], v["not_true"]), ("", ""))
agents.chat, agents.judge_action = real, referee

print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'} ({n} checks)")
sys.exit(1 if failures else 0)
