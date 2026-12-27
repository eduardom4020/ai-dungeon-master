"""The world's sound plan: the data side (milestone 1, phase 8; plan section 3).

The Sound Designer (sound_designer.py, an agent of its own) decides what the
world sounds like. This module turns its answers into a closed, valid list --
ids, prompts, durations, tags -- with safe defaults for anything it left out,
so the game only ever plays ids that exist (the scene tracker may only cue
those).

    plan = sound_designer.plan_world(world_dir)
    save_plan(world_dir, plan)                  # <world>/audio/plan.json

Clip records (also the library's records once generated):
    {"id", "kind": music|ambience|sfx|stinger, "prompt", "seconds", "loop",
     "mood"?, "place_kind"?, "time"?, "bpm"?, "label"}
"""

from __future__ import annotations

import json
import re
from pathlib import Path

MOODS = {
    "calm": "gentle, warm, unhurried, soft dynamics",
    "tense": "tense, restrained, low pulse, building unease",
    "danger": "urgent, driving rhythm, dark, percussive hits",
    "mystery": "mysterious, sparse, suspended chords, curious",
    "sorrow": "sad, slow, lonely melody, minor key",
    "triumph": "triumphant, uplifting, bold, major key",
}
MOOD_BPM = {"calm": 72, "tense": 90, "danger": 128, "mystery": 76, "sorrow": 64, "triumph": 112}

STINGERS = {
    "complication": "a short dissonant orchestral hit, something has gone wrong",
    "failure": "a short falling low brass and drum hit, a setback",
    "reveal": "a short eerie rising swell ending in a soft impact, a secret revealed",
    "success": "a short bright rising chime flourish, a small victory",
}

OPENING = "sting-opening"  # heard when a new session opens; made once, with the rest of the library

MAX_PLACE_KINDS = 6
MAX_THINGS = 14

# ---- the Creator's music settings (phase 8) ---------------------------------------------
# High-level choices a world's author makes in the Creator, saved with the plan
# (plan["settings"]). Each one turns into concrete model parameters below and in
# sound_designer.py / audio_library.py; the author never sees those.
DEFAULT_SETTINGS = {
    "creativity": 0.5,   # 0 safe and familiar .. 1 bold and surprising
    "energy": 0.5,       # 0 laid-back .. 1 driving
    "tone": 0.5,         # 0 dark .. 1 bright
    "fullness": 0.5,     # 0 a few instruments .. 1 full ensemble
    "rhythm": "auto",    # auto | steady (4/4) | waltz (3/4) | lilting (6/8)
    "length": "medium",  # short (20 s) | medium (30 s) | long (60 s) per music piece
    "takes": 1,          # versions of each music piece to choose from (1-3)
    "instruments": "",   # in the author's words: "no synths, add a bagpipe"
    "voices": "none",    # none | choir (wordless choir or humming)
}
RHYTHMS = {"auto": "", "steady": "4", "waltz": "3", "lilting": "6"}
LENGTHS = {"short": 20, "medium": 30, "long": 60}
# One key for the whole world (relative keys), minor or major by mood and tone.
WORLD_KEY = {"minor": "D minor", "major": "F major"}
_MINOR_MOODS = {"tense", "danger", "mystery", "sorrow"}


# ---- references (the author's own music and sounds, as inspiration) -----------------------
# plan["references"] = [{"id", "name", "file" (audio/references/<id>.wav), "target",
#   "strength": "hint" | "inspired", "note", "looks_like", "music_words", "sound_words"}]
# A target is a group -- "music" (the whole score), "stinger", "ambience", "sfx" --
# or one piece's id ("music-danger", "sfx-door"...).
GROUP_TARGETS = {"music": "The whole score", "stinger": "The stingers", "ambience": "The places' ambience",
                 "sfx": "All the sounds"}


def refs_for(plan: dict, clip: dict) -> list:
    """The references that reach this clip: its own, then its group's."""
    refs = plan.get("references") or []
    return ([r for r in refs if r.get("target") == clip["id"]]
            + [r for r in refs if r.get("target") == clip["kind"]])


def targets(plan: dict | None) -> list:
    """What a reference can inspire, for the Creator's list: [[id, label], ...]."""
    out = [[k, v] for k, v in GROUP_TARGETS.items()]
    for c in (plan or {}).get("clips", []):
        if c["kind"] in ("music", "sfx", "ambience"):
            out.append([c["id"], ("One piece: " if c["kind"] == "music" else "One sound: ")
                        + str(c.get("label", c["id"])).replace("Music: ", "")])
    return out


