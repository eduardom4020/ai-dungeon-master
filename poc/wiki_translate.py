"""A world in another language, made once (docs/languages.md): when the Creator
makes it, or the first time someone plays it in that language. A session then
starts from this copy, so its names, places, lore and timeline are all in the
language, and nothing is translated during play.

    python create_session.py --wiki PATH --name x --lang pt-BR    a new world, and its translation
    python create_session.py --translate WORLD_ID --lang pt-BR    an existing one

The world's own wiki stays as its Creator wrote it. This writes beside it, in
<world>/lang/<code>/:

    names.json    every name in the world, English -> translated ({"en", "to",
                  "g": "he"/"she"/""}, "check" = its back-translation, when
                  that didn't match). THE CREATOR CAN EDIT THIS FILE: a run
                  after that keeps the edits and translates again only the
                  pages that use the changed names.
    wiki/         the whole wiki translated: same files, headers and links
    campaign.json the world's settings with its canon, premise and calendar in
                  the language
    sounds.json   for each of the world's sounds, words that name what makes it
                  and what it does, so it plays when the story mentions it
    done.json     what it was made from: a wiki changed since is brought up to
                  date the next time
    cache.json    each section already translated, so a second run only does
                  what changed

Names come first, so every page uses the same ones. Then each page, section
by section, with its links numbered: a translation that loses a link is asked
for again, and one that still does is reported.
"""
import hashlib
import json
import re
from pathlib import Path

import campaign as campaign_mod
import language

MAX_CHARS = 1800   # of English per call: the context is 6144 tokens, both ways
NAMES_PER_CALL = 12

SECTION_SYSTEM = """You translate a page of a roleplaying game's world wiki from English into {language}. {style}
- Translate all of it, faithfully: add nothing, leave nothing out, no comments.
- Keep the Markdown as it is: paragraphs, "- " lists, **bold**, "> " quotes.
- Links look like [text](L1). Translate the text and keep every (L1), (L2)... exactly once, on the \
words it belongs to.
- NAMES gives the fixed translation of this world's names: use it, with the articles and contractions \
the grammar needs. Any other personal name stays as it is.
- ABOUT, if given, says who the page describes, only so that you use the right gender and the third \
person. Never write it down, and add no title.
- Reply with the translated text only."""


class Cancelled(Exception):
    pass


def lang_dir(world_id: str, code: str) -> Path:
    return campaign_mod.world_dir(world_id) / "lang" / code


VERSION = 2


def _made_from(world_id: str) -> dict:
    camp = campaign_mod.load(world_id)
    return {"version": VERSION, "wiki": camp.wiki_hash}


def ready(world_id: str, code: str) -> bool:
    """Can it be played in this language now: written in it, or translated and up
    to date?"""
    if campaign_mod.load(world_id).config.get("lang") == code:
        return True
    return language._read(lang_dir(world_id, code) / "done.json") == _made_from(world_id)


def _write(f: Path, data):
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(f)


# ---- names --------------------------------------------------------------------
def world_names(camp) -> list:
    """[(name, what it is, "he"/"she"/"")]: pages, aliases, the calendar."""
    out, seen = [], set()

    def add(name, kind, g=""):
        k = language.name_key(name)
        if k and k not in seen:
            seen.add(k)
            out.append((name, kind, g))
    for p in camp.pages.values():
        if p.type in ("campaign", "core"):
            continue
        if p.type in ("character", "player"):
            g = language.gender_of(p.persona + " " + p.text)
            add(p.name, "a person's name", g)
            for a in p.aliases:
                proper = a[:1].isupper() and not a.lower().startswith("the ")
                add(a, "a person's name" if proper else "how people call a character", g)
            continue
        kind = {"place": "a place"}.get(p.type) or (camp.entities.get("pages", {}).get(p.slug, {}).get("kind")
                                                    or p.type or "a topic")
        head, _, _rest = p.name.partition(" -- ")
        if _rest:
            add(head, "a town or region")
        for n in (p.name, *p.aliases):
            add(n, kind)
    meta = camp.index.meta if camp.index else {}
    clock = camp.config.get("clock") or {}
    for key, kind in (("month", "a month of the calendar"), ("year", "how the year is said")):
        if clock.get(key) or meta.get(key):
            add(str(clock.get(key) or meta.get(key)), kind)
    return out


