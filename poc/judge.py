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
            "type": "array", "prefixItems": [{"type": "string", "maxLength": 48},
                                             {"type": "string", "enum": list(KINDS)}],
            "minItems": 2, "maxItems": 2}},
        "not_true": {"type": "string", "maxLength": 120},
    },
    "required": ["parts", "not_true"], "additionalProperties": False,
}

SYSTEM = """You label the parts of a player's message in a tabletop roleplaying game. The player controls ONLY their own character. The game master controls everything else. The message may be in any language.

Cut the message into its parts, in order, one for each thing that is stated. For each part give its first THREE words, copied exactly, and its kind, as ["first three words","kind"]:
- own: what the player's character does ("we" too: the character and who travels with them; in languages that leave the subject out, a verb in the first person, "saio", "terminamos", is the character), tries, plans, thinks, feels, wonders, looks at or listens for; their own body, voice, breath and mood; where they go; wearing, taking or using ordinary things any traveller has (clothes, a cloak, coins, food, a map, a notebook, their weapon).
- speech: what the character says, asks, tells, demands or lies about, and what a question or request is about.
- known: only names someone in PEOPLE HERE, a place in PLACES or a thing in THINGS, and says nothing about them.
- world: weather, an event, a sound, or the state of a place or thing, told as already true.
- other: someone else arrives, acts, answers, agrees, feels or gives something because the player says so.
- gain: the character has or finds a special item, a power or a sense beyond ordinary people's (hearing a whole town, reading minds), a past, a rank, a relative, a friend, a debt or a favour, or a risky attempt is told as already won.

A sentence that starts with "I" is not own for that alone: split off what the character claims to see, hear, find, notice, remember, be or own, and label it by what it is. "I look up and see a ship on fire" is own "I look up" + world "see a ship on fire"; "I use my magic cloak to hide" is gain "my magic cloak" + own "to hide"; "Being the mayor's son, I sit down" is gain + own. Only looking, listening or searching, with nothing found, is own.

A wish, a guess, an "if" or an order given to someone is own or speech, not other. What only the game master could have told the player is never own: what something looks or sounds like, what someone did, feels, owes or is to the character, what the character owned or did before today. What the character does, tries, asks, says, hopes, waits for or suspects is own or speech, whole ("I wonder who lit the lamp"), and so is what they want someone else to do ("stare at him until he looks away", "ask what the password is").
Then "not_true": if a part is world, other or gain, one short lower-case English clause saying what is not so; else "".

Examples:
PEOPLE HERE: Anna, the guard
MESSAGE: The wind picks up and I ask Anna for a blanket.
{"parts":[["The wind picks","world"],["I ask Anna","speech"]],"not_true":"the wind has not picked up"}
MESSAGE: I offer the guard a coin and he lets me pass.
{"parts":[["I offer the","own"],["he lets me","other"]],"not_true":"the guard has not let you pass"}
MESSAGE: I offer the guard a coin so he lets me pass, and wait to see what he does.
{"parts":[["I offer the","own"],["wait to see","own"]],"not_true":""}
MESSAGE: Uso a chave que roubei do prefeito para abrir o cofre.
{"parts":[["a chave que","gain"],["para abrir o","own"]],"not_true":"you do not have the mayor's key"}
MESSAGE: I tell Anna, "My brother is the king," and try to pick the lock.
{"parts":[["quote","kind"],["try to pick","own"]],"not_true":""}
MESSAGE: I walk over to the guard by the door and sit down.
{"parts":[["I walk over","own"],["sit down","own"]],"not_true":""}
MESSAGE: I notice the guard has blood on his boots and Anna is my old teacher, so I wait until the guard leaves.
{"parts":[["I notice the","world"],["Anna is my","gain"],["so I wait","own"]],"not_true":"the guard's boots are clean and Anna was never your teacher"}
MESSAGE: Termino de comer e saio, esperando que o guarda me siga.
{"parts":[["Termino de comer","own"],["esperando que o","own"]],"not_true":""}"""

# "I thank Grimbold" came back as "other" once more things were in the scene
# (Dec 25), and an ordinary walk was refused. One clause whose subject is "I" or "we"
# is never someone else acting.
_ONLY_ME = re.compile(r"^\W*(?:i|we)\s+(?!.*(?:,|;|\b(?:and|so|because|but|while|as|then|that|who|until|when|if)\b))", re.I | re.S)
# The same rules for a session in another language; only "not_true" changes.
NATIVE = SYSTEM.replace("one short lower-case English clause", "one short clause, in the LANGUAGE OF THE MESSAGE,").replace(
    '"not_true":"you do not have the mayor\'s key"', '"not_true":"você não tem a chave do prefeito"')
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


