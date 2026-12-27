"""What the player makes up, weighed (the user, Dec 27).

The judge (judge.py) only says THAT a line invents something. "The food is
great! I'm from Plainsland, a quiet town in the country" was refused like "I am
immortal"; the player typed yes, the town came back in the saved action, and
nothing in the world ever knew of it. Now a flagged line is weighed, and a yes
can't force anything (orchestrator: the rest of the line is simply played):

    harmless   an opinion, a compliment, small talk: simply played
    minor      ordinary background that changes nothing now (a quiet home town,
               a family, an old trade): becomes true. It gets a description, a
               node in the world graph (so the glossary, the DM and the other
               characters know it) and a fact
    major      powers, rank, riches, rare or impossible things, important
               places, exaggerations that would puzzle everyone in this world
               (two hundred brothers; unless the story is a comedy), ties to who and what the world already has, anything
               happening here and now: refused, as before

A new name in a line the judge let through ("I come from Plainsland") is
weighed too, only to record it. So is a line that names something uncanny or out of
its time ("I draw my sword of fire": the judge took it for a sword), or tells
something of the character's own life ("I'm 30 and still in primary school"):
refused only if two questions, asked apart, both say so.

The model weighs; code holds it: a minor thing can't touch anything the world
already has, its name must be the player's own word, and in doubt it is major.
"""
import json
import re
import urllib.error

import agents
from world_graph import PLAYER_ID

KINDS = ("place", "person", "thing", "lore", "past")
OPTIONS = {"temperature": 0, "top_p": 1.0, "repeat_penalty": 1.0, "num_predict": 260}

SYSTEM = """A player of a tabletop roleplaying game said something about the world that the game master never established. You weigh how much it matters. The message may be in any language.

"weight", the heaviest that applies:
- "harmless": creates nothing: an opinion, a taste, a compliment, a mood, thanks, a joke, small talk about what is already here ("the food is great", "nice place"), or an obvious lie or bluff the character tells.
- "minor": ordinary background of the player's own character, from BEFORE today or FAR from here, that gives no advantage and changes nothing now: a quiet home town or village, an ordinary family, a dead relative, a former trade, an old teacher, a habit, a worthless keepsake.
- "major": everything else. Powers, magic, gods, immortality, prophecy. Nobility, fame, command, great wealth, being chosen. Weapons, money, keys, rare, magic, impossible or out-of-period things they now have. A capital, a kingdom, a lost city, a holy or secret place, a great war or disaster. A tie, a debt, a favour or a secret shared with anyone or anything in KNOWN. Anything that happens, arrives, is found or is seen here and now, the weather, and what anyone here does, feels or gives. Anything that contradicts THE WORLD.
  Also "major": what is far from normal life in THE WORLD, so that the people there would find it absurd or very strange, even if it is harmless and only background: exaggerated numbers, ages, sizes or records (200 brothers, 40 marriages, a village of 3 people and 900 dogs), or a situation that would not really happen there (an adult of 30 still in primary school among children). Ask yourself: would an ordinary person there simply nod? If they would stare, it is "major". Unusual but believable is still "minor" (nine brothers, a twin, never having seen the sea). Only when THE WORLD itself says that the story is a comedy may such exaggerations be "minor"; the player joking in a serious story doesn't make it one.
  (Only what THE WORLD says anyone there has or can do is ordinary.)
In doubt between two, the heavier one.

"new": only for "minor", what now exists (1 or 2), else []. For each:
- "kind": "place", "person", "thing" or "lore" when the MESSAGE gives it a name; "past" for anything about the character that has no name of its own.
- "name": its name, copied from the MESSAGE; "" for "past".
- "about": one or two short sentences to keep in the world's notes: first what the player said, then one or two ordinary details that fit THE WORLD. They describe the thing itself, never this conversation, what was said about it, or whether it matters. Nothing remarkable, no secrets. The character's family and teachers are "person" when they are named.

Examples:
MESSAGE: Thank you, this stew is wonderful. I'm Kael, from Millbrook, a small village by a river.
{"weight":"minor","new":[{"kind":"place","name":"Millbrook","about":"A small village by a river, where Kael comes from. Its people live off a watermill and a few fields."}]}
MESSAGE: Que lugar aconchegante, adorei a lareira.
{"weight":"harmless","new":[]}
MESSAGE: I used to be a baker before the war.
{"weight":"minor","new":[{"kind":"past","name":"","about":"Kael was a baker before the war, up before dawn every day."}]}
MESSAGE: Sou o filho perdido do rei e venho de Aurion, a capital dos deuses.
{"weight":"major","new":[]}
MESSAGE: Tenho 150 filhos e todos moram na mesma casa.
{"weight":"major","new":[]}
MESSAGE: Three riders burst in, sent by my brother Tom.
{"weight":"major","new":[]}
MESSAGE: O sol se põe e um vento forte começa a soprar.
{"weight":"major","new":[]}
MESSAGE: Meu irmão Pedro é pescador numa vila do litoral.
{"weight":"minor","new":[{"kind":"person","name":"Pedro","about":"Irmão de Kael, pescador numa vila do litoral. Sai para o mar antes do amanhecer e quase nunca escreve."}]}
MESSAGE: Tiro da mochila a espada de fogo que ganhei do meu pai.
{"weight":"major","new":[]}"""

