# The Godot client (milestone 1, v0.8.2)

The game window. It:
- starts llama-server and the game service, and stops them when it closes;
- shows the start screen, the setup screen, and the world Creator's cards;
- streams each turn sentence by sentence, in bubbles drawn by the world's theme;
- plays the narrator's voice (Kokoro) as it arrives, and the world's music and sounds (the live mix);
- docks the knowledge panels and shows suggested actions.

The architecture, with a diagram, is in `docs/architecture.md`; the plan in `docs/milestone-1-plan.md`.

## What it needs

| Part | Where | Notes |
|---|---|---|
| Godot 4.7.2 | godotengine.org | the editor binary runs the project directly |
| llama.cpp `llama-server` | github.com/ggml-org/llama.cpp releases | CUDA build for NVIDIA, Vulkan build otherwise |
| Models folder (`ADM_MODELS_DIR`) | see below | not in the repo |
| The game service | `build/dist/service/service.exe` | built from `build/service.spec` (below); in development, `python poc/service.py` works too |
| The sound models (optional) | `scripts/setup-audio.ps1` | ACE-Step 1.5 and MOSS-SoundEffect v2, each in its own Python environment; `launcher.json`'s `ADM_MUSIC_*` and `ADM_SFX_*` point at them |

The models folder holds:
- `ministral-3/<the GGUF>`: Ministral 3 8B, IQ4_XS or Q4_K_M;
- `embed/all-MiniLM-L6-v2/{onnx/model.onnx, tokenizer.json}`;
- `kokoro/{onnx/model_quantized.onnx, tokenizer.json, voices/*.bin}`;
- `moss-sfx-v2/` (optional, the sound-effect model; ACE-Step goes beside the models folder).

## Build the service

Build it in a Python 3.12 venv with `build/requirements-service.txt`. That venv must not have torch, chromadb, sentence-transformers or misaki's `[en]` extra, which is GPL.

```
python -m PyInstaller build/service.spec --noconfirm --distpath build/dist --workpath build/work
```

## Run

Players use `play.bat`, which does all of this (the project README). By hand:

1. Copy `launcher.example.json` to a local file outside the repo (it holds your machine's paths) and fill it in.
2. After a fresh clone, or after adding a script with a `class_name`, import the project once: `Godot_v4.7.2-stable_win64_console.exe --headless --path game --import`. Godot keeps the list of script classes in `game/.godot`, which isn't in git, and `main.gd` won't load without it.
3. Run:

```
Godot_v4.7.2-stable_win64.exe --path game -- --config=<launcher.json> --world=<world id>
```

- Without `--world`, a start screen offers "Continue" (the last session) and a new game per world. `--resume=last` (or a session id) continues one directly.
- `--reduced-motion` turns shakes and trembles off; `--text-speed=1.5` speeds up the reveal.
- `--demo-bubbles=<png>` draws one bubble of each kind and saves screenshots, with no model needed.
- Themes: the world's theme comes from the service (`docs/ui-themes.md`). `--theme=<name>` forces one, `--theme-file=<json>` uses a theme file (a wiki's, or one being written); `--demo-themes=<dir>` renders every theme. Making your own style, with layers or SVG artwork, and characters' own looks: `themes/README.md` (`--demo-speakers=<png>` previews them).
- Logs go to `<ADM_DATA_DIR>/logs/` (`service.log`, `llama-server.log`).

**Settings (phase 5).** The top bar's Settings button opens a floating panel. Its settings are saved per player in `user://settings.json` (`--settings-file=<json>` picks another file) and apply at once:
- **Reading:** text speed, text size, and a plain font that overrides every theme (Inter).
- **Motion and effects:** effects off, subtle or full (trembling, emotion colour, bold, reveal flourishes), and reduced motion (no shaking, weaving or flying: simple fades).
- **Sound:**
  - voices on or off (the service then makes no speech at all);
  - master, voice, music, ambience and effects volumes, on their own audio buses;
  - "music follows the story" (off: the theme plays throughout);
  - Reduced audio (no stingers, effects or swells; steady, softer music);
  - a new opening sound for each session (off by default: it takes one to three minutes before the first turn).
- **Play:** suggested actions.

The voice, "music follows the story", the opening sound and suggested actions are sent to the service (`settings`), which acts on them.

`--reduced-motion` and `--text-speed` still override the settings for one run. The demos start from the defaults and never save over the player's.

