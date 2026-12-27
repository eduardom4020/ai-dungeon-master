"""What the player CHARACTER knows, and what the PLAYER knows (milestone 1,
phase 4): the source of every side panel (Glossary, Timeline, What I know,
Here and now) and of the glossary links in the bubbles.

The world graph holds everything the DM knows. The wiki does too: not only
its "## Secrets" sections, but every page (Vexin's page says he leads the
gang; the character meeting "the man in the black coat" doesn't know that).
So the panels are NOT built from the wiki. They are built from what the
character actually saw or heard in play, plus the world's common knowledge:

- **common**: what anyone in the world knows. The wiki pages marked
  `common: yes` in their header, the player character's own page and the
  pages it links to (their backstory), and the canon's time, society,
  economy and technology. Only these show wiki text (the page's lead, never
  a Secrets section).
- **character**: names, places, things and lore mentioned in the narration
  and the characters' lines the character heard, characters who spoke to
  them, the places they've been.
- **player**: learned out of character only (answers to `/dm` questions), and
  a person's or a little-known place's name that only the NARRATION gave
  ("the dwarf Grimbold Ironfist wipes the bar", the user, Dec 27): the
  character learns a name when somebody says it aloud. Until then they are
  "the dwarf". Places the character is in, and common knowledge, have a sign.
  Shown only when the player asks for it, drawn dashed and dimmed.
- **neither**: everything else. Never shown, never linked, and a name the
  character hasn't heard stays hidden ("the man in the black coat" stays
  that until someone says "Vexin").

Everything is stored on the graph's nodes, so it is saved with the session:
  known        "common" | "character" | "player"
  known_names  {form: level}, the names actually heard
  seen         the last sentences that mentioned it [{turn, clock, place, text, level}]
  met_at       for characters and things: where the character last saw them
  with         {other id: {"n", "level"}}: mentioned in the same sentence
"""
import re

import agents
from world_graph import PLAYER_ID

RANK = {"player": 1, "character": 2, "common": 3}
KINDS = {"Character": "person", "Place": "place", "Item": "thing", "Lore": "lore"}
VERSION = 1
SEEN_MAX = 8
_ARTICLES = {"the", "a", "an", "of"}
_TITLES = {"captain", "lady", "lord", "sir", "doctor", "dr", "old", "the", "master", "mister", "mr",
           "mrs", "miss", "sergeant", "father", "mother", "brother", "sister", "king", "queen",
           "prince", "princess", "young", "saint", "uncle", "aunt", "don", "dona", "señor", "señora",
           "madame", "officer", "inspector", "detective", "professor", "commander", "general"}
CANON_KEYS = ("time", "society", "economy", "technology")


def _rank(level) -> int:
    return RANK.get(level or "", 0)


def _clean_name(name: str) -> str:
    """"Ashwick -- the old mill" -> "The old mill" (a page name with its town)."""
    name = (name or "").strip()
    if " -- " in name:
        name = name.split(" -- ", 1)[1].strip()
    return name[:1].upper() + name[1:]


# ---- the names a node can be mentioned by ---------------------------------------
def _alias_ok(form: str, kind: str) -> bool:
    """Generic aliases ("the mill", "the gang", "the town") would link half the
    story: keep a form if it has a capital letter (a name), or two words that
    aren't articles, or (things) one word of 4+ letters ("the ledger")."""
    words = re.findall(r"[\w'’-]+", form)
    small = _ARTICLES | set(agents.LANG.article_words + agents.LANG.stems("small") if agents.LANG else [])
    real = [w for w in words if w.lower() not in small]
    if not real:
        return False
    if any(w[:1].isupper() for w in real):
        return True
    if len(real) >= 2:
        return True
    return kind == "Item" and len(real[0]) >= 4


def _forms(world, node_id: str) -> list:
    """[(form, case_sensitive, is_real_name)] for one node."""
    d = world.graph.node(node_id)
    t = d["type"]
    name = d.get("name") or ""
    out = []

    def add(form, cs=False, real=False):
        form = form.strip()
        if form and _alias_ok(form, t) and form.lower() != world.player_name.lower():
            out.append((form, cs, real))

    for n in {name, _clean_name(name)}:
        add(n, real=True)
        if n.lower().startswith("the ") and len(n) > 6:
            add(n[4:], cs=True, real=True)  # "The Duskborn" -> "Duskborn"
    for a in d.get("aliases") or []:
        add(a)
    if t == "Character":
        # name parts: "Grimbold" for "Grimbold Ironfist" (capitalised in the text only)
        titles = _TITLES | set(agents.LANG.stems("titles") if agents.LANG else [])
        for part in re.findall(r"[\w'’-]+", name):
            if len(part) >= 3 and part[:1].isupper() and part.lower() not in titles:
                add(part, cs=True, real=True)
    return out


