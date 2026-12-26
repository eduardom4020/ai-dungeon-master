"""Playing in another language (docs/multilingual-plan.md).

The game thinks in English: its prompts, the Referee, every regular
expression in agents.py and the English-only embedding model. Given
Portuguese lines directly, 8 of 10 of its decisions came out wrong (who is
addressed, whether time passed, whether Kael moved, even "sim" as a yes). So
the engine, the saved world and its history stay English, and this module
translates at the edge:

    player's line --to_engine()--> English engine --localize(msg)--> window

    tr = Translator(pack("pt-BR"), world_dir=..., path=<session>/language-pt-BR.json)
    tr.to_engine("Pergunto ao Grimbold...")   -> "I ask Grimbold..."
    tr.localize({"type": "sentence", ...})    -> the same message, in Portuguese

A language is one file, lang/<code>.json (the "pack"): its name, a style
rule, the game's fixed strings, and patterns for the lines the code builds.
Those never reach the model. Everything else is translated by the game's own
local model, once: results are kept with the session. Names come from the
world's names.json, made in the build step (wiki_translate.py), so a tavern
has the same name in the glossary, the narration and the player's lines.

Models propose, code commits: a reply that is empty, still English, far too
long or missing lines is asked for once more, then the English is shown.
"""
import json
import re
import threading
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
    def __init__(self, data: dict):
        self.code, self.name = data["code"], data["name"]
        self.english_name = data["english_name"]
        self.style = data.get("style", "")
        self.preparing = data.get("preparing", "Translating this world's names...")
        self.voice = bool(data.get("voice", False))  # can the narrator speak it?
        self.clock, self.date = data["clock"], data["date"]
        self.yes, self.no = set(data["yes"]), set(data["no"])
        self.articles = re.compile(r"^(?:%s)\s+" % "|".join(data["articles"]), re.I) if data.get("articles") else None
        self.examples = data.get("examples", [])  # [[the player's line, its English]]
        # everyday trades and places: {"blacksmith": ["ferreiro", "ferreira"]} (he, she) or one form
        self.terms = {k: v if isinstance(v, list) else [v, v] for k, v in data.get("terms", {}).items()}
        self.name_examples = data.get("name_examples", [])  # [[an English name, its translation]]
        self.fixed = {_key(k): v for k, v in data["fixed"].items()}
        # [[regex on the English line, template]]: {1} is a group as a name,
        # {1:t} a group translated as text, {1:c} a clock
        self.patterns = [(re.compile(rx, re.S), tpl) for rx, tpl in data["patterns"]]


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
    return (f"You translate a tabletop roleplaying game from English into {p.english_name}. {p.style}\n"
            "- Translate what each line means; add nothing, leave nothing out, never answer or continue it.\n"
            "- Keep the tense, the punctuation and any double quotes.\n"
            "- NAMES gives the fixed translation of this world's names: use it, with the articles and "
            "contractions the grammar needs. Any other given name, surname or invented place name stays exactly as "
            "it is; only a title or trade with it is translated (\"Captain\", \"the Innkeeper\").\n"
            "- The input is numbered lines, \"1| ...\". Reply with the same numbers, one translated line "
            "each, and nothing else.")