def translate_names(camp, tr, log=print, cancel=None) -> list:
    """The names nobody translated yet -> names.json. Returns the new ones."""
    # (month and year of the default clock, for a wiki that gives none)
    todo = [n for n in [*world_names(camp), ("Frostmonth", "a month of the calendar", ""),
                        ("Year 200", "how the year is said", "")] if language.name_key(n[0]) not in tr.names]
    f = lang_dir(camp.name, tr.pack.code) / "names.json"
    # everyone's own name first: a place can be called after someone in a later batch
    for n, kind, _ in world_names(camp):
        if kind == "a person's name" and not language._ARTICLE.match(n):
            tr.people |= {w.lower() for w in language.person_words(n)}
    for i in range(0, len(todo), NAMES_PER_CALL):
        _stop(cancel)
        batch = todo[i:i + NAMES_PER_CALL]
        got = tr.learn_names(batch, check=True)
        for en, to in got.items():
            back = tr.names[language.name_key(en)].get("check")
            if back:
                log(f"   ? {en} -> {to} (reads back as \"{back}\"): check it in {f.name}")
        log(f"   names: {min(i + NAMES_PER_CALL, len(todo))} of {len(todo)}")
        _write(f, tr.names)  # kept if the rest is cancelled
    if not f.exists():
        _write(f, tr.names)
    return todo


# ---- pages ----------------------------------------------------------------------
_LINK = re.compile(campaign_mod._MD_LINK.pattern + "|" + campaign_mod._WIKI_LINK.pattern)
_NUM_LINK = re.compile(r"\[([^\]]*)\]\(\s*L(\d+)\s*\)")


def number_links(text: str) -> tuple:
    """Links -> [text](L1), and what each one was."""
    links = []

    def sub(m):
        links.append(m)
        label = m.group(1) or m.group(4) or m.group(3)
        return f"[{label}](L{len(links)})"
    return _LINK.sub(sub, text), links


def drop_extras(reply: str, source: str) -> str:
    """Without what the model added: a list of the links ("L1: [Vexin](https://...)"),
    links to pages that don't exist, a title line before the text."""
    reply = re.sub(r"(?m)^\s*\[?L\d+\]?\s*:.*$", "", reply)
    reply = re.sub(r"\[([^\]]*)\]\((?!\s*L\d+\s*\))[^)]*\)", lambda m: m.group(0) if m.group(0) in source else m.group(1), reply)
    first, _, rest = reply.strip().partition("\n\n")
    if rest.strip() and len(first) < 60 and not re.search(r"[.!?:…\"”)]\s*$", first) \
            and len(re.split(r"\n\s*\n", reply.strip())) > len(re.split(r"\n\s*\n", source.strip())):
        reply = rest
    return re.sub(r"\n{3,}", "\n\n", reply).strip()


def names_lost(source: str, reply: str, tr) -> int:
    """Names that must never change and aren't in the translation."""
    return sum(1 for e in tr.names_in(source) if e["en"] == e["to"] and not language._find(reply, e["to"]))


def restore_links(text: str, links: list, files: dict) -> tuple:
    """Back to real links; and how many were lost."""
    done = set()

    def sub(m):
        i = int(m.group(2)) - 1
        if not 0 <= i < len(links) or i in done:
            return m.group(1)  # one the page never had: just its words
        done.add(i)
        old = links[i]
        if old.group(1):  # a Markdown link: same target
            return "[" + m.group(1) + old.group(0)[1 + len(old.group(1)):]
        target = files.get(campaign_mod.norm(old.group(3)))
        return f"[{m.group(1)}]({target})" if target else f"[[{old.group(3)}|{m.group(1)}]]"
    out = _NUM_LINK.sub(sub, text)
    out = re.sub(r"\s*(?:\[L\d+\]|\(L\d+\))", "", out)  # a marker the model wrote a second time
    return out, len(links) - len(done)


def relink(text: str, links: list, form_of) -> str:
    """A link the model dropped although its words are there: put it back on the
    first mention that isn't a link. form_of(English label) -> its translation."""
    there = {int(m.group(2)) for m in _NUM_LINK.finditer(text)}
    for i, old in enumerate(links, 1):
        if i in there:
            continue
        label = old.group(1) or old.group(4) or old.group(3)
        taken = [m.span() for m in re.finditer(r"\[[^\]]*\]\([^)]*\)", text)]
        at = language._find(text, form_of(label), taken)
        if at:
            text = f"{text[:at[0]]}[{text[at[0]:at[1]]}](L{i}){text[at[1]:]}"
    return text


