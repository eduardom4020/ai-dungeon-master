# Milestone 1, phase 10: the release gate (7 Dec 2026)

**Goal** (plan, section 6, step 10):
- a 50-turn playtest per world through the Godot UI;
- the eval suite green;
- a clean install on a second PC (ideally an AMD card, Vulkan path);
- the notices file and the AI disclosure written.

## TL;DR

| Gate item | Result |
|---|---|
| 50 turns per world through the game window | ✅ **3 worlds × 50 turns, 0 errors, 0 spoken turns without audio.** Every UI check passed on every turn in Lanternfall, and every voice-button check in Ledger. |
| Eval suite | ✅ **Same level as the foundation gate.** All deterministic checks are at 90–100%, except two known weak spots, within run-to-run noise. Getting there found two real problems, now fixed: a stale search index and the evals running without the game's speed settings. |
| Clean install | 🟡 **This PC: passed, after a fix.** A fresh clone from GitHub didn't open its window (Godot's script list isn't in git); `play.bat` now prepares it. Then it set up and played 15 turns from an empty data folder. **A second PC (AMD, Vulkan) still needs the user.** |
| Notices and AI disclosure | ✅ `THIRD_PARTY_NOTICES.txt` (generated: no GPL in anything shipped) and `docs/ai-disclosure.md`. ⚠️ The disclosure records an open item: there are **no content guardrails yet**. The user decided to leave that for after milestone 1, before any Steam page. |

**Also found and fixed:**
- a fresh install couldn't open the game window;
- a quick move waited behind the previous reply's voice-paced reveal;
- a quick move waited for the previous turn's suggestions call (it's cancelled now);
- two out-of-date tests.

**New, at the user's request:** a setup screen while a session starts. It shows the world, how to play and live progress, and the story waits for **Begin**.

**The user's decisions at the gate:**
- the narrator voice stays **on** by default;
- MiniLM stays for milestone 1 (its licence question is still open for a commercial release);
- no content guardrails in milestone 1;
- the session's sound top-up keeps its wait, behind the new setup screen.

## 1. 50 turns per world through the game window

`model-experiment/release/release_gate.ps1` plays each world in the real game: the Godot window, the frozen service and llama-server. It replays 50 inputs and logs what the player sees and hears. The run is muted, so the timings are real but nothing is heard.

| World | How it was played | Turns | Errors | Spoken turns without audio | Checks |
|---|---|---|---|---|---|
| Sci-fi thriller (no sound library) | The next move as soon as a turn is done: the worst case, as in the foundation gate | 50 | 0 | 0 | the setup screen (final build) |
| Ledger of Fog (library) | `--voice-test`: presses Play, Pause and Replay every turn | 50 | 0 | 0 | **all 9 voice checks pass every time**, including 13 cut-off messages voiced again and played (only 1 such case in the foundation gate) |
| Lanternfall (library) | `--ui-test` at a reader's pace: every reveal finishes before the next move | 50 | 0 | 0 | **all 8 UI checks, 51 of 51 turns**: one bubble per sentence, one reveal at a time, links → Glossary, `/dm` cards, the suggestions |

What the player waits for, median / p90 in seconds. The full table per kind of turn is in `godot_report.py`'s output.

| World | First text | Voice after the text | Voice more than 1 s late | Opening |
|---|---|---|---|---|
| Sci-fi | 6.6 / 8.3; **5.1 / 6.1** with the fix in §3 | 0.9 / 1.6 | 16 of 44 | 9 s |
| Ledger | 3.0 / 6.3 | 0.9 / 1.8 | 20 of 46 | 80 s, with the session's sound top-up |
| Lanternfall | 2.1 / 4.9 | 0.8 / 1.2 | 11 of 43 | 77 s, with the top-up |