class Matcher:
    """Finds mentions of the world's nodes in a text. Longest match wins; a
    name part shared by two characters is ambiguous and dropped."""

    def __init__(self, world):
        self.world = world
        owners = {}
        for t in KINDS:
            for n in world.graph.nodes(t):
                if n == PLAYER_ID:
                    continue
                for form, cs, real in _forms(world, n):
                    key = form if cs else form.lower()
                    owners.setdefault((key, cs), {})[n] = (form, real)
        self.items = []  # (regex, node, form, real)
        for (key, cs), who in owners.items():
            if len(who) != 1:
                continue
            (n, (form, real)), = who.items()
            rx = re.compile(r"(?<![\w])" + re.escape(form) + r"(?![\w])", 0 if cs else re.I)
            self.items.append((rx, n, form, real))

    def find(self, text: str) -> list:
        """[(start, end, node id, form, is_real_name)], not overlapping, in order."""
        hits = []
        for rx, n, form, real in self.items:
            for m in rx.finditer(text):
                hits.append((m.start(), m.end(), n, form, real))
        hits.sort(key=lambda h: (h[0], -(h[1] - h[0])))
        out, end = [], -1
        for h in hits:
            if h[0] >= end:
                out.append(h)
                end = h[1]
        return out


# ---- marking what is known --------------------------------------------------------
def _know(d: dict, level: str, form: str = "", turn: int = 0) -> bool:
    """Raise a node's level (never lower it). True if that changed what the
    panels show: it was unknown, or a name of it was heard for the first time."""
    new = "known" not in d
    if _rank(level) > _rank(d.get("known")):
        d["known"] = level
        d.setdefault("known_turn", turn)
    if form:
        names = d.setdefault("known_names", {})
        if _rank(level) > _rank(names.get(form)):
            new = new or form not in names
            names[form] = level
    return new


def prepare(world, camp=None):
    """Once per session (idempotent): wiki pages that have no node yet get
    one (things, lore) so they can be met; the common knowledge is marked;
    a session saved before phase 4 is caught up from its played turns."""
    g = world.graph
    me = g.node(PLAYER_ID)
    if camp is not None:
        have = {g.node(n).get("wiki") for n in g.nodes() if g.node(n).get("wiki")}
        for p in camp.pages.values():
            if p.slug in have or p.type in ("", "campaign", "core", "player"):
                continue
            nid = g.add_node("Item" if p.type == "thing" else "Lore", name=p.name, wiki=p.slug,
                             aliases=list(p.aliases))
            have.add(p.slug)
        by_slug = {g.node(n).get("wiki"): n for n in g.nodes() if g.node(n).get("wiki")}
        common = {p.slug for p in camp.pages.values()
                  if str(p.meta.get("common", "")).strip().lower() in ("yes", "true", "1")}
        common |= {e for e, v in (camp.entities.get("pages") or {}).items()
                   if isinstance(v, dict) and v.get("common")}
        for p in camp.pages.values():
            if p.type == "player":
                common |= set(p.links)
        for slug in common:
            n = by_slug.get(slug)
            if n and n != PLAYER_ID:
                d = g.node(n)
                _know(d, "common", d.get("name", ""))
    here = g.target(PLAYER_ID, "AT")
    for p in g.nodes("Place"):
        if p == here or "visit" in g.node(p):
            _know(g.node(p), "character", g.node(p).get("name", ""))
    if me.get("knowledge_v") != VERSION:
        me["knowledge_v"] = VERSION
        m = Matcher(world)
        for e in g.nodes("Event"):
            d = g.node(e)
            if "dm" not in d:
                continue
            ooc = bool(d.get("ooc")) or str(d.get("player", "")).strip().lower().startswith("/dm")
            dm, speaker = d["dm"], ""
            first, sep, rest = dm.partition("\n")
            name, colon, line = first.partition(": ")
            if colon and name in world.npcs:  # "Name: line" (history_dm), the name isn't said aloud
                speaker, dm = name, line + sep + rest
            observe(world, dm, "player" if ooc else "character", speaker=speaker, matcher=m, narrated=not ooc)


