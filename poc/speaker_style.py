"""A look of their own for one character, or for a group of characters.

A theme (game/themes/README.md, "Characters and groups") can hold:

    "speakers": {"Tomás Ilabaca": STYLE, ...}        one character, by name
    "groups":   {"vampires": {"match": "vampire|nosferatu", "members": [...], ...STYLE}}

STYLE = {"label", "note", "made_by": "creator" | "dm",
         "colors": {"bg", "border", "text"},   their bubbles' colours
         "name": "#hex",                        their name above the bubbles
         "shape": {"padding", "layers"}}        how their bubbles are drawn

A group's "match" is a regular expression tried on a character's name and
description, so characters that don't exist yet (created by the DM during a
session) join the group when they appear. "members" lists names explicitly.

Who writes them:
- the Creator, for characters already in the wiki and for groups
  (creator_style.py; saved in the world's wiki/theme.json);
- the DM during a session: when it brings in a new character, the stylist
  (an agent of its own, `stylist()`) decides whether they matter enough to
  look different, puts them in an existing group, or designs a style for
  them (saved in the session's speaker_styles.json, so a resumed session
  keeps it).

The game service sends each speaker's style key with their lines
("speaker:<name>" or "group:<name>"); the client draws their bubbles with
it (normal lines, whispers and thoughts; a shout stays the theme's burst
and a document the theme's paper, in their colours).
"""
import json
import re
from pathlib import Path

import theme_schema as ts

SESSION_FILE = "speaker_styles.json"


# ---- who has which style ----------------------------------------------------------
def group_of(name: str, persona: str, groups: dict) -> str:
    """The group a character belongs to ("" if none): listed by name, or
    matched by the group's words on their name and description."""
    text = f"{name} {persona or ''}"
    for g, st in (groups or {}).items():
        if not isinstance(st, dict):
            continue
        if name in (st.get("members") or []):
            return g
        pattern = st.get("match")
        if isinstance(pattern, str) and pattern.strip():
            try:
                if re.search(rf"\b(?:{pattern})", text, re.I):
                    return g
            except re.error:
                if pattern.lower() in text.lower():
                    return g
    return ""


def style_key(name: str, persona: str, aliases, speakers: dict, groups: dict) -> str:
    """"speaker:<name>", "group:<group>", or "" (the theme's usual look). A
    character's own style wins over their group's."""
    for n in [name] + list(aliases or []):
        for k in (speakers or {}):
            if k.lower() == str(n).lower():
                return f"speaker:{k}"
    g = group_of(name, persona, groups)
    return f"group:{g}" if g else ""


# ---- a session's own styles (the DM's) ------------------------------------------------
def load_session(session_dir) -> dict:
    path = Path(session_dir) / SESSION_FILE if session_dir else None
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path and path.exists() else {}
    except (ValueError, OSError):
        data = {}
    return {"speakers": data.get("speakers") or {}, "groups": data.get("groups") or {},
            "decisions": data.get("decisions") or {}}


def save_session(session_dir, data: dict) -> None:
    if session_dir:
        (Path(session_dir) / SESSION_FILE).write_text(json.dumps(data, indent=1, ensure_ascii=False),
                                                      encoding="utf-8")


# ---- designing one ----------------------------------------------------------------------
def _menu() -> str:
    return "\n".join(f"  {n}: {ts.builtin(n).get('look') or n}" for n in ts.builtins())


_FORM = """{"label": "a short name for the look",
 "shape_from": "<the theme whose bubble SHAPE suits them>",
 "bg": "#rrggbb", "text": "#rrggbb", "border": "#rrggbb", "name": "#rrggbb"}"""

_RULES = """- shape_from: one of these themes; their bubbles will be drawn like that theme's, \
in the colours you give:
{menu}
- bg and text: their bubbles' background and text; the text must read clearly on it.
- border: their bubbles' border. name: their name, written on the window background {window}.
- Make them recognisable at a glance next to the other speakers (whose bubbles are {usual}) \
while still belonging to this world's look ({world_look})."""

CREATOR_SYSTEM = """You design how one character's (or one group of characters') speech bubbles \
look in a story game's chat window. Return ONLY JSON:
""" + _FORM + "\n" + _RULES

STYLIST_SYSTEM = """You are the stylist of a story game. The Dungeon Master just brought a new \
character into the story. Decide whether they matter enough to have speech bubbles of their \
own, and if so, design them. Return ONLY JSON:
{"own_look": true or false, "reason": "one short sentence",
 "join_group": "<one of the existing groups, or empty>",
""" + _FORM[1:] + """
- own_look: true ONLY for someone who will matter to the story: an antagonist, a leader, a \
mentor or ally likely to come back, a supernatural or otherworldly being, a truly distinctive \
figure. false for passers-by, guards, shopkeepers, servants, crowds and anyone met in passing.
- join_group: whenever they belong to one of the existing groups by what they are or do (a \
sergeant of the patrol belongs to "the city watch"), name it, whether or not they matter \
otherwise, and leave the rest out: they will look like that group.
""" + _RULES