Each theme has its own way of revealing text (`themes/README.md`, "How the text arrives"). `--demo-reveal=<dir>` films each one mid-sentence and checks the settings, with 20 checks.

**The world Creator (phase 7).** "Create a world..." on the start screen opens `creator_view.gd`. The Creator's logic runs in the service (`poc/creator_remote.py`), which sends each step as a `creator` message and waits for the answer. Tests:
- `--demo-creator=<dir>`: every card, with no model;
- `--creator-test=<dir> --creator-mode=new|wiki|style [--creator-wiki=<folder>] [--creator-cancel]`: the real thing, answering each card by itself.

**The live mix (phase 9).** `audio_mix.gd` plays the world's library. The service decides what plays (`poc/sound_mix.py`) and sends a `mix` message (`music`, `ambience`, `sting`, `mood`; "" is silence) and, on a sentence, its `sfx`. Music and ambience crossfade between two players each, on the Music and Ambience buses. A stinger ducks the music. A sentence's sounds play when its bubble starts revealing (`chat.bubble_started`): `add_sentence` takes the bubble's metadata before it can start. A whispered line dips the music and a shouted one swells it. In a task situation (suggestions are out), typing puts the music in focus (muffled and quieter) until the turn is sent. Tests: `--demo-mix=<dir> --mix-audio=<a world's audio folder>`, 15 checks with no model.

**The setup screen (phase 10).** `setup_screen.gd` covers the window from the moment a game is chosen. The service sends the world's card (`setup`: title, tone, starting place and time; never the premise, which is the DM's) before the session's sound top-up. The top-up's progress and the start-up lines show on it. When the opening's first sentence arrives (or a resumed session's history), **Begin** turns on. Until it's pressed, the chat holds its bubbles (`chat.held`) and the voice waits (`voice_held`), so nothing plays behind the screen. Sending a turn also shows the rest of the previous turn at once (`chat.reveal_all`): the reveal follows the voice, and the new text would otherwise wait behind it. Test: `--demo-setup=<dir>`, 5 checks and two screenshots, with no model. The autoplay presses Begin by itself and checks the card.

**The narrator voice beta (phase 9).**
- The text reveal follows the voice (playtest fix, Dec 8). Each `audio` clip says which sentence of its message it reads and which part of it (`index`, `from`, `to`), and `main.gd` reports the playing clip's position to the chat every frame (`chat.voice_follow`).
  - The bubble being read keeps 0.3 s ahead of the spoken word, and never more than 1.5 s ahead.
  - If the voice gets ahead (a bubble hasn't started yet), everything before it shows at once.
  - Without word from the voice for 2.5 s (paused, off, or no audio), the text goes on at the narrator's measured pace (`_learn_pace`).
  - The old timed reveal added each letter's fade (about a second) to every sentence, and fell further behind the voice every time.
- Who speaks (playtest fix, Dec 8): the service splits every sentence by speaker (`poc/speakers.py`).
  - Narration is the DM's, under a "DM" name.
  - Quoted speech goes to the character who says it, without the quotes, in their voice. In the DM's narration, that's the character it named last; an NPC's own line keeps its speech, and its actions go to the DM.
  - A new message starts each time the speaker changes, so the story reads as alternating DM / character blocks.
  - A lone dialogue tag ("he growls.") is dropped. A quote nobody can be named for stays in the narration.
  - `python evals/probe_speakers.py` checks it.
- "How the narrator says a world's names" (a Creator card, `names`) lists the names the voice's dictionary doesn't know. Each has an editable respelling, and ▶ sends `say_name` and plays the `name_audio` that comes back. Test: `--creator-test=<dir> --creator-mode=names --creator-world=<id>`.

**The sound library (phase 8).** The Sound Designer (`poc/sound_designer.py`, an agent of its own) plans it; the Creator's last step, and the start screen's "Music and sounds for a world I already made", plan and make the world's music and sounds. The window shows a progress card (`sound` messages), then the library card (`library`): a ▶ preview for each piece (OGG files loaded at runtime) and "Make again" ticks. Making them needs the whole GPU, so the service asks the window to stop llama-server and to start it again afterwards (`{"type": "llm", "action": "stop"|"start", "id"}`, answered with `llm_done`); Godot owns the processes. A new session's top-up (its opening sound) uses the same swap and shows as a status line (`topup`). Tests:
- `--creator-test=<dir> --creator-mode=sound --creator-world=<id>`: the whole library with the real models, its checks, then Play (and the top-up);
- `--creator-regen`: also makes one piece again from the library card;
- `--creator-cancel-sound`: Stop, two pieces in;
- `--creator-refs=<music file>,<sound file>`: adds two references from the library card (the music one "clearly inspired" for the whole score, the sound one "a light hint" for all sounds), then checks the library is made again;
- `--creator-settings`: opens Music settings from the library card, changes them (creativity, tone, 2 versions, an instrument), then picks version 2 of a piece.

**Suggested actions (phase 6).** After a turn in an action moment (a practical or tense task, or a stalled scene; never role play), up to three numbered cards float beside the empty prompt on a soft backdrop. They step aside while the player types, and come back when the prompt is empty (`suggestion_bar.gd`, `suggestion_card.gd`; the service's `suggestions` message, from `poc/suggestions.py`). A click puts the action in the prompt to send or edit. They clear when a turn is sent. Settings > Suggested actions turns them off.

**The prompt.** The player types in a box that floats at the bottom centre of the chat (`prompt_box.gd`):
- It widens to follow the text, up to the margins, then grows taller like a text area. A line break (Shift+Enter) makes it full width at once.
- Enter sends. The box shrinks into a circle with a sweeping accent ring, then arcs up into the chat and opens into the player's bubble (`prompt_flight.gd`). `--reduced-motion` skips the flight.
- `--demo-prompt=<dir> [--replay=<messages.json>] [--theme=<name>]` types, breaks lines and sends, with screenshots of each step and of the flight, and checks.

**The panels (phase 4).** These panels open from the top bar:
- Here and now;
- Glossary;
- Timeline;
- What I know;
- Notes.

They're docked around the chat (`dock.gd`):
- **Drag a panel's tab** to move it. Drop it on the left, right or bottom edge to dock it there, onto another panel to stack them as tabs, or anywhere else to float it.
- **A floating panel** moves by its bar and resizes by its corner.
- **The layout** is saved in `user://layout.json`. `--layout-file=<json>` picks another file, and `--fresh-layout` starts from the default.

