"""The Secrets-leak test on a real, played session (milestone 1, phase 4).

probe_knowledge.py checks the rules with scripted sentences; this checks a
session played with the model, after the fact. From its saved state it
builds what the panels show (knowledge.payload) and checks that:

- no sentence of any wiki "## Secrets" section appears (4+ words);
- every name the panels show at the character's level was said in the
  story the character heard (the narration and the characters' lines,
  not /dm answers), or is common knowledge;
- every name shown at the player's level was said in the story or a /dm
  answer;
- no fact made up by the DM's worldbuilder appears.

    python poc/evals/leak_check.py <world id>/<session id>
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

import campaign  # noqa: E402
import knowledge  # noqa: E402
from world_graph import PLAYER_ID  # noqa: E402
from world_state import WorldState  # noqa: E402

failures = 0


def check(label, got, want):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label:70} -> {got!r}" + ("" if ok else f" (want {want!r})"))


ref = sys.argv[1] if len(sys.argv) > 1 else ""
if not ref or not campaign.session_path(ref).exists():
    raise SystemExit("usage: leak_check.py <world id>/<session id>")
world = WorldState.load(campaign.session_path(ref))
camp = campaign.load(world.campaign, world.session)
knowledge.prepare(world, camp)
k = knowledge.payload(world, camp)
g = world.graph

heard, told = [], []  # what the character heard; what the player was told out of character
for e in g.nodes("Event"):
    d = g.node(e)
    if "dm" in d:
        ooc = d.get("ooc") or str(d.get("player", "")).strip().lower().startswith("/dm")
        (told if ooc else heard).append(d["dm"])
heard_text = " ".join(heard).lower()
all_text = (heard_text + " " + " ".join(told)).lower()
shown = json.dumps(k, ensure_ascii=False).lower()

secrets = []
for p in camp.pages.values():
    for head, body in p.sections:
        if re.fullmatch(r"secrets?", head.strip(), re.I):
            secrets += [s.strip().rstrip(".") for s in re.split(r"(?<=[.!?])\s+", campaign.plain(body))
                        if len(s.split()) >= 4]
print(f"   {ref}: {len(heard)} turns heard, {len(told)} /dm answers, {len(k['glossary'])} glossary entries, "
      f"{len(secrets)} Secrets sentences in the wiki")
check("no Secrets sentence in the panels", [s for s in secrets if s.lower() in shown], [])
facts = [g.node(f)["text"] for f in g.nodes("Fact")]
check("no fact of the DM's worldbuilder in the panels", [f for f in facts if len(f) > 20 and f.lower() in shown], [])

unheard = []
for e in k["glossary"]:
    if e["level"] == "common" or e["kind"] in ("you", "world"):
        continue
    text = heard_text if e["level"] == "character" else all_text
    for name in [e["name"]] + list(e.get("names", [])):
        n = name.lower()
        if n.startswith(("a stranger", "a place", "a thing", "something")):
            continue
        # a full name may have been heard in parts ("Grimbold" + "Ironfist"):
        # each word of 4+ letters must have been heard
        words = [w for w in re.findall(r"[\w'’-]+", n) if len(w) >= 4 and w not in ("tavern", "the")]
        if n not in text and not all(w in text for w in words):
            unheard.append((e["level"], name))
check("every name shown was said in the story (or a /dm answer, for the player's)", unheard, [])
for e in k["glossary"]:
    print(f"     {e['level']:9} {e['kind']:7} {e['name']}")
print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
sys.exit(1 if failures else 0)
