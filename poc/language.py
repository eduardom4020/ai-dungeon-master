"""The languages the game is played in (docs/languages.md).

Nothing is translated while you play: the model reads the player's line and
writes the story in the session's own language (agents.LANG). This module holds
what a language needs besides the model:

- the **pack**, lang/<code>.json: its name, a style rule for the writing, the
  voice, the fixed lines the CODE writes (the timeline, the panels, the DM's
  set answers) and word lists for effects. A new language is this file and
  game/lang/<code>.json for the window; lang_pack.py drafts both.
- `say()`: a fixed line in the session's language. Never a model call.
- `Translator`: the one-time translation of a world when it is first used in a
  language (wiki_translate.py), names first. Given names are never translated.

English needs no pack: every function here leaves its text alone without one.
"""
import json
import re
from pathlib import Path

LANG_DIR = Path(__file__).resolve().parent / "lang"
ENGLISH = "en"
BATCH = 6             # sentences per call
CONTEXT_LINES = 2     # sentences already translated, given for agreement
OPTIONS = {"temperature": 0.1, "top_p": 0.9}

_ARTICLE = re.compile(r"^(?:the|an?)\s+", re.I)
_CLOCK = re.compile(r"^(?P<year>[^,]*), (?P<day>\d+)(?:st|nd|rd|th) of (?P<month>.*), (?P<part>[^,]+)$")
_DAY = re.compile(r"^(?P<year>[^,]*), (?P<day>\d+)(?:st|nd|rd|th) of (?P<month>[^,]+)$")
_ENGLISH_WORDS = {"the", "and", "with", "is", "are", "you", "your", "his", "of", "to", "that", "was", "it"}