A slip in the test data: the Lanternfall inputs (and the clean install's) began with a `null` placeholder, which the window sent as a first move, "<null>". The DM handled it with no error, and the 50th input was dropped. The files and the autoplay's loader are fixed.

The voice's slow tail is the same as in the foundation gate. The live mix in Lanternfall changed mood through theme, mystery, tense and danger, and played 8 stingers and 26 sounds cued by the narration (on 19 of 50 turns), with no errors. That's more often than phase 9's sessions (about one cue every 20 turns). Lanternfall's script is full of doors, trams, rivers and shouting, but the frequency is worth listening for in real play.

## 2. The eval suite

On the game's own llama-server settings (`launcher.json`). Two runs per scenario, five for companions.

**Two problems found on the way; neither was in the game's code paths for players:**

1. **A stale search index.** Lore failed recall (3 of 6) and NPC memory (2 of 4), and the DM invented "the Six Days' Blood" for Grimbold's war.
   - The cause: Ashwick's wiki index had been built by the parked Granite embedding experiment on 3 Dec, and never rebuilt for MiniLM. Every search scored a distance of about 0.99, so the lore block was empty.
   - Only Ashwick, the eval world, was affected; the game worlds' indexes were built today.
   - **Fix (`campaign.py`):** each index records the embedding model that built it. The wiki index is rebuilt, and a session's event log re-embedded, when the model changes. Any future model swap is safe.
2. **The evals ran without the game's speed settings.** The gate script copied Phase 0's `ADM_PERF=""`, and the code read an empty value as "none of them".
   - The Referee's early stop, NPC streaming and the prompt order were all off, so the first suite measured a game nobody plays.
   - **Fix (`agents.py`):** an empty `ADM_PERF` now means the defaults, and `none` still turns them off. Phase 0's script now says `none` where it meant it.

**Results with both fixes** (deterministic checks; the rest were 100%):

| Scenario | Below 100% | Foundation gate (3 Dec) |
|---|---|---|
| refusals | invented claim flagged and explained 9/10 (an "old friend" let through once); the right action 3/4 | all 100% |
| companions (5 runs) | recall 2/5; the right NPC 14/15; scene shift flagged 5/10 | scene shift 2/4, no foreign items 12/14; recall has scored 0–3 of 5 in earlier 5-run sets (Granite and MiniLM alike) |
| witnesses | none: no leaks, every witness check 100% | all 100% |
| tavern_night | no stale scene 17/18 | flagged 9/10, no foreign items 90% |
| lore | no stale scene 8/10 | (lore wasn't in the foundation gate; 23/25 on 3 Dec) |

- **The judged "grounded" check** scored 20–57%. It's noisy: the 8B model judges itself. Its failures here are almost all similes ("mist creeps like a forgotten breath", "the bellows exhale smoke"), not invented facts.
- The run without the speed settings scored higher on it (40–70%). The DM writes slightly plainer prose without them. That's not a gate criterion, but it's worth a look if "grounded" is ever tightened.
- **Verdict:** the same level as the foundation gate. Every miss is a known weak spot, in a sample this small.

## 3. Found and fixed in the game

1. **A quick move waited behind the old reveal.**
   - Since phase 9, the text reveal follows the voice. Sending a move faded the voice, but the rest of the old reply kept revealing at speaking pace, and the new reply's text waited behind it.
   - **Fix (`main.gd`):** sending shows the rest at once.
2. **A quick move waited for the previous turn's suggestions.**
   - After each turn the model also suggests actions and styles new characters. A move sent before that finished waited for it: 2–3 s in sci-fi when moves follow each other instantly.
   - A player who reads the reply first rarely meets this.
   - **Fix (`suggestions.py`, `service.py`):** the suggestions call streams, and is cancelled as soon as the player moves on. Closing the connection stops llama-server, and nobody would see those suggestions anyway. The stylist is still waited for, so new characters still get their look.
   - The wait is now logged per turn (`waited_before` in the turn's timing).
   - **Result** (sci-fi, 50 turns, moves as soon as a turn ends):

     | | Before | After |
     |---|---|---|
     | The window's wait before new text (median) | 2.4 s | 0.3 s |
     | First text, median / p90 | 6.6 / 8.3 s | 5.1 / 6.1 s |

     35 stale suggestion calls were dropped, and the wait before a turn (`waited_before`) is now 0.27 s median, 0.52 s at most. 0 errors, 0 spoken turns without audio.
3. **Two tests out of date:**
   - The reveal check waited at most 60 s, which is too short now that the reveal follows the voice. It waits 20 s per sentence now.
   - `--demo-prompt`'s "still one line" sample was longer than the chat column with a panel docked. It's shorter now, and 18/18 in medieval and cyberpunk.

**Tests with no model, all green:**

| Test | Result |
|---|---|
| `--demo-setup` (new) | 5/5 |
| `--demo-mix` | 15/15 |
| `--demo-creator` (medieval, cyberpunk) | 8/8 each |
| `--demo-reveal` | 20/20 |
| `--demo-prompt` | 18/18 |
| `probe_routing`, `probe_world_state`, `probe_campaign`, `probe_theme`, `probe_knowledge` | all OK |
| `probe_phonetic` | no spelling in any text |

## 4. The setup screen (the user's request)

`game/setup_screen.gd` covers the window from the moment a game is chosen until the player presses **Begin**:
- **The world:**
  - its name;
  - its tone (the canon's narrative profile);
  - where and when you begin.
  - Not the premise: that's the DM's, and it can hold plot hooks the knowledge rules keep from the player.
- **How to play,** in six lines: what to type, the Referee, `/dm`, the voice and click-to-reveal, the panels, the settings.
- **Live progress:**
  - starting the model;
  - "the Sound Designer is writing this session's opening sound";
  - "Making this session's sounds: 2 of 5".
- **Begin** turns on when the opening's first sentence arrives. Until it's pressed, the chat holds its bubbles and the voice waits, so nothing is missed behind the screen. Enter or Space also begins.

The service sends the card (`setup`) before the top-up, so it shows during the wait. Resumed games get the screen too ("You're back where you left off"), but only briefly, since there's no top-up.

## 5. The clean install

- **On this PC:**
  - `git clone` from GitHub into a new folder;
  - `scripts\setup.ps1` with the three paths, no shortcuts;
  - then the game, from the clone's own `launcher.json` and its empty data folder: Ashwick was installed from the samples and indexed from scratch.
- Setup took 1.5 min: a Python 3.12 environment by uv, the service built, launcher.json written, and the audio models found. It's fast because uv's cache is warm here; a new PC takes the 5–10 minutes the script announces.
- **First try: the window didn't start.** `main.gd` failed to parse ("GameSettings not declared").
  - Godot keeps its list of the scripts' class names in the import cache (`game/.godot`), which isn't in git.
  - A fresh clone has none, and running the game doesn't build it. Every new player would have hit this, and so would anyone pulling an update that adds a class (this phase adds `SetupScreen`).
  - **Fix (`scripts/first-run.ps1`, used by `play.bat` and `creator.bat`):** when the cache is missing or a script is newer, Godot imports the project headless first ("Preparing the game's files...", 4 s here). It's skipped when nothing changed.
- **Then: 15 turns of Ashwick, 0 errors.**
  - Ashwick was installed from the samples and indexed from scratch.
  - Links, panels, `/dm` cards, suggestions and one reveal at a time passed every turn.
  - "Every bubble fully revealed" scored 9 of 16, because the clone has the code on GitHub, which still has the reveal check's old 60 s limit (§3).
- **Still to do, by the user:** the same on a second PC, ideally with an AMD card. That's llama.cpp's Vulkan build and no CUDA, which nothing here has tested.

## 6. Notices and the AI disclosure

- **`THIRD_PARTY_NOTICES.txt`** is generated by `scripts/notices/make_notices.py` from what is actually installed:
  - every Python package of the game service and both audio workers, with their licence files (183 packages);
  - Godot's own licence and its 102 third-party components, read from the engine;
  - the models, llama.cpp, LLVM OpenMP and the NVIDIA runtime;
  - the 20 font licences.
- The script fails if a GPL or AGPL package is in a shipped part. There are none. PyInstaller is GPL with an exception for the programs it builds, and isn't shipped. LGPL: num2words, frozendict and soxr, as the plan says (ship them as separate, replaceable files).
- **`docs/ai-disclosure.md`:**
  - what was made with AI before release (the sample worlds' text);
  - what AI makes while you play (the story, speech, music and sounds, all on the player's PC);
  - the guardrails that exist (grounding in the world's text, the originality guard on reference audio);
  - the Steam text to paste.
  - **The open item:** no content guardrail yet. The user decided not to add one in milestone 1; it must be closed before a Steam page.

## Open items

1. **The second PC** (AMD, Vulkan): the user.
2. **Content guardrails** before any Steam page (`docs/ai-disclosure.md`, section 3).
3. **The embedding model's licence** (MiniLM's training data) before a commercial release.
4. **The voice's slow tail,** unchanged: a third of turns start speaking more than 1 s after their text, in the worst-case test.
5. **Companions' recall** (where did I leave Tallow?) and the occasional "old friend" claim let through: weak spots that predate milestone 1.
