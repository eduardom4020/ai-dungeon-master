"""The Creator's style step: how the world LOOKS (game/themes/README.md).

After the world is built, the Creator sees the theme matched to its genre
and can keep it, pick another built-in one, change a few colours, or
describe a style in words (the model picks colours and which built-in
themes to borrow the bubble shapes, window pattern and lettering from;
compose() builds the theme from that). Whatever they choose is
checked (theme_schema.validate) and saved as the world's wiki/theme.json,
which the service passes to the game. "Keep" saves nothing, so the world
keeps following its genre.

    choose_style(camp, io, summary="")

Set ADM_GODOT to the Godot executable to get a screenshot of the style
before saving it (the game's --theme-file + --demo-bubbles).
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

import session_dev as sd
import theme_schema as ts
import ui_theme

GAME_DIR = Path(__file__).resolve().parent.parent / "game"

# The model fills a short, flat form: colours, plus which built-in theme to
# borrow the bubble SHAPES, the window PATTERN and the FONTS from (each
# theme's "look" tells it what they are). compose() then builds the theme.
# Asked for the whole layer format at once, the 8B model put layers inside
# colour fields and lost the shapes (3 Dec 2026); a form it fills reliably.
_STYLE_SYSTEM = """You design the look of a story game's chat window. Return ONLY JSON \
with exactly these keys:
{"label": "a short name for the style",
 "shapes_from": "<theme>", "pattern_from": "<theme>", "fonts_from": "<theme>",
 "window": "#hex", "accent": "#hex", "border": "#hex", "name": "#hex",
 "narration": ["#bg", "#text"], "npc": ["#bg", "#text"], "player": ["#bg", "#text"],
 "whisper": ["#bg", "#text"], "shout": ["#bg", "#text"], "thought": ["#bg", "#text"],
 "document": ["#bg", "#text"], "ooc": ["#bg", "#text"]}
- shapes_from: the theme whose BUBBLE SHAPES fit best; pattern_from: the theme whose \
WINDOW PATTERN fits best; fonts_from: the theme whose LETTERING fits best. They can differ. \
The themes and how they look:
{themes}
- window: the window background. name: the speakers' names, drawn on the window (must \
read on it). accent: highlights, the player's and shouting bubbles' borders. border: the \
other bubbles' borders.
- each bubble: its background and its text colour. The text must read clearly on its \
bubble (dark on light or light on dark). narration is the narrator, npc the characters, \
player the player, whisper faint, shout loud, thought inner voice, document a written \
note, ooc the game master speaking out of character.
- colours: only "#rrggbb"."""

KINDS = ("narration", "npc", "player", "whisper", "shout", "thought", "document", "ooc")
HEXRE = ts.HEX


def _label(name: str) -> str:
    return ts.builtin(name).get("label", name)


def _themes_menu() -> str:
    return "\n".join(f"  {n}: {ts.builtin(n).get('look') or _label(n)}" for n in ts.builtins())


def _mix(a: str, b: str, t: float) -> str:
    return ts._hex(tuple(x + (y - x) * t for x, y in zip(ts._rgb(a), ts._rgb(b))))


def _retint(layers: list, old_window: str, window: str, accent: str) -> list:
    """A borrowed window pattern, recoloured for the new window: the pattern's
    own tints of the old window colour become tints of the new one (towards
    the accent); deliberate colours (embers, a compass) keep theirs."""
    out = []
    for layer in layers:
        layer = dict(layer)
        c = layer.get("color")
        if isinstance(c, str) and HEXRE.match(c) and ts.contrast(c[:7], old_window) < 1.8:
            layer["color"] = _mix(window, accent, 0.35)
        out.append(layer)
    return out


def _pair(v) -> tuple:
    """A bubble's colours as the model wrote them: ["#bg", "#text"] or {"bg", "text"}."""
    if isinstance(v, (list, tuple)) and len(v) >= 2:
        return v[0], v[1]
    if isinstance(v, dict):
        return v.get("bg"), v.get("text")
    return None, None


