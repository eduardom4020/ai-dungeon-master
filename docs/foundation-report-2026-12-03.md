# Milestone 1, phase 2: foundation report (3 Dec 2026)

**Goal** (plan, section 6, step 2): the Python service frozen into an `.exe`, plus a bare Godot window that streams a turn sentence by sentence and speaks it. Check that the Phase 0 speeds hold end to end through Godot.

## TL;DR

- **The whole chain works.** The Godot window starts llama-server and the frozen game service, connects to it with a random token, streams every sentence, and plays the narrator's and NPCs' voices. It closes everything when it exits.
- **Tested end to end:** 50 replayed turns per world, 3 rounds, no errors.
- **Phase 0 speeds hold through the UI** (median, Ledger / sci-fi):

  | | Through Godot | Phase 0 |
  |---|---|---|
  | First text on screen | 2.1 / 4.9 s | 3.0 / 4.6 s |
  | Voice starts | 0.9 / 0.7 s after the first text | — |
  | Full turn | 8.5 / 9.4 s | — |

  Godot adds 4 ms.
- **Launch:** from opening the game to the first sentence of the story takes 9–15 s. That includes loading the model and starting the service.
- **The service is 283 MB, with no torch, Chroma or GPL code.** The embeddings run on onnxruntime and give the same vectors as before (difference ≤ 2e-7). A small numpy store replaced Chroma, and every retrieval tested was word-for-word identical (560 of 560).
- **Quality gate:** see below.
- **Open items:**
  - the voice's slow tail (a third of turns start speaking 1.0–1.7 s after the text, in a worst-case test);
  - the embedding model swap to Granite, for the licence;
  - the launcher can leave llama-server running if the game is force-killed (it is cleaned up on the next start).

## What was built

| Part | File | What it does |
|---|---|---|
| Game service | `poc/service.py` | WebSocket server on 127.0.0.1. Token check, worlds, start/resume, turns. Streams sentences (DM and NPCs), out-of-character notes and audio, then the turn summary with timings. |
| Voice | `poc/voice.py` | Kokoro 82M int8 on onnxruntime with misaki (no espeak). Speaks clause by clause; long clauses are split at a joining word. NPCs get a voice by their pronouns (bf_emma or am_michael); the narrator is bm_george. |
| Embeddings | `poc/embeddings.py` | all-MiniLM-L6-v2 on onnxruntime (mean pooling, normalised): the same vectors as sentence-transformers, without torch. |
| Vector store | `poc/vector_store.py` | The part of Chroma's interface the game used, on numpy, with exact search. Old sessions are reindexed once on resume. |
| Frozen build | `build/service.spec`, `build/requirements-service.txt` | PyInstaller one-folder build: `build/dist/service/service.exe`, 283 MB, built in ~95 s. |
| Godot client | `game/` (`main.gd`) | Starts the processes, checks health, picks a random token. Streams into a chat view and plays voice clips in order; a new turn cuts off the old speech. Logs to `<data>/logs/`. Restarts nothing yet. Autoplay mode for tests. |
| Defaults | `poc/agents.py`, `poc/ollama_client.py` | llama-server is the backend; `referee_cut`, `npc_stream` and `prompt_order` are on (`ADM_PERF=none` turns them off). Docker keeps Ollama through `ADM_LLM_BACKEND=ollama`. |
| Tests | `poc/evals/service_client.py`, `godot_report.py`, `probe_vector_store.py`; `model-experiment/foundation/*.ps1` | Service test at the WebSocket, Godot autoplay report, retrieval parity check. |

## Tests and results

### 1. Same results without torch and Chroma

- **Embeddings:** 197 texts (player lines and narrations), old against new. The largest difference is 2.2e-7, the lowest cosine 1.000000, and the vocabulary is identical. So the thresholds tuned on the old model (fast path, scene shift, claim sentences, retrieval cut-offs) still apply as they are.
- **Retrieval:** 2 worlds × 40 real queries × 7 views (the DM, plus the Referee and 3 NPCs, each with and without secrets) = 560 backgrounds. All 560 are identical between Chroma and the numpy store.
- **Deterministic probes** in the new environment (no torch installed): routing, world state and campaign all pass.

### 2. The service, measured at the WebSocket (10 turns)

| | Python | Frozen `.exe` |
|---|---|---|
| Service ready | 1.7 s | 4.4 s (first run) |
| First text | 4.4 s | 4.8 s |
| First audio | 4.4 s | 5.0 s |
| Audio after first text | 0.39 s | 0.41 s |
| Errors | 0 | 0 |

- The speech files are real speech (RMS ~2,500, a third of it pauses), 40–74 s per turn.
- Problems found and fixed on the way:
  - The frozen service crashed when Godot started it, since it had no console and so no stdout. It now logs to a file from its first line.
  - Godot sent the port as `47811.0`, because its JSON parser reads numbers as floats.

### 3. Through the Godot window: 50 turns per world, 3 rounds

The autoplay replays the Phase 0 inputs. It sends the next turn as soon as the previous one is done, with no reading time, which is the worst case for the voice. Every round had 0 errors, 0 spoken turns without audio, and 0 processes left running.