def observe(world, text: str, level: str = "character", speaker: str = "", turn: int = 0,
            matcher=None, only=None, narrated: bool = False) -> tuple:
    """The character (or, out of character, the player) read or heard `text`.
    Marks what it mentions as known and returns (matches, ids whose entry
    changed: newly known, or a name heard for the first time).
    speaker: the NPC who said it (they are met, even before their name is).
    only: look only at these node ids (a sentence seen again).
    narrated: the DM's own words, not somebody's: outside quotes, a name in
    them is only the player's until the character hears it."""
    g = world.graph
    m = matcher or Matcher(world)
    hits = [h for h in m.find(text) if only is None or h[2] in only]
    newly = []
    place = world.location
    here = g.target(PLAYER_ID, "AT")
    if here:
        _know(g.node(here), "character", g.node(here).get("name", ""), turn)
    clean = " ".join(text.split())
    ids = []
    told = narrated and _introduces(text)
    for s, e, n, form, real in hits:
        d = g.node(n)
        if narrated and not told and real and level != "player" and d["type"] != "Item" and n != here and not _spoken_at(text, s):
            seen_now = d["type"] == "Character" and _is_here(world, n)
            fresh = _know(d, "character", "", turn) if seen_now else False
            fresh = _know(d, "player", form, turn) or fresh
        else:
            fresh = _know(d, level, form, turn)
        if fresh:
            newly.append(n)
        if n not in ids:
            ids.append(n)
    if speaker:
        npc = world.npcs.get(speaker)
        if npc and npc.id:
            if _know(g.node(npc.id), level, "", turn):
                newly.append(npc.id)
            if npc.id not in ids:
                ids.append(npc.id)
    for n in ids:
        d = g.node(n)
        seen = d.setdefault("seen", [])
        if not seen or seen[-1]["text"] != clean:
            seen.append({"turn": turn, "clock": world.clock_text(), "place": _clean_name(place), "text": clean,
                         "level": level})
            del seen[:-SEEN_MAX]
        t = d["type"]
        if t == "Character":
            npc = next((x for x in world.npcs.values() if x.id == n), None)
            if npc is not None and world.is_present(npc) and level != "player":
                d["met_at"] = {"place": here, "clock": world.clock_text()}
        elif t == "Item" and level != "player" and here and g.target(n, "AT") == here:
            d["met_at"] = {"place": here, "clock": world.clock_text()}
    for i, a in enumerate(ids):  # mentioned together: an edge in "What I know"
        for b in ids[i + 1:]:
            for x, y in ((a, b), (b, a)):
                w = g.node(x).setdefault("with", {}).setdefault(y, {"n": 0, "level": level})
                w["n"] += 1
                if _rank(level) > _rank(w["level"]):
                    w["level"] = level
    return hits, newly


def _is_here(world, node_id: str) -> bool:
    return any(x.id == node_id for x in world.present_npcs())


_INTRODUCES = re.compile(r"\b(?:(?:his|her|their)\s+name\s+is|introduces?\s+(?:him|her|them)sel(?:f|ves)|"
                         r"gives?\s+(?:you\s+)?(?:his|her|their)\s+name)\b", re.I)


def _introduces(text: str) -> bool:
    """"He says his name is Vexin": told in the narration, but the character heard it."""
    if not agents.LANG:
        return bool(_INTRODUCES.search(text))
    low = text.lower()
    return any(re.search(rf"(?<!\w){re.escape(p)}", low) for p in agents.LANG.stems("introduces"))


def _spoken_at(text: str, at: int) -> bool:
    """Is this position inside double quotes?"""
    before = text[:at]
    return before.count("“") > before.count("”") or before.count('"') % 2 == 1


# ---- names the character hasn't heard (the user, Dec 27) -----------------------------
def tracked(world) -> bool:
    """Is what the character knows kept for this session? (Not in the evals'.)"""
    return "knowledge_v" in world.graph.node(PLAYER_ID)