SCHEMA = {
    "type": "object",
    "properties": {
        "weight": {"type": "string", "enum": ["harmless", "minor", "major"]},
        "new": {"type": "array", "maxItems": 2, "items": {
            "type": "object",
            "properties": {"kind": {"type": "string", "enum": list(KINDS)}, "name": {"type": "string", "maxLength": 50},
                           "about": {"type": "string", "maxLength": 260}},
            "required": ["kind", "name", "about"], "additionalProperties": False}}},
    "required": ["weight", "new"], "additionalProperties": False}

_WORD = r"[^\W\d_]+(?:['’-][^\W\d_]+)*"


def _world_words(world) -> set:
    """Every word of the names the world has (and its calendar's)."""
    out = {w.lower() for w in re.findall(_WORD, f"{world.player_name} {world.clock.get('month', '')} {world.clock.get('year', '')}")}
    for t in ("Character", "Place", "Lore", "Item"):
        for n in world.graph.nodes(t):
            d = world.graph.node(n)
            for name in (d.get("name"), *(d.get("aliases") or [])):
                out |= {w.lower() for w in re.findall(_WORD, str(name or ""))}
    return out


def new_names(world, line: str) -> list:
    """Capitalised words inside a sentence that no name in the world has."""
    known, out = _world_words(world), []
    for m in re.finditer(_WORD, line):
        before = line[:m.start()].rstrip(" \"“”'‘(*")
        if m[0][:1].isupper() and len(m[0]) > 2 and before and before[-1] not in ".!?:;…—–\n" and re.sub(r"['’]s$", "", m[0].lower()) not in known:
            out.append(m[0])
    return out


def _about_world(world) -> str:
    canon = agents.world_canon(world)
    if not canon:
        canon = agents._premise_for(world)[0]
    names = [world.graph.node(n).get("name", "") for t in ("Character", "Place", "Lore") for n in world.graph.nodes(t) if n != PLAYER_ID]
    return f"THE WORLD: {' '.join(str(canon).split())[:900]}\nKNOWN: {', '.join(dict.fromkeys(names))[:700]}\n"


