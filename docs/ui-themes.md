# World themes: the whole UI follows the world's genre (3 Dec 2026)

The plan's phase 5 (genre themes), brought forward at the user's request and extended. **The theme styles the whole window**: background, bubbles, names, buttons and the input box. A world's wiki can bring its own style.

**Styles are data, not code.** A theme describes each bubble kind and the window background as a list of layers, built from general primitives:
- bubble layers: fill, edge, texture, band, decor...;
- outlines: rounded, chamfer, burst, torn...;
- window layers: grain, stars, planks...

The game interprets them: `game/style_painter.gd` for bubbles and `game/backdrop.gd` for the window. Neither holds anything specific to a theme. **How to write your own style, with every layer and parameter: [`game/themes/README.md`](../game/themes/README.md).** The Creator can also make one (see [below](#the-creators-style-step)).

## The built-in themes: 14 genres

| Theme | For | Bubbles (as first designed; now layer lists in the JSON) | Window | Fonts (licence) |
|---|---|---|---|---|
| **scifi** (the default) | science fiction, cyberpunk, space | `terminal`: cut corners, a glow on the edge, faint scanlines | near-black with scanlines and a faint grid | Share Tech Mono, Orbitron for names (SIL OFL) |
| **medieval** | medieval, high fantasy | `ink`: parchment with stains, sketchy double ink lines that overshoot the corners like quill strokes; documents are scrolls | dark leather-brown, grain, a vignette | IM Fell English (SIL OFL) |
| **contemporary** | modern day | `ios`: Messages-style pills with tails (blue for the player, grey for the others) | white | Inter (SIL OFL) |
| **victorian** | victorian, gothic, steampunk | `stained_glass`: a light glass plate framed by coloured panes in black lead | dark, with soft coloured light as through a rose window | Cormorant Garamond, Cinzel for names (SIL OFL) |
| **noir** | noir, hard-boiled, 1940s; also mystery and crime | `typed`: typed cards on paper with a drop shadow; documents get a carbon-copy red rule | dark grey, film grain | Special Elite (Apache 2.0) |
| **horror** | gothic and cosmic horror, vampires, the occult | `torn`: ragged strips of torn paper with bloodstains and drips | black, drifting dark-red fog, heavy vignette | Crimson Pro; Creepster for names |
| **cyberpunk** | cyberpunk, neon noir | `neon`: a dark panel with a neon edge, a glow and a glitch-offset second edge | near-black with a magenta perspective grid | Rajdhani; Audiowide for names |
| **post_apocalyptic** | wasteland, survival, zombies | `scrap`: rusted, scratched metal plates with rivets; documents get hazard stripes | scratched, rusted sheet metal | Arvo; Black Ops One for names |
| **western** | frontier, outlaws, weird west | `poster`: a rough-edged poster sheet with age spots, nailed up, casting a shadow | wooden planks | Arvo; Rye for names |
| **nautical** | pirates, age of sail, sea voyages | `rope`: an old chart framed in twisted rope | a dark sea chart with a grid and a compass rose | IM Fell English; Pirata One for names |
| **east_asian** | wuxia, samurai, feudal East Asia | `brush`: rice paper, dry-brush strokes top and bottom, a red seal | ink-wash mountains | Crimson Pro; Shojumaru for names |
| **fairy_tale** | fairy tale, whimsical, children's stories | `storybook`: a scalloped cloud with little sparkles | a soft starry night | Fredoka |
| **mythic** | Greek, Roman, Egyptian and Norse myth | `marble`: veined marble with a gold Greek-key (meander) border | deep night with gold constellations | Cormorant Garamond; Cinzel Decorative for names |
| **elemental** (asked for by the user) | elemental magic, the four elements, benders, elemental planes | `elemental`: each bubble is an element. Narration is air (pale, with wind curls), characters are water (flowing waves), the player is earth (faceted stone), a shout is fire (flame tongues), a whisper is mist, a thought is ripples, a document is a stone tablet | dark, with a glow of each element in its corner and drifting embers | Crimson Pro; Marcellus for names |

All the fonts are SIL OFL except Special Elite (Apache 2.0). Each ships with its licence file (6.2 MB in all).

### Why these genres (research, 3 Dec 2026)

- **Fantasy leads by far:**
  - In an EN World poll of favourite TTRPG genres, classic/dungeon fantasy got 60% of votes, and grimdark, heroic and epic fantasy 47–48% each. It's a small forum poll, not a survey.
  - D&D dominates play.
  - Fantasy also tops what writers submit, on QueryTracker.
  - The game's medieval theme covers these sub-genres.
- **Cyberpunk and horror are next:**
  - StartPlaying's 2024 ranking puts Cyberpunk RED third, after D&D and Pathfinder, and Vampire: The Masquerade fourth.
  - Roll20's industry report picks out Cyberpunk RED and the horror sci-fi game Alien.
  - Call of Cthulhu is a long-running staple.
- **Post-apocalyptic** shows up through Powered-by-the-Apocalypse games and Mörk Borg.
- **Readers of fiction** lean to mystery/thriller/crime (Statista, via TCK Publishing) and romance. These map to noir and to victorian (period drama).
- **No data was found** for western, pirates, wuxia/samurai, fairy tale or mythology. They're added as long-running RPG settings (Deadlands; 7th Sea; Legend of the Five Rings; fairy-tale and mythic games), each with a look none of the others has.

Sources:
- https://www.enworld.org/goto/post?id=9334308
- https://startplaying.games/blog/posts/the-most-popular-ttrpgs-on-startplaying-games-in-2024
- https://www.belloflostsouls.net/?p=314231
- https://www.tckpublishing.com/popular-fiction-genres/
- https://querytracker.net/agents/top-genres

- **Every bubble kind is drawn in every style:** narration, a character's line, the player's line, whisper, shout (a jagged burst in the theme's colours, hand-jittered in `ink`), thought (dotted), sound (no bubble), document, `/dm` answer and DM note.
- **Emotion tints the text** toward the theme's own emotion colours, and strong fear trembles.
- **Readability:**
  - long text always uses the body font; decorative faces are only for names;
  - a label too close in brightness to the window gets lightened automatically;
  - shouts aren't tinted.
- **Files:** `game/themes/<name>.json`; the fonts and their licence files are in `game/themes/fonts/` (6.2 MB).

## How a world gets its theme (`poc/ui_theme.py`)

1. **The wiki's own template, if it has one:** `<wiki>/theme.json` (see below).
2. **Otherwise, the world's canon,** the Creator's narrative profile (genre, period, technology). Each theme has genre words with weights: "steampunk" and "gaslight" count more than "lantern" and "fog". The highest score wins.
3. **Without a canon, the wiki's pages** (Ashwick, for example).
4. **Nothing matches:** sci-fi.

The service sends the result when a world opens (`"theme"` in `opened`), and the start screen shows each world's theme next to its name. `--theme=<name>` on the client forces one.

| World | Theme | Why |
|---|---|---|
| Ashwick | medieval | its wiki (a dwarf innkeeper, a tavern, a frontier town) |
| Quickplay | medieval | its canon: famine, war, superstition |
| Ledger of Fog | contemporary | its canon: modern-day urban fantasy, 2023 |
| The sci-fi thriller | scifi | its canon: cyber-noir, a corporate station, a rogue AI |
| Lanternfall | victorian | its canon: fantasy, steampunk, noir. A close call (9 against sci-fi's 8): exactly when a `theme.json` should decide |

## For wiki authors: `theme.json`

Put a `theme.json` next to the wiki's pages.

**Start from a built-in theme and change a few things.** Every key except `base` and `label` overrides the base theme, nested keys included:

```json
{
  "base": "medieval",
  "label": "Ashwick in winter",
  "accent": "#8b1e1e",
  "background": {"color": "#1e1a17"},
  "bubbles": {
    "narration": {"bg": "#d8c8a0"},
    "npc": {"border": "#3b2a1a"}
  }
}
```

**Or write a theme of your own** (no `base`). It starts from blank bubbles and a plain window; only the default theme's colours and fonts fill what you leave out.

The full format is in [`game/themes/README.md`](../game/themes/README.md):
- every key;
- the colour references (`@bg`, `$palette`...);
- every bubble and window layer, with its parameters and defaults;
- how a bubble kind finds its shape;
- fonts, recipes, and how to check and preview a theme.

A broken `theme.json` is ignored, and the canon decides. A theme never stops a game.

## The Creator's style step

`poc/creator_style.py` runs at the end of `create_session.py`, and on its own with `create_session.py --style <world id>`. It shows the theme matched to the world's genre, with the runners-up, and offers four options:
- keep it;
- pick another built-in theme;
- change the colours: the window, the narration bubble and the accent;
- describe a style in words.

For a description, the model fills a short form:
- the colours of the window, the accent, the borders, the speakers' names, and each bubble kind's background and text;
- which built-in theme to take the bubble shapes from, which to take the window pattern from, and which to take the lettering from. Each theme's `look` line tells it what they are.

`compose()` builds the theme from the form. The borrowed window pattern is recoloured for the new window.

Every result is checked by `poc/theme_schema.py`:
- unknown keys, layers and kinds, bad colours and missing fonts are dropped;
- unreadable text is fixed.

With `ADM_GODOT` set, the Creator renders a preview before saving. The style is saved as the world's `wiki/theme.json`. "Keep" saves nothing, so the world keeps following its genre. `--yes` keeps.

**Why a form, and not the layers.** In the first try, the model was asked for the full layer format. It put layers inside colour fields and lost the shapes (3 Dec 2026). Picking from looks that already work, plus free colours, gives it real variety with nothing to break. Hand-written layers stay fully open to people, through the README.

Three descriptions, rendered (about 15 s each):
- **"A rusty cargo freighter, amber CRT screens, worn metal, warning stripes."** Scrap-metal bubbles in amber on near-black, a sci-fi scanline window, noir typewriter lettering.
- **"Underwater merfolk kingdom: deep teal, pearl and coral, soft and rounded."** Fairy-tale scalloped bubbles on a deep teal window.
- **"1920s jazz club speakeasy: black and gold art deco."** Noir cards with gold borders. On one run, the model left out the bubble colours, so the cards kept noir's paper. When most of the form is missing, it is now asked once more, and a missing name colour is taken from the accent, made readable.

## Tests

- **`poc/evals/probe_theme.py`:** all pass.
  - genre matching on written canon text, every theme plus empty or neutral text: 10/10 for the first five themes, plus 12/12 for the second batch (two texts each for horror, post-apocalyptic, east-asian and mythic), and 2/2 for elemental;
  - the wiki template (base plus overrides, nested overrides, a theme of its own, a broken file): 7/7;
  - the real worlds: 4/4;
  - the theme format: every built-in passes the checker as shipped (14/14);
  - the checker's lists of primitives match exactly what `style_painter.gd` and `backdrop.gd` draw, both ways, so a new layer type can't be forgotten in one place;
  - a broken theme loses exactly its bad parts, unreadable text is fixed, and a theme of its own doesn't inherit the default's shapes: 11 checks.
- **The move to data (3 Dec 2026).** The 14 themes were first drawn by functions in the code, picked by `bubble_style`. They were converted to layer lists by `game/themes/tools/convert_v1_to_layers.py`, and rendered and compared side by side with the old screenshots.
  - They match, except for two fallbacks the comparison caught: a shout and a thought fell back to the theme's `default` shape, which lost the burst and the dotted edge. Fixed.
- **`--demo-themes=<dir>`:** every bubble kind in every theme, two screenshots each, checked by eye. That found two bugs:
  - the window background had zero size (anchored without offsets), so every theme showed Godot's grey;
  - a sound word ("CRACK!") was dark on a dark window; it now uses the colour made for the background.
- **The second batch, rendered and checked by eye.** That found two bugs:
  - the horror theme's torn paper didn't fill. Godot silently skips a polygon it can't triangulate, and the jagged corners could make the outline cross itself. The paper body is now drawn first, and the torn strips are simple shapes;
  - in the fairy-tale theme, see-through whispers showed their border circles as dots.
- **Real narration in a new theme:** the sci-fi world forced to horror, 3 turns. Long, wrapped sentences read well, and every UI check passed.
- **Real play through the window:** Ledger of Fog (4 turns) and Ashwick (4 turns) with `--ui-test`.
  - The service chose contemporary and medieval, and the whole UI followed.
  - Every UI check passed on all 10 records.

## Not yet (still phase 5 in the plan)

- **The theme's way of revealing text:** a terminal typing with a cursor, subtitles fading in, ink weaving in. Every theme uses the same reveal today.
- **The settings panel's "plain font" switch** (it comes with the panels, phase 4).
- **More themes:** each is a JSON file, plus a new primitive in `style_painter.gd` if it needs a drawing nothing else has. Romance (letters and wax seals) and superhero (comic panels) would be next.
