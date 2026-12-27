"""Who says each piece of a turn (playtest Dec 8).

The DM's narration quotes characters ("Grimbold doesn't smile." then
'"First time in Ashwick?"'), and an NPC's own line mixes what they do with
what they say. The window showed both as one speaker's bubbles, with the
quotes. Now every sentence is split: what is narrated goes to the DM, what is
said in quotes goes to the character who says it, without the quotes, and
the window starts a new message (with its name) each time the speaker
changes. A dialogue tag left on its own ("he growls.") is dropped: the name
above the bubble already says who speaks.

The speaker of a quote in the DM's narration is the character the narration
last named (by name or alias, e.g. "the dwarf"); with no one named yet, the
quote stays in the narration, quotes and all.
"""
import re

import agents

DM = "DM"
_VERBS = (r"(?:says?|said|asks?|asked|growls?|grunts?|mutters?|murmurs?|whispers?|snaps?|barks?|"
          r"repl(?:y|ies|ied)|adds?|added|calls?|called|shouts?|shouted|answers?|answered|continues?|"
          r"sighs?|laughs?|rasps?|hiss(?:es)?|drawls?|grumbles?|warns?|insists?|repeats?|tells? you|"
          r"goes on|offers?|admits?|counters?|demands?|orders?|yells?|cries|cried|breathes?)")
# A narration fragment that is only a dialogue tag: "he growls", "Grimbold
# says, wiping the bar" (a few words of manner after the verb are part of it).
_TAG = re.compile(rf"^\W*(?:[\w'’-]+\s+){{0,3}}{_VERBS}\b[^.!?]{{0,30}}[.!?,;:—–-]*\W*$", re.IGNORECASE)
_VERB = re.compile(rf"\b{_VERBS}\b", re.IGNORECASE)


_by_lang = {}


def _rx():
    """(a fragment that is only a dialogue tag, a speech verb, a pronoun right
    before it) in the session's language: English, or its pack's
    "speech_verbs" (whole words) and "pronouns"."""
    pack = agents.LANG
    if pack is None:
        return _TAG, _VERB, _PRONOUN
    if pack.code not in _by_lang:
        verbs = "|".join(map(re.escape, pack.stems("speech_verbs"))) or r"(?!)"
        he = "|".join(map(re.escape, pack.stems("pronouns"))) or r"(?!)"
        _by_lang[pack.code] = (
            re.compile(rf"^\W*(?:[\w'’-]+\s+){{0,3}}(?:{verbs})\b[^.!?]{{0,30}}[.!?,;:—–-]*\W*$", re.I),
            re.compile(rf"\b(?:{verbs})\b", re.I), re.compile(rf"\b(?:{he})\s*$", re.I))
    return _by_lang[pack.code]


_PRONOUN = re.compile(r"\b(?:he|she|they)\s*$", re.IGNORECASE)


def _tidy(text: str, quote: bool) -> str:
    t = text.strip().strip("—–-").strip()
    t = re.sub(r"[,;:]+$", "", t).strip()
    if not t or not re.search(r"\w", t):
        return ""
    t = t[0].upper() + t[1:]
    if t[-1] not in ".!?…" and not t.endswith(("'", "’")):
        t += "."
    return t


