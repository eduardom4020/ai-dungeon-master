# Milestone 1, phase 4: dockable panels and glossary links (4 Dec 2026)

**Goal** (plan, section 6, step 4):
- the docking system;
- the Glossary, Timeline, What I know, Notes and Here and now panels;
- what the character knows versus what the player knows, with the Secrets-leak test;
- glossary shortcuts (asked for by the user, 4 Dec 2026): speakers' names and the names, places, important items and lore in the bubbles open their Glossary entry.

## TL;DR

- **Five panels around the chat, docked VS Code style** (`game/dock.gd`).
  - Drag a panel's tab to move it:
    - onto the left, right or bottom edge to dock it there;
    - onto another panel to stack them as tabs;
    - anywhere else to float it.
  - The drop zones light up during the drag.
  - Panels open and close from the top bar; a closed panel comes back where it was.
  - The layout is saved per player.
  - Default layout: Here and now, Glossary and Timeline as tabs on the right, with Notes below. What I know (a graph, which needs room) opens floating.
- **The panels show only what the character knows.** That rule decided the design: the wiki is the DM's book. Leaving out the Secrets sections isn't enough, because ordinary pages give the plot away too (Vexin's page says he leads the smugglers). So the panels are built from:
  - what the character saw and heard in play;
  - the world's common knowledge: pages marked `common: yes`, the player character's own page and the pages it links to, and the canon's time, society, economy and technology.

  A name stays hidden until it is said: the stranger is "the man in the black coat", in the Glossary and above his bubbles, until he says he's Vexin.
- **Two levels of knowledge, plus "neither".** Answers to `/dm` questions are the player's knowledge, not the character's. They appear only when the player turns on "Also what only I know", drawn dimmed and dashed.
- **Glossary links in the bubbles.**
  - Names, places, important things (those with a wiki page, or carried) and lore get a discreet underline. Clicking one opens the Glossary on that entry: where it's docked, or floating if it was closed.
  - Hovering shows the entry's one-line summary.
  - Only the first mention in each message is linked, and only names the character has heard.
  - Speakers' names above their bubbles are links too.
  - The underline is set by the theme (a new `links` key: dotted, solid or none; colour; strength).
- **The Secrets-leak test passes**, both on a scripted session through the real service code (35 checks) and on the sessions played with the model.
- **Tested through the real window with the model:**
  - Ashwick: 5 turns, including a `/dm` question, with every UI check passing.
  - Ledger of Fog (the contemporary theme, with the Creator's character looks): 4 turns, including a `/dm` question, then the session resumed for one more turn. Every UI check passed.
  - Each turn, the panels' knowledge arrived, every link had a Glossary entry, and clicking one opened it.
  - Turn times are unchanged: the knowledge work runs after the sentences, so first text doesn't wait for it.
- **A phase 3 bug found and fixed on the way.** A `/dm` turn was saved without its "/dm", so a resumed session showed old `/dm` answers as ordinary narration. Played turns now carry an out-of-character mark, and those answers come back as `/dm` cards.

## What the character knows (`poc/knowledge.py`)

Everything is stored on the world graph's nodes, so it's saved with the session:

| On a node | Meaning |
|---|---|
| `known` | `common`, `character` or `player`; it only ever rises. |
| `known_names` | The names actually heard, each with its level. |
| `seen` | The last 8 sentences that mentioned it (clock, place, text). They become the entry's "What you saw and heard". |
| `met_at` | Where the character last saw a person or a thing. |
| `with` | What it was mentioned together with: an edge in What I know. |

- **Marking.**
  - Every sentence the service sends is read for mentions: names, aliases, and parts of a character's name ("Grimbold").
  - Generic aliases such as "the mill" or "the gang" are ignored. They would link half the story.
  - A character who speaks has been met, even before their name is said.
  - The DM's tracker runs after the narration and may create who or what it mentioned (a new NPC). Those sentences get their links after the turn, through a new `links` message.
  - A session saved before phase 4 is caught up from its played turns.
- **Never shown:**
  - the wiki's text, except the lead section of a common-knowledge page;
  - facts invented by the DM's worldbuilder;
  - the wiki's own links between pages. They would show who is tied to whom. What I know draws only ties seen in play: "seen at", "travelling with", "carries", "mentioned together".
- **Text written by the game.** The timeline log ("Kael met Vexin") is redacted: names not heard yet become the names the character knows, or "someone" / "a place".

## The protocol

- `sentence` gains:
  - `label`: the speaker's name as the character knows it;
  - `entry`: the speaker's Glossary entry;
  - `links`: `[{start, end, entry}]`.
- History items carry the same.
- New messages from the service:
  - `knowledge`: everything the panels show (`here`, `glossary`, `timeline`, `graph`, `labels`). It's sent on opening, after every turn, and as soon as a sentence makes something new known, so a link always has its entry.
  - `links`: late links for one sentence.
- New message from the client: `notes`. The player's notes are saved as `notes.md` in the session folder and sent back on resume.

## Tests

- **`poc/evals/probe_knowledge.py`** (no model; 35 checks, all OK).
  - **Setup.** A copy of Ashwick with a hidden character named only in a Secrets section. A session is played through the real `service.Game`: the opening, a stranger who speaks before his name is said, a character the tracker creates after the narration, a scene prop, a `/dm` question, notes, and a resume.
  - **What it checks:**
    - what's linked, and when;
    - the names above the bubbles;
    - first mention only;
    - late links;
    - player-level knowledge;
    - the graph's edges;
    - notes;
    - resume.
  - **The leak test.** Nothing hidden may appear in anything the panels, names or links show:
    - any Secrets sentence;
    - "red heron";
    - the hidden character;
    - the DM-side page texts;
    - the worldbuilder's fact;
    - "Vexin" before it's said.
- **`poc/evals/leak_check.py <world>/<session>`**, on a session played with the model. It checks three things:
  - no Secrets sentence and no worldbuilder fact appears;
  - every name shown at the character's level was said in the story the character heard;
  - every name at the player's level was said there or in a `/dm` answer.

  - Ashwick (5 turns): all OK, 14 entries. Captain Mira Hale and the Watch were named only in the `/dm` answer, so they're player-level.
  - Ledger of Fog (4 turns): all OK, 12 entries. These include the canon's four common-knowledge entries and the Ledger, as lore.
- **The client, `--demo-panels=<dir> --replay=<messages.json>`** (no model; 12 checks, all OK). It replays the probe's session and checks that:
  - the default layout is right;
  - the links are in the bubble's text;
  - clicking a link, or a speaker's name, opens the Glossary on that entry;
  - a closed Glossary opens floating;
  - docking works on the left and bottom edges and as a tab;
  - a real mouse drag and drop works;
  - the layout is saved and restored;
  - a panel closed from the top bar reopens where it was.

  Screenshots in medieval, romance and cyberpunk.
  - One limit: on Windows, a drop lands under the PC's real cursor. So the mouse-drag check accepts wherever that is, rather than where the simulated drag ended.
- **`--ui-test` in real play** now also checks, each turn:
  - that the panels' knowledge arrived;
  - that every link has a Glossary entry;
  - that clicking one opens it.
- **`probe_theme.py`:** the `links` and `panels` keys (the checker drops bad values and fixes unreadable panel text), and all 15 built-in themes clean.
- **`probe_world_state.py`:** still all OK (the new `ooc` mark on turns).

## Found and fixed while testing

- **Panel headings were unreadable on light themes.** The name colour is made for a dark window. Headings and faint text are now checked against the panel and fall back to the accent or the text colour.
- **What I know drew part of the graph off-panel.** Knowledge tied to nothing (the town, the war) drifted away. Such nodes now have a light pull toward the character, and the graph fits itself to the panel until the player pans or zooms.
- **Floating panels were slightly see-through** over the story. They're now opaque, with a shadow.
- **Scene props got underlined.** The DM's tracker notes props such as "the bar" and "the hearth" as things. They stay in the Glossary's Things, but only things with a wiki page, or that the character carries, are links and nodes in the graph.
- **The `/dm` mark on saved turns** (above).

## Modern buttons and graph (asked for by the user, 4 Dec 2026)

**Buttons, in every theme** (`game/layer_box.gd`, `ThemePack.button_box`).
- They looked like Windows 97: square, flat and boxy. They are now rounded (radius 10), with no shadow, a faint gradient fill and a soft gradient border. Hovered, pressed and disabled states come from the theme's colours.
- **They can be styled like the bubbles.** A theme's `buttons` key takes the same layers, SVG included, for every state or per state.
  - A new StyleBox, `LayerBox`, draws them with `StylePainter`, through `RidCanvas`: a StyleBox has only a canvas RID to draw on.
  - Fills and edges gained gradients (`color2`), for buttons and bubbles.
- **Romance draws its buttons from an SVG** (`romance/button.svg`): a soft shine, a gold-to-rose border and an inner rule, 9-sliced.
- **The checker** validates `buttons`: radius, padding, and the layers of every state.
- **Also modernised:**
  - the input box, always rounded;
  - the panels, radius 12 with a softer border;
  - thin rounded scroll bars;
  - check boxes drawn from SVG in the theme's colours, rounded and filled with the accent when on.

**What I know, redrawn after d3-force** (`game/panels/knowledge_graph.gd`). It follows the guidance in our data-visualisation checklist.
- **The layout** is a force simulation like d3's:
  - links pull to a set length;
  - every node pushes the others, up to a distance;
  - a collision force leaves room for each node's label;
  - a gentle pull to the centre keeps unconnected knowledge nearby.

  It cools down and stops. Dragging a node reheats it, and new nodes grow in next to what they're tied to.
- **Nodes:**
  - sized by how connected they are;
  - each kind has a colour and a shape;
  - a 2 px ring in the panel's colour separates nodes from the edges;
  - what only the player knows is hollow, with dashed edges;
  - the Glossary's open entry is ringed in the accent.
- **Colour.**
  - People, places and things take the first three slots of a colour-blind-checked palette, a light or dark step to suit the panel.
  - The validator passed all pairs of both sets, on a parchment panel and on dark ones. Orange and green sit under 3:1 on light panels, so every node keeps a visible label and a shape.
  - Lore and groups use the panel's ink; "you" uses the theme's accent.
- **Reading it:**
  - Hovering a node brings it and its neighbours forward and fades the rest, and a card lists how they're tied ("seen at · The Red Griffin tavern").
  - A legend shows each kind's count.
  - A faint dot grid, as on modern canvases.
  - The view frames itself smoothly until the player zooms or pans. Small icon buttons in the graph's bottom-right corner, each with a tooltip: fit and rearrange, then zoom in and zoom out at the bottom.
- **Theme-adapted:** the panel's own surface, ink, font and accent. A theme can give its own three colours (`panels.graph`).

**Checked:**
- `--demo-themes`: a row of buttons in each state, in all 15 themes;
- `--demo-panels`: still 12/12, with the graph and its hover card in medieval, romance and cyberpunk;
- `probe_theme.py`: all OK, with the new `buttons` checks.

## The floating prompt (asked for by the user, 4 Dec 2026)

The input is now a prompt like a modern AI chat's (`game/prompt_box.gd`):
- **The box:** it floats at the bottom centre of the chat column, rounded, with a soft shadow and a round send button in the accent.
- **Typing:**
  - It starts compact and widens to follow the text, up to the column's margins.
  - Past that, or after a line break (Shift+Enter), it grows taller like a text area, up to 8 lines, then scrolls.
  - Enter sends.
- **The send animation** (`game/prompt_flight.gd`, 0.8 s):
  - the box shrinks into a circle at the bottom centre while its text fades, and an accent ring sweeps round it;
  - the circle arcs up into the chat and opens into the player's new bubble, which fades in as the flight lands;
  - the emptied prompt fades back in at the end.

  `--reduced-motion` skips it.
- **Themes** can draw it with the `prompt` key: layers or SVG, and a focus state. The checker validates it.

**Checked with `--demo-prompt`** (10 checks, all OK, in medieval and cyberpunk):
- empty is compact and centred;
- short text stays compact;
- longer text widens on one line;
- past the margins it's full width, then taller;
- Shift+Enter adds a line and the box grows;
- a short line with a break becomes a full-width text area;
- Enter sends and empties it;
- the flight runs and lands as the player's bubble, fully shown;
- the prompt is compact again.

Screenshots were taken at four moments of the flight.

## Not done, or later

- Floating panels are drawn inside the game window, not as separate OS windows (Godot `Window` nodes). This works the same everywhere and in full screen, and a drag can go between docked and floating. Separate windows could come later.
- The Timeline is the vertical list; the plan's optional small time-series view isn't built.
- The Settings panel (suggestions, effects, text speed, plain font, reduced motion, volumes) belongs with phase 5's accessibility settings.
- Not looked into yet, from phase 3: the DM's refusal note with an empty player name.
