# World themes: the whole UI follows the world's genre (3 Dec 2026)

The plan's phase 5 (genre themes), brought forward at the user's request and extended. **The theme styles the whole window**: background, bubbles, names, buttons and the input box. A world's wiki can bring its own style.

**Styles are data, not code.** A theme describes each bubble kind and the window background as a list of layers, built from general primitives:
- bubble layers: fill, edge, texture, band, decor...;
- outlines: rounded, chamfer, burst, torn...;
- window layers: grain, stars, planks...

The game interprets them: `game/style_painter.gd` for bubbles and `game/backdrop.gd` for the window. Neither holds anything specific to a theme. **How to write your own style, with every layer and parameter: [`game/themes/README.md`](../game/themes/README.md).** The Creator can also make one (see [below](#the-creators-style-step)).

## The built-in themes: 15 genres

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
| **romance** (4 Dec 2026, the first drawn in SVG) | romance, regency, period drama, courtly intrigue | cream letter paper with a deckled edge, a gold double rule and corner flourishes; letters and DM notes carry a wax seal with a heart. All SVG artwork (`themes/romance/*.svg`), recoloured per bubble kind | deep wine with a faint gold damask wallpaper (a tiled SVG) | Cormorant Garamond; Parisienne (a script) for names (SIL OFL) |
| **elemental** (asked for by the user) | elemental magic, the four elements, benders, elemental planes | `elemental`: each bubble is an element. Narration is air (pale, with wind curls), characters are water (flowing waves), the player is earth (faceted stone), a shout is fire (flame tongues), a whisper is mist, a thought is ripples, a document is a stone tablet | dark, with a glow of each element in its corner and drifting embers | Crimson Pro; Marcellus for names |

All the fonts are SIL OFL except Special Elite (Apache 2.0). Each ships with its licence file (6.3 MB in all).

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

## SVG artwork (4 Dec 2026)

The user suggested SVG templates. A theme can now use drawings as well as layers, through an `svg` layer:
- **Bubble frames.** A frame drawn in any editor is 9-sliced to each bubble (`game/style_painter.gd`):
  - its corners keep their size;
  - its sides stretch or repeat.
- **Placed drawings.** A drawing such as a seal or a "POW" star can be placed at a corner or side of the bubble instead.
- **Window artwork** (`game/backdrop.gd`) is tiled as wallpaper, stretched, cropped to cover the window, or placed.
- **Recolouring.** Each SVG is recoloured before it's drawn. The drawing's own colours are mapped to the theme's (`"recolor": {"#f6ecdf": "@bg"}`), or the SVG uses tokens (`fill="@bg"`). One frame then serves every bubble kind in its own colours.
- **Speed.** Each recoloured SVG is drawn once and cached.

**Where the files come from:**
- **A world's wiki.** The service reads the SVGs the world's `theme.json` names and sends their text to the game with the theme (`ui_theme._inline_assets`). This keeps working if the game later runs on another machine. Paths can't leave the wiki, and files over 500 KB are skipped.
- **A theme file opened with `--theme-file`.** Its SVGs are found next to it.
- **The built-in themes' own artwork** in `game/themes/`. These SVGs are kept as plain files (Godot's `importer="keep"`), so an exported game has them.

**Checks** (`poc/theme_schema.py`): a missing or unreadable SVG is dropped, and so is a slice bigger than the drawing. The checker also warns when `recolor` names a colour the drawing doesn't use.

**The Creator** has a fifth option: "use your own SVG drawing as the bubble frame".
- It copies the file into the world's `wiki/art/`.
- It guesses which colours are the paper and the line. The paper is the fill of the biggest shape, with the one on top winning a tie, so a drop shadow drawn underneath isn't mistaken for it. The first version took the first fill in the file, which was the shadow; a render caught it.
- It suggests the corner size (30% of the drawing).
- The frame is used for every kind except shouts.

**Romance**, the first theme drawn entirely in SVG: `game/themes/tools/make_romance_svgs.py` draws its paper, seal and damask. The deckled paper edge repeats exactly: its period of 16 divides the 48 px middle of the 9-slice.

The README's "SVG artwork" section explains how to draw frames that slice well. That advice comes from a test: a comic-panel frame whose halftone dots crossed a slice line by half a pixel smeared that sliver along the whole edge.

## Characters and groups with a look of their own (4 Dec 2026)

Asked for by the user: a dedicated look for a character already in the wiki, or for a class or group of characters that may only appear later. The DM can also give one, through a subagent, to a character it creates that matters enough.

- **The format.** A theme's `speakers` (by name) and `groups` hold colours, a name colour and optionally a shape (any layers, SVG included). A group's `match` words are tried on a character's name and description, so the DM's future characters join it. Full format: `game/themes/README.md`.
- **The service** sends each speaker's style key with their lines and with history (`"style": "speaker:<name>"` / `"group:<name>"`). The client applies it to their ordinary lines, whispers and thoughts; shouts and documents keep their shapes, in the speaker's colours.
- **The Creator** (`creator_style.choose_characters`) runs after the world's look. It lists the wiki's characters and gives a character or a group a look, in one of three ways:
  - described in words (the stylist designs it);
  - colours;
  - your own SVG frame.

  A group shows which wiki characters it catches now. Looks are saved in the world's `wiki/theme.json`. A file holding only character looks keeps genre matching for everything else, and saving a new overall look keeps the character looks.
- **The DM's stylist** (`speaker_style.stylist`, run by `service.Game._style_new_characters`) is a separate agent with its own prompt. After a turn in which the DM's tracker added characters, it runs on its own thread, and the next turn waits for it if needed. For each new character it takes the first of these that applies:
  - their group's words match → that group, without asking;
  - barely described → the usual look;
  - otherwise the model decides: a look of their own, an existing group, or nothing.

  The client is sent `speaker_style` and restyles that character's bubbles already on screen. The look is saved in the session's `speaker_styles.json`, with each decision and its reason, and a resumed session keeps it.
- **The frozen service** now bundles the built-in themes' JSON (`build/service.spec`), because the stylist borrows their bubble shapes.

**Tests:**
- **`poc/evals/probe_stylist.py`**, with the model: 7 characters a DM could create.
  - Three who matter got their own looks: an antagonist vampire, an inspector hunting the player, and a seer who will return. Each look was readable, with contrast 6.8 to 16.8.
  - An officer joined the watch group.
  - Two passers-by got nothing.
  - A watch sergeant who is also the player's old friend went to the group on one run and got her own look on another. Both are fair, and the probe accepts either.
  - The first version left the officer out of the group; the group words are now checked first, and the prompt says to name the group whether or not the character matters.
  - Each call takes 0.2–3 s.
- **`poc/evals/probe_stylist_service.py <world>/<session>`**, the real service code with the model, on a copy of a session:
  - The DM's tracker adds three characters. The antagonist gets a look and the client is sent it; the officer joins the Creator's group; the candle seller is left alone.
  - The look is saved and isn't asked about twice.
  - Her lines carry it, and a resumed session sends it again, together with the world's own character looks.
  - 12/12 passed.
- **`probe_theme.py`:** 11 offline checks:
  - group matching for characters created later, by words and by members;
  - a character's own look winning over their group's;
  - aliases;
  - someone met in passing not being sent to the stylist;
  - a character-only `theme.json` keeping the genre's look;
  - the checker fixing unreadable text and dropping empty groups.
- **The Creator, end to end** (a throwaway copy of Ledger of Fog): Tomás was given a look described in words (sea-green and brass), and "the city watch" group was made by choosing colours. Both were saved and previewed.
- **Real play through the window,** 2 × 3 turns: Tomás's lines came through the frozen service in his own look, and every UI check passed.
  - Neither run had the DM introduce a new character. In the first, it refused the player's made-up ones, as it should. In the second, it stayed with Tomás. That's why the stylist is tested with the service probe above.
  - Separately, those runs showed an older bug in the DM's refusal note: the player's name came out empty ("Do you still want the to do this?"). Not looked into yet.
- **`--demo-speakers`,** in medieval and romance: a character's own look (lines, whisper, thought), and a group's look applied after the lines were on screen. It found a painter bug: a `double` edge crashed when its outline's `inset` was a list. Fixed.

## The Creator's style step

`poc/creator_style.py` runs at the end of `create_session.py`, and on its own with `create_session.py --style <world id>`. It shows the theme matched to the world's genre, with the runners-up, and offers five options (the fifth, an SVG frame, is described under SVG artwork above):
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
  - a broken theme loses exactly its bad parts, unreadable text is fixed, and a theme of its own doesn't inherit the default's shapes: 11 checks;
  - SVG artwork, 14 checks:
    - the wiki's SVGs are sent to the client;
    - a path out of the wiki is refused;
    - missing and unreadable SVGs are dropped, and so are oversized slices;
    - a useless recolour is pointed out;
    - sizes are read from width and height or from the viewBox;
    - every built-in SVG is kept as a plain file;
    - the anchors and edge modes match the painter's;
    - romance genre matching.
- **SVG, end to end (4 Dec 2026):**
  - The romance theme and a comic-panel test theme were rendered and checked by eye. They render their frames, seals and damask, recoloured per kind.
  - The Creator's SVG option was run on a throwaway copy of Ledger of Fog. Then 2 real turns were played through the frozen service: the world's own SVG frame was drawn on every bubble, and every UI check passed.
  - All 14 earlier themes were re-rendered and diffed pixel by pixel against the previous renders. The only changes are in the lines that tremble with fear, which are animated.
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

## Not yet

- ~~**The theme's way of revealing text**~~: done in phase 5 (below).
- ~~**The settings panel's "plain font" switch**~~: done in phase 5 (below).
- **More themes:** each is a JSON file, with SVG artwork where the layers can't draw it. A superhero theme (comic panels) would be next.

## Phase 5: reveals and settings (4 Dec 2026)

**Each theme's own reveal** (`game/reveal_fx.gd`, a RichTextEffect on every bubble).
- A theme's `reveal` key picks the style:
  - `typewriter`, with a blinking cursor: scifi, noir and post-apocalyptic;
  - `subtitle`, words fading in and rising: contemporary, fairy tale and elemental;
  - `ink`, faint ink darkening and weaving in: medieval, victorian, romance, east-asian, nautical, mythic and western;
  - `glitch`, symbols scrambling before they settle: cyberpunk;
  - `emerge`, letters rising out of the dark, trembling: horror;
  - `fade` and `plain` as well.
- The text is laid out whole from the start and each letter is animated in place. Bubbles no longer grow as their text arrives.
- Links get their underline once the sentence is complete.
- **Since phase 9, the reveal follows the voice:** a bubble the narrator reads reveals at the narrator's measured speaking pace (`chat.voice_pace`), so the text and the speech finish together. Sending a move shows the rest of the old reply at once. With the voice off, each theme's own pace applies.

**Settings** (`game/game_settings.gd`, `game/panels/settings_panel.gd`). A floating panel from the top bar, saved per player:
- **Reading:** text speed, text size (80–150%), plain font (Inter over every theme).
- **Motion and effects:** effects off, subtle or full; reduced motion.
- **Sound:** voices on or off (the service skips speech entirely), master, voice, music and effects volumes on their own audio buses, and music follows the story (used from phase 8).
- **Play:** suggested actions (used from phase 6).

Changes apply live to everything on screen. The panel uses new themed controls: switches, sliders, and a segmented choice.

**The theme checker** validates `reveal`. Every built-in theme has one.

**Tests:**
- **`--demo-reveal`** (20 checks, all OK):
  - each of six themes uses its own style, and the reveal finishes;
  - links wait for the sentence;
  - text size grows the bubbles already on screen;
  - the plain font replaces the theme's fonts;
  - fear trembles with full effects;
  - reduced motion means no trembling and a fade;
  - effects off means a plain reveal, no trembling and no tint;
  - text speed 2× halves the reveal time (2.27 s → 1.14 s);
  - settings are saved and read back.
- **Earlier demos:** `--demo-panels` (12/12) and `--demo-prompt` (10/10) still pass.
- **The probes:** all OK.
- **Real play through the rebuilt service:** 2 turns in Ashwick with `--ui-test --voice-test`. Every check passed, including autoplay, pause and resume, replay and the fade, with the voice on its new bus.

**Icons** (`game/icons.gd`, our own line icons as SVG, drawn in each theme's colours):
- **Top bar:** an open panel's button shows its icon and name; a closed one shows only the icon, and its name while hovered.
- **Panel windows:** the title is the icon and name as styled heading text, not a button. Stacked panels' titles work as tabs, with an accent line under the shown one.
- **What I know:** fit and rearrange, then zoom in and zoom out at the bottom, are small icon buttons in the graph's bottom-right corner, each with a tooltip.
