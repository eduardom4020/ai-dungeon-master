"""The Creator's style step: how the world LOOKS (game/themes/README.md).

After the world is built, the Creator sees the theme matched to its genre
and can keep it, pick another built-in one, change a few colours, or
use their own SVG drawing as the bubble frame (frame_from_svg), or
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
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

import session_dev as sd
import speaker_style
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
        got = sd.ask_json(system, user, temperature=0.6, native=False)
        if isinstance(got, dict) and filled(got) >= filled(form):
            form = got
        if filled(form) >= 5:
            break
    if not form:
        return {}
    return compose(form, closest)


def preview(theme: dict, demo: str = "bubbles") -> str:
    """A screenshot of every bubble kind in this theme ("bubbles"), or of its
    first character and group styles ("speakers"); "" without ADM_GODOT."""
    godot = os.environ.get("ADM_GODOT", "")
    if not godot or not Path(godot).exists():
        return ""
    out = Path(tempfile.mkdtemp(prefix="adm-style-"))
    tfile, png = out / "theme.json", out / "preview.png"
    tfile.write_text(json.dumps(theme, indent=1, ensure_ascii=False), encoding="utf-8")
    try:
        subprocess.run([godot, "--path", str(GAME_DIR), "--", f"--theme-file={tfile}", f"--demo-{demo}={png}"],
                       timeout=90, capture_output=True)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    shot = out / "preview-top.png"  # the demo saves the top and the bottom of the chat
    return str(shot) if shot.exists() else ""


def _show(io, theme: dict, demo: str) -> None:
    """Let the Creator see a style: in the game window, live (the remote
    Interviewer's show_theme); in the terminal, a screenshot (ADM_GODOT)."""
    if hasattr(io, "show_theme"):
        io.show_theme(theme, demo)
        return
    shot = preview(theme, demo)
    if shot:
        io.say(f"   preview: {shot}")


def _read_wiki_theme(wiki_dir: Path) -> dict:
    path = Path(wiki_dir) / "theme.json"
    try:
        t = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    except (ValueError, OSError):
        t = {}
    return t if isinstance(t, dict) else {}


def save(theme: dict, wiki_dir: Path, io) -> Path:
    """Write the world's look. Its characters' and groups' styles are kept
    (they are saved separately, by choose_characters)."""
    path = Path(wiki_dir) / "theme.json"
    old = _read_wiki_theme(wiki_dir)
    for section in ("speakers", "groups"):
        if old.get(section) and section not in theme:
            theme[section] = old[section]
    path.write_text(json.dumps(theme, indent=1, ensure_ascii=False), encoding="utf-8")
    io.say(f"   saved {path} (edit it by hand any time: game/themes/README.md)")
    return path


def main_colours(text: str) -> tuple:
    """(paper, line): the fill and the stroke of the biggest shapes in an SVG.
    The paper is what covers most of the drawing; between shapes of the same
    size the one drawn later (on top) wins, so a drop shadow drawn under the
    paper isn't taken for it. Colours given as fill="#.." or style="fill:#..";
    a shape without its own colour takes its group's."""
    import xml.etree.ElementTree as ET
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return "", ""
    nums = lambda v: [float(x) for x in re.findall(r"-?[\d.]+", v or "")]

    def area(el):
        tag = el.tag.split("}")[-1]
        if tag == "rect":
            return float(el.get("width", 0) or 0) * float(el.get("height", 0) or 0)
        if tag in ("circle", "ellipse"):
            rx = float(el.get("r", el.get("rx", 0)) or 0)
            return 3.1416 * rx * float(el.get("r", el.get("ry", 0)) or 0)
        n = nums(el.get("points") if tag in ("polygon", "polyline") else el.get("d") if tag == "path" else "")
        xs, ys = n[0::2], n[1::2]
        return (max(xs) - min(xs)) * (max(ys) - min(ys)) if len(xs) > 1 and len(ys) > 1 else 0.0

    def colour(el, attr, inherited):
        v = el.get(attr) or (re.search(attr + r"\s*:\s*(#[0-9a-fA-F]{6})", el.get("style", "")) or [None, None])[1]
        v = (v or inherited or "").lower()
        return v if HEXRE.match(v) and len(v) == 7 else ""

    best = {"fill": (0.0, -1, ""), "stroke": (0.0, -1, "")}
    order = 0

    def walk(el, fill, stroke):
        nonlocal order
        fill, stroke = colour(el, "fill", fill), colour(el, "stroke", stroke)
        a = area(el)
        for attr, c in (("fill", fill), ("stroke", stroke)):
            if c and a > 0 and (a, order) >= best[attr][:2]:
                best[attr] = (a, order, c)
        order += 1
        for child in el:
            walk(child, fill, stroke)

    walk(root, "", "")
    return best["fill"][2], best["stroke"][2]


def frame_from_svg(src: Path, wiki_dir: Path, closest: str, io) -> dict:
    """A style whose bubbles are the Creator's own SVG drawing (a frame,
    9-sliced to each bubble). The SVG is copied into the world's wiki/art/;
    its main fill and line colours are mapped to each bubble kind's colours,
    so one drawing serves narration, characters, the player..."""
    try:
        text = Path(src).read_text(encoding="utf-8-sig")
    except OSError as e:
        io.say(f"   can't read {src}: {e}")
        return {}
    size = ts.svg_size(text)
    if not size:
        io.say("   that isn't a readable SVG (it needs width and height, or a viewBox)")
        return {}
    name = re.sub(r"[^a-z0-9_-]+", "-", Path(src).stem.lower()).strip("-") or "frame"
    dest = Path(wiki_dir) / "art" / f"{name}.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    colours = lambda attr: Counter(c.lower() for c in re.findall(
        attr + r'(?:="|:\s*)(#[0-9a-fA-F]{6})\b', text))
    fills, strokes = colours("fill"), colours("stroke")
    io.say(f"   {dest.name}: {size[0]:g} x {size[1]:g}; colours in it: fills "
           f"{', '.join(fills) or 'none'}; lines {', '.join(strokes) or 'none'}")
    paper_guess, line_guess = main_colours(text)
    recolor = {}
    paper = io.ask("   Which colour is the paper (it becomes each bubble's own colour; type - to keep it as drawn)?",
                   paper_guess).lower()
    if HEXRE.match(paper or ""):
        recolor[paper] = "@bg"
    line = io.ask("   Which colour is the line (it becomes each bubble's border colour; - to keep it)?",
                  line_guess).lower()
    if HEXRE.match(line or "") and line != paper:
        recolor[line] = "@border"
    guess = max(4, round(min(size) * 0.3))
    try:
        cut = int(io.ask("   How many pixels at each corner keep their shape (the rest stretches)?", str(guess)))
    except ValueError:
        cut = guess
    cut = max(1, min(cut, int(min(size) / 2) - 1))
    edges = io.choose("   Should the sides stretch, or repeat the drawing (for patterns)?",
                      {"s": "stretch", "r": "repeat"}, "s")
    layer = {"type": "svg", "file": f"art/{name}.svg", "slice": cut,
             "edges": "tile" if edges == "r" else "stretch", "recolor": recolor}
    shape = {"padding": [cut + 6, max(12, round(cut * 0.75))], "layers": [layer]}
    # every kind the base draws its own way gets the frame too (shouts keep their burst)
    kinds = {"default"} | {k for k in ts.builtin(closest).get("shapes", {}) if k != "shout"}
    return {"base": closest, "label": io.ask("   A name for this style:", f"{name} frame"),
            "look": f"the Creator's own frame ({name}.svg) over {closest}",
            "shapes": {k: shape for k in sorted(kinds)}}