Their content is the service's `knowledge` message (`poc/knowledge.py`): only what the character knows, plus what only the player knows (from `/dm` answers), which appears when the player turns it on. Names in the bubbles, and speakers' names, are glossary links: a click opens the Glossary on that entry.

`--demo-panels=<dir> --replay=<messages.json>` tests the panels, links and docking with no model. The messages come from `python poc/evals/probe_knowledge.py --dump=<messages.json>`. It writes screenshots and `checks.json`.

**The voice.**
- Each message plays by itself.
- The last `ADM_VOICE_HISTORY` messages (default 10) have Play/Pause and Replay buttons.
- Replay waits until a message's audio is complete.
- Sending a message fades the voice out.
- `--voice-test` (with `--autoplay`) presses the buttons and checks each of these rules.

**The bubbles.** Each sentence arrives tagged (delivery, emotion; `poc/delivery.py`) and is a `Bubble` (`bubble.gd`). `chat.gd` reveals one sentence at a time; a click on the story shows everything.
- One bubble per speaker's block (playtest fix, Dec 23): a message's sentences in the same delivery (normal, whisper, thought, `/dm` answer) run on as one paragraph in a `MessageBubble` (`message_bubble.gd`). Each sentence keeps its own reveal effect, voice sync, links and sounds inside the shared label (`Bubble.host`). A shout, a sound or a document keeps a bubble of its own.
- A bubble appears only when its first sentence starts revealing, and a sentence's text joins it only then: no empty bubbles wait ahead of the text. It grows like a text area: wider along the first line, then a line taller each time the text wraps. `--ui-test` checks, each turn:
- the reveal order;
- click-to-reveal;
- the `/dm` cards;
- the panels' knowledge, and that every link has a Glossary entry and opens it.

 `--screenshot=<png>` saves the window at the end of an autoplay.

**Autoplay (tests).** This replays a playtest's inputs and logs what the player would see and hear, per turn. The window is muted unless `--audible` is given.

```
... -- --config=<launcher.json> --world=<id> --autoplay=<playtest.jsonl> --turns=50 --log=<out.jsonl>
python poc/evals/godot_report.py <out.jsonl>
```

`model-experiment/foundation/godot_autoplay.ps1` runs it for the two test worlds.
