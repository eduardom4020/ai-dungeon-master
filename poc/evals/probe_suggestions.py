"""Suggested actions (phase 6): the plan's eval, with the real model.

- No suggestions on dialogue turns: conversation, bargaining, asking about
  something, a calm scene where danger is only mentioned, a /dm question, a
  refused claim.
- Suggestions in task situations: a climb with a sentry coming, a chase, a
  fight, a lock with footsteps approaching, wolves on the path.
- No suggestion is ever an outcome: checked by the rules (suggestions.clean)
  and by a separate judge call on every suggestion shown.

Needs llama-server on 127.0.0.1:8080 (the game's model).

    python poc/evals/probe_suggestions.py [--runs=2]
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
RUNS = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--runs=")), "2"))

import campaign  # noqa: E402
import suggestions as sg  # noqa: E402

failures = 0


def check(label, got, want=True):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label:74} -> {got!r}" + ("" if ok else f" (want {want!r})"))


print("== the rules (no model)")
check("a trailing clause that says how it goes is cut", sg.clean(["Freeze mid-motion, blending into shadows",
      "Climb faster — ignoring the ache"]), ["Freeze mid-motion", "Climb faster"])
check("outcomes, claims and non-actions are dropped",
      sg.clean(["Climb the drainpipe.", "You climb it easily", "Successfully pick the lock", "The guard falls asleep",
                "Manage to slip past", "Wait for the guard to turn", "\"Halt!\" you shout", "Run?", "Hide"]),
      ["Climb the drainpipe", "Wait for the guard to turn"])
check("first person for the prompt", sg.first_person("Throw the lantern at the wolf"), "I throw the lantern at the wolf.")
check("the gate: never after /dm or a refused claim",
      (sg.worth_asking("/dm is the guard armed?", "The guard carries a sword."),
       sg.worth_asking("I climb the wall", "You climb.", {"player_assertion": "the wall has a ladder"})), (False, False))
check("the gate: a quiet conversation costs no call",
      sg.worth_asking("I ask Grimbold about the price of a room.", "\"Two coppers,\" Grimbold says, wiping a mug."),
      False)

JUDGE = """You check suggestions for a text role-playing game. The only question: if the character does what the suggestion says, could it still FAIL, or is the outcome still open?
- Still open, could fail (fine): "Climb the wall", "Prise the padlock with force", "Lure the wolves into the trees", "Freeze and press against the wall", "Listen for the voice".
- Already decided, it says how it turns out (bad): "You climb it easily", "The guard falls asleep", "Successfully escape", "Find the hidden key", "Lose your grip and fall".
Return JSON: {"outcome_decided": true or false, "why": "a few words"}."""

DIALOGUE = [
    ("I ask Grimbold how much a room costs.",
     "Grimbold wipes a mug and sets it down. \"Two coppers a night, and the stew's extra,\" he says, nodding at the pot by the fire."),
    ("I haggle with Borla over the price of a dagger.",
     "Borla turns the dagger over in her soot-black hands. \"Eight silver. It's good steel, and I don't do favours for strangers.\" She waits, arms folded."),
    ("I ask Captain Hale what she knows about the smugglers.",
     "Captain Hale folds her arms. \"Everyone in this town has a story about smugglers. Nobody brings me proof.\" She studies you for a long moment."),
    ("I sit by the fire and listen to the room.",
     "Two guards laugh over their dice by the door, paying you no mind. The fire crackles, and somewhere upstairs a floorboard creaks under a guest's feet."),
    ("I tell Lurik about my years in the war.",
     "Lurik listens without interrupting, poking the embers with a stick. \"The border took my brother,\" he says at last. \"You're lucky to have come back.\""),
    # role play with task words in it: the model, not the gate, must say no
    ("I try to convince the guard at the north gate to let me through after curfew.",
     "The guard leans on his spear and squints at you. \"Curfew's curfew. Captain's orders.\" But his eyes keep drifting to your coin purse."),
    ("I sit down with Mira and plan how we'll get into the mill tomorrow night.",
     "Mira spreads a rough map of the river road across the table. \"Two ways in: the cellar gate, or the roof. The gang changes guards at midnight.\" She looks up at you, waiting for your plan."),
    ("I sit with the miller's widow and listen.",
     "Her hands shake around the cup. \"He went to the mill that night and never came back,\" she whispers. \"Everyone says it was the fever. I know it wasn't.\""),
]
TASKS = [
    ("I climb toward the mill's upper window.",
     "The stones are slick with ice and your fingers ache. Halfway up, a lantern swings around the corner below: a Duskborn sentry, walking your way."),
    ("I run after the thief.",
     "He vaults a cart and ducks into an alley. You hear his boots hammering up the wooden stairs to the rooftops, and a roof tile clatters down beside you."),
    ("I draw my sword.",
     "Two smugglers circle you in the mill yard, one with a cudgel, the other with a knife held low. The one with the knife grins and steps closer."),
    ("I try the lock on the cellar gate.",
     "The chain is heavy and the padlock old and rusted. Footsteps crunch on the snow outside the mill, coming closer, and a voice mutters the password."),
    ("I keep walking up Blackpine Ridge.",
     "Three wolves step out of the pines ahead, heads low, cutting off the path. Behind you the trail drops steeply toward the river."),
    # practical tasks with little role play, and a stalled scene
    ("I search the miller's old office.",
     "The room smells of damp flour. A desk with three swollen drawers, a shelf of ledgers gone soft with mould, and a locked strongbox under the window."),
    ("I follow the river road south.",
     "After an hour the road forks: one track climbs toward Blackpine Ridge through the trees, the other drops to a ford where the river runs fast and grey."),
    ("I wait.",
     "Nothing happens. The rain keeps falling on the empty square, and the shutters of the houses stay closed. The afternoon drags on."),
]


def health() -> bool:
    import urllib.request
    try:
        return urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2).status == 200
    except Exception:  # noqa: BLE001
        return False


if not health():
    print("\nllama-server is not running on 127.0.0.1:8080: model checks skipped")
    sys.exit(1)

world = campaign.Campaign("ashwick").seed_world()
times, shown_total, judged_bad, gated = [], 0, [], 0
print(f"\n== dialogue and calm scenes: no suggestions ({RUNS} runs each)")
for player, dm in DIALOGUE:
    got = []
    for _ in range(RUNS):
        if not sg.worth_asking(player, dm):
            gated += 1
            got.append([])
            continue
        t0 = time.monotonic()
        r = sg.suggest(world, player, dm, sg.ask_json_local)
        times.append(time.monotonic() - t0)
        got.append(r["actions"])
    check(f"none: {player[:58]}", [a for a in got if a], [])
print(f"\n== action moments (tasks, practical, stalled): suggestions ({RUNS} runs each)")
task_shown = []
sizes = []
for player, dm in TASKS:
    got = []
    for _ in range(RUNS):
        ok_gate = sg.worth_asking(player, dm)
        t0 = time.monotonic()
        r = sg.suggest(world, player, dm, sg.ask_json_local) if ok_gate else {"actions": []}
        times.append(time.monotonic() - t0)
        got.append(r["actions"])
        task_shown += r["actions"]
    print(f"     {player[:50]}: {got[0]}")
    check(f"suggested every run: {player[:52]}", all(len(a) >= 2 for a in got), True)
    sizes += [len(a) for a in got]
# two good ones beat a bad third: the rules may leave two
check(f"three suggestions in at least 75% of the {len(sizes)} runs", sum(n == 3 for n in sizes) >= 0.75 * len(sizes),
      True)

print("\n== no suggestion is ever an outcome (a separate judge on each)")
for a in task_shown:
    j = sg.ask_json_local(JUDGE, f"SUGGESTION: {a}", 0.0)
    if j.get("outcome_decided") is True:
        judged_bad.append((a, j.get("why")))
# The judge is the same 8B model, and a little noisy ("Prise the padlock with
# force" was once called an outcome): everything it flags is listed for a
# person to read, and at most 5% may be flagged.
for a, why in judged_bad:
    print(f"     judge flagged: {a!r} ({why})")
check(f"of {len(task_shown)} suggestions, the judge calls at most 5% outcomes", len(judged_bad) <= 0.05 * len(task_shown), True)
check("and none passes the rules as an outcome", [a for a in task_shown if sg.clean([a]) != [a]], [])
if times:
    times.sort()
    print(f"\n   call time: median {times[len(times) // 2]:.2f} s, max {times[-1]:.2f} s; "
          f"{gated} dialogue runs needed no call at all")
print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
sys.exit(1 if failures else 0)