def _review(theme: dict, io, wiki_dir=None) -> dict:
    """Validate, report, preview. Returns the clean theme."""
    clean, warnings = ts.validate(theme, wiki_dir)
    for w in warnings:
        io.say(f"   - {w}")
    full = ts.full(clean)
    io.say(f"   style: {clean.get('label', '?')} (based on {clean.get('base') or 'nothing: a theme of its own'})")
    io.say(f"   {clean.get('look', '')}")
    io.say(f"   window {full.get('background', {}).get('color')}, narration "
           f"{full['bubbles']['narration'].get('bg')} / {full['bubbles']['narration'].get('text')}, "
           f"accent {full.get('accent')}, font {full.get('fonts', {}).get('body')}")
    shown = dict(clean)
    if wiki_dir:  # the preview sees the wiki's own SVGs the way the game will: sent along as text
        assets = ui_theme._inline_assets(clean, wiki_dir)
        if assets:
            shown["assets"] = {**clean.get("assets", {}), **assets}
    _show(io, shown, "bubbles")
    return clean


def choose_style(camp, io, summary: str = "") -> dict:
    """The style step: the world's look, then characters' and groups' own
    looks. Returns what the world will use: {"name", "label", "source"}."""
    _choose_look(camp, io, summary)
    choose_characters(camp, io, summary)
    return ui_theme.resolve(camp)