# ---- packs ------------------------------------------------------------------
class Pack:
    """lang/<code>.json. Only code, name and english_name are required: with no
    more than that the story is in the language, and the code's own lines and
    effects stay in English or neutral."""

    def __init__(self, data: dict):
        self.code, self.name = data["code"], data["name"]
        self.english_name = data["english_name"]
        self.style = data.get("style", "")
        self.preparing = data.get("preparing", "Preparing this world in your language (only the first time)...")
        self.voice = data.get("voice") or {}  # {"engine": "supertonic", "lang": "pt", "narrator", "he", "she"}
        self.clock, self.date = data.get("clock", "{day} {month} {year}, {part}"), data.get("date", "{day} {month} {year}")
        self.yes, self.no = set(data.get("yes", [])), set(data.get("no", []))
        self.article_words = [a.lower() for a in data.get("articles", [])]
        self.articles = re.compile(r"^(?:%s)\s+" % "|".join(self.article_words), re.I) if self.article_words else None
        # everyday trades and places: {"blacksmith": ["ferreiro", "ferreira"]} (he, she) or one form
        self.terms = {k: v if isinstance(v, list) else [v, v] for k, v in data.get("terms", {}).items()}
        self.name_examples = data.get("name_examples", [])  # [[an English name, its translation]]
        self.fixed = {_key(k): v for k, v in data.get("fixed", {}).items()}
        # [[regex on the English line, template]]: {1} is a group as it is (names
        # and quoted words are already in the language), {1:t} a fixed text, {1:c} a clock
        self.patterns = [(re.compile(rx, re.S), tpl) for rx, tpl in data.get("patterns", [])]
        # the same for what the Creator says and asks (creator_remote.py)
        self.creator = {_key(k): v for k, v in data.get("creator", {}).get("fixed", {}).items()}
        self.creator_patterns = [(re.compile(rx, re.S), tpl) for rx, tpl in data.get("creator", {}).get("patterns", [])]
        # word stems for the effects: {"whisper": [...], "shout", "emotions": {"fear": [...]}, ...}
        self.words = data.get("words", {})

    def stems(self, *path) -> list:
        w = self.words
        for p in path:
            w = w.get(p, {}) if isinstance(w, dict) else {}
        return [str(x).lower() for x in w] if isinstance(w, list) else []

    def yes_or_no(self, line: str) -> str:
        """"yes"/"no" when a short answer is made only of such words, else ""."""
        words = set(re.findall(r"[^\W\d_]+", line.lower()))
        if not words or len(words) > 5:
            return ""
        return "yes" if words <= self.yes else "no" if words <= self.no else ""

    def quotes(self, line: str) -> str:
        """Speech marked with a dash, in quotes. "— pergunta ela." after a
        question is the narrator's, not speech."""
        both = re.match(r'^\s*"([^"]+?[.!?…])\s+[—–]\s*([^"]+)"?\s*$', line)
        if both:  # what they do and, after a dash, what they say, all in one pair of quotes
            return f'{both[1]} "{both[2].strip()}"'
        rest = re.sub(r"^\s*[—–]\s*", "", line)
        if rest != line and rest[:1] in "\"“":  # both marks: — "Paga bem."
            return rest
        first = re.match(r"[^\W\d_]+", rest)
        if rest != line and first and first.group(0).lower() in self.stems("speech_verbs"):
            return rest
        return dash_to_quotes(line)

    def say(self, text: str) -> str:
        """A line the code wrote in English, in this language. One the pack
        doesn't have stays as it is: what a character said, or a name."""
        k = _key(text)
        if not k:
            return text
        if k in self.fixed:
            return self.fixed[k]
        if "\n" in str(text):
            return "\n".join(self.say(x) for x in str(text).split("\n"))
        when = self.when(k)
        if when is not None:
            return when
        for rx, tpl in self.patterns:
            m = rx.match(k)
            if m:
                def slot(s):
                    g, kind = m.group(int(s.group(1))), s.group(2)
                    if kind == "c":
                        return self.when(g) or g
                    if kind == "t":
                        return self.say(g)
                    return g.replace(" and ", f" {self.fixed.get('and', 'and')} ")
                return re.sub(r"\{(\d)(?::(\w))?\}", slot, tpl)
        return text

    def tell(self, text: str) -> str:
        """A line of the Creator's, in this language (as say())."""
        k = _key(text)
        if k in self.creator:
            return self.creator[k]
        for rx, tpl in self.creator_patterns:
            m = rx.match(k)
            if m:
                return re.sub(r"\{(\d)(?::t)?\}", lambda s: self.tell(m.group(int(s.group(1))))
                              if s.group(0).endswith(":t}") else m.group(int(s.group(1))), tpl)
        return self.say(text)

    def when(self, text: str):
        """"Year 200, 14th of Frostmonth, evening", or just the date."""
        for rx, tpl in ((_CLOCK, self.clock), (_DAY, self.date)):
            m = rx.match(_key(text))
            if m:
                return tpl.format(**{k: self.fixed.get(_key(v), v) for k, v in m.groupdict().items()})
        return None


def pack(code: str):
    """The language's pack, or None for English and unknown codes."""
    code = str(code or "").strip()
    if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})?", code) or code.lower() == ENGLISH:
        return None
    f = next((f for f in LANG_DIR.glob("*.json") if f.stem.lower() == code.lower()), None)
    return Pack(json.loads(f.read_text(encoding="utf-8"))) if f else None


def codes() -> list:
    return [ENGLISH, *sorted(f.stem for f in LANG_DIR.glob("*.json"))]


# ---- small helpers ------------------------------------------------------------
def _key(text: str) -> str:
    return " ".join(str(text or "").split())


def name_key(name: str) -> str:
    """"Ashwick -- the Red Griffin tavern" -> "red griffin tavern"."""
    name = _key(name).split(" -- ", 1)[-1]
    return _ARTICLE.sub("", name).lower()


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _short(text: str, n: int = 110) -> str:
    text = _key(text)
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


def gender_of(text: str) -> str:
    """"he", "she" or "" from the pronouns a character's page uses."""
    t = str(text or "").lower()
    she = len(re.findall(r"\b(?:she|her|hers|woman|girl|lady|widow)\b", t))
    he = len(re.findall(r"\b(?:he|him|his|man|boy|lord)\b", t))
    return "she" if she > he else "he" if he > she else ""