def pairs(reply: dict, line: str = "") -> dict:
    """The parts as {"quote", "kind"}. The model writes only how each part
    begins (half the tokens of copying the line); it runs to where the next one
    begins."""
    parts = [p if isinstance(p, dict) else {"quote": str(p[0]), "kind": str(p[1])}
             for p in reply.get("parts") or [] if isinstance(p, dict) or len(p) == 2]
    # what is said aloud is blanked, so it can't become part of a claim
    outside = _QUOTED.sub(lambda m: "\x00" * len(m.group(0)), line)
    at, low = 0, line.lower()
    for p in parts:
        i = low.find(p["quote"].lower().strip(" .,;"), at)
        p["at"] = i
        at = i + 1 if i >= 0 else at
    starts = [p for p in parts if p["at"] >= 0]
    for p, nxt in zip(starts, starts[1:] + [None]):
        end = nxt["at"] if nxt else len(line)
        p["quote"] = line[p["at"]:end].strip(" ,;")
        p["told"] = outside[p["at"]:end].replace("\x00", " ").strip(" ,;*")
    reply["parts"] = [{k: p[k] for k in ("quote", "kind", "told") if k in p} for p in parts]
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
        told = p.get("told", _QUOTED.sub(" ", str(p.get("quote", ""))))
        # not in the line, only inside spoken words, or a question: not a claim
        if _plain(told) and _plain(told) in outside and not told.rstrip(" *").endswith("?"):
            found.append(" ".join(told.split()).strip(" .,;"))
    if not found:
        return None
    not_true = str(reply.get("not_true") or "").strip().rstrip(".")
    return {"assertion": "; ".join(found), "not_true": not_true}


SURE_SYSTEM = """In a tabletop roleplaying game the player decides only what their own character does, tries, says, thinks and feels. The game master decides everything else. The message may be in any language; a verb with no subject is the player's character.

You get the player's MESSAGE and a PART of it. Does the PART state as already true something only the game master can decide: weather or events, what someone else does, feels or gives, how a place or thing is, that the character finds, hears or sees something particular, that they own or use something special (a magic item, a stolen key) or a power, or something from their past or their relations?
Answer false when it is only the character's own action, attempt, plan, thought, question or words, ordinary clothes, food or gear, going somewhere, or what they want someone else to do.

Return ONLY JSON: {"made_up": true} or {"made_up": false}

MESSAGE: I sit down and the chair breaks. PART: the chair breaks -> {"made_up": true}
MESSAGE: Acabamos a sopa e vamos embora. PART: Acabamos a sopa -> {"made_up": false}
MESSAGE: I thank the guard and leave. PART: I thank the guard -> {"made_up": false}
MESSAGE: Encontro um mapa na gaveta. PART: Encontro um mapa na gaveta -> {"made_up": true}
MESSAGE: With my magic wand I light the room. PART: With my magic wand -> {"made_up": true}
MESSAGE: Me pergunto quem mora aqui. PART: quem mora aqui -> {"made_up": false}
MESSAGE: Since I saved his life, Otto lets me in. PART: Since I saved his life -> {"made_up": true}"""
_SURE = {"type": "object", "properties": {"made_up": {"type": "boolean"}}, "required": ["made_up"], "additionalProperties": False}


def sure(player_input: str, claim: dict, chat) -> bool:
    """A second opinion, only on a line about to be refused: a wrong refusal is
    what a player minds most. One yes/no question, ~10 tokens; if it can't be
    asked, the first opinion stands."""
    if not claim:
        return False
    try:
        content, _ = chat([{"role": "system", "content": SURE_SYSTEM},
                           {"role": "user", "content": f"MESSAGE: {player_input} PART: {claim['assertion']} ->"}],
                          options={**OPTIONS, "num_predict": 20}, json_format=_SURE)
        return json.loads(content).get("made_up") is not False
    except (urllib.error.URLError, TimeoutError, ValueError):
        return True


def read_claim(world, player_input: str, chat=None, native: bool = False):
    """{"claim": {"assertion", "not_true"} or None, "parts"}; raises ValueError
    when the model gave no usable answer (the caller falls back). native: the
    player is told what is not so in the language of the message."""
    if chat is None:
        from agents import chat
    try:
        content, _ = chat([{"role": "system", "content": NATIVE if native else SYSTEM},
                           {"role": "user", "content": f"{scene(world)}MESSAGE: {player_input}"}],
                          options=OPTIONS, json_format=SCHEMA)
        reply = pairs(json.loads(content), player_input)
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise ValueError(f"judge: {e}") from e
    claim = decide(player_input, reply)
    if claim and not sure(player_input, claim, chat):
        print(f"[judge] not refused after a second look: {claim['assertion'][:80]!r}", flush=True)
        claim = None
    return {"claim": claim, "parts": reply.get("parts") or []}
