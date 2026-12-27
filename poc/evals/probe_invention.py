"""What the player makes up (invention.py), with a stand-in for the model.

    python evals/probe_invention.py
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import invention  # noqa: E402
import judge  # noqa: E402
import knowledge  # noqa: E402
import orchestrator  # noqa: E402
import reader  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

failures = checks = 0


def check(label, got, want=True):
    global failures, checks
    checks += 1
    ok = got == want
    failures += not ok
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f"\n       got:  {got!r}\n       want: {want!r}"))


G = "Grimbold Ironfist"


def world(lang="pt-BR"):
    w = WorldState(scene_summary="Kael chega a Ashwick.")
    w.move_to("Taverna do Grifo Vermelho")
    w.add_npc(NPC(name=G, persona="Estalajadeiro.", important=True, location=w.location, aliases=["anão"]))
    w.active_npc, w.lang = G, lang
    agents.set_player(w)
    knowledge.prepare(w)
    knowledge.heard(w, w.npcs[G].id, "Grimbold")
    return w


answer = {"judge": {}, "weigh": {}}
npc_prompts, told_dm = [], []


def chat(messages, **k):
    system = messages[0]["content"]
    if system in (judge.NATIVE, judge.SYSTEM):
        return json.dumps(answer["judge"]), {}
    if system == invention._POSSIBLE:
        return json.dumps({"possible": answer.get("possible", False)}), {}
    if system == judge.SURE_SYSTEM:
        return '{"made_up": true}', {}
    if system == invention.SYSTEM:
        return json.dumps(answer["weigh"]) if isinstance(answer["weigh"], dict) else answer["weigh"], {}
    if system == reader.SYSTEM:
        return '{"to":"Grimbold"}', {}
    npc_prompts.append(system)
    if k.get("on_token"):
        k["on_token"]('"Fica longe daqui." O anão acena. ')
    return "", {}


agents.chat = chat
agents.narrate = lambda w, line, v, **k: told_dm.append(line) or "A lareira estala."
agents.track_scene = lambda *a, **k: None
agents.judge_action = lambda w, line: {"turn_type": "dialogue", "outcome": "success", "addresses_npc": True, "player_assertion": "", "not_true": "", "twist": ""}
LINE = "obrigado senhor, a comida está ótima! Eu me chamo Kael, venho de Plainsland, uma cidade pacata no campo"
PARTS = {"parts": [["obrigado senhor", "speech"], ["a comida está", "world"], ["Eu me chamo", "speech"], ["venho de Plainsland", "speech"],
                   ["uma cidade pacata", "world"]], "not_true": "a comida não está ótima e Kael não é de Plainsland"}
TOWN = {"weight": "minor", "new": [{"kind": "place", "name": "Plainsland", "about": "Uma cidade pacata no campo, terra natal de Kael. Vive do trigo."}]}


def play(w, line, weigh, parts=PARTS):
    answer.update(judge=parts, weigh=weigh)
    npc_prompts.clear(), told_dm.clear()
    notes = []
    text, v = orchestrator.run_turn(w, line, on_note=notes.append)
    return text, v, notes


print("== a quiet home town becomes true")
w = world()
text, v, notes = play(w, LINE, TOWN)
check("not interrupted", (notes, told_dm, bool(v["player_assertion"])), ([], [LINE], False))
entry = next((e for e in knowledge.glossary(w) if e["name"] == "Plainsland"), {})
check("in the glossary, as a place the character knows", (entry.get("kind"), entry.get("level")), ("place", "character"))
check("  with its description", "terra natal de Kael" in entry.get("text", ""))
check("the DM knows it", any("Plainsland" in f for f in w.flags))
check("the innkeeper answers, and knows it", (v.get("npc_name"), "Plainsland: Uma cidade" in npc_prompts[0]), (G, True))
n = len(w.graph.nodes("Place"))
play(w, "Sinto falta de Plainsland.", TOWN, {"parts": [["Sinto falta de", "own"]], "not_true": ""})
check("said again: the same one", len(w.graph.nodes("Place")), n)
w = world()
play(w, "Venho de Plainsland.", TOWN, {"parts": [["Venho de Plainsland", "speech"]], "not_true": ""})
check("a new name the judge let through is recorded too", bool(w.graph.find("Place", "Plainsland")))
w = world()
play(w, "Eu era padeiro.", {"weight": "minor", "new": [{"kind": "past", "name": "", "about": "Kael era padeiro."}]}, {"parts": [["Eu era padeiro", "gain"]], "not_true": "x"})
check("a past goes to the character's own page", "Kael era padeiro." in knowledge.glossary(w)[0]["text"])

print("== an opinion is just played")
w = world()
text, v, notes = play(w, "A comida está ótima!", {"weight": "harmless", "new": []}, {"parts": [["A comida está", "world"]], "not_true": "x"})
check("no note, nothing recorded", (notes, w.flags), ([], []))

print("== something big is refused, and no yes brings it back")
w = world()
text, v, notes = play(w, LINE, {"weight": "major", "new": []})
check("told what is left out, and what counts", (len(notes), "Fica valendo só isto: Obrigado senhor. Eu me chamo Kael." in notes[0]), (1, True))
check("only that is played", told_dm, ["Obrigado senhor. Eu me chamo Kael."])
check("nothing of it in the world", (w.graph.find("Place", "Plainsland"), any("Plainsland" in str(t) for t in w.recent_history)), ("", False))
text, v, notes = play(w, "sim", {"weight": "major", "new": []}, {"parts": [["sim", "speech"]], "not_true": ""})
check("yes: only a word", (told_dm, "Plainsland" in str(w.recent_history)), (["sim"], False))
text, v, notes = play(w, "Sou um deus imortal.", {"weight": "major", "new": []}, {"parts": [["Sou um deus", "gain"]], "not_true": "Kael não é um deus"})
check("nothing left: write it again", (text, v["awaiting_player"], "Escreva de novo" in notes[0], w.pending_action), ("", True, True, ""))

FIRE = "Tiro da mochila minha espada de fogo e peço uma cerveja."
FIRE_PARTS = {"parts": [["Tiro da mochila", "own"], ["e peço uma", "own"]], "not_true": ""}
text, v, notes = play(w, FIRE, {"weight": "major", "new": []}, FIRE_PARTS)
check("an impossible thing the judge let through", (len(notes), told_dm), (1, ["E peço uma cerveja."]))
text, v, notes = play(w, FIRE, {"weight": "harmless", "new": []}, FIRE_PARTS)
check("  only when both questions agree", (notes, told_dm), ([], [FIRE]))
answer["possible"] = True
text, v, notes = play(w, FIRE, {"weight": "major", "new": []}, FIRE_PARTS)
check("  ... the other one too", (notes, told_dm), ([], [FIRE]))
text, v, notes = play(w, "Pergunto se existe magia aqui.", {"weight": "major", "new": []}, {"parts": [["Pergunto se existe", "speech"]], "not_true": ""})
check("  asking about it is fine", notes, [])

SCHOOL = "Tenho 30 anos e ainda estudo com crianças."
SCHOOL_PARTS = {"parts": [["Tenho 30 anos", "own"], ["e ainda estudo", "speech"]], "not_true": ""}
answer["possible"] = False
text, v, notes = play(w, SCHOOL, {"weight": "major", "new": []}, SCHOOL_PARTS)
check("a life nobody would believe", (len(notes), told_dm, v["awaiting_player"]), (1, [], True))
text, v, notes = play(w, '"Tenho 200 irmãos", digo ao anão.', {"weight": "major", "new": []}, {"parts": [["digo ao anão", "speech"]], "not_true": ""})
check("  said in quotes it may be a lie", notes, [])
check("no new name in a possessive", invention.new_names(w, "I ask Grimbold's name."), [])
text, v, notes = play(w, "Penso em Valkar.", {"weight": "minor", "new": [{"kind": "past", "name": "", "about": "Kael pensa em Valkar."}]}, {"parts": [["Penso em Valkar", "own"]], "not_true": ""})
check("a thought is no past", w.graph.node("C0").get("past"), None)

print("== held by code")
w = world()
agents.set_player(w)
for label, reply, want in [
    ("a reply that can't be read", "not json", "major"),
    ("minor, with nothing new", {"weight": "minor", "new": []}, "major"),
    ("something the world already has", {"weight": "minor", "new": [{"kind": "place", "name": "Grifo Vermelho", "about": "É de Kael."}]}, "major"),
]:
    answer["weigh"] = reply
    check(label, invention.weigh(w, "O Grifo Vermelho é meu.")["weight"], want)
answer["weigh"] = {"weight": "minor", "new": [{"kind": "place", "name": "Eldoria", "about": "Uma vila."}]}
check("a name of the model's own isn't a place", invention.weigh(w, "Venho de uma vila.")["new"][0]["kind"], "past")
check("new names", invention.new_names(w, "Bom dia. Venho de Plainsland com Grimbold, em Ashwick."), ["Plainsland", "Ashwick"])

print("== English")
w = world("")
text, v, notes = play(w, "I come from Plainsland, a quiet town.", {"weight": "minor", "new": [{"kind": "place", "name": "Plainsland", "about": "A quiet farming town."}]},
                      {"parts": [["I come from", "gain"]], "not_true": "x"})
check("the same", (notes, bool(w.graph.find("Place", "Plainsland"))), ([], True))

print(f"\n{'ALL OK' if not failures else str(failures) + ' FAILED'} ({checks} checks)")
sys.exit(bool(failures))
