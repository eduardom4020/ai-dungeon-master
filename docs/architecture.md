# Architecture (milestone 1, v0.7.0)

![The game window, the game service and llama-server, and what they send each other](architecture.svg)

The game is three programs on the player's own PC, talking through simple messages, plus two sound models that only run while the Creator makes a world's music and sounds. Nothing goes to the internet.

| Program | What it is | Its job |
|---|---|---|
| **1. The game window** | Our Godot project, `game/` | Everything the player sees and hears: bubbles, panels, the prompt, the voice, the music and sounds, the setup screen and the Creator's cards |
| **2. The game service** (`service.exe`) | Our Python code, `poc/`, frozen with PyInstaller | The DM's brain: the Referee, the NPCs, the narration, the world's memory, what the character knows, suggestions, the Creator, what music and sounds play, saving |
| **3. llama-server** | llama.cpp, running Ministral 3 8B on the GPU | Turns prompts into text, word by word. It knows nothing about the game. |
| **4. The sound models** (optional) | ACE-Step 1.5 (music) and MOSS-SoundEffect v2 (ambience and effects), each in its own Python environment | Make a world's library of music and sounds, in the Creator and in the short top-up before a new session. Never during a turn. |

## What happens when you play

1. **`play.bat` prepares and opens the window.** After an install or an update it first lets Godot import the project (a few seconds), which builds its list of the game's script classes. Godot then reads the launcher file (paths to the programs and the models).
2. **It starts llama-server**, then asks `/health` every quarter second until the model is loaded (15–30 s the first time).
3. **It starts `service.exe`** with a port and a random secret token, so no other program can talk to it.
4. **They connect through a WebSocket** on `127.0.0.1`: the window sends `hello` with the token, and the service answers `ready`.
5. **You choose a game.** The setup screen covers the window: the service sends the world's card (name, tone, where and when you begin), and a new session in a world with its own music first makes this session's opening sound (about a minute, see below). The opening then streams in behind the screen, and waits until you press **Begin**.
6. **You send a turn:** `{"type": "turn", "text": "I climb the wall"}`.
7. **The service plays it.** It asks llama-server for the Referee's verdict, the NPC's reply and the narration, which streams in word by word. As soon as a sentence is complete, the service:
   - sends it with its tag (whisper, shout, emotion) and its glossary links;
   - voices it with Kokoro and sends the audio (the world's names through its pronunciation list);
   - names any sound the sentence describes (`sfx`), from the world's library.
8. **The window shows each sentence** as a bubble, with the theme's reveal paced to the voice, plays its voice and its sounds, and follows the `mix` messages: music by the story's mood, ambience by place and time, a stinger on a twist or a setback.
9. **After the turn,** the service sends the panels' knowledge, saves the game, then works out suggestions and new characters' looks while the player reads. If the player moves on first, the suggestions are dropped so the new turn doesn't wait for them.
10. **When the window closes,** it says `bye` and stops the other two programs. After a crash, the next start cleans up any leftovers.

## The sound models and the GPU

An 8 GB card holds one big model at a time. When the service needs the sound models (the Creator's sound step, or a new session's top-up), it asks the window to stop llama-server (`llm` stop). The window owns that process, stops it, and answers `llm_done`. The service then runs ACE-Step and MOSS-SoundEffect as separate programs, one clip at a time, each in its own Python environment (`ADM_MUSIC_PYTHON`, `ADM_SFX_PYTHON` in launcher.json). When they finish, it asks the window to start llama-server again. The clips go to the world's folder (`data/session-<world>/audio/`), and every session of that world reuses them; during play nothing is generated, only chosen.

## How `service.exe` is made

PyInstaller follows every `import` from `poc/service.py` and copies the code it needs into `build/dist/service/`:
- our files;
- libraries such as `onnxruntime` and `numpy`;
- a private copy of Python.

It then adds `service.exe`, which starts that Python and runs our code. The recipe is `build/service.spec`: which files to include, which big libraries to leave out (such as `torch`), and extras like the themes' JSON. The models are **not** inside; the service finds them through `ADM_MODELS_DIR`.

```
python -m PyInstaller build/service.spec --noconfirm --distpath build/dist --workpath build/work
```

It's a snapshot, so rebuild it after changing the Python code. During development, `python poc/service.py` runs the same code without building.

## What Godot is

Godot is a free, open-source game engine. It provides:
- a window that redraws about 60 times a second;
- ready-made pieces (text, buttons, sliders, sound players, network connections);
- its own scripting language, GDScript, close to Python.

A Godot game is a tree of nodes, each with a script. Ours:
- `main.gd`: the window and the connection;
- `chat.gd` and `bubble.gd`: the story;
- `dock.gd`: the panels;
- `prompt_box.gd`: the input;
- `style_painter.gd`: drawing themes from data;
- `audio_mix.gd`: the music, ambience and effects;
- `setup_screen.gd` and `creator_view.gd`: the setup screen and the Creator.

For now it runs through the Godot program itself (`Godot --path game -- --config=launcher.json`, which `play.bat` runs). For a store release, Godot will export it as its own `.exe`.

## Why three programs

- **Godot** is good at windows, animation and sound.
- **Python** has the AI tools and our existing game logic.
- **llama.cpp** is the fastest way to run the model on a home GPU.

Splitting them also keeps the window smooth: the thinking happens in another program.

More detail:
- the plan's section 1, in [milestone-1-plan.md](milestone-1-plan.md);
- the message protocol, at the top of [poc/service.py](../poc/service.py);
- the game window, in [game/README.md](../game/README.md);
- the third-party software and models, with their licences, in [THIRD_PARTY_NOTICES.txt](../THIRD_PARTY_NOTICES.txt).
