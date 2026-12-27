"""Which visual theme a world gets (milestone 1 plan, 2a "Genre themes").

The Godot client owns the themes (game/themes/<name>.json: palette, fonts,
how bubbles and the whole UI are drawn). The service only decides which
one a world uses, and passes on the world's own adjustments:

1. The wiki's style template, if it has one: <wiki>/theme.json, e.g.
       {"base": "medieval", "label": "Ashwick", "colors": {"accent": "#8b1e1e"}}
   "base" picks a built-in theme to start from; everything else overrides
   it. Without "base" the file is a complete theme of its own (missing
   colours and fonts fall back to the client's default theme). The format:
   game/themes/README.md; the Creator writes it (creator_style.py).
2. Otherwise the world's canon (the Creator's narrative profile, period,
   technology...), or failing that its wiki pages, scored against each
   theme's genre words.

    resolve(campaign) -> {"name": "medieval", "label": ..., "overrides": {...}, "source": "..."}
"""
import json
import re
from pathlib import Path

THEMES = ("scifi", "medieval", "contemporary", "victorian", "noir", "horror", "cyberpunk", "post_apocalyptic",
          "western", "nautical", "east_asian", "fairy_tale", "mythic", "elemental", "romance")
DEFAULT = "scifi"
# for the model, when it chooses (a world written in another language than
# English: the words below are English ones; create_session.pick_look)
ABOUT = {"scifi": "space, starships, robots", "medieval": "castles, taverns, classic fantasy", "contemporary": "today's world, phones",
         "victorian": "19th century, gaslight, steampunk, gothic", "noir": "detectives, crime, 1920s to 1940s cities",
         "horror": "dread, ghosts, monsters, the uncanny", "cyberpunk": "neon, hackers, megacities", "post_apocalyptic": "wastelands, survivors",
         "western": "the wild west", "nautical": "pirates, sailors, islands, the sea", "east_asian": "samurai, wuxia", "fairy_tale": "storybook, whimsical",
         "mythic": "gods and heroes of myth", "elemental": "magic of fire, water, earth and air", "romance": "love stories, regency, letters"}

