"""One-off conversion (3 Dec 2026): the first themes named a hard-coded
drawing style ("bubble_style": "ink") and background pattern; this rewrites
them as layer lists that the generic painter (style_painter.gd, backdrop.gd)
interprets. Kept as a worked example of building looks from the primitives
documented in ../README.md.

    python game/themes/tools/convert_v1_to_layers.py
"""
import json
from pathlib import Path

THEMES = Path(__file__).resolve().parent.parent

F = lambda outline=None, color="@bg", **kw: {"type": "fill", "outline": outline or {}, "color": color, **kw}
E = lambda outline=None, line="solid", color="@border", width=1.5, **kw: {"type": "edge", "outline": outline or {},
                                                                       "line": line, "color": color, "width": width, **kw}
D = lambda kind, **kw: {"type": "decor", "kind": kind, **kw}
T = lambda kind, **kw: {"type": "texture", "kind": kind, **kw}
burst = lambda inset=8, jitter=0: {"shape": "burst", "inset": inset, "jitter": jitter}

SHAPES = {
    "terminal": {
        "default": {"padding": [20, 12], "layers": [
            F({"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}),
            T("scanlines", color="#ffffff06", spacing=4),
            E({"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}, "glow", width=1.4)]},
        "document": {"padding": [20, 12], "layers": [
            F({"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}),
            E({"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}, "glow", width=1.4),
            D("header_bar", from_=10, size=3)]},
        "shout": {"padding": [32, 24], "layers": [F(burst()), E(burst(), "glow", width=2)]},
    },
    "ink": {
        "default": {"padding": [26, 18], "layers": [
            F({"inset": 1}), T("stains", count=14, size=[2, 9], color="#5a381a0d"),
            E({"inset": 2}, "sketch", width=1.8, jitter=1.3, overshoot=5, passes=2)]},
        "document": {"padding": [26, 18], "layers": [
            F({"inset": 1}), T("stains", count=14, size=[2, 9], color="#5a381a0d"), D("scroll_ends"),
            E({"inset": 2}, "sketch", width=1.8, jitter=1.3, overshoot=5, passes=2)]},
        "shout": {"padding": [32, 24], "layers": [F(burst(jitter=1.5)), E(burst(jitter=1.5), width=2)]},
    },
    "ios": {
        "default": {"padding": [20, 12, 20, 18], "layers": [
            F({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}), D("tail", inset=[0, 0, 0, 6], color="@bg")]},
        "thought": {"padding": [20, 12, 20, 18], "layers": [
            F({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}),
            E({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}, width=1),
            E({"inset": [4, 4, 4, 10]}, "dotted")]},
        "document": {"padding": [20, 12, 20, 18], "layers": [
            F({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}),
            E({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}, width=1)]},
        "ooc": {"padding": [20, 12, 20, 18], "layers": [F({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]})]},
        "note": {"padding": [20, 12, 20, 18], "layers": [F({"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]})]},
    },
    "stained_glass": {
        "default": {"padding": [30, 22], "layers": [
            F({"inset": 9}), {"type": "band", "kind": "panes", "height": 8, "inset": 1, "colors": "glass",
                              "lead": "#1a1210", "step": 30}]},
        "shout": {"padding": [32, 24], "layers": [F(burst()), E(burst(), width=2.5)]},
    },
    "typed": {
        "default": {"padding": [20, 12], "layers": [
            {"type": "shadow", "offset": [4, 4], "color": "#00000059"},
            F({"inset": [0, 0, 2, 2]}), E({"inset": [0, 0, 2, 2]}, width=1)]},
        "document": {"padding": [20, 12], "layers": [
            {"type": "shadow", "offset": [4, 4], "color": "#00000059"},
            F({"inset": [0, 0, 2, 2]}), E({"inset": [0, 0, 2, 2]}, width=1), D("rule", color="#b3121b")]},
    },
    "torn": {
        "default": {"padding": [26, 18], "layers": [
            F({"shape": "torn", "depth": 6, "inset": [2, 0, 3, 0]}),
            E({"shape": "torn", "depth": 6, "inset": [2, 0, 3, 0]}, alpha=0.45, width=1),
            D("drip", color="#73050520")]},
        "whisper": {"padding": [26, 18], "layers": [
            F({"shape": "torn", "depth": 6, "inset": [2, 0, 3, 0]}),
            E({"shape": "torn", "depth": 6, "inset": [2, 0, 3, 0]}, alpha=0.45, width=1)]},
    },
    "neon": {
        "default": {"padding": [20, 12], "layers": [
            F({"inset": 2}), E({"inset": 2}, "glow", width=1.5),
            E({"inset": 2}, color="#00f0ff", alpha=0.35, width=1, offset=[3, 2]), D("notch", inset=2)]},
        "shout": {"padding": [32, 24], "layers": [F(burst()), E(burst(), "glow", width=2)]},
    },
    "scrap": {
        "default": {"padding": [24, 16], "layers": [
            F({"inset": 1}), T("stains", count=10, size=[4, 14], color="#73381423"),
            T("scratches", count=5, color="#ffffff1a"), E({"inset": 1}, width=2), D("rivets", size=3.2, color="#4a4034")]},
        "document": {"padding": [24, 16], "layers": [
            F({"inset": 1}), T("stains", count=10, size=[4, 14], color="#73381423"),
            {"type": "band", "kind": "hazard", "height": 8, "color": "#e0a020", "color2": "#1a1610"},
            E({"inset": 1}, width=2), D("rivets", size=3.2, color="#4a4034")]},
    },
    "poster": {
        "default": {"padding": [24, 16], "layers": [
            {"type": "shadow", "offset": [3, 3], "color": "#0000004d"},
            F({"jitter": 1.5, "inset": [1, 1, 3, 3]}), T("age_spots", count=6, size=[3, 10], color="#66401a0f"),
            E({"jitter": 1.5, "inset": [1, 1, 3, 3]}, alpha=0.6, width=1.2), D("nails", size=3, color="#3a3530")]},
    },
    "rope": {
        "default": {"padding": [27, 19], "layers": [
            F({"inset": 4}), T("stains", count=6, size=[6, 16], color="#4d33140d", inset=4),
            {"type": "rope", "inset": 4, "width": 4, "twist": 5}]},
    },
    "brush": {
        "default": {"padding": [26, 18], "layers": [
            F({"inset": 2}), {"type": "brush", "passes": 4, "width": 3.4}, D("seal", size=14, color="#b8261e")]},
        "whisper": {"padding": [26, 18], "layers": [F({"inset": 2}), {"type": "brush", "passes": 4, "width": 3.4}]},
        "thought": {"padding": [26, 18], "layers": [
            F({"inset": 2}), {"type": "brush", "passes": 4, "width": 3.4}, E({"inset": 4}, "dotted")]},
    },
    "storybook": {
        "default": {"padding": [27, 19], "layers": [
            {"type": "scallop", "inset": 6, "step": 18, "radius": 8, "edge_width": 1.5},
            D("sparkles", count=3, size=3, color="#ffd86a")]},
        "whisper": {"padding": [27, 19], "layers": [{"type": "scallop", "inset": 6, "step": 18, "radius": 8, "edge_width": 1.5}]},
    },
    "marble": {
        "default": {"padding": [29, 21], "layers": [
            F({"inset": 1}), T("veins", count=4, color="#73737a2e"),
            {"type": "band", "kind": "meander", "height": 8, "inset": 1}, E({"inset": 1}, alpha=0.6, width=1)]},
    },
    "elemental": {
        "narration": {"padding": [27, 19], "layers": [
            F({"shape": "rounded", "radius": 16, "inset": 2}),
            E({"shape": "rounded", "radius": 16, "inset": 2}, alpha=0.6, width=1), D("swirls", alpha=0.9)]},
        "whisper": {"padding": [27, 19], "layers": [
            F({"shape": "rounded", "radius": 16, "inset": 2}),
            E({"shape": "rounded", "radius": 16, "inset": 2}, alpha=0.6, width=1), D("swirls", alpha=0.5)]},
        "npc": {"padding": [27, 19], "layers": [
            F({"shape": "rounded", "radius": 10, "inset": 3}), {"type": "waves", "inset": 3, "amplitude": 2.6, "wavelength": 14}]},
        "thought": {"padding": [27, 19], "layers": [
            F({"shape": "rounded", "radius": 10, "inset": 3}), {"type": "waves", "inset": 3}, D("ripples")]},
        "player": {"padding": [27, 19], "layers": [
            F({"shape": "facets", "inset": 2, "min": 5, "max": 11}), T("speckles", count=8, size=[0.8, 2.2], color="#0000002e"),
            D("crack", color="#00000040"), E({"shape": "facets", "inset": 2, "min": 5, "max": 11}, width=2)]},
        "document": {"padding": [27, 19], "layers": [
            F({"shape": "facets", "inset": 2, "min": 5, "max": 11}), T("speckles", count=8, size=[0.8, 2.2], color="#0000002e"),
            E({"shape": "facets", "inset": 2, "min": 5, "max": 11}, width=2), D("frame", color="#0000004d", inset=2)]},
        "shout": {"padding": [32, 24], "layers": [F(burst()), D("flames", size=3, color="#ff6a1a", color2="#ffd23d"),
                                                  E(burst(), width=2)]},
        "default": {"padding": [27, 19], "layers": [
            F({"shape": "rounded", "radius": 10, "inset": 3}), {"type": "waves", "inset": 3}]},
    },
}

BACKGROUNDS = {
    "scanlines": lambda pc: [{"type": "scanlines", "spacing": 3, "color": pc, "alpha": 0.55},
                             {"type": "grid", "spacing": 120, "horizontal": False, "color": pc, "alpha": 0.35}],
    "grain": lambda pc: [{"type": "grain", "count": 2200, "color": pc}, {"type": "vignette"}],
    "none": lambda pc: [],
    "glass": lambda pc: [{"type": "glow_spots", "count": 9, "radius": 260, "colors": "$glass", "alpha": 0.03},
                         {"type": "vignette"}],
    "fog": lambda pc: [{"type": "glow_spots", "count": 14, "radius": 220, "colors": [pc], "alpha": 0.025},
                       {"type": "vignette"}, {"type": "vignette"}],
    "neon_grid": lambda pc: [{"type": "perspective_grid", "color": pc, "alpha": 0.12, "horizon": 0.55}],
    "metal": lambda pc: [{"type": "scratches", "count": 260, "color": pc, "alpha": 0.5},
                         {"type": "spots", "count": 30, "size": [10, 40], "color": "#662e0d", "alpha": 0.06},
                         {"type": "vignette"}],
    "wood": lambda pc: [{"type": "planks", "min": 60, "max": 90, "color": pc, "alpha": 0.5}, {"type": "vignette"}],
    "map": lambda pc: [{"type": "grid", "spacing": 80, "color": pc, "alpha": 0.6},
                       {"type": "compass", "x": 0.89, "y": 0.82, "color": "#5a7a98", "alpha": 0.6}],
    "ink_wash": lambda pc: [{"type": "mountains", "layers": 3, "color": pc, "alpha": 1.0}],
    "stars": lambda pc: [{"type": "stars", "count": 120, "color": pc},
                         {"type": "glow_spots", "count": 8, "radius": 200, "colors": ["#ffb3e6"], "alpha": 0.015}],
    "constellations": lambda pc: [{"type": "constellations", "count": 9, "color": pc},
                                  {"type": "stars", "count": 160, "size": [0.5, 1.4], "color": "#ffffff"}],
    "elements": lambda pc: [{"type": "corner_glows", "radius": 420, "colors": {"top_left": "#ff6a1a", "top_right": "#2a8cff",
                                                                              "bottom_left": "#5a9a3a", "bottom_right": "#cfefff"}},
                            {"type": "embers", "count": 90, "color": "#ff9a1a", "area": [0.6, 0.7]}, {"type": "vignette"}],
}
RADIUS = {"ios": (14, 18), "terminal": (0, 2), "typed": (0, 2), "storybook": (12, 12)}


def fix_keys(o):
    """from_ (a Python keyword workaround) -> from."""
    if isinstance(o, dict):
        return {("from" if k == "from_" else k): fix_keys(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fix_keys(v) for v in o]
    return o


for path in sorted(THEMES.glob("*.json")):
    t = json.loads(path.read_text(encoding="utf-8"))
    style = t.pop("bubble_style", None)
    if style is None:
        continue  # already converted
    bg = t.get("background", {})
    pattern, pc = bg.pop("pattern", "none"), bg.pop("pattern_color", "#333333")
    bg["layers"] = BACKGROUNDS[pattern](pc)
    t["shapes"] = fix_keys(SHAPES[style])
    if "glass" in t:
        t.setdefault("palette", {})["glass"] = t.pop("glass")
    if "elements" in t:
        t.setdefault("palette", {}).update(t.pop("elements"))
    t["whisper_alpha"] = 0.55 if style == "terminal" else 0.75
    r = RADIUS.get(style, (4, 2))
    t.setdefault("controls", {}).update({"radius": r[0], "input_radius": r[1]})
    t["$schema_version"] = 2
    path.write_text(json.dumps(t, indent=1, ensure_ascii=False), encoding="utf-8")
    print("converted", path.name, "from", style)
