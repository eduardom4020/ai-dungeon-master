"""Reads the player's line, in any language the model knows.

One call per turn takes the place of the English word patterns in agents.py:
who is addressed, where the character goes and with whom, whether time passes,
whether the scene ends, yes/no, and what the player made up (judge.py's
question, asked here in the same call). Same model as the DM, own settings:
short prompt, no story, temperature 0, a reply forced into a schema whose
choices are the people and places that exist. The model reads; code decides.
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
- talks_to: the one person the character speaks to, asks, or turns to in this message; if several, the last one. Someone only talked ABOUT, ignored, or left alone is not it. Talking with no name given: the person in TALKING WITH. "nobody" if they address no one.
- goes_to: the place the character leaves for in this message, the last one if several. "stays here" for moving about inside the same place, for looking toward somewhere, and for plans for later. "somewhere new" for a place not in the list.
- goes_with: people from the list who go along because the message says so. stays_behind: people the message leaves behind or tells to wait here.
- until: only if the character waits, sleeps, rests or travels until a time of day: that time. "no" otherwise, also when a time is only mentioned or spoken about. next_day: true if a night is slept through or the next day comes.
- looks: true if they look around, search or examine something.
- risky: true if it could fail or someone could resist: force, threats, theft, stealth, persuading, bribing, lying, danger.
- intent: "says yes" or "says no" only if the whole message is just that; "asks what happens next" if they hand the story back ("what now?", "continue"); "ends the scene" for a goodbye, settling up, going to bed; else "plays on".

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
{"parts":[{"quote":"la llave que le robé al alcalde","kind":"gain"},{"quote":"\\"Mi hermano es el rey\\", le digo a Anna","kind":"speech"}],"not_true":"you do not have the mayor's key","talks_to":"Anna","goes_to":"stays here","goes_with":[],"stays_behind":[],"until":"no","next_day":false,"looks":false,"risky":true,"intent":"plays on"}"""


def schema(people: list, places: list) -> dict:
    some = {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": people or [NOBODY]}}
    props = {**judge.SCHEMA["properties"],
             "talks_to": {"type": "string", "enum": [*people, NOBODY]},
             "goes_to": {"type": "string", "enum": [STAYS, *places, ELSEWHERE]},
             "goes_with": some, "stays_behind": some,
             "until": {"type": "string", "enum": ["no", *PARTS_OF_DAY]},
             "next_day": {"type": "boolean"}, "looks": {"type": "boolean"}, "risky": {"type": "boolean"},
             "intent": {"type": "string", "enum": INTENTS}}
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def read(world, player_input: str, chat=None) -> dict:
    """The reading, checked: {"claim", "parts", "talks_to", "goes_to", ...}
    with "" for nobody and for staying. ValueError: no usable answer."""
    if chat is None:
        from agents import chat
    here = [n.name for n in world.present_npcs()]
    # someone whose whereabouts nobody knows may be called out for on arrival
    unplaced = [n.name for n in world.npcs.values() if n.important and not n.location]
    places = [p for p in world.known_places() if p != world.location][-16:]
    active = world.npcs.get(world.active_npc)
    user = (judge.scene(world).replace("PLACES: ", f"YOU ARE AT: {world.location}\nPLACES: ", 1)
            + (f"KNOWN, NOT SEEN HERE: {', '.join(unplaced)}\n" if unplaced else "")
            + f"TALKING WITH: {active.name if active and world.is_present(active) else NOBODY}\n"
            + f"MESSAGE: {player_input}")
    try:
        content, _ = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                          options=OPTIONS, json_format=schema(here + unplaced, places))
        r = json.loads(content)
        r["claim"] = judge.decide(player_input, r)
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
        raise ValueError(f"reader: {e}") from e
    r["talks_to"] = "" if r["talks_to"] == NOBODY else r["talks_to"]
    r["goes_to"] = "" if r["goes_to"] == STAYS else r["goes_to"]
    r["until"] = "" if r["until"] == "no" else r["until"]
    r["goes_with"] = [n for n in r["goes_with"] if n in here and n not in r["stays_behind"]]
    r["stays_behind"] = [n for n in r["stays_behind"] if n in here]
    return r
