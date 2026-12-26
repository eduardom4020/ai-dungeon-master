"""The claim judge: does the player's line invent something about the world?

One narrow question, asked with its own settings: the same model as the DM
(a second one doesn't fit on an 8 GB card), but a fresh short prompt with no
story in it, temperature 0, and a reply forced into a schema.

The model only cuts the line into parts and says what each part IS. Code
decides: quotes must really be in the line, spoken words never count, and a
claim is a part that is one of CLAIMS. (docs/referee-judge-research.md: asked
"is anything invented?", the model quoted "starts to rain" and answered no.)
"""
import re
import urllib.error

import json

OPTIONS = {"temperature": 0, "top_p": 1.0, "repeat_penalty": 1.0, "num_predict": 420}
CLAIMS = ("world", "other", "gain")
KINDS = ("own", "speech", "known", *CLAIMS)

SCHEMA = {
    "type": "object",
    "properties": {
        # pairs, not objects: a third fewer tokens to write, on every turn
        "parts": {"type": "array", "minItems": 1, "maxItems": 7, "items": {
            "type": "array", "prefixItems": [{"type": "string", "maxLength": 160},
                                             {"type": "string", "enum": list(KINDS)}],
            "minItems": 2, "maxItems": 2}},
        "not_true": {"type": "string", "maxLength": 120},
    },
    "required": ["parts", "not_true"], "additionalProperties": False,
}

SYSTEM = """You label the parts of a player's message in a tabletop roleplaying game. The player controls ONLY their own character. The game master controls everything else. The message may be in any language.

Cut the message into its parts, in order, one for each thing that is stated. Copy each part word for word and give its kind, as ["part","kind"]:
- own: what the player's character does ("we" too: the character and who travels with them), tries, plans, thinks, feels, looks at or listens for; where they go; using ordinary things any traveller has (clothes, coins, food, a map, a notebook, their weapon).
- speech: what the character says, asks, tells, demands or lies about, and what a question or request is about.
- known: mentions someone in PEOPLE HERE, a place in PLACES or a thing in THINGS just as being there, with nothing new happening.
- world: weather, an event, a sound, or the state of a place or thing, told as already true.
- other: someone else arrives, acts, answers, agrees, feels or gives something because the player says so.
- gain: the character has or finds a special item, a power or a sense beyond ordinary people's (hearing a whole town, reading minds), a past, a friend or a favour that is not listed, or a risky attempt is told as already won.

A sentence that starts with "I" is not own for that alone: split off what the character claims to see, hear, find, notice, remember, be or own, and label it by what it is. "I look up and see a ship on fire" is own "I look up" + world "see a ship on fire"; "I use my magic cloak to hide" is gain "my magic cloak" + own "to hide"; "Being the mayor's son, I sit down" is gain + own. Only looking, listening or searching, with nothing found, is own.

A wish, a guess, an "if" or an order given to someone is own or speech, not other. Then "not_true": if a part is world, other or gain, one short lower-case English clause saying what did not happen; else "".

Examples:
PEOPLE HERE: Anna, the guard
MESSAGE: The wind picks up and I ask Anna for a blanket.
{"parts":[["The wind picks up","world"],["I ask Anna for a blanket","speech"]],"not_true":"the wind has not picked up"}
MESSAGE: I offer the guard a coin and he lets me pass.
{"parts":[["I offer the guard a coin","own"],["he lets me pass","other"]],"not_true":"the guard has not let you pass"}
MESSAGE: I offer the guard a coin so he lets me pass, and wait to see what he does.
{"parts":[["I offer the guard a coin so he lets me pass","own"],["wait to see what he does","own"]],"not_true":""}
MESSAGE: Uso a chave que roubei do prefeito para abrir o cofre.
{"parts":[["a chave que roubei do prefeito","gain"],["para abrir o cofre","own"]],"not_true":"you do not have the mayor's key"}
MESSAGE: I tell Anna, "My brother is the king," and try to pick the lock.
{"parts":[{"quote":"I tell Anna, \\"My brother is the king,\\"","kind":"speech"},["try to pick the lock","own"]],"not_true":""}
MESSAGE: I walk over to the guard by the door and sit down.
{"parts":[["I walk over to the guard by the door","own"],["sit down","own"]],"not_true":""}"""

# "I thank Grimbold" came back as "other" once more things were in the scene
# (Dec 25), and an ordinary walk was refused. One clause whose subject is "I" or "we"
# is never someone else acting.
_ONLY_ME = re.compile(r"^\W*(?:i|we)\s+(?!.*(?:,|;|\b(?:and|so|because|but|while|as|then|that|who|until|when|if)\b))", re.I | re.S)
_QUOTED = re.compile(r'"[^"]*"?|“[^”]*”?|«[^»]*»?')


def _plain(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.lower()))


def scene(world) -> str:
    """The few facts a mention can be checked against. No story: a model
    shown the story continues it."""
    people = [n.name + (f" ({', '.join(n.aliases)})" if n.aliases else "") for n in world.present_npcs()]
    places = world.known_places()[-12:]
    things = [world.graph.node(i)["name"] for i in world.items_at(world.location)][:12]
    row = lambda k, v: f"{k}: {', '.join(v) or 'none'}\n"
    return row("PEOPLE HERE", people) + row("PLACES", places) + row("THINGS", things)


def pairs(reply: dict) -> dict:
    """The parts as {"quote", "kind"}, however they were written."""
    reply["parts"] = [p if isinstance(p, dict) else {"quote": str(p[0]), "kind": str(p[1])}
                      for p in reply.get("parts") or [] if isinstance(p, dict) or len(p) == 2]
    return reply


def decide(player_input: str, reply: dict) -> dict:
    """Code's half: the claim in the model's labelled parts, or None."""
    outside = _plain(_QUOTED.sub(" ", player_input))
    found = []
    for p in reply.get("parts") or []:
        if p.get("kind") not in CLAIMS:
            continue
        if p["kind"] == "other" and _ONLY_ME.match(str(p.get("quote", ""))):
            continue
        quote = _plain(_QUOTED.sub(" ", str(p.get("quote", ""))))
        # not in the line, or only inside spoken words: not a claim
        if quote and quote in outside:
            found.append(str(p["quote"]).strip(" .,;"))
    if not found:
        return None
    not_true = str(reply.get("not_true") or "").strip().rstrip(".")
    return {"assertion": "; ".join(found), "not_true": not_true}


def read_claim(world, player_input: str, chat=None):
    """{"assertion", "not_true"}, None for no claim; raises ValueError when
    the model gave no usable answer (the caller falls back)."""
    if chat is None:
        from agents import chat
    try:
        content, _ = chat([{"role": "system", "content": SYSTEM},
                           {"role": "user", "content": f"{scene(world)}MESSAGE: {player_input}"}],
                          options=OPTIONS, json_format=SCHEMA)
        reply = pairs(json.loads(content))
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise ValueError(f"judge: {e}") from e
    return {"claim": decide(player_input, reply), "parts": reply.get("parts") or []}