# (pattern, weight). Strong, specific words weigh more than generic ones.
GENRE_WORDS = {
    "scifi": [(r"sci-?fi|science fiction|space ?station|starship|spacecraft|orbit\w*|galax\w*|planet\w*", 3),
              (r"cyber\w*|android|cybernetic|implant\w*|neural|hologra\w*|\bAI\b|artificial intelligence|"
               r"colony|futur\w*|dystop\w*|corporate|megacorp\w*|laser|airlock", 2),
              (r"terminal|drone|robot\w*|synthetic|data\b|network", 1)],
    "medieval": [(r"medieval|high fantasy|sword and sorcery|kingdom|feudal|castle|knight\w*", 3),
                 (r"fantasy|dwarf|dwarves|elf|elves|wizard|sorcer\w*|tavern|frontier town|dragon|sword\w*|"
                  r"lord\b|peasant\w*|famine|superstition", 2),
                 (r"village|inn\b|blacksmith|smithy|mill\b|ale\b|magic", 1)],
    "contemporary": [(r"modern[- ]day|contemporary|present[- ]day|21st century|\b20[0-4]\d\b|smartphone|"
                      r"social media", 3),
                     (r"urban fantasy|modern|phone|apartment|subway|police|journalist|photographer|car\b|"
                      r"internet|texting", 2),
                     (r"city|street|café|cafe|office", 1)],
    "victorian": [(r"victorian|steampunk|gaslight|edwardian|19th century|18[0-9]{2}s?|gothic|cathedral", 3),
                  (r"clockwork|brass|steam\w*|airship|industrial|aristocra\w*|corset|top hat|lamplighter|"
                   r"carriage|soot", 2),
                  (r"lantern\w*|fog\b|manor|parlour|parlor", 1)],
    "noir": [(r"\bnoir\b|hard-?boiled|detective|private eye|1940s|1930s|prohibition", 3),
             (r"gangster|mob\b|smoke-filled|fedora|jazz|dame|precinct|gritty", 2),
             (r"rain\w*|alley|whiskey|cigarette", 1)],
    # Added with the second batch (3 Dec 2026): the genres TTRPG polls and
    # sales put next after fantasy (horror, cyberpunk, post-apocalyptic),
    # plus long-running RPG settings (western, pirates, wuxia/samurai,
    # fairy tale, myth). See docs/ui-themes.md.
    "horror": [(r"horror|haunt\w*|eldritch|lovecraft\w*|cthulhu|cosmic dread|vampir\w*|werewol\w*|ghosts?\b|"
                r"demon\w*|occult|possess\w*", 3),
               (r"cult\b|cultists?|nightmare\w*|ritual\w*|curse[ds]?\b|undead|asylum|terror", 2),
               (r"dread|blood\w*|corpse|crypt|graveyard|shadow\w*", 1)],
    "cyberpunk": [(r"cyberpunk|netrunn\w*|cyberware|street samurai|night city|megacit\w*", 3),
                  (r"\bneon\b|hacker\w*|augment\w*|chrome\b|corpo\b|cyber-?noir|implants?\b|black market", 2),
                  (r"cyber\w*|gang\w*|synth\w*", 1)],
    "post_apocalyptic": [(r"post-?apocalyp\w*|apocalyp\w*|wasteland\w*|after the (?:bombs|fall|collapse)|"
                          r"nuclear (?:war|winter)|zombie\w*", 3),
                         (r"radiation|irradiated|mutant\w*|scaveng\w*|survivors?\b|fallout|raiders?\b|bunker", 2),
                         (r"ruins?\b|rust\w*|scrap|ash\b|barren", 1)],
    "western": [(r"\bwestern\b|wild west|old west|weird west|cowboys?|gunslinger\w*|outlaws?\b", 3),
                (r"sheriff|saloon|revolver|six-shooter|ranch\w*|stagecoach|bounty hunter|desperado|homestead", 2),
                (r"frontier|dust\w*|desert|horseback|railroad|gold rush", 1)],
    "nautical": [(r"pirat\w*|age of sail|buccaneer\w*|privateer\w*|high seas|galleon\w*|corsair\w*", 3),
                 (r"sailors?\b|ship'?s crew|treasure map|island\w*|harbou?r|navy|naval|cutlass|first mate", 2),
                 (r"\bship\w*|sea\b|ocean|port\b|captain|tide\w*", 1)],
    "east_asian": [(r"wuxia|xianxia|samurai|ninjas?\b|shogun\w*|ronin|daimyo|feudal japan|martial arts|kung fu", 3),
                   (r"dynasty|emperor|jade|shrine|kami\b|katana|sect\b|cultivat\w*|monaster\w*|warring states", 2),
                   (r"temple|bamboo|tea house|lantern festival|dragon emperor", 1)],
    "fairy_tale": [(r"fairy ?tales?|fairytale|once upon a time|storybook|whimsical|enchanted forest", 3),
                   (r"fair(?:y|ies)\b|talking animals?|princess\w*|gingerbread|pixie\w*|fae\b|goblin market", 2),
                   (r"giant\w*|witch\w*|enchant\w*|spell\w*|charming", 1)],
    # Asked for by the user (3 Dec 2026): worlds built on elemental magic.
    "elemental": [(r"elemental\w*|four elements|(?:fire|water|earth|air)-?bend\w*|benders?\b|bending\b|"
                   r"elemental (?:magic|planes?|spirits?|lords?)|primal elements", 3),
                  (r"fire nation|water tribe|earth kingdom|air nomads?|elements?\b|primordial|spirit world", 2),
                  (r"flame\w*|tide\w*|stone\w*|wind\w*|storm\w*", 1)],
    # The first theme drawn entirely in SVG (4 Dec 2026): letters and wax seals.
    "romance": [(r"\bromance\b|romantic|love story|regency|courtship|period drama|bodice|star-crossed|"
                 r"forbidden love|lovers?\b", 3),
                (r"suitors?\b|betroth\w*|marriage|wedding|debutante|ballroom|duke|duchess|countess|"
                 r"love letters?|heart\w*|scandal\w*|matchmak\w*", 2),
                (r"letters?\b|kiss\w*|ball\b|garden party|season\b|gossip|courting", 1)],
    "mythic": [(r"mytholog\w*|mythic|olymp\w*|pantheon|greek gods?|norse|valhalla|pharaoh\w*|demigods?|titans?\b", 3),
               (r"gods?\b|goddess\w*|oracle|odin|zeus|ra\b|anubis|minotaur|labyrinth|epic hero|heroic age", 2),
               (r"temple|prophec\w*|legend\w*|immortal\w*|sacred", 1)],
}
_RX = {k: [(re.compile(r"\b(?:" + p + r")", re.I), w) for p, w in v] for k, v in GENRE_WORDS.items()}