def filled(form: dict) -> int:
    """How many bubble kinds the model gave usable colours for."""
    ok = lambda c: isinstance(c, str) and bool(HEXRE.match(c))
    return sum(all(ok(c) for c in _pair(form.get(k))) for k in KINDS)


def compose(form: dict, closest: str) -> dict:
    """The model's form -> a theme (wiki/theme.json), before validation."""
    names = ts.builtins()
    pick = lambda key: form.get(key) if form.get(key) in names else closest
    shapes_from, pattern_from, fonts_from = pick("shapes_from"), pick("pattern_from"), pick("fonts_from")
    ok = lambda v: isinstance(v, str) and bool(HEXRE.match(v))
    base = ts.full({"base": shapes_from})
    window = form["window"] if ok(form.get("window")) else base["background"]["color"]
    accent = form["accent"] if ok(form.get("accent")) else base.get("accent", "#888888")
    border = form["border"] if ok(form.get("border")) else accent
    theme = {"base": shapes_from, "label": str(form.get("label") or "custom")[:40],
             "look": f"bubbles like {shapes_from}, window like {pattern_from}, lettering like {fonts_from}",
             "accent": accent, "bubbles": {}}
    pattern = ts.builtin(pattern_from).get("background", {})
    theme["background"] = {"color": window, "layers": _retint(pattern.get("layers", []),
                                                               pattern.get("color", window), window, accent)}
    if fonts_from != shapes_from:
        theme["fonts"] = ts.builtin(fonts_from).get("fonts", {})
        theme["font_size"] = ts.builtin(fonts_from).get("font_size", 17)
    for kind in KINDS:
        bg, text = _pair(form.get(kind))
        b = {"border": accent if kind in ("player", "shout") else border}
        if ok(bg) and ok(text):
            b.update(bg=bg, text=text)
        theme["bubbles"][kind] = b
    narr = theme["bubbles"]["narration"]
    theme["bubbles"]["note"] = {"bg": narr.get("bg", base["bubbles"]["narration"]["bg"]), "border": accent,
                                "text": narr.get("text", base["bubbles"]["narration"]["text"])}
    # speaker names sit on the window: the model's colour, or the accent made readable there
    theme["bubbles"]["name"] = form["name"] if ok(form.get("name")) else ts.readable(accent, window, 4.5)
    # the buttons and the input box: like the narration bubbles
    nb, nt = narr.get("bg"), narr.get("text")
    if nb and nt:
        theme["controls"] = {"bg": nb, "border": border, "text": nt, "input_bg": _mix(nb, window, 0.15)}
    theme["muted"] = _mix(nt or "#888888", nb or window, 0.45)
    return theme


def generate(description: str, world_summary: str, closest: str) -> dict:
    """A theme for a description in words (unvalidated; {} if the model fails)."""
    system = _STYLE_SYSTEM.replace("{themes}", _themes_menu())
    user = (f"THE WORLD: {world_summary[:600]}\n"
            f"THE THEME IT WAS MATCHED TO: {closest}\n"
            f"THE CREATOR WANTS THIS LOOK: {description}")
    form = {}
    for _ in range(2):  # once more if most of the form came back empty
        got = sd.ask_json(system, user, temperature=0.6)
        if isinstance(got, dict) and filled(got) >= filled(form):
            form = got
        if filled(form) >= 5:
            break
    if not form:
        return {}
    return compose(form, closest)


def preview(theme: dict) -> str:
    """A screenshot of every bubble kind in this theme, or "" (no ADM_GODOT)."""
    godot = os.environ.get("ADM_GODOT", "")
    if not godot or not Path(godot).exists():
        return ""
    out = Path(tempfile.mkdtemp(prefix="adm-style-"))
    tfile, png = out / "theme.json", out / "preview.png"
    tfile.write_text(json.dumps(theme, indent=1, ensure_ascii=False), encoding="utf-8")
    try:
        subprocess.run([godot, "--path", str(GAME_DIR), "--", f"--theme-file={tfile}", f"--demo-bubbles={png}"],
                       timeout=90, capture_output=True)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    shot = out / "preview-top.png"  # the demo saves the top and the bottom of the chat
    return str(shot) if shot.exists() else ""


