"""The live mix: which of the world's library plays, and when (phase 9; plan section 4).

The service decides, the window plays. Nothing is generated during play: this
only chooses from the world's library (audio_library.py), and only at
"very specific moments":

    opening        the session's opening stinger, the theme, the place's ambience
    on_verdict     before the narration: at most one stinger per turn --
                   complication / failure; a twist -> reveal; success only after
                   a real challenge (routine actions stay quiet)
    sentence_sfx   a sentence names one of the world's sounds (the Sound
                   Designer's cue phrases): it plays as that sentence appears;
                   at most two per turn, each once
    after_turn     the mood (embeddings + the verdict, with hysteresis: the music
                   doesn't flip every turn; /dm questions never change it), and
                   the place and time of day -> the music piece and ambience bed

Every decision is a file path (or "" for silence) sent to the window as a
{"type": "mix", ...} message, or as "sfx" on a sentence.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import audio_library
import sound_plan

MOODS = ["calm", "tense", "danger", "mystery", "sorrow", "triumph"]

# Short narration-like lines for each mood: a turn's narration is compared to
# them (MiniLM embeddings, already loaded for the game's lore search).
PROTOTYPES = {
    "calm": ["You walk on through the quiet street, nothing pressing.",
             "The room is warm and still; a kettle sighs on the stove.",
             "They talk for a while, easily, about ordinary things.",
             "You arrive somewhere new and take in the place.",
             "He answers your question plainly and goes back to his work.",
             "Morning light falls across the table; the day starts slowly."],
    "tense": ["His jaw tightens and he watches you carefully.",
              "Something is wrong here, and everyone in the room can feel it.",
              "Her grip tightens on your wrist; she doesn't let go.",
              "The lock won't give; the sound of footsteps grows closer.",
              "He lowers his voice: this is dangerous to talk about.",
              "Your breath catches as the light flickers and the machine groans."],
    "danger": ["He lunges at you with the knife.",
               "Blood spills across the floor as the fight breaks out.",
               "The explosion throws you against the wall.",
               "They draw weapons and rush forward, shouting.",
               "Something attacks from the dark, fast and violent.",
               "Run: the floor gives way and the walls start to collapse."],
    "mystery": ["The symbol on the wall glows faintly, unlike anything you know.",
                "An old letter hints at a secret no one will speak of.",
                "The fog hides a staircase that wasn't there yesterday.",
                "Strange marks, a missing name, a door that leads somewhere else.",
                "You study the clue closely: none of it quite adds up.",
                "A faint whisper seems to come from inside the old ledger."],
    "sorrow": ["She cries quietly over the letter from her lost brother.",
               "He was gone, and nothing would bring him back.",
               "The grave is small and covered in wet leaves.",
               "That was her last entry; she never came home.",
               "They grieve together in silence.",
               "An old man remembers the friend he failed to save."],
    "triumph": ["The door finally gives way and you are through.",
                "They cheer as the plan works perfectly.",
                "You win the fight and stand over your fallen enemy.",
                "At last the truth is out and the guilty one is caught.",
                "The crowd celebrates your victory.",
                "Against all odds, you made it."],
}
# Violent ACTIONS only: objects lying about ("a knife", "a smear of blood") are
# everywhere in tense and eerie scenes and don't make them a fight.
_DANGER_WORDS = re.compile(r"\b(attack(s|ed|ing)?|lung(e|es|ed|ing)|stab(s|bed|bing)?|shoot(s|ing)?|shot at|"
                           r"fir(es|ed|ing) (at|on)|gunfire|explod\w+|explosion|punch(es|ed|ing)?|slash\w*|"
                           r"swing(s|ing)? (at|for)|kill(s|ed|ing)?|fight(s|ing)?|brawl\w*|charg(es|ed|ing) at|"
                           r"chas(es|ed|ing)|flee(s|ing)?|fled|tackl\w+|grab(s|bed) (you|your|him|her)|"
                           r"collaps(es|ed|ing)|ambush\w*|"
                           # physical aggression, the way fiction tells it
                           r"lash(es|ed|ing)? (out|at|against)|shov(es|ed|ing)|yank(s|ed|ing)|wrench(es|ed|ing)|"
                           r"hurl(s|ed|ing)|slam(s|med|ming)? into|tear(s|ing)? (at|free|into)|tore (at|free|into)|"
                           r"kick(s|ed|ing)|chok(es|ed|ing)|strangl\w+|struggl(es|ed|ing)|wrestl\w+|smash(es|ed|ing)|"
                           r"crack(s|ed)? into|claw(s|ed|ing)? at|bit(es|ing)? (into|down)|throttl\w+)\b", re.I)
_proto = {}  # the search model in use -> its vectors
SWITCH_TURNS = 2       # a new mood must lead this many turns in a row ...
DANGER_MARGIN = 0.05   # ... except danger, which cuts in at once when it leads this clearly, with violence words
ESCALATE_MARGIN = 0.05  # ... and any escalation (calm < mystery < tense < danger) that leads this clearly
_INTENSITY = {"theme": 0, "calm": 0, "mystery": 1, "tense": 2, "danger": 3}
MIN_DWELL = 3          # after a change the music stays this many turns (unless danger strikes)
STING_COOLDOWN = 3     # at most one stinger every this many turns
SFX_COOLDOWN = 3       # the same sound doesn't play again for this many turns


def _embed(texts):
    import agents
    return agents._get_embed_model().encode(texts)


def _proto_vecs():
    import embeddings
    key = embeddings.MODEL_NAME
    if key not in _proto:  # the multilingual one compares these lines to a story in any language
        _proto[key] = {m: _embed(lines) for m, lines in PROTOTYPES.items()}
    return _proto[key]


def _violence():
    """Violent actions, in the session's language (its pack's "violence" stems)."""
    import agents
    if agents.LANG is None:
        return _DANGER_WORDS
    stems = agents.LANG.stems("violence")
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, stems)) + r")", re.I) if stems else re.compile(r"(?!)")


def _mood_scores(text: str) -> dict:
    import numpy as np
    v = np.asarray(_embed([text]))[0]
    v = v / (np.linalg.norm(v) + 1e-9)
    scores = {}
    for m, P in _proto_vecs().items():
        P = np.asarray(P)
        sims = (P / (np.linalg.norm(P, axis=1, keepdims=True) + 1e-9)) @ v
        scores[m] = float(np.sort(sims)[-2:].mean())  # the two closest lines
    return scores


def classify_mood(player_input: str, dm_text: str, verdict: dict | None = None) -> tuple[str, dict]:
    """The mood of a turn: ("calm"|..., scores). ("", {}) for a /dm question:
    it's outside the story, so the music stays.

    Half the whole narration, half its last two sentences (where the scene
    stands when the player acts); danger only with a violent action in it
    (else the next mood). Measured on 67 hand-labelled turns: 43 exact (34
    before), see docs/live-mix-report-*.md."""
    if (player_input or "").strip().lower().startswith("/dm"):
        return "", {}
    text = re.sub(r"\s+", " ", dm_text or "").strip()[:900]
    if not text:
        return "", {}
    whole = _mood_scores(text)
    tail = " ".join(re.split(r"(?<=[.!?])\s+", text)[-2:])
    end = _mood_scores(tail) if tail != text else whole
    scores = {m: 0.5 * whole[m] + 0.5 * end[m] for m in whole}
    out = (verdict or {}).get("outcome")
    if out in ("complication", "failure"):
        scores["tense"] += 0.03
    hits = len(_violence().findall(text))
    scores["danger"] += min(0.06, 0.02 * hits)
    best = max(scores, key=scores.get)
    if best == "danger" and not hits:  # no violent action: not a fight -- the next mood
        best = max((m for m in scores if m != "danger"), key=scores.get)
    scores = {k: round(x, 3) for k, x in scores.items()}
    scores["_violence"] = hits
    return best, scores


# ---- sound cues -----------------------------------------------------------------------
def _stem(w: str) -> str:
    """slams -> slam, creaked -> creak, dripping -> dripp. Never "hiss" -> "his"
    (the pronoun!) or "brass" -> "bras": -ss, -us, -is keep their s."""
    w = w.lower()
    if w.endswith(("ss", "us", "is")):
        return w
    for suf in ("ing", "ed", "es", "s"):
        keep = 4 if suf == "ing" else 3
        if len(w) - len(suf) >= keep and w.endswith(suf):
            return w[: -len(suf)]
    return w


# Words that say nothing about which sound it is ("like", "faint", "slowly"...).
_FILLER = set("""a an the and or but with into onto from over under through across down up out off
like as of to in on at by for its it his her their your you they them this that then than
just only very too so slow slowly soft softly faint faintly low deep heavy sharp quiet loud
distant old new wet damp cold dry hot thick thin each every one once again still now""".split())


_SIMILE = re.compile(r"\b(like|as if|as though|as when)\b.*", re.I | re.S)


class Cue:
    """A cue phrase ("door slams shut"): it matches a sentence holding its noun
    (the first key word) and another of its key words, any form ("the door
    slammed"), within five words. Similes don't count: "like fingers dragging on
    a wall" describes a comparison, not a sound that happens."""

    def __init__(self, phrase: str):
        self.words = [_stem(w) for w in re.findall(r"[a-zA-Z]+", phrase.lower())
                      if len(w) > 2 and w not in _FILLER]

    @staticmethod
    def _is(t: str, w: str) -> bool:
        """Same word, any form: equal, or only an inflection apart ("dripp"/"drip",
        "blar"/"blare") -- never "crack"/"crackle", "railing"/"rail", "stairwell"/"stair"."""
        return (t == w or (len(w) >= 4 and t.startswith(w) and len(t) - len(w) <= 2)
                or (len(t) >= 4 and w.startswith(t) and len(w) - len(t) <= 1))

    def search(self, text: str) -> bool:
        if len(self.words) < 2:
            return False
        text = re.split(r'(?<=[,;:—–-])\s*|"', _SIMILE.sub("", text))  # clauses, similes cut
        for clause in text:
            toks = [_stem(w) for w in re.findall(r"[a-zA-Z]+", clause.lower())]
            nouns = [i for i, t in enumerate(toks) if self._is(t, self.words[0])]
            others = [i for i, t in enumerate(toks) if any(self._is(t, w) for w in self.words[1:])]
            if any(abs(i - j) <= 5 and i != j for i in nouns for j in others):
                return True
        return False


# Narration describes characters' bodies all the time ("his voice drops", "her
# finger brushes the page"): a cue whose noun is one of these would fire on them.
_BODY = {"finger", "hand", "voice", "breath", "eye", "face", "lip", "mouth", "head", "arm", "knuckl",
         "palm", "wrist", "shoulder", "jaw", "teeth", "throat", "skin", "heart", "foot", "feet", "leg"}

_NEG = {"no", "not", "never", "without", "nor", "neither", "nothing", "none"}

# Verbs that ARE sounds. A sound's actions count only if they're here: the
# model's lists pad out with verbs that aren't ("settle", "shift", "fade"),
# which would fire on almost any sentence.
SOUND_VERBS = set("""bang bark bay bawl beep bellow blare blast boom bubble buzz cackle chatter chime chink chirp
chug clack clang clank clap clash clatter click clink clomp clop clunk crackle crash creak croak crunch cry
ding drip drone drum echo explode fizz fizzle gasp gong gurgle groan growl grumble grind gush hammer hiss honk hoot
howl hum jangle jingle knock moan mumble murmur mutter neigh patter peal ping pip plink plonk plop plunk pop pound
purr rap rasp rattle reverberate ring roar rumble rustle scrape scratch scream screech shatter shriek shudder sigh
sizzle skitter slam slap slosh smash snarl snort splash splatter spatter sputter squawk squeak squeal squelch
squish stomp strike swish swoosh tap thrum thud thump thunder tick tinkle tink tock toll trickle trill trumpet
twang wail warble wheeze whine whir whirr whisper whistle whoosh whump yelp yip zap zing splinter thwack whack
ting bong dong knell resound resonate""".split())
# Sound verbs distinctive enough to stand alone ("saltwater drips", "a clock
# ticks"). Others need their source: "slam" (a ledger slams against ribs),
# "creak" (doors, docks, floors), "ring" ("a ring of oil"), voices ("whisper").
_ALONE_OK = set("""tick tock jingle jangle toll howl chime clink tinkle patter plink plunk wail
whistle gurgle sizzle peal honk hoot neigh purr squelch""".split())  # not "drip": "his voice drips"
# Families of sound verbs: a sound that lists one accepts its family ("a door"
# with slam/creak also rattles, clicks, bangs, squeaks).
_FAMILIES = [
    "creak groan squeak squeal grind",
    "slam bang thud thump knock clatter clunk clank click rattle rap",
    "ring chime clang ding peal toll tinkle jingle jangle clink chink ting",
    "drip plink plunk splash trickle patter plop gurgle",
    "hiss whistle whoosh swish wheeze",
    "rumble roar thunder boom",
    "howl wail yelp yip bark whine",
    "crackle sizzle pop fizz",
    "scrape scratch rasp grind",
    "tick tock click",
    "stomp thud thump tap clatter clomp clop",
]


def _family(verbs: list) -> list:
    """A sound gains a family when it already lists two of its verbs (it fits)."""
    out = list(verbs)
    mine = {_stem(v) for v in verbs}
    for fam in _FAMILIES:
        words = fam.split()
        if len(mine & {_stem(w) for w in words}) >= 2:
            out += words
    return out


# Nouns too general to name a sound's source (they'd match any description).
_GENERIC = set("""air metal mist fog static space wall walls concrete case corner edge floor ground stone wood
light dark thing things sound sounds noise surface place room street city world part piece side top bottom
middle end layer dust smoke grain fibre fiber current tap brass iron steel copper tin bronze silver
gold lead""".split())  # materials make nothing sound: "his grip on the brass ring"  # "tap": a faucet, or "your tap"


class SourceAction:
    """A sound as narration describes it: one of its SOURCES (door, doorframe,
    hinge) doing one of its sound ACTIONS (groans, creaks, slams), close
    together in one clause. Not in a simile ("like a door slamming"), not
    negated ("no footsteps follow"); never a body part or a generic word as the
    source, never a verb that isn't a sound as the action."""

    def __init__(self, sources: list, actions: list, signature: list | None = None):
        # a sound's own verb ("drips", "ticks"), alone, is enough -- but never a voice
        # ("whisper") or a word that is often a noun ("ring", "tap": "a ring of oil")
        self.signature = [_stem(w) for w in signature or [] if w in _ALONE_OK]
        self.sources = [_stem(w) for w in sources
                        if w and w not in _GENERIC and not any(w.startswith(b[:4]) for b in _BODY)]
        verbs = {_stem(v) for v in SOUND_VERBS}
        self.actions = list(dict.fromkeys(_stem(w) for w in _family([a for a in actions if a]) if _stem(w) in verbs))

    @staticmethod
    def _hits(toks: list, words: list) -> list:
        return [i for i, t in enumerate(toks) if any(Cue._is(t, w) for w in words)]

    def _compounds(self, raw: list) -> list:
        """A compound starting with a source: "doorframe" = door + frame (the rest a
        whole word of 4+ letters, so "railing" is not rail + "ing")."""
        return [i for i, t in enumerate(raw)
                if any(len(w) >= 4 and t.startswith(w) and len(t) - len(w) >= 4 for w in self.sources)]

    def search(self, text: str) -> bool:
        return self.score(text) > 0

    def score(self, text: str) -> float:
        """0: not this sound. 1: only its own distinctive verb. 2+: a source doing
        a sound action (closer together scores a little higher)."""
        if not self.sources or not self.actions:
            return 0.0
        best = 0.0
        for clause in re.split(r'(?<=[;:—–])\s*|"', _SIMILE.sub("", text)):  # commas rarely change who does what
            raw = re.findall(r"[a-zA-Z']+", clause.lower())
            toks = [_stem(w) for w in raw]
            srcs = [i for i in self._hits(toks, self.sources) + self._compounds(raw)
                    if not any(t in _NEG or t.endswith("n't") for t in raw[max(0, i - 3):i])]
            acts = self._hits(toks, self.actions)
            pairs = [abs(i - j) for i in srcs for j in acts if abs(i - j) <= 6 and i != j]
            if pairs:
                best = max(best, 2.0 + 1.0 / (1 + min(pairs)))
            # a lone verb must be inflected ("drips", "ticked"): "the drip room" is a noun
            sig = [i for i in self._hits(toks, self.signature) if re.search(r"(s|ed|ing)$", raw[i])]
            if any(not any(t in _NEG or t.endswith("n't") for t in raw[max(0, i - 3):i]) for i in sig):
                best = max(best, 1.0)
        return best


class StemCue:
    """SourceAction for another language: the translated world lists, for each
    sound, stems of what makes it and of what it does (wiki_translate.sounds)."""

    def __init__(self, sources: list, actions: list):
        rx = lambda ws: re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w.lower()) for w in ws) + r")\w*")
        self.ok = bool(sources and actions)
        if self.ok:
            self.sources, self.actions = rx(sources), rx(actions)

    def score(self, text: str) -> float:
        if not self.ok:
            return 0.0
        for clause in re.split(r'(?<=[;:—–.])\s*|"', text.lower()):
            starts = [len(clause[:m.start()].split()) for m in self.sources.finditer(clause)]
            acts = [len(clause[:m.start()].split()) for m in self.actions.finditer(clause)]
            near = [abs(i - j) for i in starts for j in acts if i != j and abs(i - j) <= 6]
            if near:
                return 2.0 + 1.0 / (1 + min(near))
        return 0.0


