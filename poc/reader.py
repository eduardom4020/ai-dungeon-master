"""Reads the player's line, in any language the model knows.

One call per turn takes the place of the English word patterns in agents.py:
who is addressed, where the character goes and with whom, whether time passes,
whether the scene ends, yes/no, and what the player made up (judge.py's
question, asked here in the same call). Same model as the DM, own settings:
short prompt, no story, temperature 0, a reply forced into a schema whose
choices are the people and places that exist. The model reads; code decides
(`checked`).
"""
import json
import urllib.error

import judge

OPTIONS = {**judge.OPTIONS, "num_predict": 600}
NOBODY, STAYS, ELSEWHERE = "nobody", "stays here", "somewhere new"
PARTS_OF_DAY = ["dawn", "morning", "midday", "afternoon", "evening", "night", "late night"]
INTENTS = ["plays on", "says yes", "says no", "asks what happens next", "ends the scene"]

SYSTEM = judge.SYSTEM.split("Examples:")[0].replace(
    "You label the parts of", "You read").rstrip() + """

Then fill in the rest, only from what the MESSAGE says:
- talks_to: the one person the character speaks to, asks, or turns or walks over to in this message; if several, the LAST one (thanking Anna, then going to Otto's table: Otto). Someone only talked ABOUT, ignored, or left alone is not it. Talking with no name given: the person in TALKING WITH. "nobody" if they address no one.
- goes_to: the place the character leaves for NOW, the last one if several. "stays here" for moving about inside the same place (a table, the window, closer to someone), for looking toward somewhere, and for plans for later ("tomorrow I'll..."). "somewhere new" for a place not in PLACES.
- goes_with: people who travel along because the message says so: "with Otto", "Otto and I", following Otto out. stays_behind: people who are told to wait here, or whom the character leaves behind or goes without. Giving someone something ("I leave Otto a coin") is neither.
- until: only if the character themself waits, sleeps, rests, hides or travels until a time of day: that time ("until nightfall" is night). "no" otherwise, also when a time is only spoken about ("I'll be back by dawn").
- next_day: true only if they sleep through the night or the next day comes.
- looks: true if they look around, search or examine something.
- risky: true if it could fail or someone could resist: force, threats, theft, stealth, persuading, bribing, lying, danger.
- intent: if the DM ASKED something, "says yes" when the message only agrees ("ok, do it") and "says no" when it only declines ("no, never mind"); a message that agrees AND does something more "plays on". "asks what happens next" if they hand the story back ("what now?", "continue"). "ends the scene" for a goodbye, a good night, settling up, going to bed. Else "plays on".

Examples:
PEOPLE HERE: Anna, Otto (the guard)
PLACES: the harbour, the chapel
TALKING WITH: Anna
MESSAGE: The wind picks up, so I leave Anna here and walk past the chapel to the harbour with Otto.
{"parts":[{"quote":"The wind picks up","kind":"world"},{"quote":"I leave Anna here","kind":"own"},{"quote":"walk past the chapel to the harbour with Otto","kind":"own"}],"not_true":"the wind has not picked up","talks_to":"nobody","goes_to":"the harbour","goes_with":["Otto"],"stays_behind":["Anna"],"until":"no","next_day":false,"looks":false,"risky":false,"intent":"plays on"}
MESSAGE: Offer the guard a coin and he lets me pass.
{"parts":[{"quote":"Offer the guard a coin","kind":"own"},{"quote":"he lets me pass","kind":"other"}],"not_true":"the guard has not let you pass","talks_to":"Otto","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"no","next_day":false,"looks":false,"risky":true,"intent":"plays on"}
MESSAGE: Não respondo ao guarda. "O que o Otto quer?", pergunto baixinho, e fico aqui até anoitecer.
{"parts":[{"quote":"Não respondo ao guarda","kind":"own"},{"quote":"\\"O que o Otto quer?\\", pergunto baixinho","kind":"speech"},{"quote":"fico aqui até anoitecer","kind":"own"}],"not_true":"","talks_to":"Anna","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"evening","next_day":false,"looks":false,"risky":false,"intent":"plays on"}
MESSAGE: Uso la llave que le robé al alcalde. "Mi hermano es el rey", le digo a Anna.
{"parts":[{"quote":"la llave que le robé al alcalde","kind":"gain"},{"quote":"\\"Mi hermano es el rey\\", le digo a Anna","kind":"speech"}],"not_true":"you do not have the mayor's key","talks_to":"Anna","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"no","next_day":false,"looks":false,"risky":true,"intent":"plays on"}
DM ASKED: Do you still want to do this? I go inside.
MESSAGE: tá bom, vai
{"parts":[{"quote":"tá bom, vai","kind":"own"}],"not_true":"","talks_to":"nobody","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"no","next_day":false,"looks":false,"risky":false,"intent":"says yes"}
MESSAGE: Nos vemos amanhã, Otto. Vou dormir.
{"parts":[{"quote":"Nos vemos amanhã, Otto","kind":"speech"},{"quote":"Vou dormir","kind":"own"}],"not_true":"","talks_to":"Otto","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"morning","next_day":true,"looks":false,"risky":false,"intent":"ends the scene"}"""