def knows_name(world, node_id: str) -> bool:
    """Has the character heard any of its real names?"""
    d = world.graph.node(node_id)
    if d.get("known") == "common":
        return True
    real = {f.lower() for f, _, r in _forms(world, node_id) if r}
    return any(f.lower() in real and _rank(lv) >= _rank("character") for f, lv in (d.get("known_names") or {}).items())


def description(world, node_id: str) -> str:
    """How to call someone whose name isn't known, inside a sentence: "the
    dwarf", "o anão"."""
    label = display_name(world, node_id)
    label = label[:1].lower() + label[1:]
    if not agents.LANG or agents.LANG.articles is None or agents.LANG.articles.match(label):
        return label
    npc = next((x for x in world.npcs.values() if x.id == node_id), None)
    words = set(re.findall(r"\w+", f"{npc.persona} {label}".lower())) if npc else set()
    she = len(words & set(agents.LANG.stems("she"))) > len(words & set(agents.LANG.stems("he")))
    arts = agents.LANG.article_words  # (the pack lists "he" first, then "she")
    return f"{arts[1] if she and len(arts) > 1 else arts[0]} {label}"


def unnamed(world, sentence: str) -> str:
    """An NPC's action opens with their name ("Grimbold Ironfist wipes the bar"):
    until the character has heard it, with what they look like."""
    if not tracked(world):
        return sentence
    lead = sentence[:len(sentence) - len(sentence.lstrip())]
    body = sentence.lstrip()
    for npc in world.present_npcs():
        if not npc.id or knows_name(world, npc.id):
            continue
        forms = sorted((f for f, _, real in _forms(world, npc.id) if real), key=len, reverse=True)
        m = re.match("(?:" + "|".join(map(re.escape, forms)) + r")(?!\w)(?!\s*[,:])", body) if forms else None
        if m:
            d = description(world, npc.id)
            return lead + d[:1].upper() + d[1:] + body[m.end():]
    return sentence


def nameless(world) -> dict:
    """{name: what to call them} for everyone here whose name the character hasn't heard."""
    if not tracked(world):
        return {}
    return {x.name: description(world, x.id) for x in world.present_npcs() if x.id and not knows_name(world, x.id)}


def names_used(world, line: str) -> list:
    """[(node id, form, "player" | "", called)]: people and groups the player's
    line names although the character hasn't heard the name. "player": the
    narration gave it to the player; "": nobody ever did. called: said to
    their face ("Good morning, Grimbold")."""
    if not tracked(world):
        return []
    out = []
    for s, e, n, form, real in Matcher(world).find(line):
        d = world.graph.node(n)
        said = line[s:e]
        if not real or d["type"] not in ("Character", "Lore") or not said[:1].isupper() or knows_name(world, n):
            continue
        if d["type"] == "Lore" and re.search(r"(?:^|[.!?…\"“]\s*)$", line[:s]):
            continue  # a capital that only opens the sentence: "Guards! ..."
        titles = _TITLES | set(agents.LANG.stems("titles") if agents.LANG else [])
        before = re.findall(r"[\w'’-]+", line[:s])[-1:]
        called = _is_here(world, n) and (_spoken_at(line, s) or bool(re.search(r",\s*$", line[:s])) or line[e:e + 1] in (",", "!")
                                         or bool(before) and before[0].lower() in titles)
        level = "player" if d.get("known_names") and any(f.lower() in form.lower() or form.lower() in f.lower() for f in d["known_names"]) else ""
        out.append((n, said, level, called))
    return out


def heard(world, node_id: str, form: str):
    """The character knows this name from now on."""
    _know(world.graph.node(node_id), "character", form)


# ---- reading it back ---------------------------------------------------------------
def visible(d: dict, view: str = "character") -> bool:
    """Is this node shown in this view ("character" = what the character
    knows; "player" = also what only the player knows)?"""
    return _rank(d.get("known")) >= (_rank("player") if view == "player" else _rank("character"))