def in_system(p: Pack) -> str:
    return (f"You translate a player's message in a tabletop roleplaying game from {p.english_name} into "
            "plain English.\n"
            "- The player says what their character does or says: a verb with no subject in the first person "
            "is \"I ...\". Weather and events have no \"I\": they are \"It ...\" or \"There ...\". Keep the person, "
            "the tense, questions and commands as they are.\n"
            "- Translate exactly what is written, even if it is impossible or strange. Add nothing, soften "
            "nothing, never answer it.\n"
            "- Spoken words stay in double quotes. A line that opens with a dash is spoken words: put them in "
            "double quotes.\n"
            "- NAMES gives this world's names in English: use them exactly. Other names stay as written; only a title or trade with a name becomes English.\n"
            "- Reply with the English translation only."
            + "".join(f"\n{p.name}: {a}\nEnglish: {b}" for a, b in p.examples))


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
    """One language, one session. Thread-safe: the player's line and the
    window's messages are translated on different threads."""

    def __init__(self, p: Pack, world_dir=None, path=None, ask=None):
        self.pack, self.path = p, Path(path) if path else None
        self.ask = ask or translate_call
        self.lock = threading.RLock()
        self.names, self.strings = {}, {}      # {name key: {"en", "to", "g"}}, {English: translation}
        self.own = {"names": {}, "strings": {}, "said": {}, "about": ""}  # this session's, saved
        self.back = {}                         # offered translations (suggestions) -> their English
        self.recent = []                       # the last translated sentences, for agreement
        self.shown = {}                        # msg id -> [(English, translation)], for late links
        self.want, self.want_names = {}, {}    # what the panels need and nobody translated yet
        self.failed = set()                    # shown in English after two tries; not asked again
        self.calls = self.fallbacks = 0
        self.people, self.coined = set(), set()  # words that are never translated (own_words)
        if world_dir:
            d = Path(world_dir) / "lang" / p.code
            self.names.update(_read(d / "names.json"))
            self.strings.update(_read(d / "strings.json"))
        if self.path:
            self.own.update(_read(self.path))
            self.names.update(self.own["names"])
            self.strings.update(self.own["strings"])
        self.coined |= {e["en"].lower() for e in self.names.values()
                        if e["en"] == e["to"] and e["en"][:1].isupper() and " " not in e["en"]}

    # ---- what is kept
    def save(self):
        if self.path:
            with self.lock:
                text = json.dumps(self.own, ensure_ascii=False, indent=1)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(text, encoding="utf-8")
            tmp.replace(self.path)

    def _keep(self, source: str, out: str):
        with self.lock:
            self.strings[_key(source)] = self.own["strings"][_key(source)] = out

    def add_name(self, en: str, to: str, g: str = "", keep: bool = True):
        entry = {"en": _ARTICLE.sub("", _key(en).split(" -- ", 1)[-1]), "to": to, "g": g}
        with self.lock:
            self.names[name_key(en)] = entry
            if keep:
                self.own["names"][name_key(en)] = entry

    def know_people(self, names: list):
        """Characters met in play, in no wiki: a name that is all their own
        stays as it is ("Borgar Ironvein" became "Borgar Ferrobrasa"). One with
        a title is left for fill() to translate."""
        for n in names:
            own = person_words(n) if not _ARTICLE.match(n) else []
            with self.lock:
                self.people |= {w.lower() for w in own}
            if own and len(own) == len(_words(n)) and name_key(n) not in self.names and n[:1].isupper():
                self.add_name(n, _key(n))

    def said(self, english: str, original: str):
        """The player's own words for a line the engine keeps in English."""
        if english and original:
            with self.lock:
                self.own["said"][_key(english)] = original.strip()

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
        with self.lock:
            entries = sorted((e for e in self.names.values() if " " in e["en"] or not e["en"].islower()), key=lambda e: -len(e["to" if translated else "en"]))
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

    # ---- without the model
    def known(self, text: str):
        """The translation, if no model call is needed; else None."""
        k = _key(text)
        if not k or not re.search(r"[^\W\d_]", k):
            return text
        for table in (self.own["said"], self.strings, self.pack.fixed):
            if k in table:
                return table[k]
        t = self.when(k)
        if t is not None:
            return t
        for rx, tpl in self.pack.patterns:
            m = rx.match(k)
            if m:
                filled = self._fill(tpl, m)
                if filled is not None:
                    return filled
        return k if k in self.failed else None

    def _fill(self, tpl: str, m) -> str:
        missing = []

        def slot(s):
            g, kind = m.group(int(s.group(1))), s.group(2)
            if kind == "c":
                return self.when(g) or g
            if kind == "t":
                t = self.known(g)
                if t is None:
                    missing.append(g)
                    self.want.setdefault(_key(g), "")
                return t or g
            parts = re.split(r"(, | and )", g)  # "Kael and Borin"
            joined = {" and ": self.pack.fixed.get("and", "and")}
            return "".join(f" {joined[x]} " if x in joined else x if x == ", " else (self.name(x) or x) for x in parts)
        out = re.sub(r"\{(\d)(?::(\w))?\}", slot, tpl)
        return None if missing else out

    def when(self, text: str):
        """"Year 200, 14th of Frostmonth, evening", or just the date."""
        term = lambda w: self.pack.fixed.get(_key(w)) or (self.names.get(name_key(w)) or {}).get("to") or w
        for rx, tpl in ((_CLOCK, self.pack.clock), (_DAY, self.pack.date)):
            m = rx.match(_key(text))
            if m:
                return tpl.format(**{k: v if k == "day" else term(v) for k, v in m.groupdict().items()})
        return None

    # ---- English -> the player's language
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
                self._keep(line, t)
                self.recent = (self.recent + [t])[-CONTEXT_LINES:]
            else:
                self.fallbacks += 1
                self.failed.add(line)
                print(f"[language] kept in English: {line[:80]!r}", flush=True)

    def _ask_lines(self, items: list, temperature: float) -> dict:
        lines = [t for t, _ in items]
        who = []
        for i, (_, sp) in enumerate(items):
            if sp and sp != "DM":
                g = (self.names.get(name_key(sp)) or {}).get("g", "")
                who.append(f"Line {i + 1} is said by {sp}" + (f" ({g})." if g else "."))
        user = self._names_block(self.names_in("\n".join(lines)))
        if self.own["about"]:
            user += f"THE PLAYER'S CHARACTER (\"you\"; agree with their gender): {self.own['about']}\n\n"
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

    # ---- the player's language -> English
    def to_engine(self, text: str) -> str:
        text = str(text).strip()
        m = re.match(r"(?i)/dm\s*:?\s*", text)
        prefix, body = ("/dm ", text[m.end():]) if m else ("", text)
        if not re.search(r"\w", body):
            return text
        words = set(re.findall(r"[^\W\d_]+", body.lower()))
        if not prefix and words and len(words) <= 5:
            if words <= self.pack.yes:
                return "yes"
            if words <= self.pack.no:
                return "no"
        if _key(body) in self.back:
            return prefix + self.back[_key(body)]
        body = dash_to_quotes(body)
        user = self._names_block(self.names_in(body, translated=True), reverse=True) + "MESSAGE:\n" + body
        out = ""
        for temperature in (0.0, 0.4):
            try:
                self.calls += 1
                reply = _tidy(self.ask(in_system(self.pack), user, max_tokens=60 + len(body), temperature=temperature), body)
            except Exception as e:  # noqa: BLE001
                print(f"[language failed: {type(e).__name__}: {e}]", flush=True)
                continue
            if acceptable(body, reply, to_english=True):
                out = reply
                break
        if not out:  # the Referee can read it as it is; better than losing the move
            self.fallbacks += 1
            return text
        for e in self.names_in(body, translated=True):
            if e["en"].lower() != e["to"].lower() and not _find(out, e["en"]):
                hit = _find(out, e["to"])
                if hit:
                    out = out[:hit[0]] + e["en"] + out[hit[1]:]
        self.said(out, body)
        return prefix + out

    # ---- the service's messages (service.py, "Service -> client")
    def localize(self, msg: dict) -> dict:
        fn = getattr(self, "_msg_" + str(msg.get("type", "")), None)
        return fn(json.loads(json.dumps(msg))) if fn else msg

    def _msg_sentence(self, m):
        en, m["text"] = m["text"], self.text(m["text"], m.get("speaker", ""))
        self.shown.setdefault(m["msg"], []).append((en, m["text"]))
        for old in sorted(self.shown)[:-12]:
            del self.shown[old]
        m["links"] = self.links(en, m["text"], m.get("links") or [])
        if m.get("speaker") not in ("DM", None):
            m["label"] = self._label(m.get("label") or m["speaker"])
        return m

    def _msg_links(self, m):
        pairs = self.shown.get(m["msg"], [])
        m["links"] = self.links(*pairs[m["index"]], m["links"]) if m["index"] < len(pairs) else []
        return m

    def _msg_note(self, m):
        m["text"] = self.text(m["text"])
        return m

    _msg_topup = _msg_note

    def _msg_setup(self, m):
        m["tone"] = self.text(m.get("tone", ""))
        m["place"], m["clock"] = self._label(m.get("place", "")), self._now(m.get("clock", ""))
        return m

    def _msg_opened(self, m):
        hist = m.get("history", [])
        self.prime([(x["text"], "") for x in hist if x["role"] == "player" and not x["text"].startswith("/dm ")]
                   + [(s["text"], x["speaker"]) for x in hist if x["role"] == "message" for s in x["sentences"]])
        for x in hist:
            if x["role"] == "player":
                pre, body = ("/dm ", x["text"][4:]) if x["text"].startswith("/dm ") else ("", x["text"])
                x["text"] = pre + self.text(body)
                continue
            for s in x["sentences"]:
                en, s["text"] = s["text"], self._now(s["text"])
                s["links"] = self.links(en, s["text"], s.get("links") or [])
            if x["speaker"] != "DM":
                x["label"] = self._label(x.get("label") or x["speaker"])
        m["state"] = self._state(m.get("state") or {})
        return m

    def _msg_turn_done(self, m):
        m["state"] = self._state(m.get("state") or {})
        return m

    def _msg_suggestions(self, m):
        self.prime([(a["text"], "") for a in m["actions"]] + [(a["label"], "") for a in m["actions"]])
        for a in m["actions"]:
            en, a["text"], a["label"] = a["text"], self._now(a["text"]), self._now(a["label"])
            self.back[_key(a["text"])] = en  # clicked and sent as it is: no need to translate it back
            self.said(en, a["text"])
        return m

    def _msg_knowledge(self, m):
        """The panels, from what is already translated. The rest is left out
        (text) or in English (names) and noted: fill() translates it while the
        player reads, and the service sends the panels again."""
        here = m["here"]
        here["clock"] = self._panel(here["clock"])
        for x in [here["place"], *here["people"], *here["companions_away"], *here["things"], *here["carried"]]:
            x["name"] = self._label(x["name"])
        here["you"] = self._label(here["you"], person=True)
        for e in m["glossary"]:
            for k in ("name", "player_name"):
                if k in e:
                    e[k] = self._label(e[k], person=e["kind"] in ("person", "you"))
            e["names"] = [self._label(n) for n in e["names"]]
            e["text"] = "\n\n".join(filter(None, (self._panel(t) for t in e["text"].split("\n\n"))))
            for s in e["seen"]:
                s["text"], s["clock"], s["place"] = self._panel(s["text"]), self._panel(s["clock"]), self._label(s["place"])
            e["seen"] = [s for s in e["seen"] if s["text"]]
            if "status" in e:
                e["status"] = [self._panel(s) for s in e["status"]]
            e["short"] = _short(" ".join(e.get("status") or []) or e["text"] or (e["seen"][-1]["text"] if e["seen"] else "")
                                or (self._panel("You.") if e["kind"] == "you" else ""))
        lines = []
        for t in m["timeline"]:
            en, t["text"] = t["text"], self._panel(t["text"])
            t["links"] = self.links(en, t["text"], t["links"])
            t["day"], t["part"], t["clock"] = self._panel(t["day"]), self._panel(t["part"]), self._panel(t["clock"])
            t["place"] = self._label(t["place"])
            if t["text"]:
                lines.append(t)
        m["timeline"] = lines
        for n in m["graph"]["nodes"]:
            n["name"] = self._label(n["name"], person=n["kind"] in ("person", "you"))
        for x in m["graph"]["edges"]:
            x["rel"] = self._now(x["rel"])
        m["labels"] = {k: self._label(v, person=True) for k, v in (m.get("labels") or {}).items()}
        return m

    def _state(self, s: dict) -> dict:
        return {**s, "location": self._label(s.get("location", "")), "clock": self._now(s.get("clock", "")),
                "player": self._label(s.get("player", ""), person=True)}

    def _label(self, en: str, person: bool = False) -> str:
        if not en:
            return en
        t = self.name(en)
        if t is None:
            t = self.strings.get(_key(en))
        # A person's own name stays; a title with it, a description or a thing doesn't.
        described = bool(_ARTICLE.match(en))
        if t is None and not (person and not described and len(person_words(en)) == len(_words(en))):
            self.want_names.setdefault(en, "" if not person else "a character" if described else "a person's name")
        return t if t is not None else en

    def _panel(self, en: str) -> str:
        if not en:
            return en
        t = self.known(en)
        if t is None and not any(rx.match(_key(en)) for rx, _ in self.pack.patterns):
            self.want.setdefault(_key(en), "")  # (a pattern asked for the part it lacks)
        return t or ""

    def fill(self) -> bool:
        """One small call for what the panels still miss (the newest first).
        True if there was something to do; call again for the rest."""
        with self.lock:
            names = [(n, k) for n, k in self.want_names.items() if self.name(n) is None][-12:]
            texts = [t for t in self.want if self.known(t) is None][-BATCH:]
            for n, _ in names:
                self.want_names.pop(n, None)
            for t in texts:
                self.want.pop(t, None)
            if not texts:
                self.want.clear()
        if names:
            self.learn_names([(n, k, "") for n, k in names])
        elif texts:
            keep, self.recent = self.recent, []  # not part of the story's flow
            self._batch([(t, "") for t in texts])
            self.recent = keep
        return bool(names or texts)

    def learn_names(self, items: list, keep: bool = True, check: bool = False) -> dict:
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
            self.add_name(n, out[n], g, keep=keep)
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

    # ---- glossary links
    def links(self, en: str, out: str, links: list) -> list:
        """The same links on the translated text: each where its name's
        translation is. One that isn't there is dropped, never misplaced."""
        found, used = [], []
        for lk in links:
            form = en[lk["start"]:lk["end"]]
            e = self.names.get(name_key(form))
            for cand in filter(None, (e and e["to"], _ARTICLE.sub("", form))):
                at = _find(out, cand, used)
                if at:
                    used.append(at)
                    found.append({**lk, "start": at[0], "end": at[1]})
                    break
        return sorted(found, key=lambda x: x["start"])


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
