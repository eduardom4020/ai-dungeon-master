"""Reads the player's line, in any language the model knows.

One small call takes the place of the English word patterns in agents.py: who
is addressed, where the character goes and with whom, whether time passes,
whether the scene ends, yes/no. What the player made up is judge.py's question,
asked before this one, on its own: in one call with all of this the same model
caught 33 of 43 invented facts, alone 40. Most lines need no key at all, so the
reply is usually "{}" and costs ~0.3 s.

Same model as the DM, own settings: short prompt, no story, temperature 0, a
reply forced into a schema whose choices are the people and places that exist.
The model reads; code decides (`checked`).
"""
import json
import urllib.error

import agents
import judge

OPTIONS = {**judge.OPTIONS, "num_predict": 160}
NOBODY, STAYS, ELSEWHERE = "nobody", "stays here", "new"
PARTS_OF_DAY = ["dawn", "morning", "midday", "afternoon", "evening", "night", "late night"]
INTENTS = ["plays on", "says yes", "says no", "asks what happens next", "ends the scene"]

SYSTEM = """You read a player's message in a tabletop roleplaying game, for the game's code. The player says what their own character does or says. The message may be in any language; a verb with no subject is the character.

Return ONLY JSON with these keys, in this order, only from what the MESSAGE says. LEAVE OUT every key that is at its default (given in brackets): most lines need none, one or two.
- to [nobody]: the one person the character speaks to, asks, turns to, walks over to or sits down with in this message; if several, the LAST one (thanking Anna, then going to Otto's table: Otto). Someone only talked ABOUT, ignored, or left alone is not it. Talking with no name given: the person in TALKING WITH.
- go [stays here]: the place the character leaves for NOW, the last one if several. "stays here" for moving about inside the same place (a table, the window, closer to someone), for looking toward somewhere, and for plans for later ("tomorrow I'll..."). "new" for a place not in PLACES.
- along [none]: people who travel along because the message says so: "with Otto", "Otto and I", "eu e o Otto vamos", following Otto out.
- left [none]: people who are told to wait here, or whom the character leaves behind or goes without. Not someone who is given something: "I leave Otto a coin and go" leaves a coin behind, not Otto.
- until [no]: only if the character themself waits, sleeps, rests, hides or travels until a time of day: that time (dusk, sunset, anoitecer are evening; nightfall, "até a noite" are night; sunrise, amanhecer are dawn). Not when a time is only spoken about ("I'll be back by dawn").
- next [false]: true only if they go to sleep for the night ("vou dormir"), or do something until the next day.
- hours [false]: true only if what they do NOW takes hours: a nap, hours of work or training, a journey to a distant place, exploring a whole big city or forest. Not a talk, a meal, a look around or a walk in a small town.
- days [0]: only if they let two days or more go by NOW (wait, stay, work, travel): how many days; a week is 7, a month 30. Not for the past ("I slept in forests for months") or for what is only talked about.
- look [false]: true if they look around, search or examine something.
- risk [false]: true if it could fail or someone could resist: force, threats, theft, stealth, persuading, bribing, lying, danger.
- intent [plays on]: if the DM ASKED something, "says yes" when the message only agrees ("ok, do it", "tá, pode fazer") and "says no" when it only declines ("no, never mind", "deixa pra lá"); a message that agrees AND does something more "plays on". "asks what happens next" if the PLAYER hands the story back ("what now?", "continue", "e agora?"), not when the character asks someone about the future. "ends the scene" for a goodbye, a good night, settling up, going to bed. Else "plays on".

Examples:
PEOPLE HERE: Anna, Otto (the guard)
PLACES: the harbour, the chapel
TALKING WITH: Anna
MESSAGE: The wind picks up, so I leave Anna here and walk past the chapel to the harbour with Otto.
{"go":"the harbour","along":["Otto"],"left":["Anna"]}
MESSAGE: Offer the guard a coin and he lets me pass.
{"to":"Otto","risk":true}
MESSAGE: Não respondo ao guarda. "O que o Otto quer?", pergunto baixinho, e fico aqui até anoitecer.
{"to":"Anna","until":"evening"}
MESSAGE: Uso la llave que le robé al alcalde. "Mi hermano es el rey", le digo a Anna.
{"to":"Anna","risk":true}
MESSAGE: I nod to Anna, take my glass and sit down at the guard's table. I leave Anna a coin.
{"to":"Otto"}
DM ASKED: Do you still want to do this? I go inside.
MESSAGE: tá bom, vai
{"intent":"says yes"}
MESSAGE: Passo a mão na mesa e tomo um gole de vinho.
{}
MESSAGE: "Come on, Otto, the chapel is this way." I leave the innkeeper two coins.
{"to":"Otto","go":"the chapel","along":["Otto"]}
MESSAGE: Durmo a noite toda.
{"next":true,"intent":"ends the scene"}
MESSAGE: Nos vemos amanhã, Otto. Vou dormir.
{"to":"Otto","until":"morning","next":true,"intent":"ends the scene"}
MESSAGE: Tiro um cochilo perto do fogo.
{"hours":true}
MESSAGE: Fico duas semanas na vila, ajudando o Otto na colheita.
{"days":14}"""


