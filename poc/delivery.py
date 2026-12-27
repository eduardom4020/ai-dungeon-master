"""Delivery and emotion tags for each sentence the player sees (milestone 1
plan, section 2a, "Sentence by sentence, with emotion"). The Godot client
renders a sentence from its tag: a whisper is soft and slow, a shout is a
burst bubble that shakes, a document is a card...

    tagger = Tagger()                       # one per message (speaker block)
    tagger.tag("His voice drops to a whisper.")      -> normal (it announces)
    tagger.tag('"Run."')                    -> whisper (carried from the line before)

Deterministic rules only, no model call (a model call per sentence would
add seconds to every turn). Measured on hand-labelled sentences from real
playtests: evals/tag_eval.py, evals/delivery_gold.jsonl.

delivery: normal | whisper | shout | thought | sound | document
emotion:  none | fear | anger | joy | sorrow | tension, intensity 0-3
"""
import re

QUOTE = re.compile(r'["“”]')
# A speech verb is speech only with something said: a quote in the sentence,
# or a dialogue tag after a comma ("..., Tomás mutters"). "The latch hisses"
# is a sound, not a whisper.
_TAG = r"(?:,|—|–)" + r'["”’]?' + r"\s*(?:[A-Z][\w’'.-]*(?:\s+[A-Z][\w’'.-]*)*|he|she|they|it)\s+"
WHISPER_VERB = r"(?:whisper(?:s|ed|ing)?|murmur(?:s|ed|ing)?|mutter(?:s|ed|ing)?|hiss(?:es|ed|ing)?|breathes)"
SHOUT_VERB = r"(?:shout(?:s|ed|ing)?|yell(?:s|ed|ing)?|scream(?:s|ed|ing)?|roar(?:s|ed|ing)?|bellow(?:s|ed|ing)?|" \
             r"cr(?:ies|ied) out|thunder(?:s|ed)?)"
# Only as a dialogue tag ('"Enough," he snaps'): "his gaze snaps to the vent" is not speech.
SHOUT_TAG_ONLY = r"(?:snap(?:s|ped)|bark(?:s|ed))"
WHISPER_ANYWHERE = re.compile(r"\b(?:under (?:his|her|their|my) breath|barely audible|sotto voce|in a whisper|"
                              r"quieter|softly|hushed|in a low voice|voice (?:is )?(?:low|soft)|"
                              r"(?:voice|it) (?:drops?|dropping|lowers?|lowering|falls?) to an? (?:barely audible )?"
                              r"(?:\w+ )?(?:whisper|murmur)|whispered)\b", re.I)
SHOUT_ANYWHERE = re.compile(r"\b(?:at the top of (?:his|her|their|my) lungs|voice (?:rises|rising) to a (?:shout|roar|yell))\b", re.I)
ANNOUNCE_WHISPER = re.compile(r"\b(?:voice|it) (?:drops?|dropping|lowers?|lowering|falls?)\b(?: to an? (?:\w+ )*(?:whisper|murmur))?|"
                              r"\blean(?:s|ing)? (?:in|closer)\b.*\bvoice\b|\blowering (?:his|her|their) voice\b", re.I)
ANNOUNCE_SHOUT = re.compile(r"\bvoice (?:rises|rising|booms|booming)\b", re.I)
ONOMATOPOEIA = {"crack", "bang", "boom", "thud", "clang", "crash", "creak", "hiss", "beep", "click", "snap",
                "thump", "whoosh", "drip", "clank", "slam", "rumble", "buzz", "ping", "pop", "zap", "knock"}
DOC_CONTEXT = re.compile(r"\b(?:screen|display|terminal|console|monitor|badge|wristband|readout|sign|signs|note|"
                         r"letter|page|ledger|scrawl\w*|inscri\w+|etched|carved|written|reads|spells?|flash\w*)\b", re.I)
CAPS_RUN = re.compile(r"\b[A-Z][A-Z0-9-]{2,}(?:[ :]+[A-Z0-9][A-Z0-9-]*)+\b")  # "SECTOR 8 LOCKDOWN"
WRITTEN_WORDS = re.compile(r"\b(?:flash\w*|glow\w*|scrawl\w*|written|etched|carved|reads|spells?)\b[^.]*\b(?:letters|words|text|script)\b|"
                           r"\b(?:note|letter|sign|page|scrawl)\w*[^.]*['‘“\"][^'’”\"]{8,}['’”\"]", re.I)
