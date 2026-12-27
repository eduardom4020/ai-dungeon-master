"""What the character knows (knowledge.py) and the Secrets-leak test
(milestone 1, phase 4), through the real game service code (service.Game)
with scripted sentences instead of the model: no model is needed.

A copy of the Ashwick sample is used, with a hidden character added who is
named only in a page's Secrets section. A session is played: the opening,
a turn where a stranger speaks before anyone says his name, the DM's tracker
creating someone after the narration, a /dm question, notes, and a resume.
Then everything the panels, the speaker names and the links would show is
searched for anything the character hasn't learned:

- no sentence of any "## Secrets" section, and none of its words that
  matter ("red heron", the hidden character);
- nothing from the DM's side of the wiki (Vexin's page, the campaign page);
- no fact made up by the DM's worldbuilder;
- no name before somebody says it aloud: one that only the narration gave is
  the player's, not the character's;
- no link to anything unknown, or by a name that wasn't heard.

    python poc/evals/probe_knowledge.py [--dump=<messages.json>]

--dump writes what the client was sent in the first session (for the
Godot client's --demo-panels --replay=<messages.json>).
"""
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TMP = Path(tempfile.mkdtemp(prefix="adm-knowledge-"))
shutil.copytree(REPO / "campaigns" / "ashwick", TMP / "samples" / "ashwick", ignore=shutil.ignore_patterns("audio", ".chroma"))
WIKI = TMP / "samples" / "ashwick" / "wiki"
# a hidden character, named only in the old mill's Secrets
(WIKI / "morwen.md").write_text("""---
type: character
name: Morwen Vale
at: old-mill
persona: The miller's widow, who poisoned him and now hides the Duskborn's ledger.
---
# Morwen Vale

The miller's widow. She lives alone past the river road and is rarely seen in town.
""", encoding="utf-8")
mill = (WIKI / "old-mill.md").read_text(encoding="utf-8")
(WIKI / "old-mill.md").write_text(mill.rstrip() + " [Morwen Vale](morwen.md) poisoned the miller with "
                                  "river hemlock and keeps the gang's ledger under the millstone.\n", encoding="utf-8")
os.environ["ADM_DATA_DIR"] = str(TMP / "data")
os.environ["ADM_SAMPLES_DIR"] = str(TMP / "samples")
os.environ["ADM_STYLIST"] = "0"

sys.path.insert(0, str(REPO / "poc"))
sys.stdout.reconfigure(encoding="utf-8")
DUMP = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--dump=")), "")
sys.argv = sys.argv[:1]

import campaign  # noqa: E402
import knowledge  # noqa: E402
import service  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

failures = 0


def check(label, got, want=True):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label:78} -> {got!r}" + ("" if ok else f" (want {want!r})"))


class FakeConn:
    def __init__(self):
        self.sent = []

    def send(self, data):
        if isinstance(data, str):
            self.sent.append(json.loads(data))


