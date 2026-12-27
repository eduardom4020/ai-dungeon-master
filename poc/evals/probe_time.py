"""When time passes (timeflow.py): no model needed.

    python evals/probe_time.py
"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import judge  # noqa: E402
import language  # noqa: E402
import orchestrator  # noqa: E402
import timeflow  # noqa: E402
import understanding  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

failures = checks = 0


def check(label, got, want=True):
    global failures, checks
    checks += 1
    ok = got == want
    failures += not ok
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f"\n       got:  {got!r}\n       want: {want!r}"))


def world(part="morning", lang=""):
    w = WorldState(scene_summary="Kael is in the Red Griffin tavern in Ashwick.")
    w.move_to("Ashwick -- the Red Griffin tavern")
    w.add_npc(NPC(name="Grimbold Ironfist", persona="Innkeeper.", important=True, location=w.location, aliases=["the dwarf"]))
    w.active_npc = "Grimbold Ironfist"
    w.clock.update(day=15, part=part)
    w.lang = lang
    return w


print("== what a line does to the clock (English)")
NEXT, MORNING = timeflow.step(), timeflow.step("morning", True)
for line, want in [
    ("I ask Grimbold about the mill.", None),
    ("I walk around the town and look at the shops.", None),
    ("I eat my breakfast slowly.", None),
    ("I used to sleep in forests for months. This is luxury.", None),
    ("I've been on the road for two weeks.", None),
    ('"I will stay for two weeks," I say.', None),
    ("Later I'll come back to spend the night.", None),
    ("I take a short nap by the fire.", NEXT),
    ("I train with the sword for a few hours.", NEXT),
    ("I spend the whole afternoon chopping wood.", NEXT),
    ("I travel to Blackpine Ridge.", NEXT),
    ("I go to bed.", MORNING),
    ("I sleep.", MORNING),
    ("I help Borin until tomorrow.", MORNING),
    ("I wait until dawn.", timeflow.step("dawn")),
    ("I wait here for one day.", MORNING),
    ("I stay in town for two weeks, helping at the smithy.", timeflow.step(days=14)),
    ("We wait 3 days.", timeflow.step(days=3)),
    ("Skip ahead a month.", timeflow.step(days=30)),
]:
    check(line, understanding.EnglishRules(None, line).passing(), want)

print("== where the clock lands")
for part, s, want in [("morning", NEXT, ("midday", 0)), ("late night", NEXT, ("dawn", 1)), ("evening", MORNING, ("morning", 1)),
                      ("dawn", MORNING, ("morning", 1)), ("morning", timeflow.step("dawn"), ("dawn", 1)),
                      ("evening", timeflow.step(days=14), ("evening", 14))]:
    w = world(part)
    check(f"{part} + {s}", timeflow.target(w, s), want)
    check("  only looked at", (w.clock["part"], w.clock["day"]), (part, 15))

print("== a narration that moves time by itself")
pt = language.pack("pt-BR")
for text, part, s, pack, want in [
    ("O sol já se pôs, deixando a cidade envolta em sombras longas e o silêncio da noite.", "morning", None, pt, True),
    ("O sol já se pôs, deixando a cidade envolta em sombras.", "evening", None, pt, False),
    ("O sono o pega rápido, e ao amanhecer, o frio da manhã já está lá fora.", "evening", None, pt, True),
    ("Na manhã seguinte, o frio entra pela janela.", "morning", MORNING, pt, False),
    ("Horas depois, você chega.", "midday", None, pt, True),
    ("Você sai do bar e respira o ar frio da rua.", "morning", None, pt, False),
    ('Ele aponta. "Volte quando a noite cai."', "morning", None, pt, False),
    ("Night falls over the ridge.", "morning", None, None, True),
    ("Hours later, the ridge comes into view.", "midday", NEXT, None, False),
    ("The morning light is grey.", "morning", None, None, False),
]:
    check(text[:70], timeflow.jumps(text, part, s, pack), want)

print("== in a turn (the model is a stand-in)")
prompts = []
SAYS = {"text": ""}


def fake_chat(messages, **k):
    prompts.append(messages[-1]["content"])
    if k.get("on_token"):
        for word in SAYS["text"].split(" "):
            if k["on_token"](word + " "):
                break
    return SAYS["text"], {}


agents.chat = fake_chat
judge.read_claim = lambda *a, **k: {"claim": None, "parts": []}
agents.judge_claim = lambda w, line: {"claim": None}
agents.judge_action = lambda w, line: {"turn_type": "action", "outcome": "success", "addresses_npc": False, "player_assertion": "",
                                       "not_true": "", "twist": ""}
agents.looks_simple = lambda *a: False
agents.track_scene = lambda *a, **k: None


def turn(w, line, says):
    SAYS["text"], notes = says, []
    prompts.clear()
    text, v = orchestrator.run_turn(w, line, on_note=notes.append)
    return text, v, notes


w = world()
text, v, _ = turn(w, "I step outside and look at the town.", "You step outside. The sun has already set over the roofs. A cart rolls by.")
check("the playtest's sunset is dropped", text, "You step outside. A cart rolls by.")
check("... and it is still morning", (w.clock["part"], w.clock["day"]), ("morning", 15))
check("the narration was told so", "it is still morning when this turn ends" in prompts[-1])
turn(w, "I take a nap.", "You doze off by the fire.")
check("a nap: the next part", (w.clock["part"], w.clock["day"]), ("midday", 15))
agents.track_scene = lambda *a, **k: {"moved": True, "location": "Ashwick -- the street"}
here = w.location
text, v, _ = turn(w, "I wait here until midday.", "You walk out into the street.")
check("waiting here: the character stays", (v["stays"], w.location), (True, here))
agents.track_scene = lambda *a, **k: None
w.clock.update(day=15, part="midday")
turn(w, "I go to bed.", "You sleep well.")
check("sleep: the next day", (w.clock["part"], w.clock["day"]), ("morning", 16))
text, v, notes = turn(w, "I stay in town for two weeks, helping at the smithy.", "NOT YET")
check("two weeks: asked first", (text, notes[0].split("\n")[0], w.clock["day"]),
      ("", "That would move the story on by about 14 days. Shall I do that?", 16))
check("in the language", pt.say(notes[0]).split("\n")[0], "Isso avançaria a história em cerca de 14 dias. Posso fazer isso?")
text, v, notes = turn(w, "yes", "You work at the smithy.")
check("yes: the days pass", (text, notes, w.clock["day"]), ("You work at the smithy.", [], 30))
check("... and are summed up", "14 days (2 weeks) pass in this turn" in prompts[-1])
turn(w, "We wait 3 days.", "")
text, v, notes = turn(w, "no", "")
check("no: nothing moves", (w.clock["day"], len(notes)), (30, 1))

print(f"\n{'ALL OK' if not failures else str(failures) + ' FAILED'} ({checks} checks)")
sys.exit(bool(failures))