def _choose_look(camp, io, summary: str = "") -> dict:
    wiki_dir = Path(camp.wiki_dir)
    io.say("\n== The look of the game")
    r = ui_theme.resolve(camp)
    if hasattr(io, "show_theme"):  # the game window shows the proposed look at once (no cost there)
        io.show_theme({"base": r.get("name") or "", **(r.get("overrides") or {})}, "bubbles")
    if (wiki_dir / "theme.json").exists():
        io.say(f"   the wiki brings its own style: {r['label']} ({r['source']})")
    else:
        top = sorted((r.get("scores") or {}).items(), key=lambda kv: -kv[1])[:3]
        io.say(f"   matched to the genre: {r['name']} ({_label(r['name'])}), from {r['source']}"
               + (f"; runners-up: {', '.join(f'{k} {v}' for k, v in top[1:] if v)}" if top else ""))
    closest = r["name"] or ts.DEFAULT
    while True:
        pick = io.choose("   Keep it, pick another built-in theme, change colours, describe your own style, "
                         "or use your own SVG drawing as the bubble frame?",
                         {"k": "keep", "b": "built-in", "c": "colours", "d": "describe", "s": "svg"}, "k")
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
        elif pick == "s":
            src = io.ask("   The SVG file (a frame drawn in Inkscape, Figma, Illustrator...):", "")
            theme = frame_from_svg(Path(src.strip('"')), wiki_dir, closest, io) if src else {}
            if not theme:
                continue
        else:
            desc = io.ask("   Describe the look (e.g. 'rusty sci-fi cargo ship, amber screens, worn metal'):",
                          f"the usual {_label(closest)} look")
            io.say("   designing it...")
            theme = generate(desc, summary, closest)
            if not theme:
                io.say("   the model did not return a usable style; try again or pick another option")
                continue
        clean = _review(theme, io, wiki_dir)
        again = io.choose("   Save this style, try again, or keep the matched one?",
                          {"s": "save", "a": "again", "k": "keep matched"}, "s")
        if again == "s":
            save(clean, wiki_dir, io)
            return ui_theme.resolve(camp)
        if again == "k":
            return r


# ---- characters' and groups' own looks (speaker_style.py) ---------------------------
def _wiki_characters(camp) -> list:
    """[(name, description)] of the wiki's characters (entities.json)."""
    try:
        ent = json.loads((Path(camp.dir) / "entities.json").read_text(encoding="utf-8")).get("pages", {})
    except (ValueError, OSError, AttributeError):
        ent = {}
    return [(e.get("name", ""), e.get("summary") or "") for e in ent.values()
            if e.get("type") == "character" and e.get("name")]


def _design_speaker(io, about: str, theme_full: dict, wiki_dir: Path, closest: str) -> dict:
    """One character's or group's STYLE (speaker_style.py), {} to give up."""
    how = io.choose("   Describe their look in words, choose colours, or use your own SVG frame for their bubbles?",
                    {"d": "describe", "c": "colours", "s": "svg"}, "d")
    if how == "d":
        desc = io.ask("   Their look (e.g. 'cold and regal, frost-white with silver'):", about)
        io.say("   designing it...")
        return speaker_style.design(f"{about}. Look: {desc}", theme_full,
                                    lambda *a, **k: sd.ask_json(*a, **{**k, "native": False}))
    npc = theme_full.get("bubbles", {}).get("npc", {})
    if how == "c":
        colors = {"bg": io.ask("   Their bubbles (#hex):", npc.get("bg", "#222222")),
                  "border": io.ask("   Their bubbles' border (#hex):", npc.get("border", "#888888")),
                  "text": io.ask("   Their text (#hex):", npc.get("text", "#eeeeee"))}
        return {"made_by": "creator", "colors": colors,
                "name": io.ask("   Their name above the bubbles (#hex):", colors["border"])}
    src = io.ask("   The SVG file (a frame drawn in Inkscape, Figma, Illustrator...):", "")
    frame = frame_from_svg(Path(src.strip('"')), wiki_dir, closest, io) if src else {}
    if not frame:
        return {}
    return {"made_by": "creator", "label": frame.get("label", ""), "shape": frame["shapes"]["default"],
            "colors": {k: io.ask(f"   Their bubbles' {k} (#hex):", npc.get(k, "#888888")) for k in ("bg", "border", "text")}}