def save(theme: dict, wiki_dir: Path, io) -> Path:
    path = Path(wiki_dir) / "theme.json"
    path.write_text(json.dumps(theme, indent=1, ensure_ascii=False), encoding="utf-8")
    io.say(f"   saved {path} (edit it by hand any time: game/themes/README.md)")
    return path


def _review(theme: dict, io) -> dict:
    """Validate, report, preview. Returns the clean theme."""
    clean, warnings = ts.validate(theme)
    for w in warnings:
        io.say(f"   - {w}")
    full = ts.full(clean)
    io.say(f"   style: {clean.get('label', '?')} (based on {clean.get('base') or 'nothing: a theme of its own'})")
    io.say(f"   {clean.get('look', '')}")
    io.say(f"   window {full.get('background', {}).get('color')}, narration "
           f"{full['bubbles']['narration'].get('bg')} / {full['bubbles']['narration'].get('text')}, "
           f"accent {full.get('accent')}, font {full.get('fonts', {}).get('body')}")
    shot = preview(clean)
    if shot:
        io.say(f"   preview: {shot}")
    return clean


def choose_style(camp, io, summary: str = "") -> dict:
    """The style step. Returns what the world will use: {"name", "label", "source"}."""
    wiki_dir = Path(camp.wiki_dir)
    io.say("\n== The look of the game")
    r = ui_theme.resolve(camp)
    if (wiki_dir / "theme.json").exists():
        io.say(f"   the wiki brings its own style: {r['label']} ({r['source']})")
    else:
        top = sorted((r.get("scores") or {}).items(), key=lambda kv: -kv[1])[:3]
        io.say(f"   matched to the genre: {r['name']} ({_label(r['name'])}), from {r['source']}"
               + (f"; runners-up: {', '.join(f'{k} {v}' for k, v in top[1:] if v)}" if top else ""))
    closest = r["name"] or ts.DEFAULT
    while True:
        pick = io.choose("   Keep it, pick another built-in theme, change colours, or describe your own style?",
                         {"k": "keep", "b": "built-in", "c": "colours", "d": "describe"}, "k")
        if pick == "k":
            return r
        if pick == "b":
            names = ts.builtins()
            io.say("   " + ", ".join(f"{n} ({_label(n)})" for n in names))
            name = io.ask("   Which one?", closest).strip().lower()
            if name not in names:
                io.say(f"   no built-in theme called {name!r}")
                continue
            theme = {"base": name, "label": _label(name)}
        elif pick == "c":
            base = ts.full({"base": closest})
            b = base["bubbles"]
            theme = {"base": closest, "label": io.ask("   A name for this style:", f"{_label(closest)} (custom)")}
            window = io.ask("   Window background (#hex):", base["background"]["color"])
            bubble = io.ask("   Narration bubble (#hex):", b["narration"]["bg"])
            accent = io.ask("   Accent, for borders and highlights (#hex):", base.get("accent", "#888888"))
            theme["background"] = {"color": window}
            theme["accent"] = accent
            theme["bubbles"] = {"narration": {"bg": bubble, "border": accent},
                                "npc": {"border": accent}, "shout": {"border": accent}}
        else:
            desc = io.ask("   Describe the look (e.g. 'rusty sci-fi cargo ship, amber screens, worn metal'):",
                          f"the usual {_label(closest)} look")
            io.say("   designing it...")
            theme = generate(desc, summary, closest)
            if not theme:
                io.say("   the model did not return a usable style; try again or pick another option")
                continue
        clean = _review(theme, io)
        again = io.choose("   Save this style, try again, or keep the matched one?",
                          {"s": "save", "a": "again", "k": "keep matched"}, "s")
        if again == "s":
            save(clean, wiki_dir, io)
            return ui_theme.resolve(camp)
        if again == "k":
            return r