def display_name(world, node_id: str, view: str = "character") -> str:
    """The name the character knows it by: its real name once heard, else
    the first name heard, else a description ("Someone", "a stranger")."""
    d = world.graph.node(node_id)
    floor = _rank("player") if view == "player" else _rank("character")
    if node_id == PLAYER_ID:
        return world.player_name
    if d.get("known") == "common":
        return _clean_name(d.get("name", ""))
    names = {f: lv for f, lv in (d.get("known_names") or {}).items() if _rank(lv) >= floor}
    real = {_clean_name(d.get("name", "")).lower(), (d.get("name") or "").lower()}
    if d.get("name", "").lower().startswith("the "):
        real.add(d["name"][4:].lower())
    for f in names:
        if f.lower() in real:
            return _clean_name(d.get("name", ""))
    if names:
        best = max(names, key=len)  # "Grimbold" < "the man in the black coat": the fuller name
        return best[:1].upper() + best[1:]
    if d["type"] == "Character":
        titles = _TITLES | set(agents.LANG.stems("titles") if agents.LANG else [])
        own = {w for w in re.findall(r"[\w'’-]+", d.get("name", "").lower()) if w not in titles}  # "mira" gives her away
        descr = [a for a in d.get("aliases") or [] if (a.lower().startswith(("the ", "a ", "an "))
                 or (agents.LANG and a[:1].islower())) and not own & set(re.findall(r"[\w'’-]+", a.lower()))]
        return (min(descr, key=len)[:1].upper() + min(descr, key=len)[1:]) if descr else agents.say("A stranger")
    return agents.say({"Place": "A place", "Item": "A thing"}.get(d["type"], "Something"))


def speaker_label(world, speaker: str) -> tuple:
    """(label, entry id) for the name above an NPC's bubbles."""
    npc = world.npcs.get(speaker)
    if not npc or not npc.id:
        return speaker, ""
    return display_name(world, npc.id), npc.id


def redact(world, text: str, matcher=None, view: str = "character") -> str:
    """Text written by the game (the timeline log) can name what the character
    hasn't learned ("Kael met Vexin"): those names become the known ones, or
    "someone"/"somewhere"/"something"."""
    m = matcher or Matcher(world)
    out, last = [], 0
    floor = _rank("player") if view == "player" else _rank("character")
    for s, e, n, form, real in m.find(text):
        d = world.graph.node(n)
        if visible(d, view):
            ok = _heard(d, form, real, floor) or                 display_name(world, n, view).lower() == _clean_name(d.get("name", "")).lower()
            rep = text[s:e] if ok else display_name(world, n, view)
        else:
            rep = agents.say({"Character": "someone", "Place": "a place", "Item": "something"}.get(d["type"], "something"))
        if rep != text[s:e] and (text[s:s + 1].islower() or (s > 0 and rep.startswith(("The ", "A ", "An ")))):
            rep = rep[:1].lower() + rep[1:]
        out.append(text[last:s])
        out.append(rep)
        last = e
    out.append(text[last:])
    return "".join(out)


def _heard(d: dict, form: str, real: bool, floor: int) -> bool:
    """Was this form of the name heard (at this level or above)? Once the
    full name was, its parts count too ("Grimbold" after "Grimbold Ironfist")."""
    if d.get("known") == "common":
        return True
    heard = {f.lower() for f, lv in (d.get("known_names") or {}).items() if _rank(lv) >= floor}
    if form.lower() in heard:
        return True
    full = {(d.get("name") or "").lower(), _clean_name(d.get("name", "")).lower()}
    return real and bool(heard & full)


def important(world, n: str) -> bool:
    """Worth a link and a node in the graph: everything but the props the
    DM's tracker notes in a scene (the bar, the hearth). A thing is important
    when the wiki has a page for it or the character carries it."""
    d = world.graph.node(n)
    if d["type"] != "Item":
        return True
    return bool(d.get("wiki")) or world.graph.g.has_edge(PLAYER_ID, n, key="HAS")


def links(world, text: str, level: str = "character", already=None, matcher=None) -> list:
    """Glossary links in a sentence: [{start, end, entry}], only for what is
    known at this level, only names that were heard, and only the first
    mention of each entry (already: the ids linked earlier in the message,
    updated)."""
    already = set() if already is None else already
    m = matcher or Matcher(world)
    floor = _rank("player") if level == "player" else _rank("character")
    out = []
    for s, e, n, form, real in m.find(text):
        d = world.graph.node(n)
        if n in already or _rank(d.get("known")) < floor or not important(world, n):
            continue
        if not _heard(d, form, real, floor):
            continue  # a name the character never heard: underlining it would give it away
        out.append({"start": s, "end": e, "entry": n})
        already.add(n)
    return out


def _short(text: str, n: int = 110) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


