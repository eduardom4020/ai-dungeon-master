"""The Sound Designer: the agent for a world's music and sounds (phase 8).

An agent of its own, like the NPCs and the DM's stylist: its own instructions
and sampling, its own role in the timing logs ("sound_designer"), and only the
world's sound to think about. It runs on the same story model (one big model
fits an 8 GB card at a time); the audio models only render what it writes.

What it decides:
- design(world)      the world's musical palette, its kinds of place (each wiki
                     place mapped to one, with a day and a night sound), and its
                     recurring sounds;
- score(world, ...)  the music itself, in the world's own terms: the theme, a
                     piece for each mood, and the four stingers;
- session_hook(...)  each new session's opening sound, from its actual opening:
                     where it starts, who is there, what it's about.

plan_world() runs the first two and returns a closed, valid plan
(sound_plan.clean_plan): the game only ever plays ids that exist.

Later (phase 9): choosing which library sounds a turn's narration calls for.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import sound_plan

SOUND_OPTIONS = {"temperature": 0.5, "top_p": 0.9}

PERSONA = """You are the Sound Designer of a story game: you choose each world's music and \
sounds. You write short, plain prompts for two AI audio models that take every word literally: \
name instruments, rhythm, tempo, materials, places. Never story events, names, lyrics or \
vocals; no markdown, no explanations. Every value you write is ONE plain line of text \
(never a list or an object). Answer only with JSON."""

DESIGN_SYSTEM = PERSONA + """
Read the world and answer with exactly this JSON:
{"music_style": "...", "place_kinds": [{"id": "...", "day": "...", "night": "..."}], "places": {"<place id>": "<place_kind id>"}, "things": [{"id": "...", "sound": "...", "seconds": 3}]}
- music_style: the instruments and genre of the world's background music, 6 to 15 words, fitting its genre, place and period. Example: "accordion, nylon guitar, strings, old waltz".
- place_kinds: 3 to 6 kinds of place the story happens in; id short-kebab-case; day and night: what the place sounds like then, 8 to 16 words, only sounds, no music.
- places: every place id given, mapped to one place_kind id.
- things: up to 14 recurring sounds of this world (doors, footsteps on its surfaces, its vehicles, machines, weather, crowds, weapons, magic); sound: 6 to 14 words, physical ("a heavy iron door creaks open and slams"); seconds: 1 to 6."""

CUES_SYSTEM = PERSONA + """
The game plays the world's sounds when the story's narration describes them happening. A \
narration describes a sound as a SOURCE doing a sound ACTION: "the doorframe groans", "boots \
squelch", "water drips", "a horn blares". For each sound listed give:
- "sources": 4 to 8 single nouns that make this sound in a story, the plainest everyday words \
first (for a door: door, doorframe, hinge, gate, hatch; for dripping: water, drops, drip, tap; for \
footsteps on stairs: footsteps, steps, boots, stairs); never body parts, never the place itself;
- "actions": 4 to 10 single verbs of the sound itself, base form (for a door: slam, creak, groan, \
bang, knock, squeak, rattle, clatter).
Answer with exactly {"cues": {"<id>": {"sources": ["..."], "actions": ["..."]}, ...}}: every id listed."""

SCORE_SYSTEM = PERSONA + """
Now score the world's music. Its palette: {style}.
Answer with exactly this JSON, every value one plain line of 8 to 20 words:
{{"palette": "...", "theme": "...",
 "moods": {{"calm": "...", "tense": "...", "danger": "...", "mystery": "...", "sorrow": "...", "triumph": "..."}},
 "stingers": {{"complication": "...", "failure": "...", "reveal": "...", "success": "..."}}}}
- palette: the instruments and genre of the whole score, 6 to 15 words: the palette above, changed only as the world's author asks, if they ask.
- theme: the world's main theme: the instrument carrying its melody, its feel, its tempo.
- moods: how the world's music sounds in each mood: which instruments lead, rhythm, register, dynamics. Make the six clearly different.
- stingers: a 3-5 second musical hit for each moment, in the palette.
Example of one value: "slow solo cello over low string drones, sparse piano notes, quiet and wide"."""

HOOK_SYSTEM = PERSONA + """
A new session of the story is about to begin. Write its opening sound: a striking 4-5 second \
sound that sets the mood of this opening, in the world's palette ({style}). It may be musical, \
a sound of the place, or both.
Answer with exactly {{"sound": "..."}}: one plain line of 10 to 25 words."""