def signature(clip: dict) -> str:
    """What makes a made piece match the plan: if any of it changes, it is made again."""
    return "|".join(str(clip.get(k, "")) for k in ("prompt", "seconds", "takes", "style_reference"))


def clean_settings(s) -> dict:
    """Any input -> valid settings (unknown keys dropped, values clamped)."""
    s = s if isinstance(s, dict) else {}
    out = dict(DEFAULT_SETTINGS)
    for k in ("creativity", "energy", "tone", "fullness"):
        try:
            out[k] = round(max(0.0, min(1.0, float(s.get(k, out[k])))), 2)
        except (TypeError, ValueError):
            pass
    if s.get("rhythm") in RHYTHMS:
        out["rhythm"] = s["rhythm"]
    if s.get("length") in LENGTHS:
        out["length"] = s["length"]
    try:
        out["takes"] = max(1, min(3, int(s.get("takes", 1))))
    except (TypeError, ValueError):
        pass
    out["instruments"] = _short(re.sub(r"[\r\n]+", " ", str(s.get("instruments") or "")), 160)
    if s.get("voices") in ("none", "choir"):
        out["voices"] = s["voices"]
    return out


def _key_for(mood: str, tone: float) -> str:
    """Dark worlds lean minor, bright ones major; the mood decides in between."""
    if mood == "triumph":
        minor = tone < 0.15
    elif mood in _MINOR_MOODS:
        minor = tone < 0.85
    else:  # theme, calm
        minor = tone < 0.45
    return WORLD_KEY["minor" if minor else "major"]


def _words_for(settings: dict) -> list:
    """The settings as plain arrangement words for the music model."""
    w = []
    f, e = settings["fullness"], settings["energy"]
    w.append("sparse arrangement, a few solo instruments" if f < 0.34
             else "full lush ensemble arrangement" if f > 0.66 else "")
    w.append("laid-back, gentle dynamics" if e < 0.34 else "energetic, strong rhythmic drive" if e > 0.66 else "")
    if settings["voices"] == "choir":
        w.append("wordless choir humming")
    return [x for x in w if x]


def _slug(s: str, n: int = 28) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return s[:n].strip("-") or "x"


def _short(s, n: int) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def plain(v, n: int = 200) -> str:
    """One plain line for an audio model from whatever the model wrote: a nested
    answer ({"day": ..., "night": ...}, {"instrument": ..., "feel": ...}, a list)
    is flattened; markdown and quotes go; long text is cut at a word."""
    if isinstance(v, dict):
        v = ", ".join(plain(x, n) for x in v.values() if isinstance(x, (str, list, dict)))
    elif isinstance(v, list):
        v = ", ".join(plain(x, n) for x in v)
    return _short(re.sub(r"[*_`\"#]", "", str(v or "")), n)


def camp_config(world_dir: Path) -> dict:
    """The world's campaign.json, or {} (worlds older than the Creator have none)."""
    p = Path(world_dir) / "campaign.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError:
        return {}


def _wiki_brief(world_dir: Path) -> tuple[str, dict]:
    """For a world with no developed canon: its wiki's campaign page (without
    its secrets) and the pages typed as places."""
    import campaign
    c = campaign.Campaign(Path(world_dir).name.removeprefix("session-"))
    lines, places = [], {}
    if c.index is not None:
        text = re.split(r"^##\s+Secrets", c.index.text, flags=re.M | re.I)[0]
        lines.append(f"The world: {_short(text, 1200)}")
    plines = []
    for slug, page in c.pages.items():
        if page.type == "place":
            places[slug] = page.name
            body = re.split(r"^##\s+Secrets", page.text, flags=re.M | re.I)[0]
            plines.append(f"- {slug}: {page.name}. {_short(re.sub(r'^#.*$', '', body, flags=re.M), 140)}")
    if plines:
        lines.append("Places:\n" + "\n".join(plines[:30]))
    return "\n".join(lines), places


