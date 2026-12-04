"""The theme format (game/themes/README.md), seen from Python: what the
Godot painter understands, so a theme written by a person or by the model
can be checked before a world uses it.

    validate(theme) -> (clean theme, [warnings])
        Unknown layer types, kinds and keys are dropped (the painter would
        ignore them silently); bad colours and missing fonts are removed (the
        base theme's then apply); bubble text that would be hard to read on
        its bubble is darkened or lightened until it reads well (below
        contrast 3, 2.5 for whispers, it becomes 4.5; between 3 and 4.5 it
        is reported as a note and kept).
    full(theme) -> the theme merged over its base, as the client will see it
    describe() -> a compact summary of the format, for a model writing layers

    python poc/theme_schema.py <theme.json> [--fix]   checks one by hand

Kept in step with game/style_painter.gd and game/backdrop.gd by
poc/evals/probe_theme.py, which checks every built-in theme passes cleanly.
"""
import copy
import json
import re
from pathlib import Path

THEMES_DIR = Path(__file__).resolve().parent.parent / "game" / "themes"
FONTS_DIR = THEMES_DIR / "fonts"
DEFAULT = "scifi"

BUBBLE_KINDS = ("narration", "npc", "player", "whisper", "shout", "thought", "document", "ooc", "note")
SHAPE_KEYS = BUBBLE_KINDS + ("default",)

OUTLINES = {"rect": ["jitter"], "rounded": ["radius"], "chamfer": ["cut", "corners"],
            "burst": ["step", "spike", "jitter"], "torn": ["depth"], "facets": ["min", "max"]}
EDGE_LINES = {"solid": [], "double": ["gap"], "sketch": ["jitter", "overshoot", "passes"],
              "dotted": ["step", "radius"], "glow": ["layers"]}
TEXTURES = {"scanlines": ["spacing"], "stains": ["count", "size"], "age_spots": ["count", "size"],
            "speckles": ["count", "size"], "scratches": ["count"], "veins": ["count"]}
BANDS = {"meander": ["height"], "hazard": ["height", "color2"], "panes": ["height", "colors", "lead", "step"]}
DECOR = {"rivets": ["size"], "nails": ["size"], "seal": ["size", "color2"], "sparkles": ["count", "size"],
         "stain": [], "drip": [], "flames": ["size", "color2"], "swirls": [], "ripples": [], "scroll_ends": [],
         "rule": [], "header_bar": ["from", "size"], "crack": [], "frame": ["color2"], "notch": [],
         "tail": ["side"]}
LAYERS = {  # bubble layer type -> (the key naming its variant, the variants) or None
    "fill": None, "edge": ("line", EDGE_LINES), "shadow": None, "texture": ("kind", TEXTURES),
    "band": ("kind", BANDS), "waves": None, "rope": None, "brush": None, "scallop": None,
    "decor": ("kind", DECOR)}
BACKGROUND_LAYERS = {
    "scanlines": ["spacing"], "grid": ["spacing", "vertical", "horizontal"], "grain": ["count", "alpha_range"],
    "vignette": ["strength"], "glow_spots": ["count", "colors", "radius", "alpha", "step"],
    "corner_glows": ["colors", "radius"], "perspective_grid": ["horizon", "sky", "sky_alpha"],
    "planks": ["min", "max"], "scratches": ["count"], "spots": ["count", "size"], "mountains": ["layers"],
    "stars": ["count", "size"], "constellations": ["count"], "compass": ["x", "y"], "embers": ["count", "area"]}
TOP_KEYS = {"name", "label", "genre", "look", "base", "background", "fonts", "font_size", "text", "muted", "accent",
            "bubbles", "controls", "emotion_tint", "whisper_alpha", "palette", "shapes", "$schema_version"}
DICT_KEYS = {"background", "fonts", "bubbles", "controls", "emotion_tint", "palette", "shapes"}
COLOR_KEYS = {"color", "color2", "lead", "edge_color", "sky"}
REFS = {"@bg", "@border", "@text", "@accent", "@muted"}
HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def fonts() -> list:
    return sorted(p.name for p in FONTS_DIR.glob("*.ttf")) + sorted(p.name for p in FONTS_DIR.glob("*.otf"))