def sound_designer(system: str, user: str, max_tokens: int = 900, temperature: float | None = None) -> dict:
    """One call to the Sound Designer (its role in the timing logs). {} on failure."""
    from agents import chat
    opts = {**SOUND_OPTIONS, "num_predict": max_tokens}
    if temperature is not None:
        opts["temperature"] = temperature
    for _ in range(2):
        try:
            content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              options=opts, json_format=True)
            data = json.loads(content)
            if isinstance(data, dict):
                return data
        except Exception:  # noqa: BLE001 -- retry once, then give up
            pass
    return {}


_words = sound_plan.plain


def _find(d, key: str):
    """d[key], or the first d[...][key] below it (answers sometimes come wrapped)."""
    if not isinstance(d, dict):
        return None
    if key in d:
        return d[key]
    for v in d.values():
        got = _find(v, key)
        if got is not None:
            return got
    return None


def temperature(settings: dict) -> float:
    """Creativity -> how freely the Sound Designer writes (0.3 safe .. 1.0 bold)."""
    return round(0.3 + 0.7 * sound_plan.clean_settings(settings)["creativity"], 2)


def author_wishes(settings: dict) -> str:
    """The author's Creator settings, in words the Sound Designer follows."""
    s = sound_plan.clean_settings(settings)
    w = []
    c = s["creativity"]
    w.append("Keep to the classic, expected sound of this genre and period." if c < 0.34 else
             "Be bold: unusual instrument pairings and surprising textures, still true to the world." if c > 0.66
             else "")
    if s["instruments"]:
        w.append(f"Instruments they'd like (follow this): {s['instruments']}.")
    w.append("Overall energy: laid-back and gentle." if s["energy"] < 0.34 else
             "Overall energy: driving and rhythmic." if s["energy"] > 0.66 else "")
    w.append("Overall tone: dark and brooding." if s["tone"] < 0.34 else
             "Overall tone: bright and warm." if s["tone"] > 0.66 else "")
    w.append("Arrangement: a few solo instruments, sparse." if s["fullness"] < 0.34 else
             "Arrangement: a full ensemble, rich and layered." if s["fullness"] > 0.66 else "")
    if s["voices"] == "choir":
        w.append("A wordless choir or humming may join the music (never words).")
    w = [x for x in w if x]
    return ("\n\nTHE WORLD'S AUTHOR ASKS:\n- " + "\n- ".join(w)) if w else ""


def reference_notes(references: list, music: bool) -> str:
    """The author's references, as the Sound Designer reads them: what each one
    sounds like (measured, sound_plan/reference.py), what it should inspire, the
    author's note. Never the audio itself."""
    lines = []
    for r in references or []:
        tgt = str(r.get("target", ""))
        is_music = tgt in ("music", "stinger") or tgt.startswith("music-")
        if is_music != music:
            continue
        where = sound_plan.GROUP_TARGETS.get(tgt) or f"the piece {tgt}"
        how = "be clearly inspired by it" if r.get("strength") == "inspired" else "take a light hint from it"
        words = r.get("music_words") if music else r.get("sound_words")
        note = f" Their note: {sound_plan._short(r.get('note', ''), 160)}." if r.get("note") else ""
        lines.append(f"- For {where.lower()}, {how}. It sounds like: {words}.{note}")
    if not lines:
        return ""
    return ("\n\nREFERENCES THE AUTHOR LIKES (take their feel: instruments, texture, pace; never "
            "reproduce a melody, a riff or a recognisable passage):\n" + "\n".join(lines))


def design(world_dir: Path, ask=sound_designer, settings: dict | None = None,
           references: list | None = None) -> tuple[dict, dict, str]:
    """The world's palette, places and recurring sounds: (raw answer, places, start place)."""
    brief, places = sound_plan.world_brief(world_dir)
    user = (brief + ("\n\nPlace ids: " + ", ".join(places) if places else "") + author_wishes(settings)
            + reference_notes(references, True) + reference_notes(references, False))
    camp = sound_plan.camp_config(world_dir)
    return (ask(DESIGN_SYSTEM, user, 1400, temperature=temperature(settings)), places,
            str(camp.get("start_place", "")))


def score(world_dir: Path, style: str, ask=sound_designer, settings: dict | None = None,
          references: list | None = None) -> dict:
    """The music in the world's terms: {"palette"?, "theme", "moods": {...}, "stingers": {...}}
    (missing parts are left out; sound_plan falls back to its own words for them)."""
    brief, _ = sound_plan.world_brief(world_dir)
    raw = ask(SCORE_SYSTEM.format(style=style), brief + author_wishes(settings) + reference_notes(references, True),
              1400, temperature=temperature(settings))
    out = {"moods": {}, "stingers": {}}
    if not isinstance(raw, dict):
        return out
    if _find(raw, "palette"):
        out["palette"] = _words(_find(raw, "palette"), 140)
    if _find(raw, "theme"):
        out["theme"] = _words(_find(raw, "theme"))
    for key, names in (("moods", sound_plan.MOODS), ("stingers", sound_plan.STINGERS)):
        got = _find(raw, key)
        got = got if isinstance(got, dict) else {}
        for name in names:
            if got.get(name):
                out[key][name] = _words(got[name])
    return out