def score(text: str) -> dict:
    return {k: sum(w * len(rx.findall(text)) for rx, w in rules) for k, rules in _RX.items()}


def match(text: str) -> tuple:
    """(best theme, scores). Ties and empty text fall back to DEFAULT."""
    s = score(text or "")
    best = max(THEMES, key=lambda k: (s[k], k == DEFAULT))
    return (best if s[best] > 0 else DEFAULT), s


def _wiki_template(camp):
    path = camp.wiki_dir / "theme.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Windows editors add a BOM
        return data if isinstance(data, dict) else None
    except (ValueError, OSError):
        return None


def _svg_files(theme: dict) -> set:
    """Every "file" an svg layer of the theme names."""
    found = set()
    layers = [l for s in (theme.get("shapes") or {}).values() if isinstance(s, dict)
              for l in s.get("layers", []) or []]
    layers += (theme.get("background") or {}).get("layers", []) or []
    for l in layers:
        if isinstance(l, dict) and l.get("type") == "svg" and isinstance(l.get("file"), str):
            found.add(l["file"])
    return found


def _inline_assets(template: dict, wiki_dir) -> dict:
    """The wiki's own SVGs, as text, for the client (it can't see the wiki
    folder, and later may not run on the same machine). Paths must stay
    inside the wiki; files it doesn't have are left to the built-in themes'
    artwork (romance/paper.svg...)."""
    root = Path(wiki_dir).resolve()
    assets = {}
    for f in sorted(_svg_files(template)):
        path = (root / f).resolve()
        if root in path.parents and path.suffix.lower() == ".svg" and path.is_file() \
                and path.stat().st_size <= 512_000:
            assets[f] = path.read_text(encoding="utf-8-sig")
    return assets


def resolve(camp, original=None) -> dict:
    """The theme for a campaign.Campaign (see the module docstring). original:
    the world as it was written, when camp is a play of its translation (the
    genre is told by English words)."""
    original = original or camp
    template = _wiki_template(camp)
    if template is not None and not (set(template) - CHARACTER_ONLY):
        # only character and group styles: the look still follows the genre
        r = _from_genre(original)
        r["overrides"] = {k: v for k, v in template.items() if k in ("speakers", "groups")}
        assets = _inline_assets(template, camp.wiki_dir)
        if assets:
            r["overrides"]["assets"] = assets
        r["source"] += ", with the wiki's character styles"
        return r
    if template is not None:
        base = template.get("base")
        overrides = {k: v for k, v in template.items() if k != "base"}
        assets = _inline_assets(template, camp.wiki_dir)
        if assets:
            overrides["assets"] = {**(overrides.get("assets") or {}), **assets}
        if base:  # any built-in, even one added after THEMES was written (the client checks it exists)
            return {"name": base, "label": template.get("label", base), "overrides": overrides,
                    "source": "the wiki's theme.json (based on %s)" % base}
        return {"name": "", "label": template.get("label", "custom"), "overrides": overrides,
                "source": "the wiki's theme.json (a theme of its own)"}
    return _from_genre(original)


# keys a theme.json can hold without becoming a look of its own
CHARACTER_ONLY = {"speakers", "groups", "assets", "$schema_version"}


def _from_genre(camp) -> dict:
    look = (getattr(camp, "config", None) or {}).get("look")
    if look in THEMES:
        return {"name": look, "label": look, "overrides": {}, "source": "the world's canon", "scores": {}}
    canon = ""
    try:
        canon = camp.canon_text()
    except Exception:  # noqa: BLE001
        pass
    text, source = (canon, "the world's canon") if canon.strip() else (
        "\n".join(p.text if hasattr(p, "text") else "" for p in camp.pages.values()), "the wiki pages")
    name, scores = match(text)
    return {"name": name, "label": name, "overrides": {}, "source": source, "scores": scores}