def shown(msg) -> list:
    """Every string the player can see from one message: the panels, the
    names above bubbles, the text under links. (Sentence text is the
    narration itself; "speaker" is the protocol's key, never shown.)"""
    out = []

    def walk(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ("id", "entry", "place_entry", "from", "to", "kind", "level", "rel", "type", "turn"):
                    walk(v, k)
        elif isinstance(x, list):
            for v in x:
                walk(v, key)
        elif isinstance(x, str):
            out.append(x)

    if msg["type"] == "knowledge":
        walk({k: v for k, v in msg.items() if k != "type"})
    elif msg["type"] == "sentence":
        out.append(msg.get("label", ""))
        out += [msg["text"][lk["start"]:lk["end"]] for lk in msg.get("links", [])]
    elif msg["type"] == "opened":
        for it in msg.get("history", []):
            out.append(it.get("label", ""))
            for s in it.get("sentences", []):
                out += [s["text"][lk["start"]:lk["end"]] for lk in s.get("links", [])]
    return [s for s in out if s]


def secret_phrases(camp) -> list:
    """Sentences (4+ words) of every Secrets section, plus the DM-side texts."""
    out = []
    for p in camp.pages.values():
        for head, body in p.sections:
            if re.fullmatch(r"secrets?", head.strip(), re.I):
                for s in re.split(r"(?<=[.!?])\s+", campaign.plain(body)):
                    if len(s.split()) >= 4:
                        out.append(s.strip().rstrip("."))
    return out


def leaks(msgs, needles) -> list:
    text = "\n".join(s for m in msgs for s in shown(m)).lower()
    return [n for n in needles if n.lower() in text]


try:
    world, ref = campaign.start_session("ashwick")
    camp = campaign.load("ashwick", world.session)
    SECRETS = secret_phrases(camp)
    print("   Secrets sentences in the wiki:", len(SECRETS))
    VEXIN_PAGE = "Leader of the Duskborn"
    CAMPAIGN_PAGE = "move stolen iron and salt through"
    FACT = "Morwen Vale poisoned the miller with river hemlock"
    HIDDEN = ["Morwen", "red heron", "Duskborn", "hemlock", "millstone", VEXIN_PAGE, CAMPAIGN_PAGE, FACT] + SECRETS

    # the opening, as the DM would play it (no model: the text is given)
    world.log("The session began.", [n.name for n in world.present_npcs()])
    world.log("Kael met Vexin, who sat by the back door.", [])
    world.add_fact(FACT)  # the worldbuilder's own lore: the DM's, not the character's
    world.add_turn("(the session begins)", "Snow at the north gate. Inside the Red Griffin, Grimbold Ironfist "
                   "wipes the bar. By the back door sits the man in the black coat.")
    world.save(campaign.session_path(ref))

    conn = FakeConn()
    game = service.Game(conn, voice_enabled=False)
    game.open(WorldState.load(campaign.session_path(ref)), ref)
    world = game.world
    kinds = [m["type"] for m in conn.sent]
    check("opening a session sends the panels' knowledge", kinds[:2], ["opened", "knowledge"])
    k = conn.sent[1]
    by_name = {e["name"]: e for e in k["glossary"]}
    dwarf = by_name.get("The dwarf", {})
    check("the innkeeper the narration named: the character only sees a dwarf", dwarf.get("level"), "character")
    check("  his name is for the player only", dwarf.get("player_name"), "Grimbold Ironfist")
    check("  the stranger, by what he was called", "The man in the black coat" in by_name)
    check("  the place the character is in, as the place he's in",
          by_name.get("The Red Griffin tavern", {}).get("status"), ["You are here."])
    check("  common knowledge: the town and the war from his own backstory",
          (by_name.get("Ashwick", {}).get("level"), by_name.get("The Border War", {}).get("level")),
          ("common", "common"))
    check("  and nothing else of the wiki's", sorted(by_name), sorted(
        ["Kael", "The dwarf", "The man in the black coat", "The Red Griffin tavern", "Ashwick",
         "The Border War"]))
    check("the timeline doesn't name a man the character hasn't heard named",
          [t["text"] for t in k["timeline"]][-1], "Kael met the man in the black coat, who sat by the back door.")
    check("nothing hidden is shown after the opening", leaks(conn.sent, HIDDEN + ["Vexin"]), [])
    hist = conn.sent[0]["history"]
    lk = hist[0]["sentences"][1]["links"] if len(hist[0]["sentences"]) > 1 else []
    check("history comes with its links", [hist[0]["sentences"][1]["text"][x["start"]:x["end"]] for x in lk],
          ["the Red Griffin"])

    # names: what the player's line may use, and how people are written
    G = world.npcs["Grimbold Ironfist"]
    check("called by a name he never gave: he will wonder", knowledge.names_used(world, 'I say: "Good morning, Grimbold."'),
          [(G.id, "Grimbold", "player", True)])
    check("  without quotes too", knowledge.names_used(world, "Good morning, Grimbold"), [(G.id, "Grimbold", "player", True)])
    check("  only meant: allowed", knowledge.names_used(world, "I ask Grimbold for an ale."), [(G.id, "Grimbold", "player", False)])
    check("a name nobody ever gave", [x[1:] for x in knowledge.names_used(world, "I ask the dwarf where Lurik is.")], [("Lurik", "", False)])
    check("a known place is no problem", knowledge.names_used(world, "I walk around Ashwick, past the Red Griffin."), [])
    check("his action doesn't give the name away", knowledge.unnamed(world, "Grimbold Ironfist wipes the bar. "), "The dwarf wipes the bar. ")
    check("  nor does the DM get to use it", knowledge.nameless(world).get("Grimbold Ironfist"), "the dwarf")
    import orchestrator  # noqa: E402
    notes = []
    text, verdict = orchestrator.run_turn(world, "I ask the dwarf where Lurik is.", on_note=notes.append)
    check("  it is not played", (text, verdict["awaiting_player"], notes[0].split(".")[0]), ("", True, 'Kael hasn\'t heard the name "Lurik" yet'))
    import agents  # noqa: E402
    check("the innkeeper is told to wonder", "never told Kael your name" in agents.npc_view_of_turn("Hi, Grimbold", {"called_by_name": "Grimbold"}))

    # a turn: a stranger speaks before anyone says his name
    conn.sent.clear()
    game._begin()
    game._sentence("DM", "Grimbold slides a mug over and nods at the back door.", "")
    game._sentence("DM", "Grimbold leans closer, keeping his voice down.", "")
    s1, s2 = [m for m in conn.sent if m["type"] == "sentence"][:2]
    check("a name only the narration gave isn't linked", [s1["text"][x["start"]:x["end"]] for x in s1["links"]],
          [])
    game._sentence("Vexin", "\"Ask Grimbold Ironfist, he knows me.\"", "")
    game._sentence("DM", "Grimbold slides a mug over. Grimbold nods.", "")
    s1 = [m for m in conn.sent if m["type"] == "sentence"][-1]
    check("somebody says it aloud: now it links, at its first mention", [s1["text"][x["start"]:x["end"]] for x in s1["links"]], ["Grimbold"])
    check("  and he has his name", (knowledge.display_name(world, G.id), knowledge.unnamed(world, "Grimbold nods.")), ("Grimbold Ironfist", "Grimbold nods."))
    game._sentence("Vexin", "\"Looking for work, soldier?\"", "")
    v = [m for m in conn.sent if m["type"] == "sentence"][-1]
    vid = world.npcs["Vexin"].id
    check("the stranger's bubbles are named by what the character knows", (v["label"], v["entry"]),
          ("The man in the black coat", vid))
    check("  still no 'Vexin' anywhere the player can see", leaks(conn.sent, ["Vexin"]), [])
    n_before = len(conn.sent)
    game._sentence("DM", "He says his name is Vexin, and offers a coin for your time.", "")
    after = conn.sent[n_before:]
    s3 = after[0]
    check("once the name is said, it links", [s3["text"][x["start"]:x["end"]] for x in s3["links"]], ["Vexin"])
    check("  and the panels are told at once", [m["type"] for m in after][:2], ["sentence", "knowledge"])
    check("  his entry takes the name", after[1]["labels"].get(vid), "Vexin")
    game._sentence("Vexin", "\"Think about it.\"", "")
    check("  and his next bubbles too", conn.sent[-1]["label"], "Vexin")
    game._sentence("DM", "An old fisherman, Pedro, coughs in the corner by the fire.", "")
    pedro_msg = conn.sent[-1]["msg"]
    check("someone not in the world yet isn't linked", conn.sent[-1]["links"], [])
    # the DM's tracker creates him after the narration (agents.py)
    world.add_npc(NPC(name="Old Pedro", persona="An old fisherman coughing by the fire.", location=world.location))
    world.log("Kael met Old Pedro, who coughed by the fire.", ["Old Pedro"])
    world.add_turn("I sit at the bar.", "Vexin: \"Looking for work, soldier?\" \"Think about it.\"\n"
                   "Grimbold slides a mug over. He says his name is Vexin.")  # as orchestrator.py does
    game._done("(turn text)")
    late = [m for m in conn.sent if m["type"] == "links"]
    check("the tracker's new character, named only by the narration: no link gives him away",
          [m for m in late if m["msg"] == pedro_msg], [])
    k2 = [m for m in conn.sent if m["type"] == "knowledge"][-1]
    pedro = next(e for e in k2["glossary"] if e["id"] == world.npcs["Old Pedro"].id)
    check("  his glossary entry: a stranger to the character, Pedro to the player", (pedro["name"], pedro["player_name"]), ("A stranger", "Pedro"))
    check("  the entry says where the character saw him",
          next(e for e in k2["glossary"] if e["id"] == world.npcs["Old Pedro"].id)["status"], ["Here with you."])
    check("every link of the turn points at an entry the character can see",
          all(lk["entry"] in {e["id"] for e in k2["glossary"] if e["level"] != "player"}
              for m in conn.sent if m["type"] in ("sentence", "links") for lk in m["links"]))
    edges = {(e["from"], e["to"], e["rel"]) for e in k2["graph"]["edges"]}
    check("What I know: the stranger seen at the tavern",
          (vid, world.graph.target("C0", "AT"), "seen at") in edges)
    check("  never the wiki's own links (Vexin -> the Duskborn's page)",
          any(e["rel"] == "LINKS_TO" for e in k2["graph"]["edges"]), False)

    # a scene's props (the tracker's): in the glossary's Things, never underlined
    world.add_item("bar stool", place=world.location, by="tracker")
    knowledge.observe(world, "You pull a bar stool closer to the fire.", turn=2)
    check("a prop the tracker noted is known, but not a link",
          (any(e["name"] == "Bar stool" for e in knowledge.glossary(world, game.camp)),
           knowledge.links(world, "The bar stool creaks.")), (True, []))
    stool = next(i for i in world.graph.nodes("Item") if world.graph.node(i).get("name") == "bar stool")
    world.graph.add_edge("C0", "HAS", stool, by="test")
    check("  until the character carries it", [x["entry"] for x in knowledge.links(world, "The bar stool creaks.")],
          [stool])
    world.graph.remove_edge("C0", "HAS", stool)

    # a /dm question: what the PLAYER learns, not the character
    conn.sent.clear()
    game.ooc = True
    game._begin()
    game._sentence("DM", "The Watch keeps order in Ashwick with too few guards.", "")
    o = conn.sent[-2] if conn.sent[-1]["type"] == "knowledge" else conn.sent[-1]
    game.ooc = False
    game._done("(ooc)")
    k3 = [m for m in conn.sent if m["type"] == "knowledge"][-1]
    watch = next((e for e in k3["glossary"] if e["name"] == "The Watch"), {})
    check("an answer out of character: the player knows it, the character doesn't", watch.get("level"), "player")
    check("  its links can point at what only the player knows",
          [o["text"][x["start"]:x["end"]] for x in o["links"]], ["The Watch", "Ashwick"])
    gw = next(x for x in k3["graph"]["nodes"] if x["name"] == "The Watch")
    check("  drawn as the player's knowledge in What I know", gw["level"], "player")

    # notes and a resume
    game.save_notes("Ask Grimbold about the coin.\nWho is Vexin?")
    world.save(game.path)
    conn2 = FakeConn()
    game2 = service.Game(conn2, voice_enabled=False)
    game2.open(WorldState.load(campaign.session_path(ref)), ref)
    check("notes are saved with the session", conn2.sent[0]["notes"], "Ask Grimbold about the coin.\nWho is Vexin?")
    hv = [it for it in conn2.sent[0]["history"] if it.get("speaker") == "Vexin"]
    check("a resumed session names him as the character knows him now", [it.get("label") for it in hv][:1],
          ["Vexin"])

    # the leak test, over everything sent in this session
    everything = [m for c in (conn, conn2) for m in c.sent]
    if DUMP:
        Path(DUMP).write_text(json.dumps([conn2.sent[0], conn2.sent[1]], ensure_ascii=False, indent=1),
                              encoding="utf-8")
        print("   wrote", DUMP)
    check("SECRETS-LEAK TEST: nothing hidden in the panels, names or links",
          leaks(everything, HIDDEN), [])
    gl = knowledge.glossary(game2.world, game2.camp)
    check("  the hidden character has no entry, though her page exists",
          [e["name"] for e in gl if "Morwen" in e["name"]], [])
    mill = next(n for n in game2.world.graph.nodes("Place") if game2.world.graph.node(n).get("wiki") == "old-mill")
    check("  the old mill (never mentioned) can't be linked",
          knowledge.links(game2.world, "They went to the old mill.", "player"), [])
    check("  and its Secrets never reach a glossary text, even once it is known",
          (knowledge.observe(game2.world, "Lurik points south: the old mill.", turn=9),
           leaks([knowledge.payload(game2.world, game2.camp)], HIDDEN))[1], [])
except Exception:
    import traceback
    traceback.print_exc()
    failures += 1
finally:
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
    sys.exit(1 if failures else 0)