def _lead(camp, slug: str) -> str:
    p = camp.pages.get(slug) if camp is not None and slug else None
    if not p or not p.sections:
        return ""
    import campaign as _c
    head, body = p.sections[0]
    if re.fullmatch(r"secrets?", head.strip(), re.I):
        return ""
    return _short(_c.plain(body), 600)


def glossary(world, camp=None) -> list:
    """Every entry the player can see (character and player level), each
    with its level: the client hides the player-level ones unless asked."""
    g = world.graph
    m = Matcher(world)
    out = []
    me = g.node(PLAYER_ID)
    you = {"id": PLAYER_ID, "kind": "you", "name": world.player_name, "level": "common",
           "names": [], "text": me.get("summary", "") or _lead(camp, me.get("wiki", "")), "seen": []}
    you["text"] = "\n\n".join(x for x in (you["text"], *(me.get("past") or [])) if x)  # what the player told of their past
    you["short"] = _short(you["text"]) or agents.say("You.")
    out.append(you)
    canon = ((camp.config.get("canon") if camp is not None else None) or {})
    for key in CANON_KEYS:
        c = canon.get(key) or {}
        if c.get("short"):
            out.append({"id": f"W:{key}", "kind": "world", "name": c.get("title") or key.capitalize(),
                        "level": "common", "names": [], "short": _short(c["short"]), "text": c["short"],
                        "seen": []})
    party = {n.id for n in world.party()}
    here = g.target(PLAYER_ID, "AT")
    for t, kind in KINDS.items():
        for n in g.nodes(t):
            d = g.node(n)
            if n == PLAYER_ID or not visible(d, "player"):
                continue
            e = {"id": n, "kind": "group" if t == "Lore" and _is_group(camp, d) else kind,
                 "name": display_name(world, n, "character") if visible(d) else display_name(world, n, "player"),
                 "player_name": display_name(world, n, "player"), "level": d["known"],
                 "names": _other_names(world, n),
                 "seen": [{**s, "clock": agents.say(s.get("clock", "")), "text": redact(world, s["text"], m, "player" if s.get("level") == "player" else "character")}
                          for s in reversed(d.get("seen") or [])]}
            facts = []
            if d["known"] == "common":
                lead = _lead(camp, d.get("wiki", ""))
                if lead:
                    facts.append(lead)
            elif not d.get("wiki"):
                # made in play by the DM's tracker, from the narration itself
                own = d.get("persona") or d.get("detail") or d.get("description") or ""
                if own:
                    facts.append(redact(world, own, m))
            status = []
            if t == "Character":
                npc = next((x for x in world.npcs.values() if x.id == n), None)
                present = npc is not None and world.is_present(npc) and d["known"] != "player"
                if n in party:
                    status.append("Travelling with you.")
                elif present:
                    status.append("Here with you.")
                met = d.get("met_at") or {}
                if not present and met.get("place") and met["place"] in g.g and visible(g.node(met["place"])):
                    status.append(f"Last seen at {display_name(world, met['place'])}, {met['clock']}.")
            elif t == "Place":
                if n == here:
                    status.append("You are here.")
                elif "visit" in d:
                    status.append("You have been here.")
            elif t == "Item":
                if g.g.has_edge(PLAYER_ID, n, key="HAS"):
                    status.append("You carry it.")
                met = d.get("met_at") or {}
                if met.get("place") and met["place"] in g.g and visible(g.node(met["place"])):
                    status.append(f"Seen at {display_name(world, met['place'])}.")
            status = [agents.say(x) for x in status]
            e["status"] = status
            e["text"] = "\n\n".join(facts)
            first = e["seen"][-1]["text"] if e["seen"] else ""
            e["short"] = _short(" ".join(status) or (facts[0] if facts else "") or first)
            out.append(e)
    return out


def _other_names(world, n) -> list:
    """The names it was heard by, once each, without its own."""
    d = world.graph.node(n)
    own = {(d.get("name") or "").lower(), _clean_name(d.get("name", "")).lower()}
    out, seen = [], set()
    for f in sorted(d.get("known_names") or {}, key=len, reverse=True):
        k = f.lower()
        if k in own or k in seen or any(k in s for s in seen | own):
            continue  # "Grimbold" inside "Grimbold Ironfist"
        seen.add(k)
        out.append(f)
    return out