def looks_english(text: str) -> bool:
    words = re.findall(r"[a-z']+", text.lower())
    return len(words) >= 5 and sum(w in _ENGLISH_WORDS for w in words) / len(words) > 0.2


def _tidy(reply: str, source: str) -> str:
    """The model's reply without the wrapping it sometimes adds."""
    t = str(reply or "").strip().replace("*", "" if "*" not in source else "*")
    t = re.sub(r"^```\w*\n|\n```$", "", t).strip()
    if not re.search(r'["“”]', source) and re.fullmatch(r'["“][^"“”]*["”]', t):
        t = t[1:-1].strip()
    return t


def acceptable(source: str, out: str, to_english: bool = False) -> bool:
    if not out or not re.search(r"\w", out):
        return False
    if len(source) >= 20 and not 0.35 <= len(out) / len(source) <= 2.5:
        return False
    if len(source) < 20 and len(out) > 80:
        return False
    if ('"' in source) != bool(re.search(r'["“”«»]', out)) and not to_english:  # speech stays speech
        return False
    return to_english or not looks_english(out)


def translate_call(system: str, user: str, max_tokens: int = 400, temperature: float = 0.1,
                   json_format=False) -> str:
    """One call to the game's model. Not agents.chat: that swaps the word
    "Kael" for the player's name, which a translation must never do."""
    from ollama_client import chat
    content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                      options={**OPTIONS, "temperature": temperature, "num_predict": max_tokens},
                      json_format=json_format)
    return content


# ---- prompts --------------------------------------------------------------------
def out_system(p: Pack) -> str:
    return (f"You translate the texts of a tabletop roleplaying game's world into {p.english_name}. {p.style}\n"
            "- Translate what each line means; add nothing, leave nothing out, never answer or continue it.\n"
            "- Keep the tense, the punctuation and any double quotes.\n"
            "- NAMES gives the fixed translation of this world's names: use it, with the articles and "
            "contractions the grammar needs. Any other given name, surname or invented place name stays exactly as "
            "it is; only a title or trade with it is translated (\"Captain\", \"the Innkeeper\").\n"
            "- The input is numbered lines, \"1| ...\". Reply with the same numbers, one translated line "
            "each, and nothing else.")


_DASH_SPEECH = re.compile(r"^\s*[—–-]\s*(?P<said>[^—–]+?)\s*(?:[—–]\s*(?P<rest>.+))?$", re.S)


def dash_to_quotes(text: str) -> str:
    """Spoken words marked with a dash, as many languages write them, in the
    double quotes the engine reads: "— Oi! — digo." -> "\\"Oi!\\" digo."."""
    m = _DASH_SPEECH.match(text)
    if not m or '"' in text:
        return text
    return f'"{m["said"]}"' + (f' {m["rest"]}' if m["rest"] else "")


NAMES_SYSTEM = """You translate the names of a roleplaying game's world from English into {language}. \
Return ONLY JSON: an object with each number as a key and the translation as its value.
- A person's own name never changes ("Mira Hale", "Vexin"); only a title before it or a trade after it \
is translated ("Captain", "the Innkeeper").
- The words after KEEP in the brackets never change: copy them letter by letter and translate the rest.
- A name made of ordinary words is translated the way a published novel would ("the old mill", \
"the Red Griffin tavern", "Frostmonth"), and a description too ("the man in the black coat").
- The note in brackets says what it is; use the right gender. Don't translate the note.
- No article at the start. The same word gets the same translation in every name."""

OWN_SYSTEM = """You sort words found in the names of a fictional world. For each numbered word, shown with the \
name it is in, answer:
- "name": a given name, a surname, a real town or country, a word that isn't English, or a coined word that is \
only a name, also when it is two words joined together (Ashwick, Winterfell, Stonebridge, Harlow, Mordor).
- "word": an ordinary English dictionary word used for what it means (Red, Griffin, Market, Doom, Tavern, Anvil, \
Guild), also in the plural.
Return ONLY JSON: an object with each number as a key and "name" or "word" as its value."""