def _world_context(theme_full: dict) -> dict:
    b = theme_full.get("bubbles", {})
    usual = ", ".join(f"{k} {b.get(k, {}).get('bg', '?')}" for k in ("narration", "npc", "player"))
    return {"menu": _menu(), "window": theme_full.get("background", {}).get("color", "#111111"),
            "usual": usual, "world_look": theme_full.get("look") or theme_full.get("label", "")}


def _fill(template: str, ctx: dict) -> str:
    """The prompt with {menu}, {window}... filled in (not str.format: the
    prompts hold JSON braces)."""
    for k, v in ctx.items():
        template = template.replace("{" + k + "}", str(v))
    return template


def compose(form: dict, theme_full: dict, made_by: str) -> dict:
    """The model's form -> a STYLE (unvalidated)."""
    ok = lambda v: isinstance(v, str) and bool(ts.HEX.match(v)) and len(v) == 7
    names = ts.builtins()
    src = form.get("shape_from") if form.get("shape_from") in names else ""
    base_shapes = (ts.builtin(src).get("shapes") if src else None) or theme_full.get("shapes") or {}
    shape = base_shapes.get("npc") or base_shapes.get("default")
    npc = theme_full.get("bubbles", {}).get("npc", {})
    colors = {"bg": form["bg"] if ok(form.get("bg")) else npc.get("bg", "#222222"),
              "border": form["border"] if ok(form.get("border")) else npc.get("border", "#888888"),
              "text": form["text"] if ok(form.get("text")) else npc.get("text", "#eeeeee")}
    colors["text"] = ts.readable(colors["text"], colors["bg"], 4.5)
    window = theme_full.get("background", {}).get("color", "#111111")
    name = form["name"] if ok(form.get("name")) else colors["border"]
    style = {"label": str(form.get("label") or "")[:40], "made_by": made_by, "colors": colors,
             "name": ts.readable(name, window, 4.5) if ts.HEX.match(window) else name}
    if shape:
        style["shape"] = json.loads(json.dumps(shape))
    if src:
        style["note"] = f"bubbles drawn like {src}"
    return style


def design(description: str, theme_full: dict, ask_json, made_by: str = "creator") -> dict:
    """A STYLE for a character or group described in words ({} if the model fails)."""
    system = _fill(CREATOR_SYSTEM, _world_context(theme_full))
    form = ask_json(system, f"WHO: {description[:600]}")
    return compose(form, theme_full, made_by) if isinstance(form, dict) and form else {}


def stylist(name: str, persona: str, theme_full: dict, groups: dict, ask_json) -> dict:
    """The DM's stylist, for a character it just created. Returns
    {"decision": "own" | "group" | "none", "reason", "group", "style"}."""
    g = group_of(name, persona, groups)
    if g:  # the group's own words already say so: no need to ask
        return {"decision": "group", "reason": f"matches the group's words ({g})", "group": g, "style": {}}
    group_list = "\n".join(f"- {g}: {st.get('label') or ''} ({st.get('match') or ''})"
                           for g, st in (groups or {}).items()) or "(none)"
    system = _fill(STYLIST_SYSTEM, _world_context(theme_full))
    form = ask_json(system, f"THE NEW CHARACTER: {name}: {persona[:500]}\nEXISTING GROUPS:\n{group_list}")
    if not isinstance(form, dict) or not form:
        return {"decision": "none", "reason": "the stylist gave no answer", "group": "", "style": {}}
    reason = str(form.get("reason") or "")[:200]
    g = str(form.get("join_group") or "").strip()
    if g in (groups or {}):
        return {"decision": "group", "reason": reason, "group": g, "style": {}}
    if form.get("own_look") is not True:
        return {"decision": "none", "reason": reason, "group": "", "style": {}}
    style = compose(form, theme_full, "dm")
    style["note"] = (style.get("note", "") + ("; " if style.get("note") else "") + reason).strip()
    return {"decision": "own", "reason": reason, "group": "", "style": style}


def worth_asking(persona: str) -> bool:
    """A character the DM wrote almost nothing about is someone met in passing:
    no need to ask the stylist."""
    p = (persona or "").strip()
    return len(p) >= 25 and p != "Someone Kael has met."


def ask_json_local(system: str, user: str, temperature: float = 0.5) -> dict:
    """One call to the game's model that must return a JSON object ({} on failure)."""
    from ollama_client import chat
    for _ in range(2):
        try:
            content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              options={"temperature": temperature}, json_format=True)
            data = json.loads(content)
            if isinstance(data, dict):
                return data
        except Exception:  # noqa: BLE001 -- retry once, then give up
            pass
    return {}