def clean_reply(reply: str, source: str) -> str:
    """Without "Here is the translation:" and the --- lines it comes with."""
    reply = re.sub(r"^TEXT:\s*", "", language._tidy(reply, source))
    first, _, rest = reply.partition("\n")
    if rest.strip() and first.rstrip().endswith(":") and not source.split("\n")[0].rstrip().endswith(":"):
        reply = rest.strip()
    if "---" not in source:
        reply = re.sub(r"(?m)^\s*---\s*$", "", reply).strip()
    return reply


def _chunks(text: str) -> list:
    out = [""]
    for para in re.split(r"\n\s*\n", text):
        if out[-1] and len(out[-1]) + len(para) > MAX_CHARS:
            out.append("")
        out[-1] += ("\n\n" if out[-1] else "") + para
    return out


class Pages:
    def __init__(self, camp, tr, log, cancel):
        self.camp, self.tr, self.log, self.cancel = camp, tr, log, cancel
        self.dir = lang_dir(camp.name, tr.pack.code)
        self.cache = language._read(self.dir / "cache.json")
        self.used, self.lost, self.english, self.made = {}, [], [], 0
        self.about = ""  # the page being translated: its subject, for the grammar
        self.out = {p.slug: (p.filename if re.search(r"\.(md|markdown|txt)$", p.filename, re.I)
                             and not re.search(r"\.xml", p.filename, re.I) else p.slug + ".md")
                    for p in camp.pages.values()}
        self.files = {}  # every way a link can name a page -> its translated file (Campaign.resolve)
        for p in camp.pages.values():
            for k in [p.slug, *map(campaign_mod.norm, [p.filename, p.title, p.name, *p.aliases])]:
                self.files.setdefault(k, self.out[p.slug].split("/")[-1])

    def _cached(self, text: str, kind: str, make):
        """One translation, kept under its text and the names it uses."""
        names = sorted((e["en"], e["to"]) for e in self.tr.names_in(text))
        key = hashlib.sha1(json.dumps([kind, text, names, self.about], ensure_ascii=False).encode()).hexdigest()
        if key not in self.cache:
            _stop(self.cancel)
            out = make(text)
            self.made += 1
            if out is None:
                return text
            self.cache[key] = out
        self.used[key] = self.cache[key]
        return self.cache[key]

    def line(self, text: str) -> str:
        """A heading, a persona, a premise."""
        def make(t):
            self.tr.recent = []
            out = self.tr.text(t)
            return None if language._key(t) in self.tr.failed else out
        return self._cached(text, "line", make) if text.strip() else text

    def block(self, text: str, where: str) -> str:
        return "\n\n".join(self._cached(c, "text", lambda t: self._translate(t, where)) for c in _chunks(text)) \
            if text.strip() else text

    def _translate(self, text: str, where: str):
        numbered, links = number_links(text)
        system = SECTION_SYSTEM.format(language=self.tr.pack.english_name, style=self.tr.pack.style)
        user = (self.tr._names_block(self.tr.names_in(campaign_mod.plain(text)))
                + (f"ABOUT: {self.about}\n\n" if self.about else "") + "TEXT:\n" + numbered)
        best = None
        for temperature in (0.1, 0.4, 0.6):
            self.tr.calls += 1
            try:
                reply = self.tr.ask(system, user, max_tokens=120 + int(len(numbered) * 0.6), temperature=temperature)
            except Exception as e:  # noqa: BLE001 -- the page is then kept in English, and reported
                self.log(f"   ! {where}: {type(e).__name__}: {e}")
                continue
            reply = drop_extras(clean_reply(reply, numbered), numbered)
            if not language.acceptable(numbered.replace('"', ""), reply.replace('"', "")):
                continue
            # names first: a link's target ("old-mill.md") must never be "translated"
            reply = relink(self.tr._fix_names(campaign_mod.plain(text), reply), links,
                           lambda t: (self.tr.names.get(language.name_key(t)) or {}).get("to") or language._bare(t))
            out, lost = restore_links(reply, links, self.files)
            gone = names_lost(campaign_mod.plain(text), campaign_mod.plain(out), self.tr)
            if best is None or lost + gone < best[1] + best[2]:
                best = (out, lost, gone)
            if not lost + gone:
                break
        if best is None:
            self.english.append(where)
            return None
        if best[1]:
            self.lost.append(f"{where} ({best[1]})")
        if best[2]:
            self.log(f"   ? {where}: a name that shouldn't change isn't in the translation")
        return best[0]

    def page(self, p) -> str:
        tr = self.tr
        nm = lambda n: tr.name(n) or n
        g = language.gender_of(p.persona + " " + p.text) if p.type in ("character", "player") else ""
        self.about = f"{p.name} ({g})" if g and p.type == "character" else ""
        meta = dict(p.meta)
        # everything known about the page goes in its header, also what session
        # development found out (entities.json, which is in the wiki's language)
        meta.update({k: v for k, v in (("type", p.type), ("at", p.at), ("persona", p.persona)) if v})
        if p.type not in ("", "campaign", "core"):
            meta["name"] = nm(p.name)
        if p.aliases:
            meta["aliases"] = ", ".join(dict.fromkeys(
                (tr.names.get(language.name_key(a)) or {}).get("to", a) for a in p.aliases))
        for k in ("month", "year"):
            if meta.get(k):
                meta[k] = nm(meta[k])
        for k in ("persona", "premise", "summary"):
            if meta.get(k):
                meta[k] = self.line(meta[k])
        meta["lang"] = tr.pack.code
        out = ["---", *(f"{k}: {v}" for k, v in meta.items()), "---"]
        out.append(f"# {nm(p.title) if tr.name(p.title) else self.line(p.title)}\n")
        for heading, text in p.sections:
            if heading:  # "Secrets" is a marker the code looks for (campaign.chunks), not a title
                secret = re.fullmatch(r"secrets?", heading.strip(), re.I)
                out.append(f"## {'Secrets' if secret else self.line(heading)}\n")
            out.append(self.block(text, f"{p.name}{' / ' + heading if heading else ''}") + "\n")
        return "\n".join(out)

    def save(self, all_done: bool):
        _write(self.dir / "cache.json", self.used if all_done else {**self.cache, **self.used})