def choose_characters(camp, io, summary: str = "") -> None:
    """Give characters already in the wiki, or groups of characters (also
    ones that don't exist yet: the DM's, during play), a look of their own.
    Saved in the world's wiki/theme.json ("speakers", "groups")."""
    wiki_dir = Path(camp.wiki_dir)
    chars = _wiki_characters(camp)
    r = ui_theme.resolve(camp)
    theme_full = ts.full({"base": r["name"] or "", **r.get("overrides", {})})
    closest = r["name"] or ts.DEFAULT
    io.say("\n== Characters with a look of their own")
    io.say(f"   characters in the wiki: {', '.join(n for n, _ in chars) or 'none'}")
    io.say("   A group fits characters to come too: anyone whose name or description has its words joins it,"
           " including characters the DM creates during play.")
    while True:
        pick = io.choose("   Give a character, or a group of characters, a look of their own?",
                         {"n": "no, done", "c": "character", "g": "group"}, "n")
        if pick == "n":
            return
        if pick == "c":
            name = io.ask("   Which character?", chars[0][0] if chars else "").strip()
            found = next(((n, d) for n, d in chars if n.lower() == name.lower()), None)
            if not name:
                continue
            if found is None:
                io.say(f"   {name} isn't in the wiki: styled anyway, for when the DM brings them in")
            name, about = found if found else (name, "")
            section, extra, about = "speakers", {}, f"the character {name}: {about}".strip(": ")
        else:
            name = io.ask("   A name for the group (e.g. 'vampires', 'the city watch'):", "").strip()
            if not name:
                continue
            words = io.ask("   Words that make someone one of them, separated by commas "
                           "(looked for in their name and description):", name)
            pattern = "|".join(re.escape(w.strip()) for w in words.split(",") if w.strip())
            now = [n for n, d in chars if speaker_style.group_of(n, d, {name: {"match": pattern}})]
            io.say(f"   in the wiki now: {', '.join(now) or 'nobody yet'} (and whoever comes later)")
            section, extra, about = "groups", {"match": pattern}, f"the group '{name}': {words}"
        style = _design_speaker(io, about, theme_full, wiki_dir, closest)
        if not style:
            io.say("   no look made; try again or pick something else")
            continue
        style.update(extra)
        clean, warnings = ts.validate({section: {name: style}}, wiki_dir)
        for w in warnings:
            io.say(f"   - {w}")
        style = clean.get(section, {}).get(name)
        if not style:
            continue
        c = style.get("colors", {})
        io.say(f"   {name}: bubbles {c.get('bg', 'as usual')} / {c.get('text', '')}, border {c.get('border', '')}, "
               f"name {style.get('name', 'as usual')}; shape: {style.get('note') or ('own' if 'shape' in style else 'the theme\'s')}")
        current = _read_wiki_theme(wiki_dir)
        shown = {**({"base": r["name"]} if r["name"] and not current.get("base") and set(current) <=
                    ui_theme.CHARACTER_ONLY else {}), **current}
        shown[section] = {name: style, **{k: v for k, v in current.get(section, {}).items() if k != name}}
        assets = ui_theme._inline_assets(shown, wiki_dir)
        if assets:
            shown["assets"] = {**shown.get("assets", {}), **assets}
        _show(io, shown, "speakers")
        if io.choose("   Save this look?", {"s": "save", "a": "again"}, "s") == "s":
            current.setdefault(section, {})[name] = style
            (wiki_dir / "theme.json").write_text(json.dumps(current, indent=1, ensure_ascii=False), encoding="utf-8")
            io.say(f"   saved in {wiki_dir / 'theme.json'} ({section})")