def builtin(name: str) -> dict:
    path = THEMES_DIR / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def builtins() -> list:
    return sorted(p.stem for p in THEMES_DIR.glob("*.json"))


def _merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(out.get(k), dict) and isinstance(v, dict) else copy.deepcopy(v)
    return out


def full(theme: dict) -> dict:
    """What the client draws: the same merge as ThemePack.load_pack/from_file."""
    base = theme.get("base", "")
    start = builtin(base) or builtin(DEFAULT)
    if not builtin(base):  # a theme of its own: the default's colours and fonts, not its look
        start.pop("shapes", None)
        start["background"] = {"color": start.get("background", {}).get("color", "#111111"), "layers": []}
    return _merge(start, {k: v for k, v in theme.items() if k != "base"})


# ---- colours and contrast ------------------------------------------------------
def _rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _hex(rgb) -> str:
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def luminance(hex_color: str) -> float:
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in _rgb(hex_color)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def readable(text: str, bg: str, need: float = 4.5) -> str:
    """text, darkened or lightened (keeping its hue) until it reads on bg."""
    if contrast(text, bg) >= need:
        return text
    toward = (0, 0, 0) if luminance(bg) > 0.18 else (1, 1, 1)
    rgb = _rgb(text)
    for k in range(1, 21):
        t = k / 20
        c = _hex(tuple(x + (y - x) * t for x, y in zip(rgb, toward)))
        if contrast(c, bg) >= need:
            return c
    return _hex(toward)


def _color_ok(v, palette: dict) -> bool:
    if not isinstance(v, str):
        return False
    if v in REFS or HEX.match(v):
        return True
    return v.startswith("$") and v[1:] in palette


# ---- validation ------------------------------------------------------------------
def _check_colors(d: dict, where: str, palette: dict, warn) -> dict:
    out = {}
    for k, v in d.items():
        if k in COLOR_KEYS and not _color_ok(v, palette):
            warn(f"{where}.{k}: {v!r} is not a colour (#rrggbb, #rrggbbaa, @bg/@border/@text/@accent/@muted or "
                 f"$palette name); dropped")
            continue
        if k == "colors" and isinstance(v, list):
            v = [c for c in v if _color_ok(c, palette)] or ["#ffffff"]
        if k == "outline" and isinstance(v, dict):
            shape = v.get("shape", "rect")
            if not isinstance(shape, str) or shape not in OUTLINES:
                warn(f"{where}.outline.shape: unknown {shape!r} (known: {', '.join(OUTLINES)}); using rect")
                v = {**v, "shape": "rect"}
        out[k] = v
    return out


def _clean_layer(layer, where: str, palette: dict, warn):
    if not isinstance(layer, dict) or not isinstance(layer.get("type"), str) or layer["type"] not in LAYERS:
        warn(f"{where}: unknown layer {layer.get('type') if isinstance(layer, dict) else layer!r} "
             f"(known: {', '.join(LAYERS)}); dropped")
        return None
    variant = LAYERS[layer["type"]]
    if variant:
        key, known = variant
        default = "solid" if key == "line" else None
        if not isinstance(layer.get(key, default), str) or layer.get(key, default) not in known:
            warn(f"{where}: {layer['type']} {key} {layer.get(key)!r} unknown (known: {', '.join(known)}); dropped")
            return None
    return _check_colors(layer, where, palette, warn)