def _stop(cancel):
    if cancel is not None and cancel.is_set():
        raise Cancelled()


def config_in(camp, pages) -> dict:
    """campaign.json in the language: the canon, the premise, the calendar."""
    cfg = json.loads(json.dumps(camp.config))
    line = lambda t: "\n\n".join(pages.line(x) for x in str(t).split("\n\n")) if t else t
    canon = cfg.get("canon") or {}
    for key, c in canon.items():
        if not isinstance(c, dict):
            continue
        for k in ("title", "short", "answer"):
            if c.get(k) and not (key == "player" and k == "name"):
                c[k] = line(c[k])
        for k in ("proposal", "proposal_short", "note", "sources"):
            c.pop(k, None)
    for k in ("premise", "language_style"):
        if isinstance(cfg.get(k), str):
            cfg[k] = line(cfg[k])
    cfg["ominous"] = [line(o) for o in cfg.get("ominous") or []]
    clock = cfg.get("clock") or {}
    for k in ("month", "year"):
        if clock.get(k):
            clock[k] = pages.tr.name(str(clock[k])) or clock[k]
    cfg.pop("wiki_dir", None)  # the session has its own copy
    return cfg


SOUNDS_SYSTEM = """A game plays a sound when its story, written in {language}, mentions it. For each numbered sound \
give the word stems to look for in {language}:
- "sources": 2 to 5 nouns for what makes the sound (door, hinge, gate);
- "actions": 3 to 7 verbs for the sound it makes (creak, groan, slam).
Write each as the beginning of the word that all its forms share, at least 4 letters ("rang" for ranger, range, \
rangia; "port" for porta, portas), in lower case. Never a part of the body, a material or a word that could mean \
something else. Return ONLY JSON."""