class SpeechRouter:
    """feed(sentence) -> emit(speaker, text), one call per piece, in order.
    default: "DM" for the narration's stream, an NPC's name for their line.
    npcs(): the world's characters (agents.NPC), for who was named."""

    def __init__(self, emit, default: str = DM, npcs=lambda: []):
        self.emit, self.default, self.npcs = emit, default, npcs
        self.in_quote = False      # a quote runs on into the next sentence
        self.quote_speaker = None  # who that running quote belongs to
        self.last_named = None     # the character the narration named last
        self.after_quote = False   # the last piece was a quote: a lone "he growls." follows it

    # ---- who
    def _named(self, text: str):
        """The character named last in this text (name or alias), or None."""
        low, best, at = text.lower(), None, -1
        for npc in self.npcs():
            try:
                pos = agents._mention_positions(low, npc)
            except Exception:  # noqa: BLE001
                pos = [m.start() for m in re.finditer(rf"\b{re.escape(npc.name.split()[0].lower())}\b", low)]
            if pos and max(pos) > at:
                best, at = npc.name, max(pos)
        return best

    def _speaker(self, narration: str):
        if self.default != DM:
            return self.default
        named = self._named(narration)
        if named:
            return named
        _, verbs, pronoun = _rx()
        verb = verbs.search(narration)
        # (many languages leave the pronoun out: '"Sim", responde.' is whoever was named last)
        alone = agents.LANG is not None and verb and not narration[:verb.start()].strip(" ,.—–-")
        if verb and not alone and not pronoun.search(narration[:verb.start()].strip()):
            return None  # "A stranger mutters, ..." -- someone without a name says it
        return self.last_named

    # ---- split
    def _segments(self, sentence: str):
        """[(is_quote, text)] in order; the quote state carries across sentences."""
        segs, buf = [], ""
        for ch in sentence:
            opens = closes = False
            if ch == "“":
                opens = not self.in_quote
                closes = self.in_quote  # “a“ typo: treat as a close
            elif ch == "”":
                if self.in_quote:
                    closes = True
                elif not buf.strip() or buf[-1:].isspace() or buf[-1:] in "—–(":
                    opens = True  # ”Ring like noble blood -- a close quote used to open
            elif ch == '"':
                opens, closes = not self.in_quote, self.in_quote
            else:
                buf += ch
                continue
            if opens:
                segs.append((False, buf))
                buf, self.in_quote = "", True
            elif closes:
                segs.append((True, buf))
                buf, self.in_quote = "", False
        segs.append((self.in_quote, buf))
        return [(q, t) for q, t in segs if t.strip()]

    def feed(self, sentence: str):
        was_open = self.in_quote
        segs = self._segments(sentence)
        narr = " ".join(t for q, t in segs if not q)
        quotes = [t for q, t in segs if q]
        if not quotes:
            if self.after_quote and not was_open and _rx()[0].match(sentence):
                self.after_quote = False
                return  # '"Are you?" he growls.' split after the question mark
            self.after_quote = False
            if self.default != DM and narr.strip() and not was_open and _looks_spoken(narr, self.default):
                self._out(self.default, _tidy(narr, False))  # an NPC talking without quotes
                return
            self._remember(narr)
            s = sentence.strip()
            self._out(DM, s[:1].upper() + s[1:])  # "as someone knocks over a mug." left after a quote
            return
        # A short quoted name or sign inside a narrated sentence stays in it:
        # 'The sign reads "The Red Griffin".'
        if (not was_open and not self.in_quote and narr.strip() and not _rx()[1].search(narr)
                and all(len(q.split()) <= 4 for q in quotes) and segs[0][0] is False and segs[-1][0] is False):
            self._remember(narr)
            self._out(DM, sentence.strip())
            return
        if was_open and self.quote_speaker:
            speaker = self.quote_speaker
        else:
            speaker = self._speaker(narr)
        if speaker is None:  # nobody to give it to: the narration keeps its quotes
            self._remember(narr)
            self._out(DM, sentence.strip())
            return
        self.quote_speaker = speaker if self.in_quote else None
        self.after_quote = segs[-1][0]
        for q, t in segs:
            if q:
                self._out(speaker, _tidy(t, True))
            elif not _rx()[0].match(t):
                self._remember(t)
                self._out(DM, _tidy(t, False))
        if self.default == DM:
            self.last_named = speaker

    def _remember(self, narration: str):
        if self.default == DM:
            who = self._named(narration)
            if who:
                self.last_named = who

    def _out(self, speaker, text):
        if text:
            self.emit(speaker, text)


_NARRATED_START = re.compile(r"^\W*(?:he|she|they|his|her|their|the|a|an|it|its|there|then|with|as|without|"
                             r"behind|outside|inside|somewhere|for)\b", re.IGNORECASE)


def _looks_spoken(text: str, name: str) -> bool:
    """An NPC's sentence with no quotes: spoken words, or narration of what
    they do? Narration names them or starts like a description."""
    first = name.split()[0].lower() if name else ""
    low = text.strip().lower()
    if first and re.search(rf"\b{re.escape(first)}\b", low):
        return False
    if agents.LANG:  # asked for in quotes; without any, only a question or an exclamation is surely speech
        return bool(re.search(r"[?!]\W*$", low))
    if _NARRATED_START.match(low):
        return False
    # "When no sound comes, he exhales slowly": someone described in the third person
    return not re.search(r"\b(?:he|she)\s+[a-z]+(?:s|ed)\b|\b(?:his|her)\s+[a-z]+", low)


def route_text(text: str, default: str = DM, npcs=lambda: []):
    """A whole text (history, a test) -> [(speaker, sentence)]."""
    out = []
    r = SpeechRouter(lambda s, t: out.append((s, t)), default, npcs)
    pieces = []
    split = agents.NarrationFilter(emit=pieces.append, budget_words=100_000)  # as service.SentenceSplitter
    split.feed(text + " ")
    split.finish()
    for p in pieces:
        if p.strip():
            r.feed(p)
    return out