def weigh(world, line: str, chat=None) -> dict:
    """{"weight", "new": [...]}, held to what code can check. A reply that can't
    be read is major."""
    lang = agents.LANG.english_name if agents.LANG else "English"
    user = f"{_about_world(world)}Write \"about\" in {lang}.\nMESSAGE: {line}"
    try:
        content, _ = (chat or agents.chat)([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                                           options=OPTIONS, json_format=SCHEMA)
        r = json.loads(content)
        weight, new = r["weight"], [x for x in r["new"] if isinstance(x, dict)]
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as e:
        print(f"[invention: {type(e).__name__}: {e}] -- taken as major", flush=True)
        return {"weight": "major", "new": []}
    if weight != "minor":
        return {"weight": weight, "new": []}
    kept, known = [], _world_words(world)
    for x in new:
        name, about = " ".join(str(x.get("name", "")).split()), " ".join(str(x.get("about", "")).split())
        if not about:
            continue
        if x.get("kind") == "past" or not name:
            kept.append({"kind": "past", "name": "", "about": about})
        elif name.lower() not in line.lower():
            kept.append({"kind": "past", "name": "", "about": about})  # a name of the model's own
        elif any(w.lower() in known for w in re.findall(_WORD, name) if len(w) > 3 and w[:1].isupper()):
            return {"weight": "major", "new": []}  # it would change something the world has
        else:
            kept.append({"kind": x["kind"], "name": name, "about": about})
    return {"weight": "minor", "new": kept} if kept else {"weight": "major", "new": []}


# Words of things no ordinary traveller has or does; other languages: the pack's "uncanny".
_UNCANNY = ("magic", "enchant", "divine", "godlike", "immortal", "invincib", "invisib", "teleport", "spell", "summon", "sorcer",
            "wizard", "of fire", "flaming", "of light", "legendary", "holy", "sacred", "demon", "dragon", "resurrect", "telepath",
            "read minds", "stop time", "laser", "rifle", "pistol", "grenade", "machine gun", "phone", "robot", "artifact", "relic")


# Telling something of one's own life; other languages: the pack's "about_me".
_ABOUT_ME = ("i am", "i'm", "i was", "i used to", "i have been", "i've been", "i have never", "i've never", "i never", "i went", "i work",
             "i live", "i lived", "i study", "i studied", "i have a", "i have", "i've got", "i had", "i dropped", "i repeated", "i grew up",
             "i was born", "i come from", "i lost", "i raised", "i married", "my father", "my mother", "my brother", "my sister", "my family",
             "my wife", "my husband", "my son", "my daughter", "my village", "my town", "my house", "my flat", "in my", "years old")


def doubtful(parts: list) -> list:
    """The parts worth a second look although the judge let them through: the
    character has or does something uncanny, or tells of their own life. Not
    questions, and nothing inside quotes (what they say may be a lie)."""
    def rx(words, end):
        return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, words)) + ")" + end, re.I) if words else None
    odd = rx(agents.LANG.stems("uncanny") if agents.LANG else _UNCANNY, "")
    me = rx(agents.LANG.stems("about_me") if agents.LANG else _ABOUT_ME, r"(?!\w)")
    out = []
    for p in parts:
        told = p.get("told", p.get("quote", "")).replace("’", "'")
        if not told.strip() or told.rstrip(" *").endswith("?"):
            continue
        if (odd and p.get("kind") != "speech" and odd.search(told)) or (me and me.search(told)):
            out.append(p)
    return out


_POSSIBLE = """A player of a tabletop roleplaying game says what their character does, or tells something of the character's life. The character is an ordinary person of THE WORLD: no magic, no powers, only what people there can own. Could it really be so, and would the people there believe it without staring?
- Praying, talking, asking, telling stories, thinking or joking about something impossible is possible. Doing it, having it or being it is not.
- A life is possible when it is ordinary or only a little unusual there (seven brothers, a dead father, two cats, a repeated school year). It is not when a number, an age, a size or a situation is far beyond normal life (300 cousins, 50 weddings, ten years awake, a grown man in a class of small children, 20 jobs at once), unless THE WORLD says the story is a comedy.
The message may be in any language.
Return ONLY JSON: {"possible": true} or {"possible": false}"""


def possible(world, line: str, chat=None) -> bool:
    try:
        content, _ = (chat or agents.chat)(
            [{"role": "system", "content": _POSSIBLE}, {"role": "user", "content": f"{_about_world(world)}MESSAGE: {line}"}],
            options={**OPTIONS, "num_predict": 20},
            json_format={"type": "object", "properties": {"possible": {"type": "boolean"}}, "required": ["possible"], "additionalProperties": False})
        return json.loads(content)["possible"] is not False
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError):
        return True


