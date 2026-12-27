"""How the narrator says the world's names (phase 9, the narrator voice beta).

The voice turns text into sounds with misaki's English dictionary, and on
purpose with NO letter-to-sound fallback (espeak is GPL). A word it doesn't
know is dropped from the speech: "Ashwick", "Kael", "Tomás", "Valparaíso"...
were silently skipped (29 of 79 names in three worlds).

Each name the dictionary doesn't know gets a PHONETIC SPELLING, kept in the
data of whoever or whatever owns the name:
    entities.json  pages[<id>]["phonetic"] = {"Tomás": "toe moss*", "Ilabaca": "ee la ba* ca"}
    world graph    node["phonetic"]  (characters and places made up in play)
A name several owners share (a family's surname) gets the same spelling on each.
It is only ever read here, for the voice: no prompt, panel or message ever
includes it, so the story's text never shows it (test: evals/probe_phonetic.py).
The spellings are made like this:
- compounds are split into known words: Ashwick = ash + wick (no model needed);
- other names get a respelling in ordinary English words, stressed syllable
  marked with *, written by the story model ("Tomás" -> "toe moss*"), checked
  word by word against the dictionary (one retry for the unknown parts).
The phonemes always come from the dictionary itself, so they're in the voice's
own alphabet. The Creator shows the list: ▶ to hear a name, edit its "say".

    lex = build(world_dir, ask_json, world)   # fills the owners' "phonetic" entries
    voice.set_lexicon(phonemes(lex))          # the session speaks with it
"""

from __future__ import annotations

import json
import re
from pathlib import Path

_g2p = None


def g2p():
    global _g2p
    if _g2p is None:
        from misaki import en
        _g2p = en.G2P(trf=False, british=False, fallback=None)
    return _g2p


def known(word: str) -> str:
    """The dictionary's phonemes for one word, or "" if it doesn't know it."""
    ps, toks = g2p()(word)
    if not toks or any(t.phonemes in (None, "❓") for t in toks):
        return ""
    return ps.replace(" ", "")


_STRESS = "ˈ"
_SECOND = "ˌ"


def join_stressed(parts: list, stressed: int) -> str:
    """Syllables' phonemes -> one word: primary stress only on `stressed`."""
    out = []
    for i, p in enumerate(parts):
        p = p.replace(_STRESS, _SECOND if i != stressed else _STRESS)
        if i == stressed and _STRESS not in p:
            p = _STRESS + p.replace(_SECOND, "")
        out.append(p)
    return "".join(out)


# Sound-it-out respelling syllables ("roh", "kahs", "nyeh", "bleh"): the usual
# conventions an English reader follows, in the voice's own symbols. Our own
# small reader for respellings only -- never for the original name, and not
# a general letter-to-sound engine (the voice deliberately has none: espeak is GPL).
_ONSETS = {"ch": "ʧ", "sh": "ʃ", "zh": "ʒ", "th": "θ", "ny": "nj", "ll": "j", "ts": "ts", "kh": "k", "ph": "f",
           "b": "b", "c": "k", "d": "d", "f": "f", "g": "ɡ", "h": "h", "j": "ʤ", "k": "k", "l": "l",
           "m": "m", "n": "n", "p": "p", "q": "k", "r": "ɹ", "s": "s", "t": "t", "v": "v", "w": "w",
           "x": "ks", "y": "j", "z": "z"}
_VOWELS = {"eye": "I", "igh": "I", "air": "ɛɹ", "ear": "iɹ", "eer": "iɹ", "oor": "ʊɹ", "our": "Wɹ",
           "ao": "W", "au": "ɔ", "ar": "ɑɹ", "er": "ɜɹ", "ir": "ɜɹ", "ur": "ɜɹ", "or": "ɔɹ", "ey": "A", "ei": "A", "ew": "u",
           "ah": "ɑ", "aa": "ɑ", "ay": "A", "ai": "I", "eh": "ɛ", "ee": "i",
           "ea": "i", "ih": "ɪ", "oh": "O", "oa": "O", "oo": "u", "ou": "W", "ow": "W", "oy": "Y",
           "oi": "Y", "uh": "ʌ", "ue": "u", "aw": "ɔ", "a": "ɑ", "e": "ɛ", "i": "i", "o": "O", "u": "u",
           "y": "i"}
