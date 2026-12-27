"""Drafts the files a new language needs, with the game's own model:

    python lang_pack.py es "Español" "Spanish"          (llama-server must be running)
    python lang_pack.py es --check                      what the packs still lack

It writes poc/lang/<code>.json (the code's own lines, word lists for the
effects, the voice) and game/lang/<code>.json (the window's labels), from the
Brazilian Portuguese ones, and never overwrites an entry that is already
there: correct the draft by hand, run it again for what is missing. Someone who
speaks the language should read it before it ships. docs/languages.md says what
each part does and which languages each model knows.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_PACK, WINDOW_PACK = HERE / "lang", HERE.parent / "game" / "lang"
PATTERN = "pt-BR"  # the most complete pack: what a new one is drafted from

LINES_SYSTEM = """You translate the interface of a tabletop roleplaying game from English into {language}. For each \
number, "en" is the text and "pt" how it was done in Brazilian Portuguese, to show what is meant. Use exactly the \
placeholders that "pt" has, each once and spelled the same (such as {{1}}, {{2:c}}, {{1:t}}, {{year}}, %s, %d, /dm): \
they stand for the parts written ".+" in "en". Keep the length similar. Natural, contemporary \
{language}. Return ONLY JSON: an object with each number as a key and the {language} text as its value."""

WORDS_SYSTEM = """A text roleplaying game written in {language} looks for certain words in its story. "pt" is the list \
for Brazilian Portuguese: write the {language} list that does the same job ({job}). {form} Not a translation word by \
word: the words a {language} novel would use. Lower case. Return ONLY JSON: {{"words": [...]}}"""

JOBS = {"small": "articles and prepositions that say nothing in a name", "titles": "titles, trades and roles put before or instead of a name",
        "abbreviations": "abbreviated titles whose full stop doesn't end a sentence, without the full stop",
        "he": "words that show a described person is a man", "she": "words that show a described person is a woman",
        "pronouns": "he, she, they", "you": "you and your, as the narrator addresses the player's character", "speech_verbs": "verbs that report speech after a quote, present and past, third person",
        "night_falls": "the narration says that evening or night comes", "day_breaks": "the narration says that the day begins",
        "to_you": "the pronoun for 'to you' placed next to the verb (lhe, te)", "told_me": "somebody told me something, in the first person (me contou)",
        "uncanny": "things no ordinary traveller has or does: magic, divine powers, legendary or out-of-period objects",
        "about_me": "how someone starts telling something of their own life: I am, I was, I have, I live, my father",
        "introduces": "the narration reports that someone says what their name is",
        "time_skips": "the narration jumps ahead by hours or days",
        "whisper": "someone speaks very low", "shout": "someone shouts", "sounds": "onomatopoeias",
        "written": "something written is being read", "thought": "the reader's own thoughts, addressed as you",
        "stronger": "something gets more intense", "violence": "violent actions", "not_things": "smells, light, weather, sounds: not objects",
        "fear": "fear", "anger": "anger", "sorrow": "sorrow", "joy": "joy", "tension": "tension"}
WHOLE = {"small", "titles", "abbreviations", "he", "she", "pronouns", "you", "speech_verbs", "not_things", "night_falls", "day_breaks", "time_skips", "to_you", "about_me"}


def _load(f: Path) -> dict:
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _save(f: Path, data: dict):
    f.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _lines(ask, language: str, todo: dict) -> dict:
    """{English: Portuguese} -> {English: the language's}; a reply that lost a placeholder is left out."""
    out, items = {}, list(todo.items())
    marks = lambda t: sorted(re.findall(r"\{[^}]*\}|%[sd]|/dm", t))
    for i in range(0, len(items), 8):
        part = items[i:i + 8]
        keys = [str(j + 1) for j in range(len(part))]
        user = json.dumps({k: {"en": en, "pt": pt} for k, (en, pt) in zip(keys, part)}, ensure_ascii=False, indent=1)
        schema = {"type": "object", "properties": {k: {"type": "string"} for k in keys}, "required": keys,
                  "additionalProperties": False}
        try:
            got = json.loads(ask(LINES_SYSTEM.format(language=language), user, max_tokens=1200, json_format=schema))
        except Exception as e:  # noqa: BLE001 -- run it again for these
            print(f"  ! {type(e).__name__}: {e}")
            continue
        for k, (en, pt) in zip(keys, part):
            if got.get(k) and marks(got[k]) == marks(pt):
                out[en] = got[k].strip()
        print(f"  {min(i + 8, len(items))} of {len(items)}", flush=True)
    one = {"type": "object", "properties": {"1": {"type": "string"}}, "required": ["1"], "additionalProperties": False}
    for en, pt in items:  # what lost a placeholder in a group, alone
        for temperature in () if en in out else (0.0, 0.4, 0.7):
            try:
                got = json.loads(ask(LINES_SYSTEM.format(language=language), json.dumps({"1": {"en": en, "pt": pt}}, ensure_ascii=False),
                                     max_tokens=300, temperature=temperature, json_format=one))
            except Exception:  # noqa: BLE001
                continue
            if marks(got["1"]) == marks(pt):
                out[en] = got["1"].strip()
                break
    return out


def draft(code: str, name: str, english: str, ask) -> None:
    import voice_multi
    model, pt = _load(MODEL_PACK / f"{code}.json"), _load(MODEL_PACK / f"{PATTERN}.json")
    base = code.split("-")[0].lower()
    if not model:
        model = {"code": code, "name": name, "english_name": english,
                 "style": f"Write natural, contemporary {english} that is easy to read, like a modern novel. "
                          "Short, direct sentences with everyday words."}
        if base in voice_multi.LANGUAGES:
            model["voice"] = {**pt["voice"], "lang": base}
    print("the code's own lines")
    single = {"clock": pt["clock"], "date": pt["date"], "preparing": pt["preparing"]}
    english_of = {"clock": "{day} {month}, {year}, {part}", "date": "{day} {month}, {year}",
                  "preparing": "Preparing this world in English (only the first time, it takes a few minutes)..."}
    todo = {english_of[k]: v for k, v in single.items() if k not in model}
    got = _lines(ask, english, todo)
    model.update({k: got[english_of[k]] for k in single if english_of[k] in got})
    for mine, theirs in ((model, pt), (model.setdefault("creator", {}), pt["creator"])):  # the game's, the Creator's
        fixed = mine.setdefault("fixed", {})
        fixed.update(_lines(ask, english, {k: v for k, v in theirs["fixed"].items() if k not in fixed}))
        have = {rx for rx, _ in mine.setdefault("patterns", [])}
        readable = {rx: re.sub(r"\\(.)", r"\1", rx.strip("^$")) for rx, _ in theirs["patterns"] if rx not in have}
        got = _lines(ask, english, {readable[rx]: tpl for rx, tpl in theirs["patterns"] if rx in readable})
        mine["patterns"] += [[rx, got[readable[rx]]] for rx in readable if readable[rx] in got]
        order = [rx for rx, _ in theirs["patterns"]]
        mine["patterns"].sort(key=lambda p: order.index(p[0]) if p[0] in order else 999)  # the specific ones first
    _save(MODEL_PACK / f"{code}.json", model)

    print("words")
    words = model.setdefault("words", {})

    def ask_words(key, example):
        form = "Whole words, all common forms." if key in WHOLE else \
            "Each as the beginning of the word that all its forms share, or a short phrase."
        schema = {"type": "object", "properties": {"words": {"type": "array", "maxItems": 45, "items": {"type": "string", "maxLength": 32}}},
                  "required": ["words"], "additionalProperties": False}
        r = json.loads(ask(WORDS_SYSTEM.format(language=english, job=JOBS.get(key, key), form=form),
                           json.dumps({"pt": example}, ensure_ascii=False), max_tokens=700, json_format=schema))
        return list(dict.fromkeys(w.strip().lower() for w in r["words"] if len(w.strip()) > (0 if key in WHOLE else 2)))
    for key, example in pt["words"].items():
        try:
            if key == "emotions":
                emo = words.setdefault("emotions", {})
                for k, ex in example.items():
                    if k not in emo:
                        emo[k] = ask_words(k, ex)
            elif key not in words:
                words[key] = ask_words(key, example)
        except Exception as e:  # noqa: BLE001
            print(f"  ! {key}: {type(e).__name__}: {e}")
    simple = {"yes": "short answers that agree, one word each, also informal", "no": "short answers that decline, one word each, also informal",
              "articles": "the articles that can start a name"}
    for key, job in simple.items():
        if key not in model:
            JOBS[key] = job
            WHOLE.add(key)
            try:
                model[key] = ask_words(key, pt[key])
            except Exception as e:  # noqa: BLE001
                print(f"  ! {key}: {e}")
    _save(MODEL_PACK / f"{code}.json", model)

    print("the window")
    window, wpt = _load(WINDOW_PACK / f"{code}.json") or {"name": name, "strings": {}}, _load(WINDOW_PACK / f"{PATTERN}.json")
    window["strings"].update(_lines(ask, english, {k: v for k, v in wpt["strings"].items() if k not in window["strings"]}))
    _save(WINDOW_PACK / f"{code}.json", window)


def check(code: str) -> int:
    pt, wpt = _load(MODEL_PACK / f"{PATTERN}.json"), _load(WINDOW_PACK / f"{PATTERN}.json")
    mine, window = _load(MODEL_PACK / f"{code}.json"), _load(WINDOW_PACK / f"{code}.json")
    lacks = [f"{k}" for k in pt if k not in mine and k not in ("terms", "name_examples")]
    lacks += [f"fixed: {k}" for k in pt["fixed"] if k not in mine.get("fixed", {})]
    lacks += [f"pattern: {rx}" for rx, _ in pt["patterns"] if rx not in {r for r, _ in mine.get("patterns", [])}]
    own, theirs = mine.get("creator", {}), pt["creator"]
    lacks += [f"creator: {k}" for k in theirs["fixed"] if k not in own.get("fixed", {})]
    lacks += [f"creator pattern: {rx}" for rx, _ in theirs["patterns"] if rx not in {r for r, _ in own.get("patterns", [])}]
    lacks += [f"words: {k}" for k in pt["words"] if k not in mine.get("words", {})]
    lacks += [f"window: {k}" for k in wpt["strings"] if k not in window.get("strings", {})]
    print("\n".join(lacks) or f"{code}: nothing missing")
    return len(lacks)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("code", help="e.g. es, fr, de, pt-PT")
    ap.add_argument("name", nargs="?", help='its own name, e.g. "Español"')
    ap.add_argument("english", nargs="?", help='its English name, e.g. "Spanish"')
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        sys.exit(bool(check(a.code)))
    if not (a.name and a.english):
        ap.error('give its name and its English name: python lang_pack.py es "Español" "Spanish"')
    from language import translate_call
    draft(a.code, a.name, a.english, translate_call)
    check(a.code)


if __name__ == "__main__":
    main()