class Translator:
    """Translates a world, once (wiki_translate.py)."""

    def __init__(self, p: Pack, world_dir=None, ask=None):
        self.pack = p
        self.ask = ask or translate_call
        self.names, self.strings = {}, {}      # {name key: {"en", "to", "g"}}, {source line: translation}
        self.recent = []                       # the last translated lines, for agreement
        self.failed = set()                    # kept as they were after two tries
        self.calls = self.fallbacks = 0
        self.people, self.coined = set(), set()  # words that are never translated (own_words)
        if world_dir:
            self.names.update(_read(Path(world_dir) / "lang" / p.code / "names.json"))
        self.coined |= {e["en"].lower() for e in self.names.values()
                        if e["en"] == e["to"] and e["en"][:1].isupper() and " " not in e["en"]}

    def add_name(self, en: str, to: str, g: str = ""):
        self.names[name_key(en)] = {"en": _ARTICLE.sub("", _key(en).split(" -- ", 1)[-1]), "to": to, "g": g}

    # ---- names
    def name(self, en: str):
        """A name's translation, capitalised for a label; None if unknown."""
        fixed = self.pack.fixed.get(_key(en))
        if fixed:
            return fixed
        if " -- " in en:  # "Ashwick -- the Red Griffin tavern": each part
            return " -- ".join(self.name(x) or x for x in _key(en).split(" -- "))
        e = self.names.get(name_key(en))
        return _cap(e["to"]) if e else None

    def names_in(self, text: str, translated: bool = False) -> list:
        """The names a text mentions, longest first (a part of a longer name
        that was already found is left out). Everyday words people use as names
        ("the smith", "the inn") aren't here: a sentence reads better when the
        model picks its own word. They only serve labels and links."""
        entries = sorted((e for e in self.names.values() if " " in e["en"] or not e["en"].islower()),
                         key=lambda e: -len(e["to" if translated else "en"]))
        out, rest = [], text
        for e in entries:
            form = e["to" if translated else "en"]
            m = _find(rest, form) if form else None
            if m:
                out.append(e)
                rest = rest[:m[0]] + "\x00" * (m[1] - m[0]) + rest[m[1]:]
        return out[:14]

    def _names_block(self, entries: list, reverse: bool = False) -> str:
        rows = []
        for e in entries:
            a, b = (e["to"], e["en"]) if reverse else (e["en"], e["to"])
            rows.append(f"{a} = {b}" + (f" ({e['g']})" if e.get("g") else ""))
        return "NAMES:\n" + "\n".join(dict.fromkeys(rows)) + "\n\n" if rows else ""

    def _fix_names(self, source: str, out: str) -> str:
        """A name left in English although it has a translation, and a surname
        that was translated although it must not be."""
        for e in self.names_in(source):
            first, _, rest = e["to"].partition(" ")
            if rest and e["en"] == e["to"] and not _find(out, e["to"]):
                m = re.search(rf"(?<!\w){re.escape(first)}((?:[ -][A-ZÀ-Ý][\w'’-]*)+)", out)
                if m and not any(w in source for w in m.group(1).split()):
                    out = out[:m.start()] + e["to"] + out[m.end():]
            if e["en"].lower() != e["to"].lower() and not _find(out, e["to"]):
                m = _find(out, e["en"])
                if m:
                    out = out[:m[0]] + e["to"] + out[m[1]:]
        return out

    def known(self, text: str):
        """The translation, if no model call is needed; else None."""
        k = _key(text)
        if not k or not re.search(r"[^\W\d_]", k):
            return text
        if k in self.strings:
            return self.strings[k]
        said = self.pack.say(k)
        return said if said != k or k in self.failed else None

    # ---- lines
    def prime(self, items: list):
        """Translate these (text, speaker) now, a few per call, in order."""
        todo, seen = [], set()
        for text, speaker in items:
            for line in str(text).split("\n"):
                if self.known(line) is None and _key(line) not in seen:
                    seen.add(_key(line))
                    todo.append((_key(line), speaker))
        for i in range(0, len(todo), BATCH):
            self._batch(todo[i:i + BATCH])

    def text(self, text: str, speaker: str = "") -> str:
        self.prime([(text, speaker)])
        return "\n".join(self._now(line) for line in str(text).split("\n"))

    def _now(self, line: str) -> str:
        t = self.known(line)
        return line if t is None else t

    def _batch(self, items: list):
        out = self._ask_lines(items, 0.1)
        for i, (line, speaker) in enumerate(items):
            t = out.get(i + 1, "")
            if not acceptable(line, t):  # once more, on its own
                t = self._ask_lines([(line, speaker)], 0.4).get(1, "")
            if acceptable(line, t):
                t = self._fix_names(line, t)
                self.strings[_key(line)] = t
                self.recent = (self.recent + [t])[-CONTEXT_LINES:]
            else:
                self.fallbacks += 1
                self.failed.add(line)
                print(f"[language] not translated: {line[:80]!r}", flush=True)

    def _ask_lines(self, items: list, temperature: float) -> dict:
        lines = [t for t, _ in items]
        who = []
        for i, (_, sp) in enumerate(items):
            if sp and sp != "DM":
                g = (self.names.get(name_key(sp)) or {}).get("g", "")
                who.append(f"Line {i + 1} is said by {sp}" + (f" ({g})." if g else "."))
        user = self._names_block(self.names_in("\n".join(lines)))
        if self.recent:
            user += "JUST BEFORE (already translated, only for agreement):\n" + "\n".join(self.recent) + "\n\n"
        if who:
            user += " ".join(who) + "\n\n"
        user += "TRANSLATE:\n" + "\n".join(f"{i + 1}| {t}" for i, t in enumerate(lines))
        try:
            self.calls += 1
            reply = self.ask(out_system(self.pack), user, max_tokens=60 + sum(map(len, lines)), temperature=temperature)
        except Exception as e:  # noqa: BLE001 -- the game goes on, in English
            print(f"[language failed: {type(e).__name__}: {e}]", flush=True)
            return {}
        found = {int(n): _tidy(t, lines[int(n) - 1]) for n, t in re.findall(r"(?m)^\s*(\d+)\s*\|\s*(.+?)\s*$", reply)
                 if 1 <= int(n) <= len(lines)}
        if not found and len(lines) == 1:  # one line, answered without its number
            found = {1: _tidy(reply, lines[0])} if "\n" not in reply.strip() else {}
        return found

    def learn_names(self, items: list, check: bool = False) -> dict:
        """[(English name, what it is, "he"/"she"/"")] -> {name: translation}.
        A person's own name never changes, whatever the model says. check (the
        build step): each one is translated back to English by a call that
        doesn't see the original; one that comes back as something else ("the
        Red Griffin" -> "Águia Vermelha" -> "Red Eagle") is asked for again,
        and marked "check" for the Creator if it still does."""
        own = self.own_words(items)
        out = {n: _bare(n) for n, *_ in items}
        fixed = {n: self.pack.terms[_bare(n).lower()][g == "she"] for n, _, g in items if _bare(n).lower() in self.pack.terms}
        out.update(fixed)
        todo = [it for it in items if it[0] not in fixed  # nor what is all own name
                and len(own[it[0]]) < len(_words(_bare(it[0])))]
        for temperature in (0.0, 0.4):  # again for a reply that lost a word it had to keep
            if todo:
                out.update(self._ask_names(todo, temperature, own))
                todo = [it for it in todo if out[it[0]] == _bare(it[0]) and own[it[0]]]
        doubts = {}
        if check:
            for attempt in (1, 2, 3):
                todo = [it for it in items if (it[0] in doubts or attempt == 1)
                        and it[0] not in fixed and out[it[0]].lower() != _bare(it[0]).lower()]
                if not todo:
                    break
                back = self._back([out[n] for n, *_ in todo])
                for n, *_ in todo:
                    score = _same_words(_bare(n), back.get(out[n], ""))
                    if score >= 1:
                        doubts.pop(n, None)
                    elif n not in doubts or score > doubts[n][0]:
                        doubts[n] = (score, out[n], back.get(out[n], ""))
                if not doubts or attempt == 3:
                    break
                again = [(n, f"{k + '; ' if k else ''}not \"{doubts[n][1]}\", which means \"{doubts[n][2]}\"", g)
                         for n, k, g in items if n in doubts]
                out.update(self._ask_names(again, 0.5, own))
        for n, kind, g in items:
            if n in doubts:
                out[n] = doubts[n][1]
            self.add_name(n, out[n], g)
            if n in doubts:
                self.names[name_key(n)]["check"] = doubts[n][2]
        return out

    def own_words(self, items: list) -> dict:
        """{name: [its words that are never translated]}. A person's: all but
        titles and trades, in code. In other names the model says which words
        are names and which are ordinary ("Blackpine" / "Ridge"); code then
        holds every translation to it."""
        out, ask = {}, {}
        person = lambda n, kind: kind.startswith("a person's name") and not _ARTICLE.match(n)
        for n, kind, _ in items:
            if person(n, kind):
                out[n] = person_words(n)
                self.people |= {w.lower() for w in out[n]}
        for n, kind, _ in items:
            if n not in out and "calendar" not in kind and "the year" not in kind:
                for w in _words(_bare(n)):
                    if w[:1].isupper() and w.lower() not in self.coined | self.people:
                        ask.setdefault(w, f'{w} (in "{_bare(n)}"{", " + kind if kind else ""})')
        words = list(ask)
        for i in range(0, len(words), 15):
            part = words[i:i + 15]
            try:
                self.calls += 1
                data = json.loads(self.ask(OWN_SYSTEM, "\n".join(f"{j + 1}. {ask[w]}" for j, w in enumerate(part)),
                                           max_tokens=40 + 8 * len(part), temperature=0.0,
                                           json_format=_numbered(len(part), ["name", "word"])))
                self.coined |= {w.lower() for j, w in enumerate(part) if data.get(str(j + 1)) == "name"
                                and not _in_dictionary(w)}  # "Griffin", "Watch": it called them names
            except Exception as e:  # noqa: BLE001
                print(f"[language failed: {type(e).__name__}: {e}]", flush=True)
        for n, kind, _ in items:
            if n in out:
                continue
            bare = _bare(n)
            words = _words(bare)
            # "Borin's farm" and the alias "hale" keep a person's name; "the
            # stone bridge" isn't about Captain Stone.
            out[n] = [w for w in words if w.lower() in self.coined or (w.lower() in self.people and (
                len(words) == 1 or re.search(re.escape(w) + r"['’]s\b", bare)))]
        return out

    def _back(self, forms: list) -> dict:
        try:
            self.calls += 1
            data = json.loads(self.ask(
                f"You translate names from {self.pack.english_name} into plain English. Return ONLY JSON: "
                "an object with each number as a key and the English as its value.",
                "\n".join(f"{i + 1}. {f}" for i, f in enumerate(forms)),
                max_tokens=80 + 20 * len(forms), temperature=0.0, json_format=_numbered(len(forms))))
            return {f: str(data.get(str(i + 1), "")) for i, f in enumerate(forms)}
        except Exception as e:  # noqa: BLE001
            print(f"[language failed: {type(e).__name__}: {e}]", flush=True)
            return {}

    def _ask_names(self, items: list, temperature: float, own: dict) -> dict:
        keep = lambda n: "KEEP " + " ".join(own[n]) if own[n] else ""
        rows = [f"{i + 1}. {_bare(n)}" + (f" [{', '.join(filter(None, (k, g, keep(n))))}]" if k or g or own[n] else "")
                for i, (n, k, g) in enumerate(items)]
        system = NAMES_SYSTEM.replace("{language}", self.pack.english_name) + "".join(
            f"\nExample: {a} -> {b}" for a, b in self.pack.name_examples)
        try:
            self.calls += 1
            data = json.loads(self.ask(system, "\n".join(rows),
                                       max_tokens=80 + 25 * len(rows), temperature=temperature,
                                       json_format=_numbered(len(rows))))
        except Exception as e:  # noqa: BLE001
            print(f"[language failed: {type(e).__name__}: {e}]", flush=True)
            data = {}
        out = {}
        for i, (n, kind, g) in enumerate(items):
            bare = _bare(n)
            to = data.get(str(i + 1)) if isinstance(data, dict) else None
            to = re.sub(r"\s*[\[(].*$", "", str(to or "")).strip(" .\"'")
            if self.pack.articles:
                to = self.pack.articles.sub("", to)
            if not to or len(to) > 3 * len(bare) + 20 or any(not _find(to, w) for w in own[n]):
                to = bare
            if bare.islower() and "call a character" in kind:  # "the stranger", not "the Stranger"
                to = to.lower()
            out[n] = to
        return out