_CODAS = {"ng": "ŋ", "ck": "k", "ch": "ʧ", "sh": "ʃ", "th": "θ", "ss": "s", "ll": "l", "rr": "ɹ",
          **{k: v for k, v in _ONSETS.items() if len(k) == 1 and k not in "hwy"}}


def _greedy(s: str, table: dict) -> tuple:
    for n in (3, 2, 1):
        if s[:n] in table:
            return table[s[:n]], s[n:]
    return None, s


def sound_out(syl: str) -> str:
    """One respelling syllable -> phonemes ("" if it doesn't read as one)."""
    s, out = syl.lower(), ""
    while s and (s[:1] not in "aeiou" or s[:2] in ("y",)):  # onset consonants
        ph, rest = _greedy(s, _ONSETS)
        if ph is None or s[:1] in "aeiou":
            break
        out, s = out + ph, rest
    ph, s = _greedy(s, _VOWELS)
    if ph is None:
        return ""
    out += ph
    while s:  # coda consonants
        ph, rest = _greedy(s, _CODAS)
        if ph is None:
            return ""
        out, s = out + ph, rest
    return "ˈ" + out


def from_say(say: str) -> str:
    """"toe moss*" -> phonemes, or "" if a part is neither a known word nor a
    syllable that reads plainly ("roh", "kahs")."""
    parts = say.lower().replace("-", " ").split()
    if not parts:
        return ""
    stressed = next((i for i, p in enumerate(parts) if p.endswith("*")), 0)
    ph = [known(p.rstrip("*")) or sound_out(p.rstrip("*")) for p in parts]
    if not all(ph):
        return ""
    return join_stressed(ph, stressed)


def split_compound(word: str) -> str:
    """"Ashwick" -> "ash wick" if both halves are known words (3+ letters)."""
    w = word.lower()
    for i in range(3, len(w) - 2):
        a, b = w[:i], w[i:]
        if known(a) and known(b):
            return f"{a}* {b}"
    return ""


PHONETIC = "phonetic"  # the owner's field: {name word: phonetic spelling}


def _name_words(*names) -> list:
    out = []
    for n in names:
        for x in re.findall(r"[A-Za-zÀ-ÿ'’]+", str(n or "")):
            if x[:1].isupper() and len(x) > 1:
                out.append(x.replace("’", "'"))
    return out


def _entities(world_dir: Path) -> dict:
    f = Path(world_dir) / "entities.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        data = {}
    data.setdefault("pages", {})
    return data