THOUGHT = re.compile(r"^(?:you (?:think|wonder|realize|realise)|a thought\b|in your (?:head|mind)|your inner voice)", re.I)

EMOTION_WORDS = {
    "fear": (r"fear|afraid|terror|terrif\w*|dread|panic\w*|trembl\w*|shiver\w*|pale|corpse|dead\b|blood|"
             r"as if something|something (?:wetter|darker|dragg\w*)|convuls\w*|guttural|flesh|glisten\w*|slick|"
             r"buried|stitched|"
             r"chitter\w*|skitter\w*|wet\b|dragg\w*|crawl\w*|too many|too wide|wrong\b|flinch\w*|recoil\w*|"
             r"horror|scream\w*|bone\b|teeth|alive\b|monster|creature|gasp\w*|knuckles whiten|whiten\w*|"
             r"freez\w*|planted|erasure|reflection"),
    "anger": (r"anger|angr\w*|rage|furious|fury|snarl\w*|growl\w*|glar\w*|venom\w*|spit\w*|disgust\w*|"
              r"bitter\w*|razor|sneer\w*|goddamn|damn\b|curs\w*|seeth\w*|pulveriz\w*|smash\w*"),
    "sorrow": (r"sorrow|grief|griev\w*|weep\w*|tears?\b|sob\w*|mourn\w*|sad\w*|voice (?:cracks|cracked|breaks|broke)|"
               r"broken\b|lost\b|vanished|took it all away|unspoken|raw\b"),
    "joy": r"laugh\w*|chuckl\w*|smil\w*|grin\w*|delight\w*|cheer\w*|joy\w*|warmly|beam\w*",
    "tension": (r"tens\w*|tight\w*|grip\w*|jaw\b|wrist\w*|warning|static|groan\w*|creak\w*|hiss\w*|silence|"
                r"still\b|careful\w*|slow\w*|sharp\w*|flicker\w*|lock\w*|seal\w*|alert|clench\w*|glanc\w*|"
                r"twitch\w*|hitch\w*|calculat\w*|measured|edge\b|rattl\w*|lunge\w*|snatch\w*|yank\w*|"
                r"dig\w*|crimson|breach|urgent|throbb\w*|hover\w*|exhal\w*|stutter\w*|glitch\w*|"
                r"blade|cuts? through|vise|bruis\w*"),
}
_EMO = {k: re.compile(r"\b(?:" + v + r")", re.I) for k, v in EMOTION_WORDS.items()}
INTENSIFIERS = re.compile(r"\b(?:suddenly|violently|so hard|too|again|harder|louder|frantic\w*|desperat\w*|"
                          r"slams?|explod\w*|shatter\w*)\b|!", re.I)


class Words:
    """The same cues in another language, from its pack's word lists
    (lang/<code>.json, "words"): stems, matched at the start of a word."""

    def __init__(self, pack):
        def rx(*path):
            stems = pack.stems(*path)
            return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, stems)) + r")", re.I) if stems else None
        self.whisper, self.shout, self.sounds = rx("whisper"), rx("shout"), rx("sounds")
        self.written, self.thought, self.stronger = rx("written"), rx("thought"), rx("stronger")
        self.emotions = {k: rx("emotions", k) for k in EMOTION_WORDS}


def _speech_with(verb: str, text: str) -> bool:
    """The verb used as a dialogue verb: with a quote in the sentence, or as
    a tag after a comma ("..., Tomás mutters")."""
    if not re.search(r"\b" + verb + r"\b", text, re.I):
        return False
    return bool(QUOTE.search(text) or re.search(_TAG + verb + r"\b", text))


