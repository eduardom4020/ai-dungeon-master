"""When time passes, and how much (the user, Dec 27).

A playtest woke up in the morning, talked for a few turns, stepped outside, and
it was night: the scene-ending prompt asked for a cut ("Later that night..."),
the narration took it, and the clock followed the narration. Now code decides
BEFORE the narration, from what the player's character does:

    a talk, a meal, a walk in a small town      nothing: the same part of the day
    a nap, hours of work, a long way to go      the next part of the day
    waiting until a time                        that time
    sleeping, anything until tomorrow           the next morning
    two days or more                            the DM asks first, then that many days

The narration is told (`block`), a sentence that moves time by itself is
dropped (`jumps`), and the clock takes the step whatever the prose says. Only
when the player hands the story over ("what now?") does the DM choose.

A step is {"part", "next_day", "days"}, or None. This is also where a planned
event will be able to cut a step short, once the game has any.
"""
import re

PARTS_OF_DAY = ["dawn", "morning", "midday", "afternoon", "evening", "night", "late night"]
ASK_FROM_DAYS = 2

_NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "a couple of": 2, "couple of": 2, "three": 3, "a few": 3, "few": 3, "several": 5,
            "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12}
_UNITS = {"day": 1, "week": 7, "month": 30, "year": 365}
_N = r"(\d{1,3}|" + "|".join(sorted(map(re.escape, _NUMBERS), key=len, reverse=True)) + r")"
# What the character does now; "I've slept in forests for months" is the past.
_NOW = r"\b(?:i|we)\s+(?:(?:will|want\s+to|decide\s+to|am\s+going\s+to|'ll|just|then)\s+)*"
_DAYS = re.compile(_NOW + r"(?:wait|stay|rest|spend|work|live|train|camp|travel|ride|walk|remain|hide|let|pass|help|sleep|recover)\b"
                   rf"[^.!?]{{0,50}}?\b{_N}\s+(?:whole\s+|full\s+|more\s+)?(day|week|month|year)s?\b"
                   rf"|\bskip\s+(?:ahead\s+|forward\s+)?(?:by\s+)?{_N}\s+(day|week|month|year)s?\b")
_SLEEP = re.compile(_NOW + r"(?:go\s+(?:back\s+|up\s+)?to\s+(?:bed|sleep)|sleep|fall\s+asleep|call\s+it\s+a\s+(?:night|day)|turn\s+in)\b"
                    r"|\bi'm\s+going\s+to\s+(?:bed|sleep)\b|\b(?:until|till)\s+(?:tomorrow|the\s+next\s+day)\b")
_NAP = re.compile(_NOW + r"(?:(?:take|have)\s+(?:a|another)\s+(?:\w+\s+)?nap|nap|doze)\b")
_HOURS = re.compile(_NOW + r"[^.!?]{0,60}?\b(?:for|spend)\s+(?:a\s+few|several|some|many|two|three|four|five|six|\d+|the\s+next\s+few)\s+hours\b"
                    + "|" + _NOW + r"[^.!?]{0,60}?\b(?:all|the\s+whole|the\s+rest\s+of\s+the)\s+(?:morning|afternoon|evening|day)\b"
                    + "|" + _NOW + r"(?:travel|journey|trek|march|sail)\s+(?:to|towards?|across|through)\b"
                    + "|" + _NOW + r"(?:explore|search|cross)\s+the\s+(?:whole|entire)\s+(?:city|forest|valley|region|desert|mountain)\b")

# Sentences that move time by themselves, in English; other languages: the
# pack's "night_falls", "day_breaks" and "time_skips".
_FALLS = ("night falls", "night has fallen", "night fell", "darkness falls", "the sun sets", "the sun has set", "the sun has already set",
          "dusk settles", "dusk falls", "nightfall")
_BREAKS = ("dawn breaks", "the sun rises", "the sun comes up", "by dawn", "at daybreak")
_SKIPS = ("hours later", "hours pass", "an hour later", "the next morning", "the next day", "the following day", "the following morning",
          "later that night", "later that evening", "later that day", "the night passes", "by morning", "by nightfall", "days later",
          "days pass", "weeks later")


def english(line: str):
    """The step the player's line asks for, in English (`line` without its quoted speech, lower case)."""
    line = line.replace("’", "'")
    m = _DAYS.search(line)
    if m:
        n, unit = (m[1], m[2]) if m[1] else (m[3], m[4])
        days = (int(n) if n.isdigit() else _NUMBERS[n]) * _UNITS[unit]
        if days:
            return step("morning", True) if days == 1 else step(days=days)
    if _NAP.search(line) or _HOURS.search(line):
        return step()
    if _SLEEP.search(line):
        return step("morning", True)
    return None


def step(part: str = "", next_day: bool = False, days: int = 0) -> dict:
    return {"part": part, "next_day": bool(next_day), "days": int(days)}


def target(world, s: dict) -> tuple:
    """(the part of the day it will be, how many days later)."""
    before = dict(world.clock)
    try:
        world.advance_clock(s["part"], s["next_day"], s["days"])
        return world.clock["part"], int(world.clock["day"]) - int(before["day"])
    finally:
        world.clock = before


def block(world, s, move_on: bool = False) -> str:
    """The narration's TIME instruction, placed with the other end-of-message ones."""
    now = world.clock["part"]
    if s is None and move_on:
        return (f" TIME: it is {now} now. Skip no further than the story needs, often only some minutes; the night "
                "passes only if they were about to sleep.")
    if s is None:
        return (f" TIME: it is {now}, and it is still {now} when this turn ends. Only minutes pass: no sunset, nightfall, "
                "dawn or 'hours later', and nothing that belongs to another time of day.")
    part, days = target(world, s)
    if days > 1:
        weeks = f" ({days // 7} weeks)" if days >= 14 and days % 7 == 0 else ""
        return (f" TIME: {days} days{weeks} pass in this turn, all of them. First sum up in one or two sentences how they spent them, only from "
                f"what the PLAYER line says; then the present: it is {part}, {days} days later, and something here and now needs "
                "their choice.")
    when = {0: f"later the same day: {part}", 1: f"{part} of the next day"}[days]
    return (f" TIME: in this turn time moves on to {when}. Say so in a few words, and end the narration then, not earlier "
            "and not later.")


def jumps(sentence: str, part: str, s, pack=None) -> bool:
    """Does this narrated sentence move time further than was decided? part: the
    part of the day this turn ends in. Speech in quotes says nothing."""
    t = re.sub(r'["“][^"“”]*["”]?', " ", sentence).lower().replace("’", "'")
    words = lambda key, own: pack.stems(key) if pack else own
    has = lambda phrases: any(re.search(rf"(?<!\w){re.escape(p)}(?!\w)", t) for p in phrases)
    if has(words("night_falls", _FALLS)) and part not in ("evening", "night", "late night"):
        return True
    if has(words("day_breaks", _BREAKS)) and part not in ("dawn", "morning"):
        return True
    return s is None and has(words("time_skips", _SKIPS))


def question(days: int) -> str:
    """The DM checks before a long skip (out of character)."""
    return f"That would move the story on by about {days} days. Shall I do that?\n(Type yes to go ahead, or write what you do instead.)"