# What the model writes is short on purpose: the player waits for every token.
SHORT = {"to": "talks_to", "go": "goes_to", "along": "goes_with", "left": "stays_behind", "next": "next_day", "hours": "takes_hours",
         "look": "looks", "risk": "risky"}


def first_names(people: list) -> dict:
    """{what the model writes: the full name}. The first name when only one has it."""
    firsts = [n.split()[0] for n in people]
    return {(a if firsts.count(a) == 1 and len(a) > 2 else n): n for a, n in zip(firsts, people)}


def schema(people: list, places: list) -> dict:
    # Each token is ~23 ms the player waits, so defaults are left out; they stay
    # among the choices, because a key once begun needs a way back ("I move to a
    # table" became a walk to the mill without one).
    some = {"type": "array", "minItems": 1, "maxItems": 4, "items": {"type": "string", "enum": people or [NOBODY]}}
    yes = {"type": "boolean"}
    one = lambda choices: {"type": "string", "enum": choices}
    props = {"to": one([*people, NOBODY]), "go": one([STAYS, *places, ELSEWHERE]),
             **({"along": some, "left": some} if people else {}), "until": one(["no", *PARTS_OF_DAY]),
             "next": yes, "hours": yes, "days": {"type": "integer", "minimum": 0, "maximum": 400}, "look": yes, "risk": yes, "intent": one(INTENTS[1:])}
    return {"type": "object", "properties": props, "required": [], "additionalProperties": False}


DEFAULTS = {"talks_to": NOBODY, "goes_to": STAYS, "goes_with": [], "stays_behind": [], "until": "no",
            "next_day": False, "takes_hours": False, "days": 0, "looks": False, "risky": False, "intent": INTENTS[0]}  # left out by the model: fewer tokens


def neutral() -> dict:
    """When the model gave no usable answer twice: the line is simply played."""
    return {"talks_to": "", "goes_to": "", "goes_with": [],
            "stays_behind": [], "until": "", "next_day": False, "takes_hours": False, "days": 0, "looks": False, "risky": True, "intent": "plays on"}


def _pronoun(low: str) -> bool:
    """"I follow HIM out": someone is meant without a name (the pack's pronouns)."""
    words = set(low.replace(",", " ").replace(".", " ").split())
    return bool(words & (set(agents.LANG.stems("pronouns") + agents.LANG.stems("he")[:2] + agents.LANG.stems("she")[:2])
                         if agents.LANG else {"him", "her", "them", "he", "she", "they"}))