def _save_entities(world_dir: Path, data: dict) -> None:
    (Path(world_dir) / "entities.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _page_owners(world_dir: Path) -> dict:
    """{name word: [page id, ...]} for the world's wiki pages (names and aliases)."""
    import campaign
    c = campaign.Campaign(Path(world_dir).name.removeprefix("session-"))
    owners: dict = {}
    named: dict = {}  # the page NAMED by the word: its whole name or an alias IS the word
    for slug, page in c.pages.items():  # ("Ashwick", not "Ashwick -- the old mill")
        whole = {str(x).strip() for x in [page.name, *(page.aliases or [])]}
        for w in _name_words(page.name, *(page.aliases or [])):
            owners.setdefault(w, [])
            if slug not in owners[w]:
                owners[w].append(slug)
            if w in whole:
                named.setdefault(w, []).append(slug)
    return {w: named.get(w) or slugs for w, slugs in owners.items()}


def _node_owners(world) -> dict:
    """{name word: [node id, ...]} for characters and places made up in play
    (wiki ones keep their spelling on their page) and the player's character."""
    owners: dict = {}
    if world is None:
        return owners
    for t in ("Character", "Place"):
        for nid in world.graph.nodes(t):
            node = world.graph.node(nid)
            if node.get("wiki"):
                continue
            for w in _name_words(node.get("name")):
                owners.setdefault(w, []).append(nid)
    return owners


def load(world_dir: Path, world=None) -> dict:
    """Every phonetic spelling the world's owners hold:
    {word: {"say", "phonemes", "owners": [names]}} ("phonemes" "" if it can't be read)."""
    lex: dict = {}
    pages = _entities(world_dir)["pages"]
    for pid, e in pages.items():
        for w, say in (e.get(PHONETIC) or {}).items():
            ent = lex.setdefault(w, {"say": say, "phonemes": from_say(say) if say else "", "owners": []})
            ent["owners"].append(e.get("name") or pid)
    if world is not None:
        for t in ("Character", "Place"):
            for nid in world.graph.nodes(t):
                node = world.graph.node(nid)
                for w, say in (node.get(PHONETIC) or {}).items():
                    ent = lex.setdefault(w, {"say": say, "phonemes": from_say(say) if say else "", "owners": []})
                    ent["owners"].append(node.get("name") or nid)
    return lex


def _put(world_dir: Path, world, word: str, say: str, page_ids: list, node_ids: list, data: dict) -> None:
    for pid in page_ids:
        data["pages"].setdefault(pid, {}).setdefault(PHONETIC, {})[word] = say
    for nid in node_ids:
        world.graph.node(nid).setdefault(PHONETIC, {})[word] = say


def _migrate(world_dir: Path, owners: dict, data: dict) -> bool:
    """Older worlds kept one pronunciations.json: move each spelling to its owners."""
    old = Path(world_dir) / "pronunciations.json"
    if not old.exists():
        return False
    try:
        prev = json.loads(old.read_text(encoding="utf-8"))
    except ValueError:
        prev = {}
    for w, e in prev.items():
        if isinstance(e, dict) and e.get("say") and w in owners:
            for pid in owners[w]:
                data["pages"].setdefault(pid, {}).setdefault(PHONETIC, {}).setdefault(w, e["say"])
    old.unlink()
    return True


RESPELL_SYSTEM = """You help a text-to-speech voice say names from a story world. It only knows \
ordinary English words. For each name, write how it is said as a respelling made ONLY of common, \
real English words (each one a word in an English dictionary: toe, moss, val, par, eye, so, \
bay, sir, oh, fell, ya, lee, bro...), one per syllable, separated by spaces, with a * after the \
stressed syllable. Follow the name's own language (Spanish, Italian, made-up fantasy...).
Examples: Tomás -> "toe moss*", Valparaíso -> "val par eye* so", Ofelia -> "oh fell* ya", Kael -> "kale*".
Answer with exactly {"say": {"<name>": "...", ...}}: every name listed."""


def _respell(names: list, ask, hint: dict | None = None) -> dict:
    if not names:
        return {}
    lines = "\n".join(f"- {n}" + (f" (not: \"{hint[n]}\": {', '.join(_bad(hint[n]))} isn't a word it knows)"
                                    if hint and n in hint else "") for n in names)
    raw = ask(RESPELL_SYSTEM, lines)
    got = raw.get("say") if isinstance(raw, dict) else None
    return {n: str(got[n]).strip().strip('"') for n in names if isinstance(got, dict) and got.get(n)}


def _bad(say: str) -> list:
    """The parts of a respelling the voice can't read."""
    return [p for p in say.lower().replace("-", " ").split()
            if not (known(p.rstrip("*")) or sound_out(p.rstrip("*")))]


def build(world_dir: Path, ask, world=None) -> dict:
    """Phonetic spellings for the world's names the voice doesn't know, written
    into their owners (keeps the ones already there, e.g. the author's own).
    ask(system, user) -> dict. Returns load(world_dir, world)."""
    data = _entities(world_dir)
    pages = _page_owners(world_dir)
    nodes = _node_owners(world)
    changed = _migrate(world_dir, pages, data)
    have = {w: say for e in data["pages"].values() for w, say in (e.get(PHONETIC) or {}).items()}
    if world is not None:
        for t in ("Character", "Place"):
            for nid in world.graph.nodes(t):
                have.update(world.graph.node(nid).get(PHONETIC) or {})
    words = sorted(w for w in set(pages) | set(nodes) if not known(w))
    spell = {}
    rest = []
    for w in words:
        if have.get(w):
            spell[w] = have[w]
            continue
        say = split_compound(w)
        if say and from_say(say):
            spell[w] = say
        else:
            rest.append(w)
    got = _respell(rest, ask)
    retry = {w: got[w] for w in rest if got.get(w) and not from_say(got[w])}
    again = _respell(list(retry), ask, hint=retry)  # once more, told which parts it can't read
    for w in rest:
        cand = [again.get(w), got.get(w)]
        spell[w] = next((c for c in cand if c and from_say(c)), got.get(w) or "")
    for pid, e in data["pages"].items():  # spellings left on pages that no longer own the word
        for w in list((e.get(PHONETIC) or {})):
            if pid not in pages.get(w, [pid]):
                del e[PHONETIC][w]
                changed = True
    for w, say in spell.items():  # every owner of the name holds its spelling
        if not say:
            continue  # nothing usable came back: the Creator's card asks the author
        pids, nids = pages.get(w, []), nodes.get(w, [])
        before = [data["pages"].get(p, {}).get(PHONETIC, {}).get(w) for p in pids] + \
                 [world.graph.node(n).get(PHONETIC, {}).get(w) for n in nids]
        if any(b != say for b in before):
            _put(world_dir, world, w, say, pids, nids, data)
            changed = True
    for pid in list(data["pages"]):  # no empty leftovers
        e = data["pages"][pid]
        if PHONETIC in e and not e[PHONETIC]:
            del e[PHONETIC]
            changed = True
        if not e:
            del data["pages"][pid]
    if changed:
        _save_entities(world_dir, data)
    return load(world_dir, world)


def set_say(world_dir: Path, word: str, say: str) -> dict:
    """The author's own phonetic spelling (the Creator's card), on every owner of the name."""
    data = _entities(world_dir)
    owners = _page_owners(world_dir).get(word, [])
    for pid in owners:
        data["pages"].setdefault(pid, {}).setdefault(PHONETIC, {})[word] = say
    _save_entities(world_dir, data)
    return {"say": say, "phonemes": from_say(say), "unknown": _bad(say)}


# ---- in another language (voice_multi.py) ---------------------------------------
# That voice needs no spellings, only to know which names aren't of the story's
# language: "Ironfist" is said as in English in a Portuguese game too.
LANGUAGES_FILE = "name_languages.json"  # in <world>/lang/<code>: {"Ironfist": "en", "Kael": ""}; the author can edit it
_ORIGINS = {"English": "en", "Portuguese": "pt", "Spanish": "es", "French": "fr", "German": "de", "Italian": "it"}
LANGUAGES_SYSTEM = """You help a narrator pronounce the words found in the names of a fictional world. For each \
numbered word, shown with the name it is in, say which language it is written in, so that it is read as in that language:
- an ordinary word of a language, or two of its words joined together: that language (Stonebridge, Nightfall: \
English; Moinho: Portuguese; Schwarzwald: German);
- a real given name or surname: the language it comes from (Whitaker: English; Jacques: French; Joaquim: Portuguese);
- a made-up word that no language has (Zorvath, Quenlir): "invented".
Return ONLY JSON: an object with each number as a key and the language as its value."""


def _story_names(world) -> dict:
    """{name word: the name it is in}: the people, places and lore of a session."""
    out: dict = {}
    for t in ("Character", "Place", "Lore"):
        for nid in world.graph.nodes(t):
            node = world.graph.node(nid)
            for name in (node.get("name"), *(node.get("aliases") or [])):
                for w in _name_words(name):
                    out.setdefault(w.removesuffix("'s"), str(name))
    return out


def _two_english_words(word: str) -> bool:
    """"Blackpine" = black + pine. Four letters each: in shorter ones chance finds
    English everywhere ("Marcos" = mar + cos)."""
    w = word.lower()
    try:
        return any(known(w[:i]) and known(w[i:]) for i in range(4, len(w) - 3))
    except ImportError:  # no English voice here
        return False


def _english_reading(word: str) -> bool:
    """Is there an English word in it to say as in English? The model called
    "Kael" and "Vexin" English in one run and invented in the next."""
    try:
        return bool(known(word.lower()) or split_compound(word))
    except ImportError:
        return True


def _translated_words(world_dir: Path, world) -> set:
    """Words that are only in the translation of the world's names, so they are
    in the story's language: "Serra" in "Serra Blackpine" (Blackpine Ridge)."""
    f = Path(world_dir) / "lang" / (getattr(world, "lang", "") or "-") / "names.json"
    try:
        names = json.loads(f.read_text(encoding="utf-8")).values()
    except (OSError, ValueError):
        return set()
    words = lambda k: {w.lower() for e in names for w in re.findall(r"[^\W\d_]+", str(e.get(k, "")))}
    return words("to") - words("en")


def languages(world_dir: Path, world, ask=None) -> dict:
    """{name word: the code of its language, "" if invented or unknown}. The model
    is asked once per word; the answers are kept with the world's translation."""
    f = Path(world_dir) / "lang" / (getattr(world, "lang", "") or "en") / LANGUAGES_FILE
    try:
        have = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        have = {}
    names = _story_names(world)
    todo = sorted(w for w in names if w not in have)
    if not todo:
        return have
    from language import _numbered, pack, translate_call
    ask = ask or translate_call
    p = pack(getattr(world, "lang", ""))
    here, translated = p.voice.get("lang", "") if p else "", _translated_words(world_dir, world)
    new = {w: here for w in todo if w.lower() in translated}
    todo = [w for w in todo if w not in new]
    for i in range(0, len(todo), 15):
        part = todo[i:i + 15]
        try:
            data = json.loads(ask(LANGUAGES_SYSTEM, "\n".join(f'{j + 1}. {w} (in "{names[w]}")' for j, w in enumerate(part)),
                                  max_tokens=40 + 8 * len(part), temperature=0.0,
                                  json_format=_numbered(len(part), [*_ORIGINS, "another language", "invented"])))
            new.update({w: _ORIGINS.get(data[str(j + 1)], "") for j, w in enumerate(part) if str(j + 1) in data})
        except Exception as e:  # noqa: BLE001 -- read as the story's language; asked again next time
            print(f"[voice] name languages failed: {type(e).__name__}: {e}", flush=True)
    for w, lang in new.items():
        if w.lower() in translated:
            continue
        if lang != "en" and _two_english_words(w):  # Blackpine: "German"
            new[w] = "en"
        elif lang == "en" and not _english_reading(w):
            new[w] = ""
    if new:
        have.update(new)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(have, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    return have


def ask_json_local(system: str, user: str) -> dict:
    """The game's model, with room for a list of names ({} on failure)."""
    from agents import chat
    for _ in range(2):
        try:
            content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              options={"temperature": 0.2, "num_predict": 900}, json_format=True)
            data = json.loads(content)
            if isinstance(data, dict):
                return data
        except Exception:  # noqa: BLE001 -- retry once, then give up
            pass
    return {}


def phonemes(lex: dict) -> dict:
    """{word: phonemes} for the voice (only the spellings it can read)."""
    return {w: e["phonemes"] for w, e in lex.items() if isinstance(e, dict) and e.get("phonemes")}