INSPIRE_SYSTEM = PERSONA + """
The world's author gave you references: sounds they like. Rewrite each listed sound of the \
world in the spirit of the reference meant for it: its texture, attack, length, brightness, \
rhythm. Each sound MUST stay the same thing, made by the same source doing the same action \
(a bell stays a bell, a door stays a door): only HOW it sounds changes. With "a light hint", \
keep it nearly as it is and only nudge its texture. Never describe the reference itself.
Answer with exactly {"sounds": {"<id>": "...", ...}}: every id listed, one plain line of 6 to 16 words each."""


def inspire(plan: dict, ask=sound_designer) -> None:
    """Ambience and sounds the author's references reach get new descriptions
    inspired by them; ones no reference reaches any more get their own back."""
    reached = {}
    for c in plan["clips"]:
        if c["kind"] not in ("sfx", "ambience"):
            continue
        c.setdefault("base_prompt", c["prompt"])
        refs = sound_plan.refs_for(plan, c)
        if refs:
            reached[c["id"]] = (c, refs)
        else:
            c["prompt"] = c["base_prompt"]
    for i in range(0, len(reached), 12):  # a dozen at a time: short answers stay whole
        batch = list(reached.items())[i:i + 12]
        lines = []
        for cid, (c, refs) in batch:
            r = refs[0]
            how = "clearly inspired by" if r.get("strength") == "inspired" else "with a light hint of"
            note = f" (the author: {sound_plan._short(r.get('note', ''), 100)})" if r.get("note") else ""
            what = str(c.get("label") or cid).replace("(", "by ").replace(")", "")
            lines.append(f"- {cid} (it is: {what}; it must stay that): now \"{c['base_prompt']}\"; "
                         f"{how} a reference that sounds like: {r.get('sound_words', '')}{note}")
        raw = ask(INSPIRE_SYSTEM, "\n".join(lines), 900, temperature=temperature(plan.get("settings")))
        got = _find(raw, "sounds") if isinstance(raw, dict) else None
        for cid, (c, _) in batch:
            new = _words(got.get(cid), 160) if isinstance(got, dict) else ""
            prefix = "ambience, " if c["kind"] == "ambience" else ""
            tail = ", continuous background soundscape, no music" if c["kind"] == "ambience" else ""
            c["prompt"] = (prefix + new + tail) if new else c["base_prompt"]


PLACE_SYSTEM = PERSONA + """
The story is now at a place. Which of the world's kinds of place should its background sound be? Choose by what the place IS and where it is (a back room of a tavern belongs to the town; a den on a ridge to the ridge), not by single words in its name.
Answer with exactly {"kind": "<one of the ids listed>"}."""


def place_kind(plan: dict, name: str, about: str = "", ask=sound_designer) -> str:
    """The kind of place (a plan's place_kinds id) for a place, or "" if no answer."""
    kinds = plan.get("place_kinds") or []
    if not kinds or not name:
        return ""
    lines = "\n".join(f"- {k['id']}: by day {k['day']}; by night {k['night']}" for k in kinds)
    user = f"KINDS OF PLACE:\n{lines}\n\nTHE PLACE: {name}" + (
        f"\nABOUT IT: {sound_plan._short(about, 300)}" if about else "")
    raw = ask(PLACE_SYSTEM, user, 40, temperature=0.0)
    got = sound_plan._slug(str(_find(raw, "kind") or "")) if isinstance(raw, dict) else ""
    return got if got in {k["id"] for k in kinds} else ""


def write_cues(plan: dict, ask=sound_designer) -> bool:
    """Each sound's sources and sound actions, for the sounds that have none
    (worlds planned before them). Returns True if the plan changed."""
    todo = [c for c in plan.get("clips", []) if c["kind"] == "sfx" and not c.get("sources")]
    if not todo:
        return False
    changed = False
    for i in range(0, len(todo), 7):  # a few at a time: the answers stay whole
        batch = todo[i:i + 7]
        lines = "\n".join(f"- {c['id']}: {c.get('label', '')}: {c.get('base_prompt') or c['prompt']}" for c in batch)
        raw = ask(CUES_SYSTEM, lines, 900, temperature=0.2)
        got = _find(raw, "cues") if isinstance(raw, dict) else None
        for c in batch:
            cue = got.get(c["id"]) if isinstance(got, dict) else None
            if isinstance(cue, dict) and isinstance(cue.get("sources"), list) and isinstance(cue.get("actions"), list):
                # one word each: a phrase's head noun or verb ("bronze bell" -> "bell")
                one_word = lambda xs: [w for w in ((re.findall(r"[a-z]+", str(x).lower()) or [""])[-1] for x in xs)
                                       if len(w) > 2]
                c["sources"], c["actions"] = one_word(cue["sources"])[:8], one_word(cue["actions"])[:10]
                changed = True
    return changed


