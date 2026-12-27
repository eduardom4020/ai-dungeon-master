"""The same action told twice (playtest Dec 27).

An NPC's agent writes what they say and one thing they do; the player reads
both. The DM then narrates the reaction, and often narrated that same action
again ("Grimbold Ironfist vira as costas e pega uma garrafa." / "Grimbold vira
as costas e pega uma garrafa."), whatever the prompt said. An NPC also copies
their own action from an earlier turn, which is in their thread.

Code compares sentences by the stems of their longer words, so it works in any
language written with spaces. Measured on every saved game (3,386 pairs of an
NPC's action and a sentence narrated after it): at SAME_ACTION, 5 of 26 in
Portuguese, all of them repeats but one ("Kael sobe a escada", about the
player's character: see `about`), and 8 of 3,360 in English.
"""
import re
import unicodedata

SAME_ACTION = 0.6   # share of a sentence's stems already in the action just shown
SAME_LINE = 0.75    # stems two sentences share, of all they have: nearly word for word
MIN_STEMS = 4       # "His voice cracks." says too little to compare

_QUOTED = re.compile(r'["“][^"“”]*(?:["”]|$)')


def stems(text: str, skip=frozenset()) -> set:
    t = "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))
    return {w[:5] for w in re.findall(r"[^\W\d_]+", t) if len(w) > 3} - set(skip)


def deeds(line: str) -> str:
    """What an NPC's line says they do: the line without its speech."""
    return " ".join(_QUOTED.sub(" ", line or "").split())


def spoken_lines(line: str) -> list:
    """Each sentence said aloud, on its own."""
    return [s for q in _QUOTED.findall(line or "") for s in re.split(r"(?<=[.!?…])\s+", q.strip('"“” ')) if s]


def speech(line: str) -> str:
    """The spoken part, in its quotes."""
    return " ".join(_QUOTED.findall(line or ""))


def sentences(text: str) -> list:
    return [s for s in re.split(r"(?<=[.!?…])\s+", deeds(text)) if s.strip()]


def about(sentence: str, words) -> bool:
    """Does the sentence open with one of these words (the player's character)?"""
    first = re.match(r"\W*([^\W\d_]+)", sentence)
    return bool(first) and first[1].lower() in words


def retells(sentence: str, action: str, name: str = "", player=()) -> bool:
    """Is this narrated sentence the NPC's action, just shown, once more?
    player: words the player's character is called by; what they do is new."""
    if not action or about(sentence, player):
        return False
    skip = stems(name)
    s = stems(sentence, skip)
    return len(s) >= MIN_STEMS and len(s & stems(action, skip)) / len(s) >= SAME_ACTION


def told_before(sentence: str, earlier: list, name: str = "") -> bool:
    """Is it nearly word for word one of these earlier sentences?"""
    skip = stems(name)
    s = stems(sentence, skip)
    if len(s) < MIN_STEMS:
        return False
    return any(len(s & e) / len(s | e) >= SAME_LINE for e in (stems(x, skip) for x in earlier) if e)


def same_words(a: str, b: str, at_least: float = 0.6, least: int = 3) -> bool:
    """Do two spoken lines say the same thing in mostly the same words?"""
    x, y = stems(a), stems(b)
    return min(len(x), len(y)) >= least and len(x & y) / len(x | y) >= at_least


def deed_out_of_quotes(line: str, name: str) -> str:
    """'"Enough talk. Borla wipes her brow."' -> '"Enough talk." Borla wipes her brow.'
    An NPC who names themself after a full stop is being narrated."""
    first = re.escape(name.split()[0]) if name else ""
    if first:  # a deed alone between quotes
        line = re.sub(rf'"({first}(?: [A-ZÀ-Ý][\w-]*)* [a-zà-ÿ][^".!?…]*[.!?…])"', r'\1', line)
        # '"Grimbold Ironfist laughs. If I had, you'd know."'
        line = re.sub(rf'"({first}(?: [A-ZÀ-Ý][\w-]*)* [a-zà-ÿ][^"]*?[.!?…])\s+([^"]+(?:"|$))', r'\1 "\2', line)
    return re.sub(rf'"([^"]*?[.!?…])\s+({first}\b(?!,)[^"]*?[.!?…]?)\s*(?:"|$)', r'"\1" \2 ', line).rstrip(" ") + line[len(line.rstrip(" ")):] if first else line