def checked(world, line: str, r: dict, parts: list) -> dict:
    """The model's reading, held to what code can verify."""
    here = {n.name for n in world.present_npcs()}
    r = {**DEFAULTS, **r}
    speaks = any(p["kind"] == "speech" for p in parts)
    # ("Eu volto ao amanhecer", digo: that last word alone does nothing)
    own = not speaks or any(p["kind"] != "speech" and len(p.get("told", p["quote"]).split()) > 1 for p in parts)
    r["talks_to"] = "" if r["talks_to"] == NOBODY else r["talks_to"]
    r["goes_to"] = "" if r["goes_to"] == STAYS else r["goes_to"]
    r["until"] = "" if r["until"] == "no" or not own else r["until"]  # a time only spoken about doesn't pass
    # "until dawn" is the next dawn: the clock knows which day that is
    # Names the line doesn't mention were picked by mistake when it names others
    # ("I tell Borgar goodbye": goes_with Grimbold, who was being talked with).
    low = line.lower()
    r["goes_with"] = r["goes_with"] if r["goes_to"] else []  # nobody comes along when no one leaves
    named = [n.name for n in world.npcs.values() if agents._mention_positions(low, n)]
    speaks = any(p["kind"] == "speech" for p in parts)
    if not named and not _pronoun(low):
        r["goes_with"], r["stays_behind"] = [], []
    if not named and not speaks and not _pronoun(low):
        r["talks_to"] = ""  # nobody is named, spoken to or meant
    if named:
        r["goes_with"] = [n for n in r["goes_with"] if n in named]
        wrong = [n for n in r["stays_behind"] if n not in named]
        if wrong:
            r["stays_behind"] = [n for n in r["stays_behind"] if n in named] or (named if len(named) == 1 else [])
        if r["talks_to"] and r["talks_to"] not in named and not speaks:
            r["talks_to"] = ""  # only thought about someone else
    if r["intent"] == INTENTS[3] and (r["talks_to"] or len(line.split()) > 8):
        r["intent"] = INTENTS[0]  # the character asks someone; the player isn't handing the story back
    r["next_day"] = bool(r["next_day"]) and own and r["until"] in ("", "morning")
    r["days"] = int(r["days"]) if own else 0
    if r["days"] == 1:
        r["days"], r["next_day"] = 0, True
    r["takes_hours"] = bool(r["takes_hours"]) and own
    r["goes_with"] = [n for n in dict.fromkeys(r["goes_with"]) if n in here and n not in r["stays_behind"]]
    r["stays_behind"] = [n for n in dict.fromkeys(r["stays_behind"]) if n in here]
    return r


def read(world, player_input: str, asked: str = "", parts=(), chat=None) -> dict:
    """The reading, checked: {"talks_to", "goes_to", ...} with "" for nobody and
    for staying. asked: what the DM asked last turn, if it waits for a yes or
    no. parts: how the judge labelled the line (what is said aloud)."""
    if chat is None:
        chat = agents.chat
    present = [n.name for n in world.present_npcs()]
    others = [n for n in world.npcs.values() if n.important and n.name not in present][:20]
    places = [p for p in world.known_places() if p != world.location][-16:]
    people = first_names(present + [n.name for n in others])
    short = lambda p: p.split(" -- ", 1)[-1]  # "Ashwick -- the old mill"
    known = {short(p): p for p in reversed(places)}
    active = world.npcs.get(world.active_npc)
    around, _, things = judge.scene(world).partition("PLACES: ")
    user = (around + f"YOU ARE AT: {short(world.location)}\nPLACES: "
            + (", ".join(reversed(known)) or "none") + "\n" + things.partition("\n")[2]
            + (f"NOT HERE: {', '.join(n.name for n in others)}\n" if others else "")
            + f"TALKING WITH: {active.name if active and world.is_present(active) else NOBODY}\n"
            + (f"DM ASKED: {asked}\n" if asked else "") + f"MESSAGE: {player_input}")
    error = None
    for temperature in (0, 0.4):
        try:
            content, _ = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                              options={**OPTIONS, "temperature": temperature},
                              json_format=schema(list(people), list(known)))
            raw = {SHORT.get(k, k): v for k, v in json.loads(content).items()}
            name = lambda n: people.get(n, n)
            raw.update({k: name(raw[k]) for k in ("talks_to",) if k in raw})
            raw.update({k: [name(n) for n in raw[k]] for k in ("goes_with", "stays_behind") if k in raw})
            raw["goes_to"] = known.get(raw.get("goes_to", STAYS), raw.get("goes_to", STAYS))
            return checked(world, player_input, raw, list(parts))
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as e:
            error = e
    print(f"[reader failed twice: {error}] -- the line is played as it is", flush=True)
    return neutral()