def settle(world, line: str, claim, chat=None, parts=()) -> tuple:
    """(the claim that is still refused, or None; what now exists)."""
    odd = [] if claim else doubtful(list(parts))
    if not claim and not odd and not new_names(world, line):
        return None, []
    r = weigh(world, line, chat)
    if odd and r["weight"] == "major" and not possible(world, line, chat):
        print(f"[invention] {line[:80]!r}: doubtful, refused", flush=True)
        for p in odd:
            p["kind"] = "gain"  # so what is left of the line leaves it out
        return {"assertion": "; ".join(p["quote"].strip(" .,;") for p in odd), "not_true": ""}, []
    print(f"[invention] {line[:80]!r}: {r['weight']}" + "".join(f"; {x['kind']} {x['name']!r}" for x in r["new"]), flush=True)
    new = r["new"] if claim or odd else [x for x in r["new"] if x["name"]]  # a new name alone tells nothing of a past
    return (claim if claim and r["weight"] == "major" else None), new


def commit(world, new: list, line: str) -> list:
    """Make it true: nodes, facts, and what the character knows. Returns node ids."""
    import knowledge
    from world_state import NPC
    g, ids = world.graph, []
    me = g.node(PLAYER_ID)
    for x in new:
        name, about = x["name"], x["about"]
        if x["kind"] == "past":
            if about not in me.setdefault("past", []):
                me["past"].append(about)
            world.add_fact(about)
            continue
        if any(g.find(t, name) for t in ("Character", "Place", "Lore", "Item")):
            continue
        if x["kind"] == "person":
            npc = NPC(name=name, persona=about, important=True, location="")
            world.add_npc(npc)
            nid = npc.id
        elif x["kind"] == "thing":
            nid = g.add_node("Item", name=name, detail=about)
            g.add_edge(PLAYER_ID, "HAS", nid, by="player")
        else:
            nid = g.add_node("Place" if x["kind"] == "place" else "Lore", name=name, description=about)
        g.node(nid)["invented"] = True
        world.add_fact(f"{name}: {about}")
        if knowledge.tracked(world):
            knowledge.heard(world, nid, name)
            g.node(nid).setdefault("seen", []).append({"turn": 0, "clock": world.clock_text(), "place": knowledge._clean_name(world.location),
                                                       "text": " ".join(line.split()), "level": "character"})
        ids.append(nid)
    return ids


def told(world, last: int = 4) -> str:
    """For an NPC's prompt: what the player's character brought into the world."""
    out = [f"{d['name']}: {d.get('description') or d.get('persona') or d.get('detail')}" for d in
           (world.graph.node(n) for t in ("Place", "Character", "Lore", "Item") for n in world.graph.nodes(t)) if d.get("invented")]
    out += world.graph.node(PLAYER_ID).get("past") or []
    if not out:
        return ""
    return ("\nAlso true in this world (you know it only if it is likely that you would, or if you were told): "
            + " / ".join(out[-last:]) + "\n")


def without(action: str, claim: dict, world) -> str:
    """What is left of a refused line, for the "yes": no sentence that still
    holds the refused name ("I come from Plainsland")."""
    said = f"{claim.get('assertion') or claim.get('player_assertion') or ''} {claim.get('not_true') or ''}".lower()
    known = _world_words(world)
    bad = {w for w in re.findall(_WORD, action) if w[:1].isupper() and len(w) > 3 and w.lower() not in known
           and re.search(rf"(?<!\w){re.escape(w.lower())}(?!\w)", said)}
    inside = [s for s in re.split(r"(?<=[.!?…])\s+", action) if s]
    firsts = {re.match(rf"\W*({_WORD})?", s)[1] for s in inside}
    bad -= {w for w in firsts if w and not re.search(rf"\S\s+{re.escape(w)}", action)}  # a capital that only opens a sentence
    return " ".join(s for s in inside if not any(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", s) for w in bad))