def validate(theme: dict) -> tuple:
    """(a cleaned copy, warnings). See the module docstring."""
    warnings = []
    warn = warnings.append
    if not isinstance(theme, dict):
        return {}, ["not a JSON object"]
    t = {}
    for k, v in theme.items():
        if k not in TOP_KEYS:
            warn(f"unknown key {k!r}; dropped")
        elif k in DICT_KEYS and not isinstance(v, dict):
            warn(f"{k}: must be an object {{...}}, not {type(v).__name__}; dropped")
        else:
            t[k] = copy.deepcopy(v)
    if "base" in t and (not isinstance(t["base"], str) or t["base"] not in builtins()):
        warn(f"base {t['base']!r} is not a built-in theme ({', '.join(builtins())}); dropped (a theme of its own)")
        t.pop("base")
    palette = full(t).get("palette", {})

    for k, f in list(t.get("fonts", {}).items()):
        if not isinstance(f, str) or f not in fonts():
            warn(f"fonts.{k}: {f!r} is not in game/themes/fonts; dropped")
            del t["fonts"][k]

    for key in ("text", "muted", "accent"):
        if key in t and not (isinstance(t[key], str) and HEX.match(t[key])):
            warn(f"{key}: {t[key]!r} is not a #hex colour; dropped")
            t.pop(key)
    for kind, c in list(t.get("bubbles", {}).items()):
        if kind == "name":
            if not (isinstance(c, str) and HEX.match(c)):
                warn(f"bubbles.name: {c!r} is not a #hex colour; dropped")
                del t["bubbles"]["name"]
            continue
        if kind not in BUBBLE_KINDS or not isinstance(c, dict):
            warn(f"bubbles.{kind}: not a bubble kind ({', '.join(BUBBLE_KINDS)}); dropped")
            del t["bubbles"][kind]
            continue
        for part in list(c):
            if part not in ("bg", "border", "text") or not (isinstance(c[part], str) and HEX.match(c[part])):
                warn(f"bubbles.{kind}.{part}: {c[part]!r} dropped (bg/border/text, #hex)")
                del c[part]
    for k, v in list(t.get("controls", {}).items()):
        if k in ("bg", "border", "text", "input_bg") and not (isinstance(v, str) and HEX.match(v)):
            warn(f"controls.{k}: {v!r} is not a #hex colour; dropped")
            del t["controls"][k]

    if "shapes" in t:
        shapes = {}
        for key, s in t["shapes"].items():
            if key not in SHAPE_KEYS or not isinstance(s, dict):
                warn(f"shapes.{key}: not a bubble kind or 'default'; dropped")
                continue
            pad = s.get("padding", [20, 12])
            if not (isinstance(pad, list) and len(pad) in (2, 4) and all(isinstance(x, (int, float)) for x in pad)):
                warn(f"shapes.{key}.padding: {pad!r} must be [h, v] or [left, top, right, bottom]; using [20, 12]")
                pad = [20, 12]
            layers = [x for i, l in enumerate(s.get("layers", []))
                      if (x := _clean_layer(l, f"shapes.{key}.layers[{i}]", palette, warn)) is not None]
            if not layers:
                warn(f"shapes.{key}: no usable layers; dropped (the fallback applies)")
                continue
            shapes[key] = {**s, "padding": pad, "layers": layers}
        t["shapes"] = shapes
    bg = t.get("background")
    if isinstance(bg, dict):
        if "color" in bg and not (isinstance(bg["color"], str) and HEX.match(bg["color"])):
            warn(f"background.color: {bg['color']!r} is not a #hex colour; dropped")
            bg.pop("color")
        kept = []
        for i, l in enumerate(bg.get("layers", [])):
            if not isinstance(l, dict) or l.get("type") not in BACKGROUND_LAYERS:
                warn(f"background.layers[{i}]: unknown {l.get('type') if isinstance(l, dict) else l!r} "
                     f"(known: {', '.join(BACKGROUND_LAYERS)}); dropped")
                continue
            kept.append(_check_colors(l, f"background.layers[{i}]", palette, warn))
        if "layers" in bg:
            bg["layers"] = kept

    # readability, on the merged result: fix only what this theme sets or makes unreadable
    merged = full(t)
    for kind in BUBBLE_KINDS:
        c = merged.get("bubbles", {}).get(kind, {})
        if "bg" in c and "text" in c:
            # Below the floor it is fixed; under 4.5 (the usual guideline for body
            # text) it is only reported: white on iMessage blue is 3.6 and reads fine.
            floor = 2.5 if kind == "whisper" else 3.0  # a whisper is meant to be faint, not unreadable
            ratio = contrast(c["text"], c["bg"])
            fixed = c["text"] if ratio >= floor else readable(c["text"], c["bg"], max(floor, 4.5))
            if fixed != c["text"]:
                warn(f"bubbles.{kind}.text {c['text']} was hard to read on {c['bg']} "
                     f"(contrast {ratio:.1f}); now {fixed}")
                t.setdefault("bubbles", {}).setdefault(kind, {})["text"] = fixed
            elif ratio < 4.5 and kind != "whisper":
                warn(f"note: bubbles.{kind}.text on its bg has contrast {ratio:.1f} (4.5+ reads best); kept")
    win = merged.get("background", {}).get("color")
    name = merged.get("bubbles", {}).get("name")
    if isinstance(win, str) and isinstance(name, str) and HEX.match(win) and HEX.match(name):
        fixed = name if contrast(name, win) >= 3.0 else readable(name, win, 4.5)
        if fixed != name:
            warn(f"bubbles.name {name} was hard to read on the window {win}; now {fixed}")
            t.setdefault("bubbles", {})["name"] = fixed
    return t, warnings


