# AI Dungeon Master

A text role-playing game where an AI plays the Dungeon Master. It tells the story, plays every character, and pushes back when you try something that wouldn't work. Everything runs on your own computer: no internet, no accounts, no paid AI.

You play in a game window (made with Godot):
- the story arrives sentence by sentence, in bubbles, read aloud by a narrator;
- the look changes with the world's genre;
- each world can have its own music and sounds, which follow the story;
- side panels show what your character knows.

**In short:** install three free programs and download the model files (section 1). Then there are two launchers in the project folder:

| Launcher | What it does |
|---|---|
| `play.bat` | **Play** in the game window, and **make your own worlds** there too (**Create a world...** on the start screen). The first time, it sets things up (it asks where three things are) and can put two shortcuts on your desktop. |
| `creator.bat`, or `./creator.sh` from a shell | The same world Creator, in a text window instead |

**Contents**
- [1. What you need](#1-what-you-need)
- [2. The first time](#2-the-first-time)
- [3. Play](#3-play)
- [4. Make your own world](#4-make-your-own-world)
- [5. When something goes wrong](#5-when-something-goes-wrong)
- [6. For developers: the commands behind the scripts](#6-for-developers-the-commands-behind-the-scripts)
- [More to read](#more-to-read)

> **Windows.** The game and its AI are Windows programs, so keep the project on a Windows drive (C:, D:...).
> - `play.bat` and `creator.bat`: double-click them, or type them in PowerShell or Command Prompt.
> - `creator.sh`: the same Creator from a shell, Git Bash or WSL.

---

## 1. What you need

**A computer with:**
- **Windows 10 or 11**;
- an **NVIDIA graphics card with at least 8 GB of memory** (tested on an RTX 4060 Laptop). Other cards may work with the Vulkan build of llama.cpp, but they haven't been tested;
- about **10 GB of free disk space**.

**Programs (all free).** Download them and remember where you put them:

| What | What it's for | Where to get it |
|---|---|---|
| **Godot 4.7.2** | Shows the game window | [godotengine.org](https://godotengine.org/download): the standard Windows version, not .NET. It's a zip with one program inside, `Godot_v4.7.2-stable_win64.exe`; no install needed. |
| **llama.cpp** | Runs the AI model | [github.com/ggml-org/llama.cpp/releases](https://github.com/ggml-org/llama.cpp/releases): the Windows **CUDA** zip (for NVIDIA). Unzip it; you need `llama-server.exe` from inside. |
| **Python 3.12**, or **uv** | Builds the game's engine | [python.org](https://www.python.org/downloads/) (tick **"Add python.exe to PATH"** when installing), or [uv](https://docs.astral.sh/uv/), which fetches the right Python by itself |
| **Git** (optional) | Downloads the project | [git-scm.com](https://git-scm.com/). Or download the project from GitHub as a zip (green **Code** button > **Download ZIP**). |

**Model files.** Make one folder for them, for example `C:\AI\models`: this is your **models folder**. Put the files inside it exactly like this:

```
C:\AI\models\
  qwen3.5\
    Qwen3.5-9B-Q4_K_M.gguf                                  the AI that writes the story (about 5.3 GB)
  embed\
    all-MiniLM-L6-v2\
      onnx\model.onnx                                       helps the game find the right lore (English)
      tokenizer.json
    granite-embedding-97m-multilingual-r2\
      onnx\model.onnx                                       the same, for the other languages
      tokenizer.json
  kokoro\
    onnx\model_quantized.onnx                               the narrator's voice (English)
    tokenizer.json
    voices\*.bin
  supertonic-3\
    onnx\*                                                  the narrator's voice (the other languages)
    voice_styles\*.json
```

They all come from [Hugging Face](https://huggingface.co). Search for "Qwen3.5-9B GGUF", "all-MiniLM-L6-v2", "granite-embedding-97m-multilingual-r2", "Kokoro-82M ONNX" and "supertonic-3". To play only in English you don't need the Granite and Supertonic folders. The game also runs without the voices: the story is then silent.

**Languages.** The game can be played in English and in Brazilian Portuguese. Choose it in Settings before you start a new game. [docs/languages.md](docs/languages.md) says which languages each model knows and how to add one.

**Music and sounds (optional).** Each world can have its own music, the sound of its places and its recurring sounds, made on your PC by two more AI models: ACE-Step (music) and MOSS-SoundEffect (sounds). They need about **35 GB more disk**. After the first time (section 2), install them with one command in the project folder; it downloads about 20 GB, so it takes a while:

```
powershell -ExecutionPolicy Bypass -File scripts\setup-audio.ps1
```

It puts them next to your models folder (for example `C:\AI\ace-step`) and tells the game where they are. Without them, everything else works; worlds just have no music of their own.

---

## 2. The first time

1. **Get the project:** `git clone https://github.com/eduardom4020/ai-dungeon-master.git`, or download the zip and unzip it. Avoid putting it inside OneDrive.
2. **Open the project folder** in File Explorer and **double-click `play.bat`**. The first time, it sets things up before the game opens:
   - **It builds the game's engine.** This takes 5 to 10 minutes and needs the internet. Wait until it moves on.
   - **It asks three questions:** where Godot is, where `llama-server.exe` is, and where your models folder is. To answer, find the file or folder in File Explorer, hold **Shift**, right-click it, choose **Copy as path**, then paste it into the window and press **Enter**.
   - **It offers two desktop shortcuts,** "AI Dungeon Master" and "AI Dungeon Master Creator". Press **Enter** to accept, or type `n`.
3. When it says **All set**, it prepares the game's files for Godot (a few seconds, only after an install or an update) and the game window opens. From then on, `play.bat` (or the desktop shortcut) goes straight to the game.

It saves your answers in `launcher.json` in the project folder. That file is only for your PC and is never uploaded. If you move something later, or update the project (`git pull`, or a new zip), run `play.bat --setup`: it rebuilds the game's engine, shows your previous answers, and Enter keeps them.

---

## 3. Play

**Double-click `play.bat`** (or the "AI Dungeon Master" shortcut). The game window opens and starts the AI by itself. The first start takes 15 to 30 seconds; the line at the top says what it's doing.

**The start screen** offers:
- **Continue:** your last game, from where you stopped;
- **New game:** one button per world. The project comes with three: **ashwick** (a cold border town, low fantasy), **lanternfall** and **quickplay**. Worlds you make yourself (section 4) appear here too.

**While the game sets up,** a screen shows the world (its name, its tone, where and when you begin) and how to play. A new game in a world with its own music first makes a few sounds for this session, which takes about a minute; the screen says how far it is. When the story is ready, press **Begin** (or Enter): the opening waits for you.

**How to play**
- **Type what your character does** in the box at the bottom, and press **Enter**. For example: *I sit at the bar and ask the innkeeper about work.* **Shift + Enter** starts a new line.
- Write what your character **tries**, not how it turns out. *"I climb the wall"* works. *"I climb the wall and the guards don't see me"* gets a gentle "that's not up to you", because the DM decides what happens.
- **Click the story** to show the rest of the sentences at once.
- **Ask the DM a question out of character** by starting with `/dm`, for example `/dm how much does a room cost here?`. Your character doesn't learn what the DM tells you this way.
- **Suggestions:** when it's time to act (a climb, a search, a fight, a scene where nothing happens), a few numbered ideas appear beside the box. Click one to put it in the box; you can still change it before sending. They never appear while you're talking with people, and they step aside while you type.
- **Underlined names** in the story (people, places, things) open the **Glossary** on that entry. A character's name above their lines does too.
- **Voices:** every line is read aloud. **Play/Pause** and **Replay** sit next to recent messages.
- **Your game saves by itself** after every turn. Close the window whenever you like and pick **Continue** next time.

**The icons at the top right** open panels:

| Panel | What it shows |
|---|---|
| Here and now | Where you are, the time, who and what is here |
| Glossary | People, places, things and lore **your character** knows |
| Timeline | What happened, day by day |
| What I know | A map of everything your character knows and how it connects |
| Notes | Your own notes, saved with your game |
| Settings | Language, text speed and size, a plain font, effects, reduced motion, voices and volumes, suggestions on or off |

Drag a panel by its title to move it: to the left, right or bottom edge, onto another panel (they become tabs), or anywhere else to make it float. The game remembers where you put them.

**Shortcuts.** In PowerShell or Command Prompt, from the project folder:
- `play.bat --world=ashwick`: a new game in that world, straight away;
- `play.bat --resume=last`: your last game, straight away;
- `play.bat --reduced-motion`: no shaking or sliding, only simple fades.

---

## 4. Make your own world

**In the game window:** open the game with `play.bat`, and click **Create a world...** at the bottom of the start screen. Type a name for the world if you like, then choose one of three:
- **A new world, from a few questions.** No preparation needed. Answer four questions (the tone, the period, real or fictional world, anything else), or leave them empty to let the DM decide. The DM writes a small world in about a minute.
- **A world from my own notes.** First, make a folder with one text or Markdown page per place, person, faction or legend. Link pages like `[the old mill](old-mill.md)` or `[[The Old Mill]]`, and put anything the player must not see under a heading called `## Secrets`. Then pick that folder.
  - The Creator reads everything, then shows a card for each part of the world: the story, the calendar, money, technology and so on. Each card has a badge saying whose it is: **Yours** (from your notes), **Real world**, or **The DM's**. Keep it, or edit it.
  - If two of your pages disagree, it shows both versions side by side: **Keep mine**, **Use the DM's fix**, or **Leave it unexplained**.
  - For things your notes are missing, it asks: **Write it**, **Leave it a mystery**, or **Skip**.
  - It never changes your folder: it works on a copy.
  - **How the story is written.** By default the DM narrates in plain, modern English, and the characters add a few expressions of their time. To give your world its own style, say so in your notes: a page or a section called `## Writing style`, or a sentence like "Tell the story like a classic western, with cowboy slang in the dialogue" or "The narration style is old-fashioned, like a 19th-century novel". The DM and the characters then use that style instead. A genre or a tone ("a noir tone") alone doesn't change the language.
- **Change the look of a world I already made.** Click the world, then keep its style, pick another, change its colours, describe your own, or give one character a look of their own.
- **Music and sounds for a world I already made.** Click the world (needs the music and sound models, section 1).

**Music and sounds.** When a world is made, the **Sound Designer** (an AI agent of its own, like the characters) plans its sound: the style of its music, a piece for each mood (calm, tense, danger, mystery, sorrow, triumph), the background sound of each kind of place by day and night, and its recurring sounds (doors, footsteps, its vehicles, the weather...). Then it makes them, about 40 pieces in **about 15 minutes** on an RTX 4060, with a progress bar. The story model rests meanwhile, to make room on the graphics card. Before it starts, a **Music settings** card lets you shape the music without knowing anything about AI:
- **Creativity** (safe and familiar, or bold and surprising);
- **Energy** (laid-back, or driving);
- **Tone** (dark, or bright);
- **Fullness** (a few instruments, or a full ensemble);
- **Rhythm** (let the music decide, steady, waltz or lilting);
- the **length** of each piece;
- how many **versions** of each music piece to choose from;
- **voices** (none, or a wordless choir);
- the **instruments you'd like**, in your own words ("no synths, add a bagpipe").

**References.** On the same card you can add **music or sounds you like** (wav, ogg, mp3 or flac) and say what each one should inspire:
- the whole score, one piece, the stingers, the places' ambience, all the sounds, or one sound;
- either as **a light hint** or **clearly inspired**, with a note on what you like in it.

The world's music and sounds then take their feel (instruments, texture, pace), **never their notes**. Every piece made from a reference is checked against it, and anything too close is thrown away and made again. References stay in the Creator: they're never played in the game.

At the end, a list lets you **listen to each piece (▶)**, pick your favourite **version**, tick the ones you don't like and **make them again**. **Music settings...** on that list changes the settings later; only the pieces that change are made again. **Stop** keeps what's already made; the rest can be made later from the start screen. The opening sound is part of the library, so a session starts at once. Settings can ask for a new one in every session, which takes one to three minutes before the first turn.

**While you play,** the world's music follows the mood of the story, each place has its own background sound (by day and by night), short musical stings mark setbacks and surprises, and some things the narration describes are heard (a door slamming, a distant horn). It stays sparse on purpose. Settings has a volume for each (Music, Ambience, Effects), "Music follows the story", and **Reduced audio** for anyone sensitive to sudden sounds (no stings, effects or swells; steady, softer music).

**How the narrator says names.** The narrator's voice only knows English words, so the Creator gives it a respelling for each invented or foreign name ("Tomás" = "toe moss"). **Create a world... > How the narrator says a world's names** lists them: press ▶ to hear one, and change its respelling if it sounds wrong.

While it works, the steps scroll by and each question appears as a card. When it proposes a style, **the whole window changes to show it**. At the end, click **Play it now**. **Stop** cancels at any point and keeps nothing of a world that wasn't finished.

**In a text window instead:** double-click `creator.bat` (or the "AI Dungeon Master Creator" shortcut), or run `./creator.sh` from Git Bash or WSL. A menu offers the same three choices, and you type the answers. At the end it shows the new world's name, for example `my-world-3f9a`, and the world is on the game's start screen.

> To design a visual style by hand, see [game/themes/README.md](game/themes/README.md).

---

### Play in Portuguese (pt-BR)

Choose **Settings > Language > Português (Brasil)** on the start screen. The window changes at once, and the story, the characters and the narrator's voice are in Portuguese from the next **new** game you start. A game you continue stays in the language it began in.

The first time a world is played in Portuguese, the game prepares it (about two minutes for a small world). The Creator speaks Portuguese too: a new world, or notes you wrote in Portuguese, become a world written in Portuguese from the start. Notes in English are translated when the world is built. To prepare one yourself, run:

```
.venv\Scripts\python poc\create_session.py --translate <world id> --lang pt-BR
```

(with `llama-server` running). It prints any name worth checking. You can change names in the world's `lang\pt-BR\names.json` and run it again.

## 5. When something goes wrong

The `.bat` windows stay open when something fails, so you can read the message. Most messages say what to do.

| What you see | What to do |
|---|---|
| The setup didn't finish | Run `play.bat` again: it picks up where it stopped. |
| "Godot couldn't prepare the game's files", or the window opens blank with "Parse Error" in it | Read `data\godot-import.log`. Check that launcher.json points at Godot **4.7.2**, then run `play.bat` again. |
| "game does not exist", or Godot opens its project list | You ran Godot by hand from another folder. Use `play.bat` instead: it always finds the game. |
| Setup says "Python is not installed" | Install Python 3.12 from python.org with **"Add python.exe to PATH"** ticked (or install uv), close the window, and run `play.bat` again. |
| Setup fails while "Installing the game service's packages" | Usually no internet, or an antivirus blocking the download. Run `play.bat` again. |
| It stays on "Starting the language model..." | Another `llama-server` may already be running: close it in Task Manager. Also check the models folder (section 1) and run `play.bat --setup`. |
| "The game service stopped unexpectedly" | Read `data\logs\service.log`. Usually a file is missing from the models folder. |
| The story has no voice | The `kokoro` folder (English) or the `supertonic-3` folder (other languages) is missing from your models folder, or voices are off in Settings. |
| It's very slow | Another program may be using the graphics card. Close other games and AI tools. |
| `creator.sh` says the project is inside WSL's own disk | Move the project to a Windows drive, for example `/mnt/c/Users/you/ai-dungeon-master`. |
| `play.bat` in WSL does nothing | Run it from Windows (double-click), or with `cmd.exe /c play.bat` from the project folder. |

Logs are in `data\logs\`: `service.log`, and `llama-server.log` (or `llama-server-creator.log` when the Creator is running).

---

## 6. For developers: the commands behind the scripts

The launchers run the PowerShell scripts in `scripts\`. These are the steps they do for you:

- **The setup** (`scripts\setup.ps1`). `play.bat` and `creator.bat` run it through `scripts\first-run.ps1` when this PC isn't set up yet, or with `--setup`. It:
  - makes `.venv` (`uv venv --python 3.12`, or `py -3.12 -m venv`);
  - installs `build\requirements-service.txt`;
  - builds the service: `python -m PyInstaller build\service.spec --noconfirm --distpath build\dist --workpath build\work`;
  - writes `launcher.json` (see `game\launcher.example.json`);
  - offers the desktop shortcuts.

  Run directly, `powershell -ExecutionPolicy Bypass -File scripts\setup.ps1 -SkipBuild` only rewrites `launcher.json`.
- **Godot's import** (`scripts\first-run.ps1`, for both launchers): when `game\.godot\global_script_class_cache.cfg` is missing or a `.gd` file is newer, it runs `Godot --headless --path game --import` first (log: `data\godot-import.log`). Godot's list of the game's script classes lives in that cache, which isn't in git: without it the window can't load `main.gd`.
- **`play.bat`** (`scripts\play.ps1`) runs `Godot --path <project>\game -- --config=<project>\launcher.json`, plus anything you add after `play.bat`.
- **`creator.bat`** (`scripts\creator.ps1`)
  - sets the `env` values from `launcher.json`;
  - starts `llama-server` with its `llama_args` (hidden), unless one is already running;
  - runs `.venv\Scripts\python poc\create_session.py` with your choice;
  - stops `llama-server` at the end.

  Anything after `creator.bat` goes straight to `create_session.py`, for example `creator.bat --new --name my-world`. `creator.sh` runs the same script through `powershell.exe`.
- **The original text-only game:** with `llama-server` running and the same `env`, run `python poc\play.py --world <id>`, `--resume last`, or `--sessions`.

---

## More to read

- [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt): the software, models and fonts the game uses, with their licences. `python scripts/notices/make_notices.py` writes it again from what is installed.
- [docs/ai-disclosure.md](docs/ai-disclosure.md): what the AI makes, before release and while you play.
- [docs/architecture.md](docs/architecture.md): a diagram of how the game window, the game service and the AI model work together.
- [docs/project-overview.md](docs/project-overview.md): what this project is, how the AI agents work, how the model was chosen, and the older Docker version.
- [docs/milestone-1-plan.md](docs/milestone-1-plan.md): the plan, and what's done. Each phase has its own report in `docs/`; the last is [the release gate](docs/release-gate-report-2026-12-07.md).
- [docs/milestone-2-plan.md](docs/milestone-2-plan.md): what comes next.
- [game/README.md](game/README.md): the game window, in detail (for developers).
- [game/themes/README.md](game/themes/README.md): how to make your own visual style.