class Tagger:
    """Tags the sentences of ONE message (a speaker's block) in order: a line
    that announces a whisper or a shout without saying anything carries that
    delivery to the next quoted sentence."""

    def __init__(self, speaker: str = "DM", mood: str = "", words: "Words" = None):
        self.words = words  # None: English
        self.carry = ""
        self.speaker = speaker  # "DM" or an NPC's name
        self.mood = mood  # the turn's mood, e.g. the Referee's outcome ("complication")
        self.last_emotion = ("none", 0)

    def tag(self, text: str) -> dict:
        t = text.strip()
        delivery = self._delivery(t)
        emotion, intensity = self._emotion(t, delivery)
        if emotion == "none" and self.last_emotion[0] != "none":
            # A line with no cue of its own ("Not now.") keeps the message's
            # mood, at the lowest strength.
            emotion, intensity = self.last_emotion[0], 1
        self.last_emotion = (emotion, intensity)
        return {"delivery": delivery, "emotion": emotion, "intensity": intensity}

    def _delivery_in(self, w: "Words", t: str) -> str:
        n = len(re.findall(r"[^\W\d_]+", t))
        if 0 < n <= 4 and t.endswith("!") and ((w.sounds and w.sounds.match(t)) or t.isupper()):
            return "sound"
        if self.speaker == "DM" and w.thought and w.thought.match(t) and not t.rstrip('"”').endswith("?"):
            return "thought"
        if w.written and w.written.search(t) and (CAPS_RUN.search(t) or re.search(r"[\"“'‘][^\"”'’]{8,}[\"”'’]", t)):
            return "document"
        has_quote = bool(QUOTE.search(t)) or self.speaker != "DM"
        for kind, rx in (("whisper", w.whisper), ("shout", w.shout)):
            if rx and rx.search(t):
                if has_quote:
                    self.carry = ""
                    return kind
                self.carry = kind  # it announces the next line
                return "normal"
        if not has_quote:
            return "normal"
        if "!!" in t:
            return "shout"
        carried, self.carry = self.carry, ""
        return carried or "normal"

    def _delivery(self, t: str) -> str:
        if self.words is not None:
            return self._delivery_in(self.words, t)
        words = re.findall(r"[A-Za-z]+", t)
        if 0 < len(words) <= 4 and (words[0].lower().rstrip("s") in ONOMATOPOEIA or
                                    (t.isupper() and t.rstrip().endswith("!"))):
            return "sound"
        if self.speaker == "DM" and THOUGHT.search(t) and not t.rstrip('"”').endswith("?"):
            return "thought"  # the narrator voicing the character's mind, not an NPC asking
        if DOC_CONTEXT.search(t) and (CAPS_RUN.search(t) or WRITTEN_WORDS.search(t)):
            return "document"
        has_quote = bool(QUOTE.search(t))
        if WHISPER_ANYWHERE.search(t) and (has_quote or re.search(r"\bwhispered\b", t)):
            self.carry = ""
            return "whisper"
        if SHOUT_ANYWHERE.search(t) and has_quote:
            self.carry = ""
            return "shout"
        if _speech_with(WHISPER_VERB, t):
            self.carry = ""
            return "whisper"
        if (_speech_with(SHOUT_VERB, t) or re.search(_TAG + SHOUT_TAG_ONLY + r"\b", t)
                or (has_quote and ("!!" in t or re.search(r"\b[A-Z]{3,}!", t)))):
            self.carry = ""
            return "shout"
        if not has_quote:
            if ANNOUNCE_WHISPER.search(t):
                self.carry = "whisper"
            elif ANNOUNCE_SHOUT.search(t):
                self.carry = "shout"
            return "normal"
        carried, self.carry = self.carry, ""
        return carried or "normal"

    def _emotion(self, t: str, delivery: str):
        emo, strong = (self.words.emotions, self.words.stronger) if self.words is not None else (_EMO, INTENSIFIERS)
        scores = {k: len(rx.findall(t)) if rx else 0 for k, rx in emo.items()}
        # fear and anger outrank plain tension when both are present
        weighted = {k: v * (1.5 if k in ("fear", "anger", "sorrow", "joy") else 1.0) for k, v in scores.items()}
        best = max(weighted, key=weighted.get)
        if weighted[best] == 0:
            if delivery == "shout":
                return "anger", 2
            if self.mood in ("complication", "failure"):
                return "tension", 1
            if QUOTE.search(t) or t.endswith("?"):
                return "none", 0
            return "none", 0
        raw = scores[best] + (len(strong.findall(t)) if strong else t.count("!")) * 0.5 + (1 if delivery == "shout" else 0)
        intensity = 1 if raw < 2 else 2 if raw < 3.5 else 3
        return best, intensity