def plan_world(world_dir: Path, ask=sound_designer, settings: dict | None = None,
               references: list | None = None) -> dict:
    """Design and score a world: its whole sound plan, closed and valid."""
    raw, places, start = design(world_dir, ask, settings, references)
    plan = sound_plan.clean_plan(raw, places, start, settings)
    plan["references"] = list(references or [])
    _scored(world_dir, plan, ask)
    inspire(plan, ask)
    write_cues(plan, ask)  # each sound's sources and actions, for the live mix's sound cues
    add_opening(world_dir, plan, ask)
    return plan


def add_opening(world_dir: Path, plan: dict, ask=sound_designer) -> bool:
    """The world's opening sound, in a plan that has none (worlds planned before
    27 Dec made a new one for every session: three minutes of waiting)."""
    if any(c["id"] == sound_plan.OPENING for c in plan["clips"]):
        return False
    sound_plan.set_opening(plan, session_hook(world_dir, ask, plan),
                           str(sound_plan.camp_config(world_dir).get("premise", "")))
    return True


def _scored(world_dir: Path, plan: dict, ask) -> dict:
    plan["score"] = score(world_dir, plan["music_style"], ask, plan["settings"], plan.get("references"))
    if plan["score"].get("palette"):
        plan["music_style"] = plan["score"]["palette"]
    return sound_plan.apply_score(plan)


def update(world_dir: Path, plan: dict, settings: dict, references: list | None = None,
           ask=sound_designer) -> None:
    """New settings or references for a world that has a plan: score its music
    again and re-inspire the sounds (places and their mapping stay). Pieces whose
    result changes no longer match their signature, so they are made again."""
    plan["settings"] = sound_plan.clean_settings(settings)
    if references is not None:
        plan["references"] = list(references)
    _scored(world_dir, plan, ask)
    inspire(plan, ask)


def session_hook(world_dir: Path, ask=sound_designer, plan: dict | None = None) -> str:
    """An opening sound, from how the story opens (place, who's there, premise). "" if none."""
    world_dir = Path(world_dir)
    plan = plan or sound_plan.load_plan(world_dir) or {}
    camp = sound_plan.camp_config(world_dir)
    pages = {}
    ent = world_dir / "entities.json"
    if ent.exists():
        pages = json.loads(ent.read_text(encoding="utf-8")).get("pages", {})
    lines = [f"Premise: {sound_plan._short(camp.get('premise', ''), 300)}"] if camp.get("premise") else []
    if not camp.get("premise"):  # a world older than the Creator: its wiki says what it's about
        lines.append(sound_plan._short(sound_plan.world_brief(world_dir)[0], 900))
    for key, what in (("start_place", "It opens at"), ("start_npc", "With")):
        p = pages.get(str(camp.get(key, "")), {})
        if p:
            lines.append(f"{what}: {p.get('name', '')} ({p.get('kind', '')}). {sound_plan._short(p.get('summary', ''), 200)}")
    if camp.get("clock"):
        c = camp["clock"]
        lines.append(f"Time: {c.get('part', '')}, {c.get('month', '')} {c.get('year', '')}".strip())
    raw = ask(HOOK_SYSTEM.format(style=plan.get("music_style", "")), "\n".join(lines), 400,
              temperature=temperature(plan.get("settings")))
    return _words(_find(raw, "sound"), 220) if isinstance(raw, dict) else ""


if __name__ == "__main__":  # python sound_designer.py <world dir> [--hook]: plan a world, print it
    import sys
    wd = Path(sys.argv[1])
    if "--hook" in sys.argv:
        print(session_hook(wd))
        sys.exit()
    plan = plan_world(wd)
    print(sound_plan.save_plan(wd, plan))
    print(json.dumps({k: v for k, v in plan.items() if k != "clips"}, ensure_ascii=False, indent=1))
    for c in plan["clips"]:
        print(f"{c['id']:32s} {c['seconds']:>4}s  {c['prompt']}")