def describe() -> str:
    """The format in a few lines, for a model writing a theme."""
    def kinds(d):
        return "; ".join(f"{k}({', '.join(v)})" if v else k for k, v in d.items())
    return f"""THEME FORMAT (JSON). Colours are "#rrggbb" (or "#rrggbbaa").
- "base": one of {', '.join(builtins())} (start from it; everything else overrides it)
- "label": a short name for the style
- "background": {{"color": "#..", "layers": [{{"type": T, "color": "#..", "alpha": 0-1, ...}}]}}
  background layer types: {kinds(BACKGROUND_LAYERS)}
- "fonts": {{"body", "italic", "title", "mono"}}, each one of: {', '.join(fonts())}
- "font_size": 15-21; "accent", "muted", "text": "#.."
- "bubbles": for each of {', '.join(BUBBLE_KINDS)}: {{"bg", "border", "text"}}; plus "name" (speaker \
names, drawn on the window background)
- "controls": {{"bg", "border", "text", "input_bg", "radius", "input_radius"}}
- "palette": named colours, used as "$name" in layers; a list of colours for "panes"/"glow_spots"
- "shapes" (optional): per bubble kind or "default": {{"padding": [h, v], "layers": [...]}}; a layer:
  {{"type": "fill", "outline": O, "color": C}}  {{"type": "edge", "outline": O, "line": L, "color": C, "width": n}}
  outline O = {{"shape": S, "inset": n, ...}}, S: {kinds(OUTLINES)}
  line L: {kinds(EDGE_LINES)}
  {{"type": "texture", "kind": K}} K: {kinds(TEXTURES)}
  {{"type": "band", "kind": K}} K: {kinds(BANDS)}
  {{"type": "decor", "kind": K}} K: {kinds(DECOR)}
  {{"type": "shadow", "offset": [x, y]}}, {{"type": "waves"}}, {{"type": "rope"}}, {{"type": "brush"}}, \
{{"type": "scallop"}}
  C: "@bg", "@border", "@text", "@accent", "@muted", "$palette name" or "#.."; any layer takes "alpha"
"""


if __name__ == "__main__":
    # python poc/theme_schema.py path/to/theme.json [--fix]: check a theme by hand
    import sys
    if len(sys.argv) < 2:
        raise SystemExit("usage: python poc/theme_schema.py <theme.json> [--fix]")
    src = Path(sys.argv[1])
    try:
        theme = json.loads(src.read_text(encoding="utf-8-sig"))  # -sig: Windows editors add a BOM
    except ValueError as e:
        raise SystemExit(f"{src}: not valid JSON ({e})")
    clean, warnings = validate(theme)
    for w in warnings:
        print("-", w)
    print(f"{src}: {'OK' if not warnings else f'{len(warnings)} note(s)'}")
    if "--fix" in sys.argv and warnings:
        src.write_text(json.dumps(clean, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote the cleaned theme back to {src}")
