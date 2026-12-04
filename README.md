# AI Dungeon Master

A text role-playing game where an AI plays the Dungeon Master. It tells the story, plays every character, and pushes back when you try something that wouldn't work. Everything runs on your own computer: no internet, no accounts, no paid AI.

You play in a game window (made with Godot):
- the story arrives sentence by sentence, in bubbles, read aloud by a narrator;
- the look changes with the world's genre;
- side panels show what your character knows.

This guide shows how to set it up and play. It's written for Windows, which is where it's tested.

**Contents**
- [1. What you need](#1-what-you-need)
- [2. Set it up (once)](#2-set-it-up-once)
- [3. Play in the game window](#3-play-in-the-game-window)
- [4. Make your own world (command line)](#4-make-your-own-world-command-line)
- [5. Play in the terminal instead (optional)](#5-play-in-the-terminal-instead-optional)
- [6. When something goes wrong](#6-when-something-goes-wrong)
- [More to read](#more-to-read)

---

## 1. What you need

**A computer with:**
- an **NVIDIA graphics card with at least 8 GB of memory** (tested on an RTX 4060 Laptop). Other cards may work with the Vulkan build of llama.cpp, but they haven't been tested;
- about **10 GB of free disk space**.

**Programs (all free):**

| What | What it's for | Where to get it |
|---|---|---|
| **Godot 4.7.2** | Shows the game window | [godotengine.org](https://godotengine.org/download) (the standard version, not .NET) |
| **llama.cpp** (`llama-server`) | Runs the AI model | [github.com/ggml-org/llama.cpp/releases](https://github.com/ggml-org/llama.cpp/releases) (the Windows **CUDA** zip for NVIDIA) |
| **Python 3.12** | Builds the game's engine, and runs the command-line tools | [python.org](https://www.python.org/downloads/) |

**Model files**, all in one folder, which this guide calls your **models folder**:

| File | What it is |
|---|---|
| `ministral-3/mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf` | The AI that writes the story (about 4.5 GB). Search Hugging Face for "Ministral-3-8B-Instruct-2512 GGUF". |
| `embed/all-MiniLM-L6-v2/onnx/model.onnx` and `tokenizer.json` | Helps the game find the right lore in the world's pages |
| `kokoro/onnx/model_quantized.onnx`, `tokenizer.json`, `voices/*.bin` | The narrator's voice |

> The last two come from Hugging Face too ("all-MiniLM-L6-v2" and "Kokoro-82M ONNX"). The game also runs without the voice: then the story is silent.

---

## 2. Set it up (once)

### Step 1: get the project

```
git clone https://github.com/eduardom4020/ai-dungeon-master.git
cd ai-dungeon-master
```

### Step 2: build the game's engine

The game window talks to a small program, the **service**, that runs the story. Build it once, and again after you update the project:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r build/requirements-service.txt
python -m PyInstaller build/service.spec --noconfirm --distpath build/dist --workpath build/work
```

This makes `build/dist/service/service.exe`. Keep this window open: section 4 uses the same `.venv`.

### Step 3: tell the game where everything is

Copy `game/launcher.example.json` somewhere **outside the project folder**, for example `Documents\adm-launcher.json`. It holds your own computer's paths, so it never goes into the project.

Open it and replace the `<...>` parts with your folders:

```json
{
    "llama_server": "C:/AI/llama.cpp/llama-server.exe",
    "llama_args": ["-m", "C:/AI/models/ministral-3/mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf",
                   "-ngl", "99", "-c", "6144", "-np", "1", "-fa", "on", "-ctk", "f16", "-ctv", "f16",
                   "--jinja", "--host", "127.0.0.1", "--port", "8080"],
    "service": "C:/Projects/ai-dungeon-master/build/dist/service/service.exe",
    "service_args": [],
    "env": {
        "ADM_MODELS_DIR": "C:/AI/models",
        "ADM_DATA_DIR": "C:/Projects/ai-dungeon-master/data",
        "ADM_SAMPLES_DIR": "C:/Projects/ai-dungeon-master/campaigns"
    },
    "port": 47811
}
```

Use forward slashes `/` in the paths. The game's data (your worlds and saved games) goes in `data/`.

---

## 3. Play in the game window

Run Godot with the project and your launcher file:

```
"C:\path\to\Godot_v4.7.2-stable_win64.exe" --path game -- --config=C:/Users/you/Documents/adm-launcher.json
```

The game starts the AI by itself. The first time takes about 15–30 seconds; the status line at the top says what it's doing.

**The start screen** offers:
- **Continue:** your last game, from where you stopped;
- **New game:** one button per world. The project comes with three: **ashwick** (a cold border town, low fantasy), **lanternfall** and **quickplay**. Worlds you make yourself (section 4) appear here too.

**How to play**
- **Type what your character does** in the box at the bottom, and press **Enter**. For example: *I sit at the bar and ask the innkeeper about work.* **Shift + Enter** starts a new line.
- Write what your character **tries**, not how it turns out. *"I climb the wall"* works. *"I climb the wall and the guards don't see me"* gets a gentle "that's not up to you", because the DM decides what happens.
- **Click the story** to show the rest of the sentences at once.
- **Ask the DM a question out of character** by starting with `/dm`, for example `/dm how much does a room cost here?`. Your character doesn't learn what the DM tells you this way.
- **Suggestions:** when it's time to act (a climb, a search, a fight, a scene where nothing happens), a few numbered ideas appear beside the box. Click one to put it in the box; you can still change it before sending. They never appear while you're talking with people.
- **Underlined names** in the story (people, places, things) open the **Glossary** on that entry. A character's name above their lines does too.
- **Voices:** every line is read aloud. **Play/Pause** and **Replay** sit next to recent messages.
- **Your game saves by itself** after every turn. Close the window whenever you like and pick **Continue** next time.

**The buttons at the top right** open panels:

| Button | What it shows |
|---|---|
| Here and now | Where you are, the time, who and what is here |
| Glossary | People, places, things and lore **your character** knows |
| Timeline | What happened, day by day |
| What I know | A map of everything your character knows and how it connects |
| Notes | Your own notes, saved with your game |
| Settings | Text speed and size, a plain font, effects, reduced motion, voices and volumes, suggestions on or off |

Drag a panel by its title to move it: to the left, right or bottom edge, onto another panel (they become tabs), or anywhere else to make it float. The game remembers where you put them.

**Shortcuts for the command line** (add them after `--config=...`):
- `--world=ashwick`: start a new game in that world straight away;
- `--resume=last`: continue your last game straight away;
- `--reduced-motion`: no shaking or sliding, only simple fades.

---

## 4. Make your own world (command line)

The game window doesn't have the world Creator yet (it's the next part to be built). For now you make worlds in the terminal, and then play them in the window.

**Before you start**, the AI must be running. In a terminal, start it with the same model and settings as your launcher file:

```
"C:\AI\llama.cpp\llama-server.exe" -m "C:/AI/models/ministral-3/mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf" -ngl 99 -c 6144 -np 1 -fa on --jinja --host 127.0.0.1 --port 8080
```

Leave it running. Then, in a **second** terminal:

```
cd ai-dungeon-master
.venv\Scripts\activate
set ADM_MODELS_DIR=C:/AI/models
cd poc
```

(That's for Command Prompt. In PowerShell, use `$env:ADM_MODELS_DIR = "C:/AI/models"` instead of the `set` line.)

**Then choose one of these:**

**A. Start from nothing.** The Creator asks you a few questions (genre, the hero, the place) and writes a small world for you:
```
python create_session.py --new --name my-first-world
```

**B. Start from your own world notes.** Make a folder of text or Markdown pages: one page per place, person, faction or legend. Link them like `[the old mill](old-mill.md)` or `[[The Old Mill]]`. Then:
```
python create_session.py --wiki C:/path/to/my/notes --name my-world
```
The Creator reads everything, asks you about what's missing (when the story starts, where the hero begins), and fills the gaps you allow it to. It never changes your folder: it works on a copy. A page section called `## Secrets` stays hidden from the player.

**C. Change only the look of a world you already made** (its colours, its style, or a special look for one character):
```
python create_session.py --style my-world-3f9a
```

**At the end, the Creator prints the world's id**, for example `my-first-world-3f9a`. Open the game window (section 3): your world is on the start screen. Or go straight in:
```
... --config=C:/Users/you/Documents/adm-launcher.json --world=my-first-world-3f9a
```

> Close `llama-server` before opening the game window: the game starts its own.
>
> Want to make your own visual style by hand? See [game/themes/README.md](game/themes/README.md).

---

## 5. Play in the terminal instead (optional)

The original text-only version still works. With `llama-server` running (section 4):

```
python play.py --world my-first-world-3f9a    # a new game in a world
python play.py --resume last                  # continue the last game
python play.py --sessions                     # list worlds and saved games
```

Type what you do and press Enter. `/dm` questions work here too.

---

## 6. When something goes wrong

| What you see | What to do |
|---|---|
| "No --config=<launcher.json> given." | Add `--config=` with the full path to your launcher file (section 3). |
| It stays on "Starting the language model..." | Check the `llama_server` and `-m` paths in your launcher file. Make sure no other `llama-server` is already running (Task Manager). |
| "The game service stopped unexpectedly" | Read `data/logs/service.log`. Usually a wrong `ADM_MODELS_DIR`, or the service needs rebuilding (section 2, step 2). |
| The story has no voice | The Kokoro files are missing from `kokoro/` in your models folder, or voices are off in Settings. |
| It's very slow | Another program may be using the graphics card. Close other games and AI tools. |

Logs are in `data/logs/` (`service.log`, `llama-server.log`).

---

## More to read

- [docs/architecture.md](docs/architecture.md): a diagram of how the game window, the game service and the AI model work together.
- [docs/project-overview.md](docs/project-overview.md): what this project is, how the AI agents work, how the model was chosen, and the older Docker version.
- [docs/milestone-1-plan.md](docs/milestone-1-plan.md): the plan, and what's done.
- [game/README.md](game/README.md): the game window, in detail (for developers).
- [game/themes/README.md](game/themes/README.md): how to make your own visual style.