def _numbered(n: int, choices: list = None) -> dict:
    """The JSON schema {"1": "...", ..., "n": "..."}: one short string each. (Asked
    only for "JSON", the model explained every name word by word.)"""
    keys = [str(i + 1) for i in range(n)]
    value = {"type": "string", "enum": choices} if choices else {"type": "string", "maxLength": 60}
    return {"type": "object", "properties": {k: value for k in keys},
            "required": keys, "additionalProperties": False}


def _bare(name: str) -> str:
    return _ARTICLE.sub("", _key(name).split(" -- ", 1)[-1])


def _same_words(a: str, b: str) -> float:
    """How many of a name's words came back (by their first letters, so
    "miller's" and "miller", "smith" and "smithy" are the same)."""
    words = lambda t: [w[:5] for w in re.findall(r"[^\W\d_]+", t.lower())
                       if w not in ("the", "a", "an", "of", "in", "with", "at", "s", "and", "on", "from", "who")]
    wa, wb = words(a), words(b)
    return sum(w in wb for w in wa) / len(wa) if wa else 1.0


def _in_dictionary(word: str) -> bool:
    """An ordinary English word, by the embedding model's vocabulary (~30k)."""
    try:
        import agents
        return agents._is_common_word(word)
    except Exception:  # noqa: BLE001 -- no embedding model here: the language model's word stands
        return False


