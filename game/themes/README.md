# Making your own style

Everything the game window looks like comes from a theme file: the window
background, every speech bubble, the fonts, the buttons and the input box.
A theme is plain JSON. The game reads it and draws what it describes. No
theme is written into the code, so you can make a completely new look
without touching any GDScript.

The 15 built-in themes in this folder (`scifi.json`, `medieval.json`, ...)
use the same format as yours will, so they're the best examples to learn from.

There are two ways to draw, and a theme can mix them:
- **layers**: built-in shapes, lines, textures and decorations, set up in
  the JSON. They give hand-drawn variation: every bubble's wobble and stains
  are slightly different.
- **SVG artwork**: your own drawing, made in Inkscape, Figma or
  Illustrator. It's stretched to fit each bubble and recoloured to the
  theme. Anything you can draw, you can use. The `romance` theme (letters
  and wax seals) is drawn entirely this way.

- [Quick start](#quick-start)
- [Where a theme comes from](#where-a-theme-comes-from)
- [The file, top to bottom](#the-file-top-to-bottom)
- [Colours](#colours)
- [Bubbles: kinds, shapes and layers](#bubbles-kinds-shapes-and-layers)
- [Layer reference](#layer-reference)
- [SVG artwork](#svg-artwork)
- [Characters and groups with a look of their own](#characters-and-groups-with-a-look-of-their-own)
- [How the text arrives](#how-the-text-arrives)
- [Buttons](#buttons)
- [The side panels and the glossary links](#the-side-panels-and-the-glossary-links)
- [Window background reference](#window-background-reference)
- [Fonts](#fonts)
- [Recipes](#recipes)
- [Checking and previewing](#checking-and-previewing)
- [What a theme can't change](#what-a-theme-cant-change)

## Quick start

The quickest way is to let the Creator do it. When a world is created
(`python poc/create_session.py ...`), or later with
`python poc/create_session.py --style <world id>`, it shows the theme that
matches the world's genre and offers five options:

- **keep** it;
- **pick another built-in theme**;
- **change colours**: the window, the narration bubble and the accent;
- **describe your own style** in words, such as "a candle-lit monastery
  library, dark oak, vellum, gold leaf". The model picks the colours and
  decides which built-in themes to borrow the bubble shapes, window pattern
  and lettering from;
- **use your own SVG drawing** as the bubble frame. The Creator copies it
  into the world's `wiki/art/` and guesses which of its colours are the
  paper and the line, so they can follow each bubble kind's colours. It
  also suggests how much of each corner keeps its shape. You confirm each
  guess.

The result is checked and saved as the world's `wiki/theme.json`.

Then it offers to give **characters**, or **groups of characters**, a look
of their own (see [below](#characters-and-groups-with-a-look-of-their-own)).
`--style <world id>` runs both steps again on an existing world.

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
| `reveal` | How text arrives: `{"style": "ink"}`. See [How the text arrives](#how-the-text-arrives). |
| `prompt` | How the floating prompt is drawn: `radius`, `layers`, `focus`. Optional: see [Buttons](#buttons). |
| `buttons` | How buttons are drawn: layers, SVG included, like the bubbles. Optional: see [Buttons](#buttons). |
| `panels` | The side panels' colours: `bg`, `border`, `text`, `title`. Optional: see [below](#the-side-panels-and-the-glossary-links). |
| `links` | How glossary links look in the bubbles: `line`, `color`, `alpha`. Optional: see [below](#the-side-panels-and-the-glossary-links). |

## Colours

Anywhere a layer takes a colour (`color`, `color2`, `edge_color`, `lead`,
`sky`), you can write any of these:

| Write | Means |
|---|---|
| `"#rrggbb"`, `"#rrggbbaa"` | A colour; the last pair is opacity. |
| `"@bg"`, `"@border"`, `"@text"` | This bubble kind's colours, from `bubbles`. One shape can then serve every kind, each in its own colours. |
| `"@accent"`, `"@muted"` | The theme's general colours. |
| `"$name"` | A colour from your `palette`. |
| `"@window"` | The window's background colour (in SVG artwork). |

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
| `svg` | `file`, and `slice` or `place` | Your own drawing. See [SVG artwork](#svg-artwork). |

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

## SVG artwork

```json
{"type": "svg", "file": "romance/paper.svg", "slice": 24, "edges": "tile",
 "recolor": {"#f6ecdf": "@bg", "#b08d57": "@border"}}
```

**Where the file is.** `file` is a path relative to:
- your `theme.json` (a world's wiki: put the drawings in `wiki/art/` next
  to it);
- or `game/themes/`, for the built-in themes' artwork, so any theme can
  reuse `romance/seal.svg`.

Paths can't leave those folders (no `..`). When a world opens, the service
sends the wiki's SVGs to the game along with the theme.

For artwork added to `game/themes/` itself, put a `<name>.svg.import` file
next to the SVG containing:

```
[remap]

importer="keep"
```

This keeps Godot from turning the SVG into a texture: the game reads the
SVG's text to recolour it, and an exported game must include the file as
is. `tools/make_romance_svgs.py` writes these files for its drawings. A
wiki's SVGs don't need one.

**Fitting a frame to any bubble (9-slice).** Bubbles grow with their text,
so a frame is cut into nine parts:

```
 ┌────┬──────────────┬────┐
 │ TL │     top      │ TR │   the four corners keep their size;
 ├────┼──────────────┼────┤   the sides and the middle stretch,
 │left│    middle    │right│  or repeat ("edges": "tile")
 ├────┼──────────────┼────┤
 │ BL │    bottom    │ BR │
 └────┴──────────────┴────┘
```

| Parameter | Meaning |
|---|---|
| `slice: 16` | How far in from each edge the corners reach, in the drawing's own pixels. One number, or `[left, top, right, bottom]`. |
| `edges: "stretch"` | How the sides and middle fill the space: `stretch`, `tile` (repeat, cutting off the last copy) or `tile_fit` (repeat, squeezed to a whole number of copies). |
| `inset: 0` | Shrinks the area the frame covers. |

To draw a frame that works well:
- **Put corner details inside the corners.** A flourish or halftone dot that
  crosses a slice line, even by half a pixel, gets smeared along the whole side.
- **Keep the sides plain if they stretch.** A plain line, a flat colour, or a
  gradient across the side (not along it) stretches cleanly.
- **Patterned sides should repeat exactly.** A deckled edge, a rope or a
  chain needs `"edges": "tile"`, and the pattern's period must divide the
  middle's length. `tools/make_romance_svgs.py` shows how: the paper is 96 px,
  the slice 24, the middle 48, and the waves 16.
- **Leave room for the text.** Make the shape's `padding` at least the
  frame's border width. The corners' size alone isn't enough, since a corner
  can be mostly empty.
- **Give the SVG a size:** `width` and `height`, or a `viewBox`.

**Placing a drawing** (a seal, a stamp, a star) instead of stretching it:

```json
{"type": "svg", "file": "romance/seal.svg", "place": "bottom_right", "size": [34, 34], "offset": [-8, -5]}
```

`place` is one of `top_left`, `top`, `top_right`, `left`, `center`,
`right`, `bottom_left`, `bottom` or `bottom_right`. `size` defaults to the
drawing's own size. `"mirror_for_player": true` flips it, and swaps left
and right, on the player's bubbles. That's useful for a tail.

**Colours.** One drawing can serve every bubble kind, each in its own colours:

- **`recolor`** maps the colours you drew with to theme colours:
  `{"#f6ecdf": "@bg", "#b08d57": "@border", "#9b1b30": "$wax"}`. Draw with
  real colours in your editor, then map them here. Write them as
  `#rrggbb`. The checker warns about a mapped colour the drawing doesn't use.
- **Tokens** written straight into the SVG work too: `fill="@bg"`,
  `stroke="$wax"`. Editors won't show those colours, though, so `recolor`
  is easier to work with.
- **Opacity** belongs in the SVG (`opacity`, `fill-opacity`) or in the
  layer's `alpha`. Whisper bubbles fade it like everything else; set
  `"fade": false` to stop that.
- **`scale`** draws the SVG bigger or smaller before it's used. Use it to
  make a small drawing sharper on large bubbles.

The game draws each recoloured SVG once and reuses it, so artwork costs
nothing per bubble.

## Characters and groups with a look of their own

One character's lines, or every member of a group, can have bubbles of
their own: their colours, their name colour, and if you like their own
shape. A theme holds them in `speakers` (one character, by name) and
`groups`:

```json
"speakers": {
  "Tomás Ilabaca": {"label": "Old harbour man",
                    "colors": {"bg": "#2a5c4d", "border": "#cd7f32", "text": "#f0e68c"},
                    "name": "#e8c25a",
                    "shape": {"padding": [26, 18], "layers": [ ...any layers, SVG too... ]}}
},
"groups": {
  "the city watch": {"match": "guard|watch|police|officer", "members": ["Rook"],
                     "colors": {"bg": "#1d2a44", "border": "#7fb2ff", "text": "#e6efff"}, "name": "#9cc4ff"}
}
```

| Key | Meaning |
|---|---|
| `colors` | Their bubbles' `bg`, `border` and `text`, over the theme's character colours. |
| `name` | The colour of their name above their bubbles (it sits on the window background). |
| `shape` | Their own `padding` and `layers`, the same as a theme's `shapes`. Leave it out to keep the theme's shape in their colours. |
| `match` (groups) | Words (a regular expression) looked for in a character's name and description. **Characters who don't exist yet join when they appear**, including ones the DM creates in play. |
| `members` (groups) | Characters in the group by name. |
| `label`, `note`, `made_by` | Labels for people: what the look is, why, and who made it (`creator` or `dm`). |

**Which lines use them.** Their ordinary lines, whispers and thoughts get
their look. A shout keeps the theme's burst, and a document the theme's
paper, both in their colours. A character's own look wins over their
group's. Names are matched without regard to case, and through the
character's aliases.

**The DM's stylist.** When the DM brings a new character into the story,
a separate agent, the *stylist*, looks at them after the turn:

- If the group words already match the character, they join that group,
  and the stylist isn't asked.
- Someone the DM barely described (met in passing) is left alone.
- Otherwise the stylist decides, from who they are:
  - an antagonist, a leader, a mentor or ally likely to return, a
    supernatural being → **a look of their own**. It's designed to stand
    out from the other speakers while fitting the world. It borrows a
    built-in theme's bubble shape and uses colours of its own.
  - a member of an existing group (a sergeant of the patrol, for "the city
    watch") → **that group's look**;
  - anyone else → the usual look.

Their bubbles already on screen change at once. The look is saved with the
session (`speaker_styles.json`, next to its `state.json`), so a resumed
session keeps it. It never changes the world: the next session starts from
the world's own looks.

The stylist runs on its own thread after the turn. The player can read
and type meanwhile. If they send their next move before it finishes, the
turn waits for it, for up to `ADM_STYLIST_WAIT_S` (20) seconds. It usually
takes 1 to 3 seconds. Settings:
- `ADM_STYLIST=0` turns the stylist off;
- `ADM_STYLIST_MAX` caps the looks it creates in one session (6).

**Preview:** `Godot --path game -- --theme-file=<theme.json> --demo-speakers=shot.png`
shows the theme's first character and group, and a restyle like the
stylist's. Without `speakers` or `groups`, it uses samples.

## How the text arrives

Each sentence is revealed letter by letter, at its delivery's pace:
whispers are slow and shouts fast. **How** the letters arrive is the
theme's choice:

```json
"reveal": {"style": "typewriter"}
```

| Style | What it looks like | Built-ins |
|---|---|---|
| `fade` | Letters fade in. The default. | (a theme without `reveal`) |
| `typewriter` | Letters typed in, the newest bright and flickering, a cursor blinking ahead (a block, or `_` if the font has no block) in the accent. | scifi, noir, post-apocalyptic |
| `subtitle` | Words fade in and rise a little, like film subtitles. | contemporary, fairy tale, elemental |
| `ink` | Letters drawn in: they darken from faint ink and weave into place. | medieval, victorian, romance, east-asian, nautical, mythic, western |
| `glitch` | The newest letters scramble through symbols in the accent before they settle. | cyberpunk |
| `emerge` | Letters rise out of the bubble's own dark, trembling, then still. | horror |
| `plain` | Letters simply appear. | (what "Effects: off" uses) |

The player's settings come first:
- **reduced motion** makes every reveal a simple `fade`;
- **effects off** makes it `plain`;
- **effects subtle** halves the motion.

Glossary links get their underline only once the sentence is all there,
so no line runs ahead of the letters. `--demo-reveal=<dir>` films each
style mid-sentence.

## Buttons

Every theme's buttons look soft and modern with no work: rounded corners
(radius 10), no shadow, a faint top-to-bottom gradient in the fill and a
soft gradient border. Their colours come from `controls`:
- **hovered:** the border leans to the accent;
- **pressed** (or a toggled panel button): an accent tint and an accent border;
- **disabled:** faded toward the window.

To draw them yourself, give `buttons` layers, exactly as in a bubble's
`shapes`. Every layer type works, SVG included:

```json
"buttons": {
  "radius": 14,
  "padding": [16, 7],
  "layers": [{"type": "svg", "file": "romance/button.svg", "slice": 15}]
}
```

| Key | Meaning |
|---|---|
| `radius` | The corner radius of the default look, and of the focus ring (0 to 40; 10). |
| `padding` | Space around the text, `[h, v]` or `[left, top, right, bottom]` (`[14, 7]`). |
| `layers` | The layers, for every state. |
| `hover`, `pressed`, `disabled`, `focus` | `{"layers": [...]}` for one state only. `focus` is drawn over the button when it has the keyboard; by default it's a thin accent ring. |

**One list of layers is usually enough.** In a button's layers (and its
SVG), `@bg`, `@border`, `@text` and `@accent` are the colours of the state
being drawn, so the same layers already look different when hovered,
pressed or disabled.

**Gradients**, for buttons and bubbles alike: a `fill`, or a `solid` or
`glow` `edge`, with `color2` goes from `color` at the top to `color2` at the
bottom. `alpha2` and `lighten2` adjust the second colour. The default
button is:

```json
[{"type": "fill", "outline": {"shape": "rounded", "radius": 10},
  "color": "@bg", "lighten": 0.04, "color2": "@bg", "lighten2": -0.03},
 {"type": "edge", "outline": {"shape": "rounded", "radius": 10, "inset": 0.5},
  "color": "@border", "lighten": 0.18, "color2": "@border", "alpha2": 0.35, "width": 1.2}]
```

Romance draws its buttons from `romance/button.svg`: paper with a soft
shine, a gold-to-rose gradient border and a fine inner rule, 9-sliced so
the corners keep their curve. The bubble demo
(`--demo-bubbles`/`--demo-themes`) shows a row of buttons in each state.

**The prompt.** The player's input floats at the bottom centre of the chat
column, like a modern AI chat's prompt. It has a soft shadow and a round
send button in the accent. By default it uses `controls.input_bg` and a
gradient border that turns to the accent while you type. Its own key
works like `buttons`:

```json
"prompt": {"radius": 22, "layers": [...], "focus": {"layers": [...]}}
```

In its layers, `@bg` is `controls.input_bg`. `radius` (22) is capped at
half the box's height, so a one-line prompt is a pill. Other text boxes
are always rounded too (at least 10, or the theme's `input_radius` if
larger). Scroll bars are thin and rounded, and check boxes
are rounded and filled with the accent when on.

## The side panels and the glossary links

The panels around the chat (Here and now, Glossary, Timeline, What I know,
Notes) follow the theme without any work: their fonts are the theme's, and
their colours come from `controls` and the window. Two optional keys change
them.

**`panels`** sets their colours yourself:

```json
"panels": {"bg": "#f3e6c8", "border": "#8a6a3a", "text": "#2b2116", "title": "#7a2a1a"}
```

| Key | Meaning | Default |
|---|---|---|
| `bg` | The panels' background. | `controls.input_bg`, slightly see-through (floating panels are always solid) |
| `border` | Their outline. | `controls.border` |
| `text` | Their text. | whichever of `controls.text` and the narration's text reads better on `bg` |
| `title` | Headings (a day in the Timeline, a Glossary entry's name). | the speakers' name colour |
| `radius` | The panels' corner radius. | 12 |
| `graph` | Three colours for What I know: people, places, things. | a colour-blind-safe set, stepped for light or dark panels |

Headings and faint text are checked against `bg`. A heading that wouldn't
read moves to the accent, then to the text colour. The checker fixes
unreadable `text` (contrast under 4.5).

**`links`** sets how names, places, things and lore look in the bubbles
when they are glossary links (a click opens the Glossary on them):

```json
"links": {"line": "dotted", "color": "", "alpha": 0.55}
```

| Key | Meaning |
|---|---|
| `line` | `dotted` (the default: a faint dotted underline), `solid` (a thin line), or `none` (only the colour, if you set one). |
| `color` | The linked word's colour: `@accent`, `@muted`, `@text`, a `$palette` name or `#hex`. Leave it out (or `""`) to keep the text's own colour, which is the most discreet. |
| `alpha` | How strong the line is, 0 to 1 (0.55). |

**What I know**, the knowledge graph, is drawn on the panel's own colours:
- edges, labels, the faint dot grid, and lore and groups use the panel's text colour;
- you are drawn in the accent.

People, places and things take three colours that stay distinct for
colour-blind players, a lighter or darker step to suit the panel. Every
kind also has its own shape (a circle, a rounded square, a triangle, a
diamond for lore, a hexagon for groups), so colour is never the only cue.
If you set `panels.graph` to your own three colours, check them with a
colour-blind checker: they must stay apart from each other and readable
on your panel.

Hovering over a link shows the entry's one-line summary. The built-ins:
sci-fi and cyberpunk use a solid line in their accent colour, noir a
fainter dotted one, and the rest use the default.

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
| `svg` | `file`, `mode: "tile"` (or `"stretch"`, `"cover"`, `"place"`), `place`, `size`, `offset`, `scale`, `recolor` | Your own drawing: repeated as wallpaper, stretched or cropped to the window, or placed in a corner. `"@window"` in it is the background colour. |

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

`tools/convert_v1_to_layers.py` builds the first 14 built-in looks from these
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
colours, and fonts that aren't in `fonts/`. For SVG artwork, it also drops
files it can't find or read, and slices bigger than the drawing. The game would quietly ignore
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