def _is_group(camp, d) -> bool:
    p = camp.pages.get(d.get("wiki", "")) if camp is not None else None
    return bool(p and p.type in ("faction", "group", "organisation", "organization", "guild", "order", "gang"))


def here_and_now(world) -> dict:
    g = world.graph
    here = g.target(PLAYER_ID, "AT")
    party = {n.id for n in world.party()}
    people, strangers = [], 0
    for npc in world.present_npcs():
        if visible(g.node(npc.id)):
            people.append({"entry": npc.id, "name": display_name(world, npc.id), "companion": npc.id in party})
        else:
            strangers += 1
    things = [{"entry": i, "name": display_name(world, i)} for i in world.items_at(world.location)
              if visible(g.node(i))]
    carried = [{"entry": i, "name": display_name(world, i)} for i in g.targets(PLAYER_ID, "HAS")
               if visible(g.node(i))]
    away = [{"entry": n.id, "name": display_name(world, n.id)} for n in world.party()
            if not world.is_present(n)]
    return {"place": {"entry": here, "name": display_name(world, here) if here else agents.say("Unknown")},
            "clock": agents.say(world.clock_text()), "people": people, "strangers": strangers,
            "companions_away": away, "things": things, "carried": carried, "you": world.player_name}


def timeline(world, last: int = 200) -> list:
    g = world.graph
    m = Matcher(world)
    out = []
    for e in g.nodes("Event"):
        d = g.node(e)
        if "text" not in d or not g.g.has_edge(PLAYER_ID, e, key="KNOWS"):
            continue
        text = redact(world, agents.say(d["text"]), m)
        day, _, part = agents.say(str(d.get("clock", ""))).rpartition(", ")
        pid = g.target(e, "AT_PLACE")
        out.append({"id": e, "day": day or d.get("clock", ""), "part": part, "clock": agents.say(d.get("clock", "")),
                    "place": display_name(world, pid) if pid and visible(g.node(pid)) else "",
                    "place_entry": pid if pid and visible(g.node(pid)) else "",
                    "text": text, "links": links(world, text, matcher=m)})
    return out[-last:]


def graph_view(world) -> dict:
    """Nodes and edges of "What I know": only what's known, edges only from
    play (never the wiki's own links, which would tell who is tied to whom)."""
    g = world.graph
    nodes = [{"id": PLAYER_ID, "kind": "you", "name": world.player_name, "level": "common"}]
    keep = {PLAYER_ID}
    for t, kind in KINDS.items():
        for n in g.nodes(t):
            d = g.node(n)
            if n != PLAYER_ID and visible(d, "player") and important(world, n):
                nodes.append({"id": n, "kind": kind, "level": "character" if visible(d) else "player",
                              "name": display_name(world, n, "character") if visible(d) else display_name(world, n, "player")})
                keep.add(n)
    level = {x["id"]: x["level"] for x in nodes}
    edges, done = [], set()

    def add(a, b, rel, lv="character"):
        k = (min(a, b), max(a, b), rel)
        if a in keep and b in keep and a != b and k not in done:
            done.add(k)
            lv = "player" if "player" in (lv, level[a], level[b]) else "character"
            edges.append({"from": a, "to": b, "rel": agents.say(rel), "level": lv})

    here = g.target(PLAYER_ID, "AT")
    if here:
        add(PLAYER_ID, here, "is at")
    for npc in world.party():
        add(PLAYER_ID, npc.id, "travels with")
    for i in g.targets(PLAYER_ID, "HAS"):
        add(PLAYER_ID, i, "carries")
    for n in list(keep):
        d = g.node(n)
        met = d.get("met_at") or {}
        if met.get("place"):
            add(n, met["place"], "seen at" if d["type"] == "Character" else "found at")
        if d["type"] == "Place":
            for rel, label in (("PART_OF", "part of"), ("CONNECTED_TO", "leads to")):
                for o in g.targets(n, rel):
                    add(n, o, label)
        for o, w in (d.get("with") or {}).items():
            add(n, o, "mentioned together", w.get("level", "character"))
    return {"nodes": nodes, "edges": edges}


def payload(world, camp=None) -> dict:
    """The "knowledge" message: everything the panels show."""
    return {"type": "knowledge", "here": here_and_now(world), "glossary": glossary(world, camp),
            "timeline": timeline(world), "graph": graph_view(world)}
