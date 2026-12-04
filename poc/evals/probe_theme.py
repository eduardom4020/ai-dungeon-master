"""Deterministic probe for world themes (ui_theme.py): genre matching, the
wiki's theme.json template, and the real worlds' choices. No model, <1 s.

    python evals/probe_theme.py
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
import ui_theme  # noqa: E402

failures = 0


def check(label, got, want):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label:70} -> {got!r}" + ("" if ok else f" (want {want!r})"))


print("== genre matching on canon text")
for text, want in [
    ("A claustrophobic cyber-noir thriller aboard a corporate space station run by a rogue AI.", "scifi"),
    ("Year 3150. Colony ships, android crews, neural implants and hologram markets.", "scifi"),
    ("A medieval kingdom of knights and castles, where dwarves keep the old forges.", "medieval"),
    ("High fantasy: a frontier town with a tavern, a wizard's tower and dragons in the hills.", "medieval"),
    ("Modern-day Lisbon, 2024. Smartphones, a photographer, and an urban fantasy mystery.", "contemporary"),
    ("A Victorian city of gaslight and fog, 1888, with a gothic cathedral and steam carriages.", "victorian"),
    ("Steampunk airships and clockwork automatons over a soot-covered industrial capital.", "victorian"),
    ("A hard-boiled detective story in 1940s Los Angeles: fedoras, jazz clubs and a dame in trouble.", "noir"),
    ("Cosmic horror in a haunted New England town; cultists, eldritch rituals and a creeping dread.", "horror"),
    ("A vampire court rules the city's nights; old blood, curses and a ghost in the crypt.", "horror"),
    ("Cyberpunk megacity 2077: netrunners, street samurai, chrome and neon, corpo black markets.", "cyberpunk"),
    ("Thirty years after the bombs: a wasteland of mutants, raiders and scavengers in irradiated ruins.", "post_apocalyptic"),
    ("Zombies overran the cities; the survivors hold a bunker and ration the last water.", "post_apocalyptic"),
    ("The wild west, 1876: a gunslinger, a corrupt sheriff, a saloon and a bounty hunter on the trail.", "western"),
    ("Pirates of the Caribbean age of sail: a galleon, a treasure map and a mutinous first mate.", "nautical"),
    ("A wuxia tale of rival martial arts sects, a jade emperor and a wandering ronin.", "east_asian"),
    ("Feudal Japan under the shogun: samurai, ninja and a daimyo's shrine.", "east_asian"),
    ("Once upon a time, in an enchanted forest of talking animals, a princess and a gingerbread house.", "fairy_tale"),
    ("Greek mythology: the gods of Olympus, a demigod hero, the oracle and the minotaur's labyrinth.", "mythic"),
    ("Norse myth: Odin's ravens, Valhalla and the coming of the titans.", "mythic"),
    ("A world of the four elements, where benders shape fire, water, earth and air.", "elemental"),
    ("Elemental magic rules the realm: fire-benders, the water tribe and the elemental planes beyond.", "elemental"),
    ("A Regency romance: a debutante's first season, a ballroom scandal and a duke's love letters.", "romance"),
    ("Star-crossed lovers at a country manor; a secret courtship, a betrothal and forbidden love.", "romance"),
    ("", ui_theme.DEFAULT),
    ("A quiet story about nothing in particular.", ui_theme.DEFAULT),
]:
    check(text[:68], ui_theme.match(text)[0], want)


class FakeCampaign:
    def __init__(self, wiki_dir, canon=""):
        self.wiki_dir, self._canon, self.pages = Path(wiki_dir), canon, {}

    def canon_text(self):
        return self._canon


print("\n== the wiki's theme.json")
with tempfile.TemporaryDirectory() as d:
    camp = FakeCampaign(d, canon="A space station thriller with androids.")
    check("no theme.json: the canon decides", ui_theme.resolve(camp)["name"], "scifi")
    (Path(d) / "theme.json").write_text(json.dumps(
        {"base": "medieval", "label": "Ashwick in winter", "accent": "#8b1e1e",
         "bubbles": {"narration": {"bg": "#d8c8a0"}}}), encoding="utf-8")
    r = ui_theme.resolve(camp)
    check("base + overrides: the base wins over the canon", r["name"], "medieval")
    check("  the overrides are passed on", r["overrides"].get("accent"), "#8b1e1e")
    check("  nested overrides too", r["overrides"]["bubbles"]["narration"]["bg"], "#d8c8a0")
    check("  the label", r["label"], "Ashwick in winter")
    (Path(d) / "theme.json").write_text(json.dumps(
        {"label": "Coral reef", "shapes": {"default": {"layers": [{"type": "fill"}]}}, "background": {"color": "#003344"}}), encoding="utf-8")
    r = ui_theme.resolve(camp)
    check("no base: a theme of its own (the client fills gaps from its default)", (r["name"], r["label"]),
          ("", "Coral reef"))
    (Path(d) / "theme.json").write_text("{ not json", encoding="utf-8")
    check("a broken theme.json is ignored (the canon decides)", ui_theme.resolve(camp)["name"], "scifi")

print("\n== the real worlds")
import campaign  # noqa: E402
for world, want in [("ashwick", "medieval"), ("scifi-thriller-d445", "scifi"),
                    ("ledger-of-fog-765b", "contemporary"), ("lanternfall", "victorian")]:
    if world in campaign.worlds():
        check(world, ui_theme.resolve(campaign.Campaign(world))["name"], want)

print("\n== the theme format (theme_schema.py, game/themes/README.md)")
import re  # noqa: E402
import theme_schema as ts  # noqa: E402
for name in ts.builtins():
    _, w = ts.validate(ts.builtin(name))
    check(f"built-in {name} is valid as shipped", [x for x in w if not x.startswith("note:")], [])
# the Python lists name exactly what the Godot painter draws
game = Path(__file__).resolve().parents[2] / "game"
painter = (game / "style_painter.gd").read_text(encoding="utf-8")
backdrop = (game / "backdrop.gd").read_text(encoding="utf-8")
# match-case lines: tabs, one or more "names", a colon, then nothing but a comment
cases = lambda src: {m for line in re.findall(r'^\t+("[a-z_0-9]+"(?:, "[a-z_0-9]+")*):\s*(?:#.*)?$', src, re.M)
                     for m in re.findall(r'"(\w+)"', line)}
known = set(ts.LAYERS) | set(ts.OUTLINES) - {"rect"} | set(ts.EDGE_LINES) - {"solid"} | set(ts.TEXTURES) | \
    set(ts.BANDS) | set(ts.DECOR)
check("every painter primitive is in theme_schema", sorted(cases(painter) - known), [])
check("every theme_schema primitive is in the painter", sorted(known - cases(painter)), [])
check("every background layer is in the backdrop (and the SVG modes)",
      sorted((set(ts.BACKGROUND_LAYERS) | set(ts.SVG_MODES) - {"tile"}) ^ cases(backdrop)), [])
art = sorted((game / "themes").rglob("*.svg"))
check(f"the built-in artwork ({len(art)} SVGs) is kept as plain files (importer keep), so it exports",
      [p.name for p in art if 'importer="keep"' not in
       (p.with_name(p.name + ".import").read_text(encoding="utf-8") if p.with_name(p.name + ".import").exists() else "")],
      [])
check("  and every one is readable SVG", [p.name for p in art if ts.svg_size(p.read_text(encoding="utf-8")) is None], [])
check("the SVG anchors are the painter's", sorted(set(ts.SVG_PLACES) ^ set(re.findall(r'"(\w+)": Vector2\(', painter))), [])
check("the SVG edge modes are the painter's", sorted(set(ts.SVG_EDGES) ^ set(re.findall(r'"(\w+)": StyleBoxTexture', painter))), [])

bad = {"base": "medieval", "label": "x", "sparkle": 1, "fonts": {"body": "Comic.ttf"},
       "bubbles": {"narration": {"bg": "#f0f0f0", "text": "#e8e8e8"}, "villain": {"bg": "#000"}},
       "shapes": {"default": {"layers": [{"type": "fill"}, {"type": "lasers"},
                                         {"type": "decor", "kind": "dragons"},
                                         {"type": "edge", "line": "zigzag"},
                                         {"type": "edge", "color": "red"}]}},
       "background": {"layers": [{"type": "rain"}, {"type": "stars"}]}}
clean, w = ts.validate(bad)
check("unknown keys are dropped", "sparkle" in clean, False)
check("missing fonts are dropped", clean.get("fonts"), {})
check("unknown bubble kinds are dropped", "villain" in clean["bubbles"], False)
check("unknown layers, kinds and lines are dropped; bad colours too",
      [l.get("type") for l in clean["shapes"]["default"]["layers"]], ["fill", "edge"])
check("  the edge keeps its default colour", "color" in clean["shapes"]["default"]["layers"][1], False)
check("unknown background layers are dropped", [l["type"] for l in clean["background"]["layers"]], ["stars"])
check("unreadable text is fixed", ts.contrast(clean["bubbles"]["narration"]["text"], "#f0f0f0") >= 3.0, True)
check("  and the Creator is told why", any("hard to read" in x for x in w), True)
own, _ = ts.validate({"label": "Coral", "shapes": {"default": {"layers": [{"type": "fill"}]}}})
check("a theme of its own doesn't inherit the default's shapes", sorted(ts.full(own)["shapes"]), ["default"])
check("  nor its background pattern", ts.full(own)["background"]["layers"], [])
check("describe() names every primitive", all(k in ts.describe() for k in known | set(ts.BACKGROUND_LAYERS)), True)

print("\n== SVG artwork (a wiki's own, and the checker)")
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="64" fill="#ff00ff"/></svg>'
with tempfile.TemporaryDirectory() as d:
    wiki = Path(d) / "wiki"
    (wiki / "art").mkdir(parents=True)
    (wiki / "art" / "frame.svg").write_text(SVG, encoding="utf-8")
    (Path(d) / "outside.svg").write_text(SVG, encoding="utf-8")
    template = {"base": "medieval", "shapes": {"default": {"layers": [
        {"type": "svg", "file": "art/frame.svg", "slice": 20, "recolor": {"#ff00ff": "@bg"}},
        {"type": "svg", "file": "../outside.svg", "place": "top_left"},
        {"type": "svg", "file": "romance/seal.svg", "place": "bottom_right"}]}}}
    (wiki / "theme.json").write_text(json.dumps(template), encoding="utf-8")
    r = ui_theme.resolve(FakeCampaign(wiki))
    check("the wiki's SVG is sent to the client, as text", r["overrides"].get("assets", {}).get("art/frame.svg"), SVG)
    check("  a path out of the wiki is not", "../outside.svg" in r["overrides"].get("assets", {}), False)
    check("  a built-in's artwork is left to the client", "romance/seal.svg" in r["overrides"].get("assets", {}), False)
    clean, w = ts.validate(template, wiki)
    check("the checker finds the wiki's SVG and the built-in one; refuses the escape",
          [l["file"] for l in clean["shapes"]["default"]["layers"]], ["art/frame.svg", "romance/seal.svg"])
    big = {"shapes": {"default": {"layers": [{"type": "svg", "file": "art/frame.svg", "slice": 40}]}}}
    check("a slice bigger than the drawing is caught", ts.validate(big, wiki)[0]["shapes"], {})
    (wiki / "art" / "broken.svg").write_text("<svg><rect", encoding="utf-8")
    bad = {"shapes": {"default": {"layers": [{"type": "svg", "file": "art/broken.svg"}, {"type": "fill"}]}}}
    check("an unreadable SVG is dropped", [l["type"] for l in ts.validate(bad, wiki)[0]["shapes"]["default"]["layers"]],
          ["fill"])
    note = {"shapes": {"default": {"layers": [{"type": "svg", "file": "art/frame.svg", "recolor": {"#123456": "@bg"}}]}}}
    check("a recolour of a colour the drawing doesn't use is pointed out",
          any("doesn't appear" in x for x in ts.validate(note, wiki)[1]), True)
    check("an SVG's size is read from width/height or the viewBox",
          (ts.svg_size(SVG), ts.svg_size('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 12"/>')),
          ((64.0, 64.0), (30.0, 12.0)))

print("\n== characters' and groups' own looks (speaker_style.py)")
import speaker_style as sp  # noqa: E402
G = {"vampires": {"match": "vampire|nosferatu", "colors": {"bg": "#220000"}},
     "the watch": {"members": ["Rook"], "colors": {"bg": "#1d2a44"}}}
S = {"Tomás Ilabaca": {"colors": {"bg": "#2a5c4d"}}}
check("a group catches a character created later, by its words",
      sp.style_key("Lady Morwen", "An ancient vampire of the night court", [], S, G), "group:vampires")
check("  or by name in its members", sp.style_key("Rook", "a mercenary", [], S, G), "group:the watch")
check("a character's own look wins over a group's", sp.style_key("Tomás Ilabaca", "a vampire", [], S, G),
      "speaker:Tomás Ilabaca")
check("  found by any alias, any case", sp.style_key("Tom", "", ["tomás ilabaca"], S, G), "speaker:Tomás Ilabaca")
check("everyone else keeps the theme's look", sp.style_key("Baker", "sells bread", [], S, G), "")
check("a broken group pattern still matches its plain words",
      sp.group_of("Old Smith", "a smith (retired", {"smiths": {"match": "smith (retired"}}), "smiths")
check("the stylist isn't asked about someone met in passing",
      (sp.worth_asking("Someone Kael has met."), sp.worth_asking("A guard."), sp.worth_asking(
          "The queen of the night court, who wants the ledger.")), (False, False, True))
with tempfile.TemporaryDirectory() as d:
    (Path(d) / "theme.json").write_text(json.dumps({"speakers": S, "groups": G}), encoding="utf-8")
    r = ui_theme.resolve(FakeCampaign(d, canon="A space station thriller with androids."))
    check("a theme.json with only character looks keeps the genre's look", r["name"], "scifi")
    check("  and passes the looks on", sorted(r["overrides"]), ["groups", "speakers"])
clean, w = ts.validate({"speakers": {"X": {"colors": {"bg": "#111111", "text": "#121212"}}},
                        "groups": {"Y": {"label": "nobody"}}})
check("the checker fixes a look's unreadable text",
      ts.contrast(clean["speakers"]["X"]["colors"]["text"], "#111111") >= 4.5, True)
check("  and drops a group with nothing to show", "Y" in clean.get("groups", {}), False)

print("\n== phase 4: the panels' colours and the glossary links' look")
clean, w = ts.validate({"links": {"line": "wavy", "color": "@accent", "alpha": 3, "size": 2},
                        "panels": {"bg": "#f4ead5", "text": "#f0e6d0", "title": "red"}})
check("links: a known line and colour kept, the rest dropped", clean["links"], {"color": "@accent"})
check("panels: unreadable text fixed",
      ts.contrast(clean["panels"]["text"], "#f4ead5") >= 4.5, True)
check("  and a colour that isn't #hex dropped", "title" in clean["panels"], False)
for name in ts.builtins():
    _, ww = ts.validate(json.loads((ts.THEMES_DIR / f"{name}.json").read_text(encoding="utf-8-sig")))
    check(f"built-in {name}: no links/panels/buttons warnings",
          [x for x in ww if x.startswith(("links", "panels", "buttons", "reveal"))], [])
clean, w = ts.validate({"buttons": {"radius": 99, "layers": [{"type": "nope"}], "shine": 1,
                                    "hover": {"layers": [{"type": "fill", "color": "@bg", "color2": "@accent"}]}}})
check("buttons: bad radius, layers and keys dropped; a good state kept", clean["buttons"],
      {"hover": {"layers": [{"type": "fill", "color": "@bg", "color2": "@accent"}]}})
clean, w = ts.validate({"prompt": {"radius": 28, "layers": [{"type": "fill", "color": "@bg"}], "hover": {}}})
check("reveal: a known style kept, an unknown one dropped",
      (ts.validate({"reveal": {"style": "ink"}})[0]["reveal"], ts.validate({"reveal": {"style": "wavy", "x": 1}})[0]["reveal"]),
      ({"style": "ink"}, {}))
check("every built-in theme has a reveal of its own",
      sorted(n for n in ts.builtins() if not json.loads((ts.THEMES_DIR / f"{n}.json").read_text(encoding="utf-8-sig")).get("reveal")), [])
check("prompt: radius and layers kept, a state it doesn't have dropped", clean["prompt"],
      {"radius": 28, "layers": [{"type": "fill", "color": "@bg"}]})
print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
sys.exit(1 if failures else 0)