def cue_pattern(phrase: str):
    c = Cue(phrase)
    if len(c.words) < 2 or any(c.words[0].startswith(b[:4]) for b in _BODY):
        return None
    return c


def clean_cues(cues) -> list:
    """Cue phrases worth trusting: two words or more ("door slams"), never one --
    single words ("ring", "voice", "stairs") fire on the wrong sentences."""
    out = []
    for c in cues if isinstance(cues, list) else []:
        c = re.sub(r"[^a-z' ]", " ", str(c).lower()).strip()
        if len([w for w in c.split() if len(w) > 2]) >= 2 and c not in out:
            out.append(c)
    return out[:4]


class Mix:
    """One session's mix: what plays now, and the turn-by-turn decisions."""

    def __init__(self, world_dir: Path, enabled: bool = True, ask=None):
        self.world_dir = Path(world_dir)
        self.ask = ask  # the Sound Designer, to place new places (None: by meaning only)
        self.plan = sound_plan.load_plan(self.world_dir) or {}
        lib = audio_library.load_library(self.world_dir).get("clips", {})
        audio = self.world_dir / "audio"
        self.files = {cid: str(audio / r["file"]) for cid, r in lib.items()
                      if r.get("status") == "ok" and r.get("file") and (audio / r["file"]).exists()}
        self.enabled = enabled
        self.adapt = True  # the player's "Music follows the story": off, the theme stays
        self.mood, self.music, self.ambience = "", "", ""
        self._lead, self._lead_n = "", 0
        self._turn_sfx: set = set()
        self.turn = 0
        self._last_sting = -99
        self._last_sfx: dict = {}
        self._changed_at = 0
        self._place_kind_cache: dict = {}
        self.cues = []
        import agents
        if agents.LANG:
            f = self.world_dir / "lang" / agents.LANG.code / "sounds.json"
            words = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            self.cues = [(cid, [StemCue(w.get("sources", []), w.get("actions", []))])
                         for cid, w in words.items() if cid in self.files]
        for c in [] if agents.LANG else self.plan.get("clips", []):
            if c["kind"] == "sfx" and c["id"] in self.files:
                pats = []
                if c.get("sources") and c.get("actions"):  # the Sound Designer's sources and actions,
                    words = [w for w in re.findall(r"[a-z]+", str(c.get("label", "")).lower())  # + its own name
                             if len(w) > 2 and w not in _FILLER and w not in _GENERIC]
                    verbs = [re.sub(r"(ing|ed|s)$", "", w) for w in words]  # "dripping" -> "dripp"... and "drip"
                    verbs += [v[:-1] for v in verbs if len(v) > 3 and v[-1] == v[-2]]
                    pats.append(SourceAction(c["sources"] + words, c["actions"] + words, signature=verbs))
                else:  # older plans: its cue phrases
                    pats = [p for p in (cue_pattern(x) for x in clean_cues(c.get("cues"))) if p]
                if pats:
                    self.cues.append((c["id"], pats))

    @property
    def ready(self) -> bool:
        return self.enabled and bool(self.files)

    # ---- choosing pieces
    def music_for(self, mood: str) -> str:
        return self.files.get(f"music-{mood}") or self.files.get("music-theme", "")

    def place_kind(self, world) -> str:
        """The current place's kind of ambience: the Sound Designer's mapping of
        its wiki page; else its earlier answer for this place; else it's asked
        now (and the answer saved); else a known place named in it; else the
        closest kind by meaning; else the opening's."""
        kinds = [k["id"] for k in self.plan.get("place_kinds", [])]
        if not kinds:
            return ""
        name = world.location or ""
        if name in self._place_kind_cache:
            return self._place_kind_cache[name]
        mapping = dict(self.plan.get("places", {}))
        guessed = set(self.plan.get("places_guessed", []))
        if len(mapping) >= 3 and len(set(mapping.values())) == 1 and len(kinds) >= 3:
            guessed |= set(mapping)  # an older plan where every place got one kind: those were guesses
        for g in guessed:
            mapping.pop(g, None)
        kind = ""
        pid = world.graph.target("C0", "AT")
        wiki = world.graph.node(pid).get("wiki") if pid else None
        if wiki in mapping:
            kind = mapping[wiki]
        extra = self.plan.setdefault("places_extra", {})
        if not kind and name in extra:
            kind = extra[name]
        if not kind and self.ask and name:  # the Sound Designer decides, once per place
            import sound_designer
            node = world.graph.node(pid) if pid else {}
            about = str(node.get("description") or node.get("summary") or "")
            try:
                kind = sound_designer.place_kind(self.plan, name, about, self.ask)
            except Exception:  # noqa: BLE001 -- then by meaning
                kind = ""
            if kind:
                extra[name] = kind
                try:
                    sound_plan.save_plan(self.world_dir, self.plan)
                except OSError:
                    pass
        if not kind:  # "Ashwick -- the old mill": a wiki place named in it
            for p in world.graph.nodes("Place"):
                node = world.graph.node(p)
                if node.get("wiki") in mapping and node.get("name") and node["name"].lower() in name.lower():
                    kind = mapping[node["wiki"]]
                    break
        if not kind and name:  # a place made up in play: the closest kind by meaning
            import numpy as np
            texts = [f"{k['id'].replace('-', ' ')}: {k['day']}" for k in self.plan["place_kinds"]]
            vecs = np.asarray(_embed([name] + texts))
            vecs = vecs / (np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9)
            kind = kinds[int(np.argmax(vecs[1:] @ vecs[0]))]
        kind = kind or self.plan.get("start_kind") or kinds[0]
        self._place_kind_cache[name] = kind
        return kind

    def ambience_for(self, world) -> str:
        part = str((world.clock or {}).get("part", "")).lower()
        time = "night" if part in ("evening", "night", "late night") else "day"
        kind = self.place_kind(world)
        return self.files.get(f"amb-{kind}-{time}") or self.files.get(f"amb-{kind}-day", "")

    # ---- the moments
    def opening(self, world, session_id: str, fresh: bool) -> dict:
        """When a session opens: its own stinger (a new session), the theme, the place."""
        if not self.ready:
            return {}
        self.music = self.files.get("music-theme") or self.music_for("calm")
        self.mood = "theme"
        self.ambience = self.ambience_for(world)
        out = {"music": self.music, "ambience": self.ambience, "mood": self.mood}
        if fresh:  # one made for this session, the world's own, or (older worlds) the last session's
            older = [cid for cid in self.files if cid.startswith("sting-hook-")]
            sting = next((self.files[c] for c in (f"sting-hook-{session_id}", sound_plan.OPENING, *sorted(older, reverse=True))
                          if c in self.files), "")
            if sting:
                out["sting"] = sting
        return out

    def on_verdict(self, verdict: dict, challenge: bool) -> str:
        """The stinger for this verdict ("" for none): at most one per turn."""
        self.turn += 1
        self._turn_sfx = set()
        if (not self.ready or not verdict or str(verdict.get("rationale", "")).startswith("heuristic")
                or verdict.get("turn_type") != "action" or self.turn - self._last_sting < STING_COOLDOWN):
            return ""
        out = verdict.get("outcome")
        sting = ""
        if out in ("complication", "failure"):
            sting = self.files.get(f"sting-{out}", "")
        elif verdict.get("twist") and out in ("success", "partial"):
            sting = self.files.get("sting-reveal", "")
        elif out == "success" and challenge:
            sting = self.files.get("sting-success", "")
        if sting:
            self._last_sting = self.turn
        return sting

    def sentence_sfx(self, text: str) -> list:
        """The world's sounds this sentence names: at most two per turn, each once."""
        if not self.ready or len(self._turn_sfx) >= 2:
            return []
        best, best_id = 0.0, ""
        for cid, pats in self.cues:  # one sound per sentence: the best supported
            if cid in self._turn_sfx or self.turn - self._last_sfx.get(cid, -99) < SFX_COOLDOWN:
                continue
            sc = max((p.score(text) if hasattr(p, "score") else 2.0 * p.search(text)) for p in pats)
            if sc > best:
                best, best_id = sc, cid
        if not best_id:
            return []
        self._turn_sfx.add(best_id)
        self._last_sfx[best_id] = self.turn
        return [self.files[best_id]]

    def after_turn(self, world, player_input: str, dm_text: str, verdict: dict) -> dict:
        """The music and the bed after a turn: only what changes."""
        if not self.ready:
            return {}
        out = {}
        mood, scores = classify_mood(player_input, dm_text, verdict) if self.adapt else ("", {})
        if mood:
            if mood == self.mood or (self.mood == "theme" and mood == "calm"):
                self._lead, self._lead_n = "", 0
            else:
                self._lead_n = self._lead_n + 1 if mood == self._lead else 1
                self._lead = mood
                cur = scores.get(self.mood, 0.0)
                strike = (mood == "danger" and scores["_violence"] > 0
                          and scores["danger"] - cur >= DANGER_MARGIN)  # danger cuts in at once
                # escalating (calm -> mystery -> tense -> danger) follows the story at once when
                # the new mood leads clearly; calming down waits (two turns, three-turn dwell)
                up = (_INTENSITY.get(mood, -1) > _INTENSITY.get(self.mood, -1) >= 0
                      and scores[mood] - cur >= ESCALATE_MARGIN)
                settled = self.turn - self._changed_at >= MIN_DWELL or self.mood == "theme"
                if strike or up or (settled and self._lead_n >= SWITCH_TURNS):
                    music = self.music_for(mood)
                    self.mood, self._lead, self._lead_n = mood, "", 0
                    self._changed_at = self.turn
                    if music and music != self.music:
                        self.music = out["music"] = music
                    out["mood"] = mood
        amb = self.ambience_for(world)
        if amb != self.ambience:
            self.ambience = out["ambience"] = amb
        return out