def world_brief(world_dir: Path) -> tuple[str, dict]:
    """The text the model reads, and the wiki's places {id: name}."""
    camp = camp_config(world_dir)
    canon = camp.get("canon", {})
    if not canon:
        return _wiki_brief(world_dir)
    lines = []
    for key in ("narrative", "time", "technology", "geography"):
        a = canon.get(key, {})
        if isinstance(a, dict) and a.get("answer"):
            lines.append(f"{a.get('title', key)}: {_short(a['answer'], 420)}")
    if camp.get("premise"):
        lines.append(f"Premise: {_short(camp['premise'], 300)}")
    places = {}
    ent = world_dir / "entities.json"
    if ent.exists():
        pages = json.loads(ent.read_text(encoding="utf-8")).get("pages", {})
        plines = []
        for pid, p in pages.items():
            if p.get("type") == "place":
                places[pid] = p.get("name", pid)
                plines.append(f"- {pid}: {p.get('name', pid)} ({p.get('kind', '')}). {_short(p.get('summary', ''), 140)}")
        if plines:
            lines.append("Places:\n" + "\n".join(plines[:30]))
    if camp.get("lang"):  # a world written in another language: the audio models read English
        lines.append("(The world is written in another language. Write every value and every id you make up in English.)")
    return "\n".join(lines), places


def _music(style: str) -> list:
    out = [{"id": "music-theme", "kind": "music", "mood": "theme", "loop": True, "seconds": 40, "bpm": 96,
            "label": "World theme",
            "prompt": f"instrumental, {style}, memorable main theme, cinematic game score, 96 bpm, no vocals"}]
    for mood, words in MOODS.items():
        out.append({"id": f"music-{mood}", "kind": "music", "mood": mood, "loop": True, "seconds": 30,
                    "bpm": MOOD_BPM[mood], "label": f"Music: {mood}",
                    "prompt": f"instrumental, {style}, {words}, background game score, "
                              f"{MOOD_BPM[mood]} bpm, loopable, no vocals"})
    return out


def _stingers(style: str) -> list:
    return [{"id": f"sting-{k}", "kind": "stinger", "loop": False, "seconds": 4, "label": f"Stinger: {k}",
             "prompt": f"{v}, {style}"} for k, v in STINGERS.items()]


def apply_score(plan: dict) -> dict:
    """Build every music and stinger clip from the Sound Designer's score
    (plan["score"]) and the author's settings (plan["settings"]): prompt,
    tempo, key, time signature, length. Parts it didn't score keep the
    default words above. Safe to run again after the settings change."""
    sc = plan.get("score") or {}
    st = plan["settings"] = clean_settings(plan.get("settings"))
    style = plan.get("music_style", "")
    extra = _words_for(st)
    pace = 0.8 + 0.45 * st["energy"]  # tempo: x0.8 laid-back .. x1.25 driving
    for c in plan.get("clips", []):
        if c["kind"] == "music":
            mood = c.get("mood", "")
            base = 96 if mood == "theme" else MOOD_BPM.get(mood, 90)
            words = sc.get("theme") if mood == "theme" else sc.get("moods", {}).get(mood)
            m = re.search(r",?\s*(?:at|around|about|~)?\s*(\d{2,3})\s*bpm\b", words or "", re.I)
            if m:  # the Sound Designer chose the tempo: it's the base (within reason)
                base = max(50, min(180, int(m.group(1))))
                words = (words[:m.start()] + words[m.end():]).strip(" ,")
            if not words:
                words = "memorable main theme" if mood == "theme" else MOODS.get(mood, "")
            c["bpm"] = int(max(45, min(190, round(base * pace))))
            c["key"] = _key_for(mood, st["tone"])
            c["timesig"] = RHYTHMS[st["rhythm"]]
            c["seconds"] = LENGTHS[st["length"]] + (10 if mood == "theme" else 0)
            c["takes"] = st["takes"]
            refs = refs_for(plan, c)  # the guard checks every piece against all of them
            c["references"] = [r["file"] for r in refs]
            strong = [r for r in refs if r.get("strength") == "inspired"]
            c["style_reference"] = strong[0]["file"] if strong else ""  # the most specific one
            role = "cinematic game score, main theme" if mood == "theme" else "background game score, loopable"
            c["prompt"] = ", ".join(["instrumental", style, words, *extra, role, f"{c['bpm']} bpm",
                                     c["key"].lower()] + ([] if st["voices"] == "choir" else ["no vocals"]))
        elif c["kind"] == "stinger" and c["id"] != OPENING:  # (the opening is about the story, not the score)
            words = sc.get("stingers", {}).get(c["id"].removeprefix("sting-"))
            c["prompt"] = (f"{words}, short musical sting" if words
                           else f"{STINGERS.get(c['id'].removeprefix('sting-'), 'a short musical sting')}, {style}")
    return plan


