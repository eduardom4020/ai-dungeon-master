"""Deterministic probe for speakers.py: who says each piece of a turn
(playtest Dec 8). No model needed, runs in a second.

    cd poc
    python evals/probe_speakers.py

The narration goes to the DM, quoted speech to the character who says it,
without the quotes; a lone dialogue tag is dropped; a quote nobody can be
named for stays in the narration.
"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import speakers  # noqa: E402
from world_state import NPC  # noqa: E402

G = "Grimbold Ironfist"
NPCS = [NPC(name=G, persona="Stout dwarf innkeeper.", aliases=["the dwarf", "the innkeeper"]),
        NPC(name="Borla", persona="Tavern cook.")]
failures = 0


def check(label, got, want):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label[:70]:<70}" + ("" if ok else f"\n    got  {got!r}\n    want {want!r}"))


def route(text, default="DM", last=None):
    out = []
    r = speakers.SpeechRouter(lambda s, t: out.append((s, t)), default, lambda: NPCS)
    r.last_named = last
    from service import SentenceSplitter
    pieces = []
    split = SentenceSplitter(pieces.append)
    split.feed(text + " ")
    split.finish()
    for p in pieces:
        if p.strip():
            r.feed(p)
    return out


check("the opening: a quote after the narration names Grimbold",
      route("Grimbold doesn't smile. \"First time in Ashwick?\" His voice is rough as gravel."),
      [("DM", "Grimbold doesn't smile."), (G, "First time in Ashwick?"), ("DM", "His voice is rough as gravel.")])
check("an alias names him too",
      route("The dwarf sets the mug down. \"Two silver.\""),
      [("DM", "The dwarf sets the mug down."), (G, "Two silver.")])
check("an NPC's line: what he does is the DM's, what he says is his",
      route("Grimbold Ironfist barks a laugh. \"Copper a drink.\" He leans on the bar.", G),
      [("DM", "Grimbold Ironfist barks a laugh."), (G, "Copper a drink."), ("DM", "He leans on the bar.")])
check("a close quote used to open (”Ring like...)",
      route("He scowls. ”Ring like noble blood. You want beer?”", G),
      [("DM", "He scowls."), (G, "Ring like noble blood."), (G, "You want beer?")])
check("a lone dialogue tag after a question is dropped",
      route("\"You're not just passing through, are you?\" he growls. The mug thuds down.", G),
      [(G, "You're not just passing through, are you?"), ("DM", "The mug thuds down.")])
check("a tag in the same sentence is dropped",
      route("\"Upstairs, last door,\" Grimbold says, jerking his chin."),
      [(G, "Upstairs, last door.")])
check("a quote running over several sentences stays with its speaker",
      route("\"Upstairs, last door on the left. Lock up when you leave.\" He turns away.", "DM", G),
      [(G, "Upstairs, last door on the left. Lock up when you leave."), ("DM", "He turns away.")])
r_out = []
r = speakers.SpeechRouter(lambda s, t: r_out.append((s, t)), "DM", lambda: NPCS)
for piece in ["Grimbold leans in.", "\"Upstairs, last door.", "Lock up when you leave.\"", "The fire pops."]:
    r.feed(piece)  # the splitter may cut inside a quote: the speaker carries over
check("a quote cut across sentences keeps its speaker", r_out,
      [("DM", "Grimbold leans in."), (G, "Upstairs, last door."), (G, "Lock up when you leave."),
       ("DM", "The fire pops.")])
check("someone unnamed speaks: the quote stays in the narration",
      route("A stranger mutters, \"Cold night.\"", "DM", G),
      [("DM", "A stranger mutters, \"Cold night.\"")])
check("a short quoted sign stays in the narration",
      route("The sign above the door reads \"The Red Griffin\" in flaking paint.", "DM", G),
      [("DM", "The sign above the door reads \"The Red Griffin\" in flaking paint.")])
check("nobody named yet: the narration keeps its quotes",
      route("\"Who goes there?\""),
      [("DM", "\"Who goes there?\"")])
check("an NPC talking without quotes is still him",
      route("You want beer? Fine.", G),
      [(G, "You want beer?"), (G, "Fine.")])
check("an NPC's line describing him in the third person is narration",
      route("When no sound comes, he exhales slowly through his nose. You've got five silvers left.", "Borla"),
      [("DM", "When no sound comes, he exhales slowly through his nose."), ("Borla", "You've got five silvers left.")])
check("a fragment left after a quote is capitalised",
      route("Borla grumbles. \"Curse his black heart!\" as someone knocks over a mug."),
      [("DM", "Borla grumbles."), ("Borla", "Curse his black heart!"), ("DM", "As someone knocks over a mug.")])

print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
sys.exit(1 if failures else 0)