def sounds(camp, tr, log=print) -> dict:
    """{sound id: {"sources", "actions"}} in the language, for sound_mix.StemCue."""
    import sound_plan
    plan = sound_plan.load_plan(camp.dir) or {}
    todo = [c for c in plan.get("clips", []) if c.get("kind") == "sfx" and (c.get("sources") or c.get("cues"))]
    out = {}
    words = {"type": "array", "minItems": 1, "maxItems": 7, "items": {"type": "string", "maxLength": 24}}
    one = {"type": "object", "properties": {"sources": words, "actions": words}, "required": ["sources", "actions"],
           "additionalProperties": False}
    for i in range(0, len(todo), 6):
        part = todo[i:i + 6]
        keys = [str(j + 1) for j in range(len(part))]
        rows = [f"{k}. {c.get('label', c['id'])}: made by {', '.join(c.get('sources') or c.get('cues'))}; "
                f"it goes: {', '.join(c.get('actions') or [])}" for k, c in zip(keys, part)]
        try:
            tr.calls += 1
            got = json.loads(tr.ask(SOUNDS_SYSTEM.format(language=tr.pack.english_name), "\n".join(rows),
                                    max_tokens=120 * len(part), temperature=0.0,
                                    json_format={"type": "object", "properties": {k: one for k in keys},
                                                 "required": keys, "additionalProperties": False}))
            for k, c in zip(keys, part):
                # "rangia" -> "rang": the model gives whole words more often than stems
                cut = lambda w: w[:-2] if len(w) >= 6 else w[:-1] if len(w) == 5 else w
                clean = lambda ws: [w for w in dict.fromkeys(cut(str(w).strip().lower()) for w in ws)
                                    if len(w) >= 3 and re.fullmatch(r"[^\W\d_]+", w)]
                out[c["id"]] = {k2: clean(got[k].get(k2, [])) for k2 in ("sources", "actions")}
        except Exception as e:  # noqa: BLE001 -- those sounds then don't play by name
            log(f"   ! sounds: {type(e).__name__}: {e}")
    return out


def sync_sounds(world_id: str, log=print, ask=None) -> None:
    """After a world's sounds were planned or changed: the words that call them,
    in every language it can be played in."""
    camp = campaign_mod.load(world_id)
    codes = {d.name for d in (camp.dir / "lang").glob("*") if d.is_dir()} | {camp.config.get("lang", "")}
    for code in sorted(codes - {""}):
        pack = language.pack(code)
        if pack is not None:
            _write(lang_dir(world_id, code) / "sounds.json", sounds(camp, language.Translator(pack, ask=ask), log))


def translate_world(world_id: str, code: str, log=print, ask=None, cancel=None) -> dict:
    """Make (or bring up to date) a world's translation. Returns the counts."""
    pack = language.pack(code)
    if pack is None:
        raise ValueError(f"no language pack for {code!r}; there is: {', '.join(language.codes()[1:])}")
    campaign_mod.load.cache_clear()
    camp = campaign_mod.Campaign(world_id)
    out = lang_dir(world_id, pack.code)
    tr = language.Translator(pack, world_dir=camp.dir, ask=ask)
    log(f"== Translating the world into {pack.name}")
    new = translate_names(camp, tr, log, cancel)
    result = {"names": len(tr.names), "new_names": len(new),
              "check": [e["en"] for e in tr.names.values() if e.get("check")]}
    pages = Pages(camp, tr, log, cancel)
    done = False
    written = set()
    try:
        for i, p in enumerate(camp.pages.values()):
            before = pages.made
            f = out / "wiki" / pages.out[p.slug]
            _write(f, pages.page(p))
            written.add(f)
            log(f"   page {i + 1} of {len(camp.pages)}: {p.name}" + (" (unchanged)" if pages.made == before else ""))
        pages.about = ""
        _write(out / "campaign.json", config_in(camp, pages))
        _write(out / "sounds.json", sounds(camp, tr, log))
        done = True
    finally:
        pages.save(done)
    for f in (out / "wiki").rglob("*"):  # pages the wiki no longer has
        if f.is_file() and f not in written:
            f.unlink()
    _write(out / "done.json", _made_from(world_id))
    result.update(pages=len(written), translated=pages.made, lost_links=pages.lost, kept_in_english=pages.english,
                  calls=tr.calls)
    log(f"   {len(written)} pages, {result['names']} names; {pages.made} texts translated now, the rest was up to date")
    if pages.lost:
        log("   links lost in: " + ", ".join(pages.lost))
    if pages.english:
        log("   kept in English (the model failed twice): " + ", ".join(pages.english))
    if result["check"]:
        log("   names worth a look: " + ", ".join(result["check"]))
    log(f"   to change a name: edit {(out / 'names.json').name} in the world's lang/{pack.code} folder and run this again")
    return result