def _words(name: str) -> list:
    """Its words, without the "s" of "Borin's"."""
    return re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.sub(r"['’]s\b", "", name))


def person_words(name: str) -> list:
    """The words of a person's name that never change: all but titles before it
    and what follows "the" ("Captain Mira Hale" -> Mira Hale, "Joel the
    Innkeeper" -> Joel). A title on its own ("Captain") isn't a name."""
    head = re.split(r"\s*,?\s+(?:the|of the)\s+", _key(name), maxsplit=1, flags=re.I)[0]
    return [w for w in _words(head) if w.lower() not in _TITLES]


_TITLES = set("""captain doctor dr doc father mother brother sister lord lady sir dame old young elder king queen
prince princess duke duchess count countess baron baroness emperor empress knight squire master mistress mister mr
mrs ms miss madam madame saint st uncle aunt grandfather grandmother granny widow sergeant sgt corporal private
lieutenant lt major colonel general admiral commander commodore ensign marshal officer detective inspector constable
sheriff deputy agent chief chancellor president minister mayor governor senator ambassador magistrate judge
professor prof teacher nurse priest priestess bishop abbot abbess monk friar reverend high archmage mage wizard witch
sorcerer sorceress druid shaman innkeeper barkeep bartender blacksmith smith miller baker butcher merchant hunter
huntress trapper guard guardsman warden ranger scout soldier farmer fisherman healer herbalist cook tailor carpenter
boatman ferryman beggar thief and""".split())


def _find(text: str, form: str, taken=()) -> tuple:
    """(start, end) of a whole-word mention outside `taken`, or None."""
    for m in re.finditer(r"(?<!\w)" + re.escape(form) + r"(?!\w)", text, re.I):
        if all(m.end() <= a or m.start() >= b for a, b in taken):
            return m.span()
    return None


def _read(f: Path) -> dict:
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}