def schema(people: list, places: list, native: str = "") -> dict:
    some = {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": people or [NOBODY]}}
    props = {**judge.SCHEMA["properties"],
             "talks_to": {"type": "string", "enum": [*people, NOBODY]},
             "goes_to": {"type": "string", "enum": [STAYS, *places, ELSEWHERE]},
             "goes_with": some, "stays_behind": some,
             "until": {"type": "string", "enum": ["no", *PARTS_OF_DAY]},
             "next_day": {"type": "boolean"}, "looks": {"type": "boolean"}, "risky": {"type": "boolean"},
             "intent": {"type": "string", "enum": INTENTS}}
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def neutral() -> dict:
    """When the model gave no usable answer twice: the line is simply played."""
    return {"claim": None, "parts": [], "not_true": "", "talks_to": "", "goes_to": "", "goes_with": [],
            "stays_behind": [], "until": "", "next_day": False, "looks": False, "risky": True, "intent": "plays on"}


def checked(world, line: str, r: dict) -> dict:
    """The model's reading, held to what code can verify."""
    here = {n.name for n in world.present_npcs()}
    own = any(p.get("kind") == "own" for p in r.get("parts") or [])
    r["claim"] = judge.decide(line, r)
    r["talks_to"] = "" if r["talks_to"] == NOBODY else r["talks_to"]
    r["goes_to"] = "" if r["goes_to"] == STAYS else r["goes_to"]
    r["until"] = "" if r["until"] == "no" or not own else r["until"]  # a time only spoken about doesn't pass
    # "until dawn" is the next dawn: the clock knows which day that is
    r["next_day"] = bool(r["next_day"]) and own and r["until"] in ("", "morning")
    r["goes_with"] = [n for n in dict.fromkeys(r["goes_with"]) if n in here and n not in r["stays_behind"]]
    r["stays_behind"] = [n for n in dict.fromkeys(r["stays_behind"]) if n in here]
    return r


def read(world, player_input: str, asked: str = "", language: str = "", chat=None) -> dict:
    """The reading, checked: {"claim", "parts", "talks_to", "goes_to", ...}
    with "" for nobody and for staying. asked: what the DM asked last turn, if
    it waits for a yes or no. language: write not_true in it."""
    if chat is None:
        from agents import chat
    present = [n.name for n in world.present_npcs()]
    others = [n for n in world.npcs.values() if n.important and n.name not in present][:20]
    places = [p for p in world.known_places() if p != world.location][-16:]
    active = world.npcs.get(world.active_npc)
    user = (judge.scene(world).replace("PLACES: ", f"YOU ARE AT: {world.location}\nPLACES: ", 1)
            + (f"NOT HERE: {', '.join(n.name for n in others)}\n" if others else "")
            + f"TALKING WITH: {active.name if active and world.is_present(active) else NOBODY}\n"
            + (f"DM ASKED: {asked}\n" if asked else "") + f"MESSAGE: {player_input}")
    system = SYSTEM.replace("one short lower-case English clause", f"one short {language} clause") if language else SYSTEM
    error = None
    for temperature in (0, 0.4):
        try:
            content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              options={**OPTIONS, "temperature": temperature},
                              json_format=schema(present + [n.name for n in others], places))
            return checked(world, player_input, json.loads(content))
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as e:
            error = e
    print(f"[reader failed twice: {error}] -- the line is played as it is", flush=True)
    return neutral()
