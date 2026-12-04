# Making your own style

Everything the game window looks like comes from a theme file: the window
background, every speech bubble, the fonts, the buttons and the input box.
A theme is plain JSON. The game reads it and draws what it describes. No
theme is written into the code, so you can make a completely new look
without touching any GDScript.

The 14 built-in themes in this folder (`scifi.json`, `medieval.json`, ...)
use the same format as yours will, so they're the best examples to learn from.

- [Quick start](#quick-start)
- [Where a theme comes from](#where-a-theme-comes-from)
- [The file, top to bottom](#the-file-top-to-bottom)
- [Colours](#colours)
- [Bubbles: kinds, shapes and layers](#bubbles-kinds-shapes-and-layers)
- [Layer reference](#layer-reference)
- [Window background reference](#window-background-reference)
- [Fonts](#fonts)
- [Recipes](#recipes)
- [Checking and previewing](#checking-and-previewing)
- [What a theme can't change](#what-a-theme-cant-change)

## Quick start

The quickest way is to let the Creator do it. When a world is created
(`python poc/create_session.py ...`), or later with
`python poc/create_session.py --style <world id>`, it shows the theme that
matches the world's genre and offers four options:

- **keep** it;
- **pick another built-in theme**;
- **change colours**: the window, the narration bubble and the accent;
- **describe your own style** in words, such as "a candle-lit monastery
  library, dark oak, vellum, gold leaf". The model picks the colours and
  decides which built-in themes to borrow the bubble shapes, window pattern
  and lettering from.

The result is checked and saved as the world's `wiki/theme.json`.

By hand:

1. Make a `theme.json` that starts from the built-in theme closest to what you want:
   ```json
   {
     "base": "medieval",
     "label": "Frost and iron",
     "accent": "#5fa8d3",
     "background": {"color": "#16202a"},
     "bubbles": {
       "narration": {"bg": "#e6eef3", "border": "#4a6378", "text": "#1c2a36"},
       "name": "#cfe3f2"
     }
   }
   ```
   Anything you don't write stays as it is in `medieval`.
2. Preview it without starting a game:
   ```
   Godot --path game -- --theme-file=path/to/theme.json --demo-bubbles=shot.png
   ```
   That saves `shot-top.png` and `shot-bottom.png`: every kind of bubble, drawn in your theme.
3. Check it: `python poc/theme_schema.py path/to/theme.json`.
4. Put it in a world's wiki folder as `theme.json`. That world now uses it.

## Where a theme comes from

When a world opens, the game uses the first of these that applies:

1. **`--theme=<name>` or `--theme-file=<path>`** on the command line. These
   are for testing.
2. **The world's `wiki/theme.json`**, written by the Creator or by you.
   - With `"base": "<built-in name>"`, it starts from that theme and
     everything else in the file overrides it.
   - Without `base`, it's a theme of its own. It starts from blank bubbles
     and a plain window, and only the default theme's colours and fonts fill
     whatever you leave out.
3. **The world's genre.** The service reads the world's canon (or its wiki
   pages) and picks the built-in theme whose genre words match best. These
   are in `poc/ui_theme.py`.

Overrides are merged key by key: `{"bubbles": {"npc": {"bg": "#fff"}}}`
changes only that one colour. **Lists are replaced whole.** A shape's
`layers` and `padding`, and the background's `layers`, are never merged
item by item.

To add a new **built-in** theme, put `<name>.json` in this folder. It can be
used straight away with `--theme=<name>`, or as the `base` of a wiki's
theme. If you also want it chosen automatically by genre, add its words to
`GENRE_WORDS` (and its name to `THEMES`) in `poc/ui_theme.py`.

## The file, top to bottom

| Key | What it is |
|---|---|
| `base` | Only in a wiki's or a test's theme.json: the built-in to start from. |
| `name`, `label` | The theme's id, and its human name (shown on the start screen). |
| `genre`, `look` | Words about the genre, and one line about how it looks. The Creator's model reads `look` when it borrows from this theme. |
| `background` | The window: `{"color": "#..", "seed": 7, "layers": [...]}`. See [the reference](#window-background-reference). |
| `fonts` | `{"body", "italic", "title", "mono"}`: file names in `fonts/`. Bold is made from `body`. |
| `font_size` | The body text size (17 by default). Whispers are 2 smaller, shouts 6 bigger, sounds 16 bigger. |
| `text`, `muted`, `accent` | General colours: text, faint text (the input's placeholder), and highlights (the caret). |
| `bubbles` | The colours of each bubble kind, `{"bg", "border", "text"}`. Also `"name"`: the colour of speakers' names, which sit on the window background. |
| `shapes` | How each bubble kind is drawn. See [Bubbles](#bubbles-kinds-shapes-and-layers). |
| `palette` | Your own named colours, used as `"$name"`. A list of colours is allowed (stained-glass panes, glow spots). |
| `controls` | Buttons and the input box: `bg`, `border`, `text`, `input_bg`, `radius` (buttons' corner radius), `input_radius`. |
| `emotion_tint` | The colour that text leans towards when a line carries an emotion: `fear`, `anger`, `joy`, `sorrow`, `tension`. |
| `whisper_alpha` | How faint whisper bubbles are drawn (0 to 1; 0.75 by default). |

## Colours

Anywhere a layer takes a colour (`color`, `color2`, `edge_color`, `lead`,
`sky`), you can write any of these:

| Write | Means |
|---|---|
| `"#rrggbb"`, `"#rrggbbaa"` | A colour; the last pair is opacity. |
| `"@bg"`, `"@border"`, `"@text"` | This bubble kind's colours, from `bubbles`. One shape can then serve every kind, each in its own colours. |
| `"@accent"`, `"@muted"` | The theme's general colours. |
| `"$name"` | A colour from your `palette`. |

Any layer also takes `"alpha": 0.4` (sets the opacity) and `"lighten": 0.2`
(a negative value darkens). Whisper bubbles fade their fills, edges and
decorations by `whisper_alpha` on their own.

Keep text readable. The checker darkens or lightens any bubble text whose
contrast with its bubble is below 3 (2.5 for whispers, which are meant to
be faint).

## Bubbles: kinds, shapes and layers

Every line in the chat is one of these **kinds**:

| Kind | When |
|---|---|
| `narration` | The narrator. |
| `npc` | A character speaking. |
| `player` | What the player typed. |
| `whisper` | A whispered line (it reveals slowly, and is smaller and faded). |
| `shout` | A shouted line (it shakes, and is bigger and bold). |
| `thought` | Inner voice (italic). |
| `document` | A note, sign or letter being read (monospace). |
| `ooc` | The DM answering out of character (`/dm ...`). |
| `note` | A DM note. |

A sound ("CRACK!") has no bubble: it's one big word in `bubbles.name`'s colour.

`shapes` maps a kind, or `"default"`, to a shape:

```json
"shapes": {
  "default": {"padding": [20, 12], "layers": [ ...layers, drawn first to last... ]},
  "shout":   {"padding": [32, 24], "layers": [ ... ]}
}
```

- `padding` is the space between the bubble's edge and its text. It's
  `[horizontal, vertical]` or `[left, top, right, bottom]`. Give decorations
  room: a stained-glass band 8 px thick needs a padding above 8.
- `layers` are painted in order, like layers in an image editor. A **fill**
  usually comes first, then textures, then the **edge** and decorations on
  top.

**Which shape a bubble gets.** Take a whispered line by a character:
1. `shapes.whisper`, if the theme has it.
2. Otherwise, a shout uses the built-in spiky burst, in the theme's colours.
3. Otherwise, the speaker's shape (`shapes.npc` or `shapes.narration`),
   then `shapes.default`, then a plain rounded rectangle.
4. A thought that has no shape of its own gets that shape plus a dotted edge.

So a theme only needs `default`. Add other kinds only where they should
look different. The `elemental` theme gives every kind its own element.

**Which colours.** A bubble takes its colours from `bubbles.<its delivery>`
(whisper, shout, ...), or else from `bubbles.narration` or `bubbles.npc`.

## Layer reference

Every layer is `{"type": ..., ...}`. All parameters are optional; the
defaults are shown. Sizes are in pixels.

### Outlines

`fill` and `edge` draw an **outline**: `"outline": {"shape": ..., "inset": 0}`.
`inset` shrinks it: one number, or `[left, top, right, bottom]` (leave room
for a tail at the bottom, for instance).

| `shape` | Parameters | Looks like |
|---|---|---|
| `rect` | `jitter: 0` (a few px gives a hand-cut edge) | A rectangle. |
| `rounded` | `radius: 12` | Rounded corners (phone chat). |
| `chamfer` | `cut: 10`, `corners: [1,1,1,1]` (top-left, top-right, bottom-right, bottom-left; 0 = square) | Cut corners (sci-fi panels). |
| `burst` | `step: 26`, `spike: [7, 4]`, `jitter: 0` | Spiky all round (shouts). |
| `torn` | `depth: 6` | Ripped top and bottom edges. |
| `facets` | `min: 5`, `max: 11` | A chipped stone slab with random corners. |

### Bubble layers

| `type` | Parameters | What it draws |
|---|---|---|
| `fill` | `outline`, `color: "@bg"` | The outline, filled. |
| `edge` | `outline`, `line: "solid"`, `color: "@border"`, `width: 1.5`, `offset: [0, 0]` | The outline's line. Lines: `solid`; `double` (`gap: 3`); `sketch`, hand-drawn (`jitter: 1.3`, `overshoot: 4`, `passes: 2`); `dotted` (`step: 7`, `radius: 1.4`); `glow` (`layers: 3`). A colour plus an `offset` gives a glitch double. |
| `shadow` | `offset: [4, 4]`, `color: "#00000059"` | A hard drop shadow. Put it first. |
| `texture` | `kind`, `inset: 2`, `color: "#00000014"`, `count: 10`, `size: [2, 9]` | Kinds: `scanlines` (`spacing: 4`), `stains`, `age_spots`, `speckles` (dots of random size), `scratches`, `veins` (marble). |
| `band` | `kind`, `inset: 1`, `height: 8`, `color: "@border"` | Kinds: `meander` (a Greek key, top and bottom); `hazard` (stripes along the top, `color2: "#1a1610"`); `panes` (stained glass all round: `colors: "glass"`, a palette list, plus `lead: "#1a1210"` and `step: 30`). |
| `waves` | `inset: 3`, `amplitude: 2.6`, `wavelength: 14`, `layers: 2`, `width: 1.8`, `color: "@border"` | Wavy lines along the top and bottom. |
| `rope` | `inset: 4`, `width: 4`, `twist: 5`, `color: "@border"` | A twisted-rope frame. |
| `brush` | `inset: 0`, `passes: 4`, `width: 3.4`, `color: "@border"` | Dry ink-brush strokes along the top and bottom. |
| `scallop` | `inset: 6`, `step: 18`, `radius: 8`, `color: "@bg"`, `edge_color: "@border"`, `edge_width: 1.5` | A cloud-shaped bubble, filled and edged (use it instead of `fill`). |
| `decor` | `kind`, `inset: 0`, `color: "@border"`, `size: 3` | One decoration. See below. |

**`decor` kinds:**

| `kind` | Extra | Draws |
|---|---|---|
| `rivets` | `size` | A rivet in each corner. |
| `nails` | `size` | Two nails at the top. |
| `seal` | `size`, `color2` | A square seal stamp, bottom right. |
| `sparkles` | `count: 3`, `size` | Small stars along the top. |
| `stain` | | A blot near the right. |
| `drip` | | A blot that runs down. |
| `flames` | `size`, `color2: "#ffd23d"` | Flames licking along the top. |
| `swirls` | | Wind spirals in two corners. |
| `ripples` | | Ripples on the left side. |
| `scroll_ends` | | Rolled paper edges, top and bottom. |
| `rule` | | A typewriter margin line on the left. |
| `header_bar` | `from: 10`, `size` | A bar across the top. |
| `crack` | | A crack running down. |
| `frame` | `color2: "#ffffff2e"` | An inner double frame. |
| `notch` | | A short tick on the left edge. |
| `tail` | `side: "auto"` (or `"left"`, `"right"`) | A chat-bubble tail at the bottom: on the right for the player, on the left for everyone else. |

Hand-drawn wobble, stains and the like are random, but each bubble always
draws the same way: the randomness is seeded by its text.

## Window background reference

```json
"background": {"color": "#1a1626", "seed": 7, "layers": [
  {"type": "stars", "count": 120, "color": "#ffffff"},
  {"type": "vignette"}
]}
```

Every layer takes `color` (`"#ffffff"` by default, `"$name"` allowed),
`alpha` (0.3) and, where it makes sense, `count` (50).

| `type` | Parameters | Draws |
|---|---|---|
| `scanlines` | `spacing: 3` | Horizontal lines. |
| `grid` | `spacing: 80`, `vertical: true`, `horizontal: true` | A grid (a chart, a blueprint). |
| `grain` | `count`, `alpha_range: [0.3, 0.9]` | Film grain or paper fibre. |
| `vignette` | `strength: 0.035` | Darkened edges. Add it twice for more. |
| `glow_spots` | `count`, `colors` (a list or `"$name"`), `radius: 260`, `alpha: 0.03`, `step: 0.012` | Soft round glows (bokeh, fog, light through glass). |
| `corner_glows` | `colors: {"top_left", "top_right", "bottom_left", "bottom_right"}`, `radius: 420` | A glow from each corner you name. |
| `perspective_grid` | `horizon: 0.55`, `sky: "#0d001f"`, `sky_alpha: 0.4` | A retro neon floor grid. |
| `planks` | `min: 60`, `max: 90` | Wooden planks. |
| `scratches` | `count` | Short scratches (metal). |
| `spots` | `count`, `size: [10, 40]` | Round blotches (rust, damp). |
| `mountains` | `layers: 3` | Ink-wash mountain ridges. |
| `stars` | `count`, `size: [0.6, 2.2]` | Stars. |
| `constellations` | `count` | Stars joined by lines. |
| `compass` | `x: 0.9`, `y: 0.82` (a fraction of the window) | A compass rose. |
| `embers` | `count`, `area: [0.6, 0.7]` (the share of the window from the top-left) | Floating sparks. |

## Fonts

Fonts live in `game/themes/fonts/`. A theme names them by file name:

```json
"fonts": {"body": "CrimsonPro.ttf", "italic": "CrimsonPro-Italic.ttf",
          "title": "CinzelDecorative-Regular.ttf", "mono": "ShareTechMono-Regular.ttf"}
```

`title` is used for sounds ("CRACK!") and `mono` for documents. To add a
font, copy its `.ttf` or `.otf` here **with its licence file** (the fonts
here are SIL Open Font License or Apache 2.0) and open the project in Godot
once, so it gets imported. A wiki's theme can only use fonts that are in
this folder.

## Recipes

**A phone chat** (rounded, with a tail; `contemporary.json` is the full version):
```json
"default": {"padding": [20, 12, 20, 18], "layers": [
  {"type": "fill", "outline": {"shape": "rounded", "radius": 18, "inset": [0, 0, 0, 6]}},
  {"type": "decor", "kind": "tail", "inset": [0, 0, 0, 6], "color": "@bg"}]}
```

**Old parchment and ink** (`medieval.json`):
```json
"default": {"padding": [26, 18], "layers": [
  {"type": "fill", "outline": {"inset": 1}},
  {"type": "texture", "kind": "stains", "count": 14, "size": [2, 9], "color": "#5a381a0d"},
  {"type": "edge", "outline": {"inset": 2}, "line": "sketch", "width": 1.8, "overshoot": 5}]}
```

**A frozen stone slab** (new: facets, frost speckles and an icy double edge):
```json
"default": {"padding": [26, 18], "layers": [
  {"type": "fill", "outline": {"shape": "facets", "inset": 2}},
  {"type": "texture", "kind": "speckles", "count": 12, "size": [0.8, 2], "color": "#ffffff88"},
  {"type": "edge", "outline": {"shape": "facets", "inset": 2}, "line": "double", "gap": 3}]}
```

**A glowing control panel** (`scifi.json`):
```json
"default": {"padding": [20, 12], "layers": [
  {"type": "fill", "outline": {"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}},
  {"type": "texture", "kind": "scanlines", "color": "#ffffff06"},
  {"type": "edge", "outline": {"shape": "chamfer", "cut": 10, "corners": [1, 0, 1, 0]}, "line": "glow", "width": 1.4}]}
```

`tools/convert_v1_to_layers.py` builds all 14 built-in looks from these
primitives, side by side, which makes it a good place to see how each
effect is put together.

## Checking and previewing

```
python poc/theme_schema.py my_theme.json          # what's wrong, if anything
python poc/theme_schema.py my_theme.json --fix    # ...and write the cleaned version back

Godot --path game -- --theme-file=my_theme.json --demo-bubbles=shot.png   # every bubble kind
Godot --path game -- --theme=<built-in> --demo-bubbles=shot.png
Godot --path game -- --demo-themes=<folder>                               # every built-in, two shots each
Godot --path game -- --theme-file=my_theme.json --config=<launcher.json>  # play with it
```

The checker drops unknown keys, layer types and kinds, colours that aren't
colours, and fonts that aren't in `fonts/`. The game would quietly ignore
all of those, so this is how you find typos. It also fixes unreadable text.
When the Creator saves a style, it runs the same checks. To see the style
before saving it, set `ADM_GODOT` to the Godot executable, and the Creator
will render a preview.

`poc/evals/probe_theme.py` checks that every built-in theme passes the
checker, and that the checker's list of layer types matches exactly what
`style_painter.gd` and `backdrop.gd` can draw.

## What a theme can't change

These belong to the game itself, not to how it looks:

- the reveal speed of each kind;
- the shake on a shout and the tremble on fear;
- which kinds are italic, bold or monospace;
- the relative text sizes;
- reduced motion.

A new kind of drawing, such as a new `decor` or a new outline shape, is a
small addition to `game/style_painter.gd` (or `backdrop.gd` for the window).
When you add one, also add it to the lists in `poc/theme_schema.py` and to
this file. The probe will fail until all three agree.