def set_opening(plan: dict, words: str = "", premise: str = "") -> None:
    """The world's opening sound, in the Sound Designer's words (else a default)."""
    plan["clips"] = [c for c in plan["clips"] if c["id"] != OPENING] + [{
        "id": OPENING, "kind": "stinger", "loop": False, "seconds": 5, "label": "Opening sound",
        "prompt": words or (f"a short, striking opening sting for a story, {plan.get('music_style', '')}"
                            + (f", the mood of: {_short(premise, 110)}" if premise else ""))}]


def clean_plan(raw: dict, places: dict, start_place: str = "", settings: dict | None = None) -> dict:
    """Turn the model's answer into a closed, valid plan (never raises)."""
    raw = raw if isinstance(raw, dict) else {}
    style = plain(raw.get("music_style"), 140) or "orchestral strings, piano, soft percussion"
    kinds, ids = [], set()
    for k in (raw.get("place_kinds") or [])[:MAX_PLACE_KINDS]:
        if not isinstance(k, dict):
            continue
        kid = _slug(plain(k.get("id") or k.get("name") or ""))
        day, night = plain(k.get("day"), 160), plain(k.get("night"), 160)
        if kid in ids or not (day or night):
            continue
        ids.add(kid)
        kinds.append({"id": kid, "day": day or night, "night": night or day})
    if not kinds:
        kinds = [{"id": "outdoors", "day": "light wind, distant voices, birds", "night": "quiet wind, crickets"},
                 {"id": "indoors", "day": "a quiet room, a clock ticking, muffled steps",
                  "night": "a quiet room at night, a clock ticking, creaking wood"}]
        ids = {k["id"] for k in kinds}
    amb = []
    for k in kinds:
        for t in ("day", "night"):
            amb.append({"id": f"amb-{k['id']}-{t}", "kind": "ambience", "place_kind": k["id"], "time": t,
                        "loop": True, "seconds": 20, "label": f"{k['id'].replace('-', ' ')} ({t})",
                        "prompt": f"ambience, {k[t]}, continuous background soundscape, no music"})
    mapping = {}
    for pid, kid in (raw.get("places") or {}).items() if isinstance(raw.get("places"), dict) else []:
        kid = _slug(plain(kid))
        if pid in places and kid in ids:
            mapping[pid] = kid
    guessed = [pid for pid in places if pid not in mapping]
    for pid in guessed:  # a place the model skipped: the first kind for now, marked as a guess
        mapping[pid] = kinds[0]["id"]  # (the live mix decides those by meaning: sound_mix.Mix.place_kind)
    sfx, seen = [], set()
    for t in (raw.get("things") or [])[:MAX_THINGS]:
        sound = plain(t.get("sound"), 160) if isinstance(t, dict) else ""
        if not sound:
            continue
        tid = _slug(plain(t.get("id")) or sound)
        if tid in seen:
            continue
        seen.add(tid)
        try:
            secs = max(1.0, min(6.0, float(t.get("seconds", 3))))
        except (TypeError, ValueError):
            secs = 3.0
        sfx.append({"id": f"sfx-{tid}", "kind": "sfx", "loop": False, "seconds": secs,
                    "label": tid.replace("-", " "), "prompt": sound,
                    # phrases that mean it happens in a narration (phase 9's sound cues)
                    "cues": [plain(x, 40).lower() for x in t.get("cues", [])][:4]
                    if isinstance(t.get("cues"), list) else []})
    return apply_score({"version": 1, "music_style": style, "place_kinds": kinds, "places": mapping,
                        "start_kind": mapping.get(start_place, kinds[0]["id"]), "places_guessed": guessed,
                        "settings": clean_settings(settings), "score": {},
                        "clips": _music(style) + amb + sfx + _stingers(style)})


def audio_dir(world_dir: Path) -> Path:
    d = Path(world_dir) / "audio"
    d.mkdir(parents=True, exist_ok=True)
    return d


def save_plan(world_dir: Path, plan: dict) -> Path:
    p = audio_dir(world_dir) / "plan.json"
    p.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load_plan(world_dir: Path) -> dict | None:
    p = Path(world_dir) / "audio" / "plan.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