| Round, change | First text (Ledger / sci-fi) | Voice after first text, median (p90) | Voice > 1 s late |
|---|---|---|---|
| 1. first version | 3.5 / 5.2 s | 0.9 (2.1) / 0.7 (1.7) s | 22/45, 16/44 |
| 2. a speech thread per turn (the old turn's clause no longer blocks) | 2.5 / 5.2 s | 0.8 (1.8) / 0.7 (1.8) s | 16/46, 15/44 |
| 3. **+ CPU budgets (embeddings 2 threads, voice 12) + long clauses split** | **2.1 / 4.9 s** | **0.9 (1.4) / 0.7 (1.7) s** | 17/46, 13/44 |

The cause of the late voice, measured:
- **Contention between the two models on the CPU.** All of the delay is in the service; playback adds 0 ms. Kokoro takes 0.74 s alone and 1.3–2.0 s while the embedding model runs beside it, with both using every core. With the embeddings capped at 2 threads, Kokoro is back to 0.78 s.
- **Long first clauses:** a median of 11 words, up to 26. These are now split at "and", "as", "while" and similar words.

Round 3 in detail, by kind of turn (median / p90, in seconds):

| Kind of turn | Ledger: first text, voice | Sci-fi: first text, voice |
|---|---|---|
| NPC speaks | 2.1 / 5.7, 3.3 / 6.9 | 4.8 / 6.3, 5.1 / 8.2 |
| Referee, no NPC | 5.4 / 6.1, 6.2 / 7.4 | 5.6 / 7.0, 7.2 / 8.1 |
| Fast path | 1.8 / 2.3, 2.9 / 3.3 | 1.9 / 3.1, 2.8 / 3.8 |

### 4. Quality gate

The eval suite (refusals, companions, witnesses, tavern_night; 2 runs each) on the foundation code was compared with the Phase 0 gate (combo2). It passes at the same level:

| Check | Foundation |
|---|---|
| invented claims flagged and explained | refusals 10/10; tavern_night 9/10 (the known "someone entered the room" weak spot, which the control misses too) |
| no puppeting, right NPC, NPC no leak | 100% everywhere |
| recall | 100% everywhere (tavern_night was 83% in the Phase 0 gate) |
| no foreign items | 86% (companions), 90% (tavern_night), 100% elsewhere; the Nov 30 suite had 87% on companions |
| grounded (judged, noisy) | 50–60%, within ±12 points of earlier runs |
| time per turn | the same as Phase 0 (4.1–10.5 s) |

The new code can't change what the model reads (identical vectors, identical retrieval), so the differences are sampling noise.

### 5. Voice controls (the user's design, 3 Dec)

A first version stopped the voice when the player typed, pressed Esc or clicked. The user replaced it with this design:

| Rule | How it works |
|---|---|
| **Typing doesn't stop the voice** | Only **sending** a message does, with a 0.5 s fade. |
| **Each message has its own controls** | A message is one speaker's block: an NPC's line, or the DM's narration. The last N messages (`ADM_VOICE_HISTORY`, default 10, read by both the client and the service) get **Play/Pause** and **Replay** buttons. Older messages lose their audio and buttons. |
| **New messages play by themselves** | In order, one after another. Clicking the playing message pauses it, and stops the rest of that turn's autoplay. The next turn's messages autoplay again. |
| **No replay of audio still being generated** | Replay stays disabled until the service says that message's speech is complete (a new `voice_done` event). Pause and resume do work while it is generating. |
| **Cut-off messages** | Sending a message stops the service voicing the old turn, so the new turn gets the CPU. A message cut off that way has a Play button. Pressing it asks the service to voice it again (`voice_message`); its buttons are off until that is done, then it plays. |

**Test:** `--voice-test` presses the buttons like a player and checks each rule, every turn.

| Check | Run 1 (sci-fi, history 3) | Run 2 (Ledger, history 5) |
|---|---|---|
| A new message plays by itself | 7/7 | 7/7 |
| Replay refused while generating | 4/4 | 5/5 |
| Pause holds the position; play resumes | 7/7, 7/7 | 7/7, 7/7 |
| Replay restarts a finished message | 7/7 | 7/7 |
| Only the last N messages keep audio and buttons | 7/7 | 7/7 |
| The narration fades out on send | 5/6, see below | 6/6 |
| Play on a cut-off message: voiced again, buttons off meanwhile, then plays | not reached | 1/1, 1/1 |

- **Run 1's fade "failure":** a fast turn started its own voice 0.57 s after sending, so it overrode the old one's fade. That's correct behaviour, and the check now accepts it.
- **Run 1's missing check:** with a history of 3, the cut-off messages had already lost their audio before the check reached them.
- **Thin coverage:** the cut-off case came up only once across both runs.

## Open items

1. **The voice's slow tail.** About a third of turns start speaking 1.0–1.7 s after the text in this worst-case test. In real play the player reads before answering, so the previous turn's speech is finished and nothing competes. If it's still noticeable in play, options:
   - Kokoro on the GPU (onnxruntime DirectML or CUDA, small: 82M);
   - the first clause of a turn split even shorter.
2. **The embedding model swap to Granite R2,** a licence item: MiniLM's training data includes MS MARCO, which is research-only. Granite gives different scores, so the thresholds must be recalibrated, using the probes and the eval suite. It should be done before the release gate; it doesn't block the next phases.
3. **Process safety on Windows.** If Godot is killed (not closed), llama-server and the service keep running until the next launch, which kills them from a saved PID list. A Windows job object would end them with Godot, which needs a small native helper or GDExtension. Later.
4. **Not built yet in the client:** restarting a crashed process once, the hardware check, the world picker, settings. These belong to later phases (plan, sections 1 and 2).
5. **Docker.** The image still uses Ollama, torch and Chroma. It isn't part of the shipped game (plan, section 1: "drop Docker") and wasn't rebuilt.
