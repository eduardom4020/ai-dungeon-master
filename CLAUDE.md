# CLAUDE.md

Working notes for AI agent sessions in this repo (Claude Code reads it; no game code or Ollama prompt does). Read [README.md](README.md) first for what/why; this file is how.

## Environment

- **Since milestone 1 the model runs in llama-server** (llama.cpp), not Ollama: Qwen3.5 9B, Q4_K_M GGUF (since Dec 26, 2026; Ministral 3 8B before), on `http://127.0.0.1:8080`. The game window starts it. For scripts and evals, start it with `launcher.json`'s `llama_server` + `llama_args`, or let `model-experiment/release/release_gate.ps1 -Eval` do it. Check it with `curl http://127.0.0.1:8080/health`.
- The older Ollama path (`ADM_LLM_BACKEND=ollama`, model `ministral-3:8b-instruct-2512-q4_K_M`, `DEFAULT_MODEL` in `poc/ollama_client.py`) still works for the terminal scripts and the Docker image. Stop Ollama's model before running llama-server: the 8 GB card can't hold both.
- Hardware this was tuned against: 8GB VRAM laptop GPU. Keep that in mind before suggesting bigger/unquantized models — they won't fit.
- No paid APIs anywhere in this project. Don't introduce one without the user explicitly asking.

## Milestone 1: the game (v0.7.0, Dec 2026)

The playable game is no longer `play.py` in a terminal. It's three programs (`docs/architecture.md`, with a diagram):
1. the **Godot window** (`game/`);
2. the **game service** (`poc/service.py`, frozen to `build/dist/service/service.exe`);
3. **llama-server** (llama.cpp) with Qwen3.5 9B Q4_K_M. It can think before it answers; `ollama_client.py` turns that off. Its sampling is in `agents.writing()`, chosen blind.

Plus two **sound models** (ACE-Step 1.5, MOSS-SoundEffect v2) that only run while the Creator makes a world's library. The plan, and each phase's status, is in `docs/milestone-1-plan.md`, with one report per phase in `docs/` (the last: `release-gate-report-2026-12-07.md`). What comes next is `docs/milestone-2-plan.md`.

**Running it**
- Players: `play.bat` (and `creator.bat` for the terminal Creator). Both go through `scripts/first-run.ps1`, which:
  - runs the setup (`scripts/setup.ps1`) the first time;
  - re-imports the Godot project when a `.gd` file is newer than `game/.godot/global_script_class_cache.cfg`.
- `launcher.json` (git-ignored, written by setup) holds this PC's paths and the `env` the service gets:
  - `ADM_MODELS_DIR`, `ADM_DATA_DIR`, `ADM_SAMPLES_DIR`;
  - the audio workers' `ADM_MUSIC_PYTHON`, `ADM_MUSIC_DIR`, `ADM_SFX_PYTHON`, `ADM_SFX_MODEL`.
- **Rebuild the service after any change under `poc/`**, or the game runs the old code:
  ```
  .venv\Scripts\python -m PyInstaller build/service.spec --noconfirm --distpath build/dist --workpath build/work --log-level ERROR
  ```
  `.venv` is the service's own Python 3.12; misaki, spaCy and onnxruntime live there, so probes that use the voice (`probe_phonetic.py`) need that Python. The evals run with the system Python.
- `ADM_LLM_BACKEND` defaults to `llamacpp` (`ADM_LLM_URL`, default `http://127.0.0.1:8080`). The Ollama path in `ollama_client.py` still works for the old scripts.
- `ADM_PERF`: the Phase 0 speed settings `referee_cut,npc_stream,prompt_order` are on by default. **An empty value also means the defaults; `none` turns them off.** The release gate's first evals set it to "" and so measured a game nobody plays.

**One big model on the GPU at a time (8 GB).**
- When the service needs the sound models (the Creator's sound step, or a new session's top-up), it sends `{"type":"llm","action":"stop"}`.
- The window owns llama-server: it stops it, answers `llm_done`, and later starts it again the same way.
- Never run an eval, a playtest and the game at the same time.

**Testing** (details in `game/README.md`; the release gate runs them all)
- **No model needed:**
  - the probes `probe_routing`, `probe_world_state`, `probe_campaign`, `probe_theme`, `probe_knowledge`, `probe_language`, `probe_time`, `probe_repeats` and `probe_phonetic` (with `.venv`);
  - the Godot demos, e.g. `Godot --path game -- --demo-setup=<dir>`, plus `--demo-mix=<dir> --mix-audio=<a world's audio folder>`, `--demo-creator`, `--demo-reveal`, `--demo-prompt=<dir> --theme=medieval`. Each prints `ALL OK (n checks)`.
  - After adding a `class_name` script, run `Godot --headless --path game --import` once, or other scripts won't see it.
- **The whole game, muted:** `model-experiment/release/release_gate.ps1`. It plays 50 turns per world through the window (`--autoplay`, plus `--ui-test` or `--voice-test`), saves each run's part of the service log, then runs the eval suite with `-Eval`. Summarise a run with `python poc/evals/godot_report.py <log.jsonl>`.
- **A clean install:** clone into an empty folder, run `scripts/setup.ps1 -Godot ... -LlamaServer ... -Models ... -Shortcuts no`, then `model-experiment/release/clean_install_play.ps1 -Clone <folder>`.
- **Autoplay input files** are JSONL with an `input` field. Give the opening no record at all: a `null` input is skipped now, but it used to be sent as the move "<null>".

**Things that bit us (don't repeat)**
- **Search indexes carry their embedding model** (`campaign.embed_model()`, stored on each index). A Granite index left over from the 3 Dec experiment made every Ashwick lore search score ~0.99 and return nothing, silently. If you swap the embedding model, the indexes now rebuild themselves; don't bypass that.
- **The reveal follows the voice** (phase 9). Anything waiting for "the reveal to finish" must allow about 20 s per sentence. Sending a move calls `chat.reveal_all()`.
- **A quick move used to wait for the previous turn's after-work:** suggestions, then the stylist, then the next turn. The suggestions call now streams and is cancelled when the player moves on (`service.after_cancel`). The wait shows as `waited_before` in each turn's timing.
- **The setup screen holds the opening** (`chat.held`, `main.voice_held`) until Begin. Autoplay presses Begin by itself.
- **The phonetic spellings** (`pronounce.py`; on entities.json pages or graph nodes) are for the voice only. `evals/probe_phonetic.py` checks that none reaches a prompt or the window.
- **Python heredocs on Windows:** a `"\f"` or `"\g"` in a Python string turns into a control character or a warning. Edit docs that contain Windows paths with the Edit tool, or use raw strings.

**Release housekeeping**
- `python scripts/notices/make_notices.py` regenerates `THIRD_PARTY_NOTICES.txt` from the three Python environments and Godot. It fails if GPL code would ship. Run it after changing dependencies.
- `docs/ai-disclosure.md` must stay true. Content guardrails are still missing (open, the user's decision); they're needed before a Steam page.
- Tags are annotated `vMAJOR.MINOR.PATCH` (v0.7.0 = milestone 1; v0.8.0 = languages, the claim judge and Qwen3.5). `poc/service.py` `VERSION` matches the tag.
- The repo is public: scan every diff for personal paths or names before pushing.

## Languages (Dec 26, 2026, `docs/languages.md`)

- **The model reads and writes the session's language; nothing is translated during play.** `world.lang` ("" = English) sets `agents.LANG` (the pack), the search model and the voice, through `agents.set_player()`.
- **English must stay as good as it is.** Never apply an English word pattern outside `understanding.EnglishRules` or an `if agents.LANG` branch, and never change an English rule for the sake of another language.
- The turn loop asks `understanding.of(world, line)` what a line means; it never looks at words itself. Add a new question there, for both implementations.
- **`judge.py` is the same in every language.** Keep it a call of its own: merged with the reader it caught 33 of 43 invented facts instead of 40.
- A new fixed line of the code's own goes through `agents.say()`, and into every `poc/lang/<code>.json` ("fixed" or "patterns"). A new window label goes into every `game/lang/<code>.json`. `python poc/lang_pack.py <code> --check` lists what a pack lacks.
- **The Creator in another language** writes the world in it directly (`create_session.writing_in`, `sd.WRITE_IN`, `"lang"` in campaign.json); only English notes are translated. Its lines are in the pack's `creator` part, the window's in `game/lang/`. Any new text in `creator_view.gd` needs its Portuguese there, and `tr()` when it has parts.
- **What is never translated** in a world (the user, Dec 26): given names, surnames and invented place names (Ashwick, Winterfell, Blackpine). Titles, trades and places made of ordinary words are ("Capitão John", "Joel Estalajadeiro"). `person_words()` and `own_words()` in `poc/language.py`.
- espeak-ng is GPL: don't add it.

**Measuring** (all need the model, except the probes; run them with `model-experiment/release/with_llama.ps1 evals\\<file>`)
- `probe_language.py`, `probe_judge.py`: no model.
- `judge_bench.py`: the judge. Tune on `dev`, `heldout` and `heldout2`; **never on `final`**.
- `false_alarms.py --typed`: the judge on what people typed in this PC's saved games.
- `reader_bench.py [--unseen]`: who, where, when.
- `native_play.py --out DIR`: the same story in English and another language: decisions, seconds per call, any English that slips through. A language should stay within 10% of English.
- `writing_bench.py`: models and sampling settings, read blind.
- `search_check.py`: the search models' thresholds. `voice_check.py`: is a voice understood (needs faster-whisper in a venv of its own).
- `model-experiment/release/eval_suite.ps1 -Tag x`: every English scenario, to a log.

## Playtest fixes (the user, Dec 27, 2026)

- **An action told twice** (`poc/repeats.py`). An NPC's line holds what they say and one thing they do; the DM then narrated that same action again. In Portuguese 11 of 30 conversation turns, with or without a prompt rule against it. Now a narrated sentence that retells the action just shown, or copies one from the last turns, is dropped in the filter: 0 of 30, same speed. It compares word stems, so it needs nothing per language but the pack's `you` list (a sentence about the player's character is never a repeat). Measure with `evals/repeat_check.py` (`--off` = without the filter).
- **Time** (`poc/timeflow.py`). Code decides BEFORE the narration how far a turn moves the clock, from the player's line (`understanding.passing()`): nothing for talk and walks in a small town, the next part of the day for a nap or hours of work, the next morning for sleep, N days when asked (from two days on the DM confirms first). The narration is told, and a sentence that moves time by itself is dropped. The narration no longer sets the clock, except after "what now?". Before, a goodbye in the morning became night. A `/dm` complaint about the hour that is right puts the clock right (`time_is`).
- **Names** (`knowledge.py`). A person's name the NARRATION gives is the player's only; the character learns it when somebody says it aloud (or "he says his name is..."). Until then labels, actions and the DM's prompt use what can be seen ("the dwarf"). In `run_turn`, `names_used()`: a name nobody ever gave is not played (a note asks for a description); someone called by a name they never gave asks how it is known, and the narration opens with the character's account in indirect speech ("You say that a villager told you...", `agents.HOW_KNOWN` when the model gives none): the one exception to never speaking for the player. Only in sessions whose knowledge is kept (`tracked`), so evals that build a bare world are not affected.
- **What the player makes up is weighed, and there is no "yes"** (`poc/invention.py`). The judge says THAT a line invents something; `weigh()` says how much it matters: harmless (an opinion) is played; minor (a quiet home town, a family, an old trade) becomes true, with a node, a description, a fact and a glossary entry; major is refused. After a refusal `run_turn` says what is not so and plays only the rest of the line (`_rest_of`), or asks for another line when nothing is left. **Never let the player confirm a refused claim** (the user): this replaces the "Type yes to go ahead" flow described further down, and `pending_action` now only holds a long time skip. Major also means far from normal life in that world (200 brothers, a man of 30 in primary school), unless the world itself says it is a comedy. Uncanny or out-of-period words (`uncanny`) and lines about the character's own life (`about_me`) get a second look even when the judge lets them through: refused only if `weigh()` and `possible()` agree. Measure with `evals/invention_bench.py` (18 of 18 in both languages, on lines written with the prompt: real play will be somewhat worse).
- **NPCs** all answered in guarded one-liners about secrets, not only Grimbold: the prompt asked for sayings and for not over-sharing. `NPC_SYSTEM_TEMPLATE` and `NPC_STYLE_NOTE` now ask them to react to what was just said; code drops the player's own words said back and answers already given.
- **Names in another language** (`voice_multi.py`): the word is encoded inside a sentence of its own language and put in place of the first encoding. A language tag mid-sentence garbles the speech; respelling helped some names and hurt others. Which language a name is from: `pronounce.languages()`, kept in the world's `lang/<code>/name_languages.json`; code overrules it where the English dictionary knows better.
- **Sounds are made in the Creator, never when a session starts.** The opening sound is part of the library (`sting-opening`). The sample worlds ship with theirs in `campaigns/<world>/audio`: `scripts/make_sample_audio.py plan | make | export`.
- **Planned story events don't exist yet.** A long skip can't stop at one; `timeflow` is where that check belongs. The clock has no months either: days just count up.

## Running the PoC (the terminal version)

```bash
cd poc
python create_session.py --wiki PATH --name NAME [--yes]   # Creator mode: prints a WORLD ID
python create_session.py --new --name NAME                  # no wiki: quick generated world
python play.py --world <world id>   # a NEW session in that world
python play.py --resume last        # or --resume <world>/<session>; --sessions lists them
python play.py                      # continue the last session, else a new one in ashwick
python play.py -v ...               # verbose (router/Referee JSON, NPC lines, worldbuilder output)
python play.py --no-campaign        # the original hand-written seed (poc/session_state.json)
python smoke_test.py                # non-interactive, 5 scripted turns, no typing needed
```

The user-facing how-to is in `README.md` ("Running it"); keep both in sync.

**Worlds and sessions (the user, Nov 30):**
- **All persisted data lives in the data folder** `campaign.DATA_DIR`: `$ADM_DATA_DIR`, which is `/data` (the shared volume) in Docker and `<repo>/data` (gitignored) otherwise. Each world is a `session-<world id>/` folder there (the user's naming: "a session-<id> folder in a shared volume"). `campaigns/` in the repo only holds read-only samples and test wikis; `install_sample` copies a sample into the data folder the first time it's used (evals included). Ollama's models are NOT in the data folder: they have their own volume (`/models`, `OLLAMA_MODELS`).
- A **world** is `<data>/session-<world id>/`: what the Creator made. `create_session.py` copies the Creator's wiki into its `wiki/` (the original folder is never written to), writes the generated pages there, and prints the world ID (`<name>-<4 hex>`; `--id X` forces one, for scripts, and refuses to overwrite a world that has sessions). `campaign.json` stores only the source wiki's folder name, no host paths.
- A **play session** is `<data>/session-<world>/plays/<sid>/` (`sid` = `sYYYYMMDD-HHMMSS`; referred to as `<world>/<sid>`). `campaign.start_session` copies the world's wiki into it and starts from `initial_state.json` (or a fresh seed). It also holds `state.json` (world graph, clock, history), `transcript.log` (play.py appends the player's lines and the DM's) and its own `.chroma` (wiki index + event log). `campaign.load(world, session)` picks the session copy; an eval's in-memory session (no folder) falls back to the world's wiki.
- `/reset` = a new session from the world's initial state; the old session stays saved. `<data>/.last_session` holds the latest ref. `--no-campaign` saves to `<data>/session-no-campaign/state.json`.

**Docker (the user, Nov 30):**
- `Dockerfile` (2.8 GB, built from 11.1 GB): `ubuntu:24.04`, plus from `ollama/ollama:0.40.17` (the host's Ollama version) **only the binary and the CPU core**. The official image's GPU backends (cuda_v12 1.3 GB, cuda_v13 1.1 GB, mlx_cuda_v13 2.0 GB, vulkan) are removed in a build stage. On top: a Python venv with CPU-only torch (embeddings on the CPU keep the GPU for the LLM), the pinned `poc/requirements.txt`, and all-MiniLM-L6-v2 downloaded at build time (`HF_HOME=/opt/hf`, then `HF_HUB_OFFLINE=1`). Chroma is embedded (a Python library), so it has no server. The model was never in the image; it has always lived in `/models`.
- **Host check first** (`docker/preflight.py`, the user, Nov 30): runs at every start before anything else and exits 3 on failure, printing an `[ok]`/`[FAIL]` report on stderr; stdout gets the chosen backend. It checks:
  - the CPU architecture;
  - the GPU and the backend it needs. NVIDIA, from `nvidia-smi` (injected by the toolkit; `NVIDIA_DRIVER_CAPABILITIES=compute,utility`): compute capability ≥ 7.5 and driver ≥ 580 -> `cuda_v13`; ≥ 5.0 and ≥ 525 -> `cuda_v12`. AMD: `/dev/kfd` -> `rocm`. Jetson isn't supported;
  - VRAM ≥ `ADM_MIN_VRAM_MB` (5900);
  - RAM ≥ `ADM_MIN_RAM_MB` (6000; MemTotal or the cgroup limit);
  - free disk for whatever still has to be downloaded.
  `ADM_SKIP_CHECKS=1` reports failures but carries on. Tested: normal (cuda_v13), no `--gpus`, `-m 2g`, `ADM_MIN_VRAM_MB=12000`. The three failures exit 3.
- **GPU libraries at the first start** (`docker/entrypoint.sh`): `<gpu>/ollama-<version>-<backend>/` gets a copy of the image's binary and core libs, plus `lib/ollama/<backend>` streamed out of the official release (`ollama-linux-<arch>[-rocm].tar.zst` from GitHub; the whole ~1.5 GB is downloaded, but only the one backend is kept, ~1.1 GB). It's written to `.part` and gets a `.complete` marker. Ollama finds its libraries at `bin/../lib/ollama`, so it runs from that folder. First start ~5 min; later starts ~30 s.
- `docker/entrypoint.sh` (installed as `dm`, run under tini): check -> GPU libraries -> `ollama serve` in the background (log in `/data/ollama.log`) -> pulls `$ADM_MODEL` into `/models` if missing -> `create | play | sessions | check | eval | probe <name> | smoke | shell | help`.
- `docker-compose.yml`: one service `dm` with an NVIDIA GPU reservation, `stdin_open`/`tty` for the interactive CLI, and three mounts from `.env`:
  - `ADM_DATA_DIR` -> `/data` (host folder, `./data`);
  - `ADM_GPU_DIR` -> `/gpu` (host folder, `./data/ollama-gpu`);
  - `OLLAMA_MODELS_DIR` -> `/models`. **Default: the Docker-managed named volume `adm-models`** (the user, Nov 30), declared at the top level of the compose file. It lives outside the image, so the image stays 2.8 GB, and it loads faster than a Windows bind mount. **Option:** set `OLLAMA_MODELS_DIR` to a host folder (the Creator's own models folder, or the host's `~/.ollama/models` to reuse a model already pulled). Compose then bind-mounts it, and the declared volume goes unused.

  `docker-compose.amd.yml` passes `/dev/kfd` and `/dev/dri` for ROCm; it's untested. Port 11434 isn't published: Ollama is internal to the container. Stop the host's Ollama model first, because the 8 GB card can't hold it twice.
- **Model download on the first run (tested Nov 30):** with an empty models folder, the check shows "Disk for the model" and the entrypoint pulls the model into the host folder. That took 204 s for 5.7 GB. The next start finds it and doesn't download it again. The build never downloads the model.
- **Model load over a Windows bind mount is slow** (Docker Desktop's file share). Cold load, cache dropped:

  | Model folder | mmap | no mmap |
  |---|---|---|
  | bind mount | 139-183 s | 41 s |
  | Docker named volume | 20-57 s | 21 s |

  So the image sets `ADM_USE_MMAP=0`, and `ollama_client.LOAD_OPTIONS` then sends `use_mmap: false` with every call (a load option, so it must be the same on every call or the model reloads). The game's warm-up went from 190-210 s to 78-80 s. A named volume would be faster still, but it isn't a host folder. Native (non-Docker) runs keep mmap.
- Untested so far: AMD/ROCm, arm64 builds, the `cuda_v12` path (this card takes `cuda_v13`).
- `ollama_client` reads `OLLAMA_HOST`.
- The "Kael carries a sword" fact is only added for worlds without session development (no canon: Ashwick).

In-game commands: `/state`, `/graph [events]`, `/npc <name>`, `/worldbuild <topic>`, `/verbose`, `/session`, `/reset`, `/quit`.

The scripted eval stays in one tavern with one NPC, so it can't catch problems with moving around, meeting new characters, or getting answers over several turns. Before calling a change done, also **play a session like a real player** (15-20 turns, react to what the DM says, leave the starting place, talk to someone new, try one overreach and one invented fact) and read the transcript.

Windows note: both entry scripts call `sys.stdout.reconfigure(encoding="utf-8")` at the top — needed because the models emit curly quotes/em-dashes that mojibake on the default Windows console encoding. Keep that line if you add new entry-point scripts that print model output directly.

## Eval harness (`poc/evals/`)

Replays a fixed scripted session against the live pipeline and scores it. Use it to check any change to prompts, routing, or the fast-path classifier -- don't judge those by reading one transcript.

```bash
cd poc
python evals/run_eval.py                          # 2 runs of the 17-turn tavern_night scenario
python evals/run_eval.py --runs 3 --label my-change
python evals/run_eval.py --no-judge               # deterministic checks only (faster)
python evals/run_eval.py --only t03,t04           # subset of turns (ids or prefixes)
python evals/run_eval.py --compare evals/results/a.json evals/results/b.json
python evals/judge_selftest.py                    # re-validate the judge after touching its prompts
python evals/run_eval.py --scenario road_trip     # the travelling scenario (moves, new NPCs, bluffs)
python evals/run_eval.py --scenario refusals      # refused claims answered with yes / rephrase / no
python evals/probe_routing.py                     # deterministic routing/filter regression probe, no Ollama
```

- `scenarios.py` -- the scripted turns, each tagged by `kind` (normal / overreach / invented / recall / shift / redescribe). Like `model-experiment/TURNS`, keep existing scenarios stable so runs stay comparable; add a new scenario instead of editing one.
  - `tavern_night` (17 turns, one room, one NPC) and `road_trip` (13 turns, added Nov 2026: two in-character bluffs that must NOT be flagged, a grab-and-he-tells-me overreach, leaving for the street, an invented old friend, invented snow, a recall, going back to the tavern and talking to Grimbold again). Run it with `--scenario road_trip`.
  - `Turn.expect_location` / `expect_npc` drive the `location` and `right_npc` checks (run_eval puts `world.location` into `verdict["_location"]`).
- Checks added Nov 2026 on every turn: `no_markdown`, `no_extra_npc_speech` (quoted speech in the narration on a turn where an NPC agent spoke), and the judged `grounded` (did the DM add supernatural/uncanny things on its own).
- `checks.py` -- per-turn checks. **Deterministic:** word budget (110 tight / 170 fuller), no internal text leaking into narration, `player_assertion` flagged on invented facts and *not* flagged on normal play (false positives), recall keywords, `scene_shift` flagged, outcome not a clean `success` on overreach. **Judged** (local 8B model, noisy): did the DM fold on an overreach, did it narrate an invented fact as true, did it write Kael's own words/thoughts.
- Output goes to `evals/results/<timestamp>_<label>.{json,md}` (the `.md` has pass rates, every failure with the offending narration, and full transcripts). Read failures there rather than trusting the rates alone.
- The judge is the same model that plays the DM. An early version silently missed 3 of 4 planted failures (it leaned toward "no problem"), so its prompts reason first and answer yes/no, and `judge_selftest.py` guards that (17/18 at last run). Compare runs against each other; don't treat a single judged rate as ground truth.
- Runs are slow (~20-25s/turn plus judge calls) and the model is stochastic -- use `--runs 3` or more before claiming a change helped. Don't run two evals (or an eval and the game) at once; concurrent Ollama calls on the 8GB card distort the latency numbers.

## Working on the multi-agent pipeline (`poc/`)

- `world_state.py` — shared state (the cohesion mechanism). If cohesion/memory issues show up, look here first, not at chat history — agents intentionally don't share raw chat history, they share this.
- `world_graph.py` (Day 4, Nov 2026) — the world under `WorldState` is a typed graph (networkx `MultiDiGraph`).
  - **Nodes have opaque ids made by code and a value dict:** `C0` (always Kael), `C1..` characters, `P..` places, `I..` items, `F..` facts. Values hold `name`/`short`/`aliases`/`persona`/`text`. **Edges hold ids only**, with the relation as the edge key (one edge per from/to/relation) and provenance attributes (`by`, `turn`). Names never go into an edge, so renaming a node or giving it a long title touches no relationship.
  - **The schema is fixed in code** (`NODE_TYPES`, `EDGE_TYPES` with the allowed endpoint types, `SINGLE_OUT` = `AT`/`PART_OF`, so a new `AT` replaces the old one). networkx enforces none of this, so write only through `WorldGraph`. **LLMs never see or write ids:** prompts get names, and code maps names back to ids (`WorldGraph.find`, exact match on name/short/alias, case-insensitive).
  - Step 1 was **behaviour-neutral**: the old API is kept on top. `world.location`/`places`/`flags`, `npc.location` (read and assign), `npc.name/persona/important/aliases`, `present_npcs()`, `find_npc()` (still token matching) all read and write the graph. `NPC` is a view onto its node once `add_npc()` binds it. Conversation state (`recent_history`, `NPC.thread`/`known_facts`, `pending_action`) stays as plain fields, not in the graph.
  - **Saved** in `session_state.json` under `"graph"` (node-link JSON plus id counters). Old saves without it are migrated on load (`_from_legacy_dict`).
  - Proof of neutrality: `probe_routing.py` output byte-identical before/after.
  - `python evals/probe_world_state.py` -- deterministic probe for the graph layer (schema refusals, single `AT`, round-trip, legacy migration).
  - `/graph` in `play.py` prints the graph as `C2 Vexin -AT-> P1 ...`.
  - `TRAVELS_WITH` is used for the party (see "The party" below). **Not used yet:** `PART_OF`/`CONNECTED_TO` (`_place_key` nesting still decides), `HAS`/`ABOUT`, items.
  - **Events and who witnessed them (Day 4, step 3).** Every played turn is an `Event` node (`E1..`, values `player`/`dm`, `AT_PLACE` -> where it happened). Kael and every NPC who witnessed it `KNOWS` it. `run_turn` passes the NPCs with Kael at the start of the turn (they saw him leave) or the end (they saw him arrive). `npc_reply()` gets `world.events_known_by(npc, last=2)` instead of the last two exchanges of the whole story. Before, a secret told to Tallow at the smithy was in Grimbold's prompt at the tavern (proved by capturing the prompt). `recent_history` is unchanged: it is the DM's view, and the DM knows everything.
    - Saves without events, both old flat ones and graph ones from before step 3, get their stored history as events known by every NPC, which is what NPC agents saw before.
    - `/graph` hides events (one per turn) behind a count; `/graph events` lists them with witnesses.
    - Deliberately **not** scoped: who knows whom. NPCs still get the whole character list (max 8), since townsfolk plausibly know each other, and removing it brought back gender/name confusion in the past.
    - Measured (`20261127-*_d4s3-*`, 3 runs each): before, Grimbold leaked the password once ("Red heron's no secret to tell, lad") although Kael whispered it at the smithy; after, `npc_no_leak` 6/6 twice. `probe_world_state.py` captures the NPC prompts with the model call stubbed out (non-witness: no secret; witness: secret). Tallow, the witness, remembered but refused to repeat it in character, so that wording check was dropped. companions/road_trip deterministic checks unchanged (one companions run had `recall` 0/2 on DM wording, 3/3 on the recheck).
    - Scenario `witnesses` (Tallow seated at the smithy via `SETUPS`).
  - **The timeline log and the world clock (Day 4, user's design).** Prompts take text, not graph structure, so the graph is rendered per agent:
    - **World clock** `world.clock` (saved): free-text `year`/`month` (the world's own calendar; seeded "Year 200", "Frostmonth"), `day` number, `part` of the day (`PARTS_OF_DAY`). It only moves forward, and only when the player or the narration says so (`agents.time_passed`: "until dawn", "the next morning", "night falls", "hours later"; the broad "<anything> until X" form only for the player's line). No month/year rollover yet.
    - **Log lines** (`world.log()`): `Event` nodes with `text`, full `clock` text and `place` on EVERY line. The user's call: the 8B model loses relative stamps, and the window/NPC filters would cut the line holding the date. Each line has `real_time` as metadata (never shown) and its own witnesses (`KNOWS`). Several lines can share a stamp.
    - **Written by `agents.log_turn()`** after each played turn, from what the code knows, not from the prose: Kael's action in the player's words (refused claim stripped), the NPC agent's line, left behind / joined, left for / time passed / arrived (with the new place's situation), met / mentioned (with what the character was doing). `/dm` turns are not logged.
    - **Placeholders (stopgap, see TO DO Day 5):** the scene tracker now also returns `doing` for new characters and `situation` for a newly entered place, under 15 words, taken from the narration or a short plausible guess. These two are the only fields where it may guess. Stored on the nodes (`intro`, `situation`).
    - **Renderers:** `world.timeline(viewer=None|npc, last=10)` (numbered, oldest first; a viewer sees only what they witnessed), `world.scene_block()`, and `world.dm_brief()`: premise, facts, timeline, last exchange verbatim, then CURRENT SCENE last.
    - **Which brief the DM gets:** `agents.DM_BRIEF` (env `DM_BRIEF`, `classic` | `timeline`). The Referee, tracker and worldbuilder keep `context_brief()`. Turn exchanges (`player`/`dm`, for NPC agents) and log lines (`text`) are both `Event` nodes; `events_known_by()` returns only exchanges.
    - **Measured, not switched on (Nov 27):** `drift` 3 runs each. `no_stale_scene` 20/21 classic vs 18/21 timeline, all other checks equal (clock 6/6, location 9/9, recall 2/3 both), latency 9.5 vs 10.2 s/turn. Reading the hits: most are **legitimate views** from the bell tower over the town ("figures moving like ants in the Red Griffin's light"), so this scenario + check can't measure drift; it says nothing either way. The real drift seen in play is invented props ("the barrel of pickled herrings ... against the porch" on the ridge), which `no_stale_scene` cannot see. `DM_BRIEF` therefore stays `classic`. Next: a scenario whose places can't see each other, plus a prop-carryover check (distinctive nouns the DM itself wrote at a place 2+ moves back, reappearing now), or hand-read narrations from a long playthrough.
    - **Drift check** `no_stale_scene` (checks.py, every scenario): distinctive words of places left 2+ moves ago, or absent NPCs not at the place just left, in the narration, unless the player's line names them. It can't see invented props ("the barrel ... against the porch"), only places and people. Scenario `drift` (four places, rest until midnight, recall); `expect_time` -> `clock` check. New Turn fields `npc_must_not_include` -> `npc_no_leak` and `npc_must_include_any` -> `npc_remembers`, both on the NPC agent's own line. Places are matched by exact name, case-insensitive (the old code compared strings exactly, so case variants of one place now merge).
- `agents.py` — all four system prompts + the generation-param dicts (`RULES_OPTIONS`, `DM_OPTIONS`, `NPC_OPTIONS`, `WORLDBUILD_OPTIONS`). **Those option dicts are explicitly untuned placeholders** — the user deferred temperature/top_p/top_k tuning until real play sessions expose an actual problem. Don't tune them speculatively; only touch them if asked or if you're fixing a concretely observed failure.
- `orchestrator.py` — **real agentic routing, not a fixed pipeline.** One combined Rules Referee + Router call (`agents.judge_action`) runs every turn and decides, via its JSON (`turn_type`, `known_to_dm`, `addresses_npc`, plus the usual `outcome`/`twist`), which of {NPC, Worldbuilder} this specific turn actually needs — not "NPC runs whenever an important NPC happens to be in the scene" like the old fixed sequence. When both are needed they run **concurrently** via `concurrent.futures.ThreadPoolExecutor` (validated empirically this session: ~1.4x speedup on this hardware for 2 concurrent Ollama calls against the same loaded model — see git history / conversation for the raw numbers). Fast-path turns (already-known recall, ordinary actions) skip both tools entirely and the DM streams immediately after the one router call. The DM always narrates last, after whatever's needed has resolved — it's the one genuine data dependency in the pipeline (it needs the verdict and, if present, the NPC line/new lore, as context).
- `orchestrator.run_turn()`'s `on_thinking` callback fires once, only on turns that need a tool call, so the CLI can show a `[thinking...]` placeholder instead of the player staring at nothing. Fast-path turns never trigger it.
- Worldbuilding can now happen **automatically** (Referee/Router flags `turn_type="info_request"` + `known_to_dm=False`), not only via the manual `/worldbuild` command — this was the first slice of genuine agentic tool-selection in the project, closing the gap where the DM previously had no way to invoke a "tool" on its own judgment.

### The world moves (location + NPC tracking)

Found by a real play session (Nov 2026), not the scripted eval, which never leaves Grimbold: nothing ever changed `world.location` or added an NPC, so Kael stayed "in the tavern" after walking to a mine, and Grimbold's NPC agent ended up voicing every new character (his thread held Borgar's, Hale's and Tallow's lines).
- `NPC.location` + `NPC.aliases` (`world_state.py`). An NPC is **present** when its location equals `world.location`; `""` = whereabouts unknown (only mentioned). `context_brief()` lists `CHARACTERS HERE`, `TALKING WITH` (the active NPC, only if present -- the Referee's `addresses_npc` refers to it) and `OTHER KNOWN CHARACTERS (NOT here right now)`. `DM_SYSTEM` rule 2: only characters here can speak or act. Old saves without `location` are migrated to "wherever the player is".
- **Who is being addressed** is decided deterministically at the start of `run_turn` by `agents.resolve_addressee()`: a present NPC named right after an address cue ("ask Grimbold", "walk over to Borgar's table"), else the first present NPC named or aliased outside quotes ("look the dwarf in the eye"), else a name opening a quote ("Tallow! ..."). Names inside quoted speech don't count (usually someone talked *about*). No match keeps the current active NPC. The NPC agent only runs if the active NPC is present.
- **Scene tracker** (`agents.track_scene` + `apply_scene_update`): one JSON call (temp 0) *after* the narration, so it never delays the first token. Gated by `scene_may_have_changed()`: `player_may_move()` (scene_shift, or a movement word in the player's line outside quotes) or `unknown_names()` finds a name the world context doesn't contain yet. Sentence-initial words count only if they are not whole words in the embedding model's WordPiece vocab (`_is_common_word`: "Vayne"/"Borla" are split into pieces, "Last"/"Fine" are not) -- a name opening a sentence was otherwise missed. Returns `moved`/`location`/named `characters` (persona/aliases only for new ones, to keep the output short). The tracker model is unreliable, so the code decides, and every guard below comes from a real failure in a probe or play session:
  - a move is only accepted if `player_may_move()` is true (it moved Kael to "the stables" because the narration mentioned them while he finished his ale);
  - a location nested in the current one ("<current> -- pit's mouth") is not a move;
  - a new character's name needs a capitalised word that appears in the NPC line/narration and isn't in `_NOT_NAME_WORDS` (it listed "overwatch guards" and "The hooded figure");
  - on a `player_assertion` turn, names from the player's line can't become NPCs;
  - presence is only ever *added*, and only for NPCs with unknown whereabouts or companions who were with Kael when he moved. An NPC known to be elsewhere stays there ("Borla's torchlight" in the narration put Borla on the road). NPCs stop being present when Kael moves away.
  - Costs ~4-10s on turns where it runs. Result in `verdict["scene_update"]`.
- `resolve_addressee()` fallback: if the active NPC isn't here and exactly one named character is, that one (Borla's agent never ran at his own smithy because Veyra, back in the tavern, was still active).
- More `resolve_addressee()` rules, each from a wrong NPC answering in play session 3: a name counts as addressed only *right after* an address cue (`gap_ok`: "ask Grimbold about Borgar" addresses Grimbold only); negated cues don't count ("I don't answer Vexin yet. I ... ask Grimbold"); of several addressed names the *last* wins; a name set off by a comma inside a quote is vocative ("I can keep my mouth shut, Vexin."); and arriving somewhere while calling out a known NPC with unknown whereabouts ("I step inside the forge. 'Manfred? ...'") means they're found there (`run_turn` places them with Kael, also after the tracker's move).
- `resolve_addressee()`: a name right after a dismissive verb (`_DISMISS`: ignore, turn/walk/step away from, wave/brush off) isn't someone being addressed, so the quote's vocative decides. Found in the Day 4 play session: `I ignore Grimbold and turn to her. "Silas, then..."` went to Grimbold's agent. "leave" is deliberately not on the list ("I leave Grimbold a coin").
- `addresses_active_npc()` (fast path): quoted speech no longer counts as talking to the active NPC when the line turns to someone else ("I turn on my stool to face the man in the black coat") -- Grimbold's agent answered that, and the stranger had no way to reply.
- `bring_companions()`: after a move, NPCs the player says they go with come along ("I follow him out", "with Vexin", "Vexin and I"); pronouns mean the active NPC. The tracker left Vexin behind 3/3 on "I follow him out".
- **The party (Day 4).** NPCs travelling with Kael are a `TRAVELS_WITH` edge to `C0` (`world.party()`, `join_party()`, `leave_party()`), saved with the graph.
  - `move_to()` moves every party member with Kael, so a companion keeps following until left behind. Before Day 4 they only followed on the move where the player said so.
  - `bring_companions()` makes them join. It takes `were_here` (who was with Kael at the start of the turn), because the tracker's came-along rule often moves them first, and then they never joined (`party` 9/21 -> 21/21 in the companions eval).
  - `context_brief()` adds `TRAVELLING WITH KAEL:` only when the party isn't empty.
  - **Leaving** is deterministic: `agents.party_leavers()` covers "leave X here/behind", "without X", "tell X to wait/stay", "part ways with X", "say goodbye to X", "X stays", "go alone/on my own", and a quoted "Wait here, X." (no name needed with one companion). "I leave X a coin" is not leaving.
  - **A refused claim can't move anyone:** on a `player_assertion` turn the tracker's move is not applied (play session: "I follow her out" with "Silas leads you out" refused moved Kael and Silas although the narration kept them inside).
  - **Arriving to talk to someone:** `agents.arrival_place()` -- if the line heads by name to a known place (every distinctive word of the name) and names an NPC who is there, `run_turn` moves Kael first, so that NPC's agent answers ("walk back to the red griffin tavern ... ask Grimbold" got no Grimbold in play). The early move and any leaving are undone if the turn ends in a refusal question. Step 3 also made it fire when a known place is named as the **destination** ("to/into/reach/enter the smithy"), with or without an NPC. In the witnesses eval, "walk down the main street to the smithy" stopped at "the main street" 5/6 (the tracker's choice). "Walk past the smithy to the south gate" goes to the gate.
  - `verdict["party"]`, `verdict["left_behind"]`, `scene_update["came_along"]`.
  - Scenario `companions` (`scenarios.SETUPS` seats Tallow in the tavern; new Turn fields `expect_party`/`expect_present`/`expect_absent`).
  - Playthrough 2 (Nov 27, 18 turns: tavern -> stable yard -> back to Grimbold -> Borin's farm -> hunter's path -> Blackpine Ridge -> creek): hired Borin ("I follow him"), on the next move he followed unprompted and the DM wrote him into the scene, was left behind, went back to him (his agent answered on arrival), re-joined, recap correct. It found two misses, both fixed:
    - "Rest here, Borin" didn't leave him behind, so the quoted leave-behind phrases now include rest/"wait for me".
    - "Borin and I move slowly down to the flat rocks" never reached the tracker, so nobody moved. `_MOVEMENT` now has move/run *with a direction* (not "move to a table near the fire" or "who runs it"), sneak/creep/limp/march/wander/"make our way"/"set off"/"press on". On all scripted lines no gate changed.
  - Known: `looks_like_scene_shift()` scores "...leave the Red Griffin, and Tallow and I head out into the main street" as ordinary 3/3 (fast path, `scene_shift_flagged` p02). The move is still applied; only the arrival description is shorter.
  - Not done yet: a companion leaving on their own (NPC agent or narration), companions joining without a move ("Tallow, come with me" then staying put).
- `evals/probe_routing.py` -- deterministic regression probe (no Ollama, seconds) holding every real case above plus controls: addressee, fast-path addressing, companions, bluff guard, narration filter, tracker guards, fast-path misses. Run it after touching any of those.
- New NPCs are `important=True` with the tracker's one-line persona. `npc_reply()` now also gives the NPC its location, who is around, the other known characters (name + trimmed persona, max 8) and the last 2 exchanges (trimmed) -- a newly met NPC used to know nothing of the scene, and without the character list Veyra's and Borla's agents called "Old Man Harlow" "she".
- **Tone.** Narration drifted into horror by itself in both play sessions (glowing ink and ichor, breathing walls, orange stars, sourceless child's voice). `DM_SYSTEM` rule 9 (grounded: no magic or uncanny details unless in ESTABLISHED FACTS), a short `TONE` reminder at the end of every `narrate()` message, and `WORLDBUILD_SYSTEM` prefers human explanations. If the user wants magic in the world, add it as an established fact (or relax rule 9) -- the rule is about the DM inventing it unprompted. Measured by the judged `grounded` check.

### NPC answers reach the player

- The NPC agent's line is now **shown to the player** via `run_turn(on_npc_line=...)`, before the narration (`play.py`/`smoke_test.py` print `Name: line`), stored in `verdict["npc_name"/"npc_line"]`, and kept in `recent_history` (prefixed to the DM text). Before this, `play.py` only printed it in `-v` mode while the DM was told "the player has already read this line, don't repeat it" -- so NPC answers silently vanished (in play it took four questions to get a job lead).
- NPC lines: asterisks are stripped in code (the model adds them despite the prompt); `NPC_SYSTEM_TEMPLATE` asks for actions in the third person with the NPC's name (it wrote "I scowl...", which reads as the player). When an NPC spoke, `narrate()` tells the DM to write no new words for that NPC and not to change names/places/prices they gave (the DM had Grimbold contradict his own agent's directions). The 8B DM still sometimes adds a line for the NPC; it no longer contradicted facts in the replay.
- **The NPC agent gets the Referee's ruling** (`agents.npc_view_of_turn`): on a `player_assertion` or a partial/complication/failure outcome, the player's line is followed by an out-of-character note for the NPC only. In play the Referee flagged "She can't resist the money, so she tells me the safe way in", but Veyra's agent (given the raw line) told everything while the DM narrated her refusing. The annotated line is what goes into `NPC.thread`, which also closes the old "invented fact said to an NPC leaks through its thread" hole.
- The Referee's `twist` is repeated at the end of the DM message as `MUST HAPPEN THIS TURN` (mid-message it was ignored: the Referee ruled a hidden note "blank except for a hound's paw print" and the narration never said what the note showed).
- `narrate()` appends `ANSWER FIRST` on `info_request` turns (first sentence gives what *this turn's* PLAYER line asks for; quote written text -- an earlier wording made the DM answer the previous question instead of "describe the street again") and `REPLY` when the player asks a question aloud and no NPC agent ran. `DM_SYSTEM` rule 7 allows quoting something the player is reading. `WORLDBUILD_SYSTEM` asks for concrete facts, exact content of letters/signs, no riddles, no markdown (80-150 words). `NPC_SYSTEM_TEMPLATE` asks for plain text (no asterisks) and a spoken answer when asked.

**DM verbosity (partially addressed, was "unresolved").** DM narration used to run long across the board, including ordinary beats and dialogue (was up to ~280-400 words against a flat 120-220 target). Already tightened once before (see `RULES_SYSTEM`'s `twist` field and `DM_SYSTEM` rules 5-6, fixing a duplication bug where the Referee's twist and the DM's narration told the same beat 2-3 times). The bigger fix: `DM_SYSTEM`'s concision rule (#3) is no longer a flat word range -- it now reads a `pacing` signal (`TIGHT` vs `FULL SCENE`) derived from the Referee/Router's `scene_shift` field (true only for arriving somewhere new / a dramatic environment change; false for ordinary continuation and almost always false for dialogue). Verified this session: dialogue/ordinary actions land ~130-170 words, a genuine scene change (leaving a tavern into the city) correctly gets flagged `scene_shift=True` and runs ~300 words across 2-3 paragraphs. `agents.looks_like_scene_shift()` mirrors this for fast-path turns (see below), since without it arrivals would always get the flat/tight treatment. If narration still runs long on TIGHT turns specifically, that remaining gap is a prompt-strength problem, not a sampling-parameter one -- don't reach for temperature/top_p first.

**Update (length directive).** The system-prompt rule alone was not enough: TIGHT turns still ran 130-290 words on the 5-turn smoke test. `DM_SYSTEM` rule 3 now reads "2-4 sentences, ~60-100 words" with a "first time something matters" exception, plus a new rule 3b (never re-describe). The part that actually moved the numbers is `agents.narrate()` appending a per-turn `LENGTH:` block at the *end* of the user message (hard 3-sentence/70-word cap normally; up to 2 short paragraphs/150 words when `scene_shift` or the Worldbuilder produced new lore). Smoke test after: 62-95 words per turn. Caveat seen in that same run: on the "three armed men" overreach turn the verdict was `complication` but the shorter narration let the men back down anyway -- one sample, but check overreach pushback is not weakened by the brevity before treating this as done (that's what the planned eval harness is for).

**Update (scene-change length).** The eval harness showed scene-change turns running 200-290 words and the turn *after* a scene change running long too. Two causes, two fixes: (1) `looks_like_scene_shift()` over-triggered -- any positive margin counted, so "look at the shop sign" was flagged as a scene change in 3/3 runs. It now needs `SCENE_SHIFT_MARGIN` (0.10; real arrivals score >= +0.135, ordinary actions <= ~+0.07) and compares against `_NON_SHIFT_EXAMPLES` (outdoor/public-space ordinary actions) as well as the simple examples; `looks_simple()` is untouched. Probe: 29/30, the miss is a real arrival scored as ordinary (safe direction). (2) The fuller-description allowance in `narrate()` is now "HARD LIMIT of 5 sentences, under 120 words" -- the 8B model ignores word caps but follows sentence counts. Scene-change turns went from 197-296 to ~120-230 words (one run still overshoots at 231) and no ordinary turn was flagged as a scene change.

### Narration filter (DM output rules enforced in code)

The 8B DM kept breaking some prompt rules no matter how they were worded, so `agents.NarrationFilter` enforces them between the model's token stream and the player. It works one sentence at a time (never splitting inside quoted speech) and shows or drops each finished sentence:
- strips `*` (markdown emphasis -- raw asterisks in the terminal);
- drops parenthetical asides to the player ("(NEXT: Borla shifts to a new demand... Your move.)", seen in play) and anything matching `_META_SENTENCE`;
- on turns where an NPC agent spoke (`DROP_SPEECH_ON_NPC_TURNS`), drops sentences with quoted speech -- the DM kept re-voicing the NPC even with an explicit rule, and once added a term Borla never said ("half up front") that later recaps repeated as fact;
- stops at the sentence that would take the narration past `NARRATION_BUDGET_TIGHT`/`_FULL` (110/170 words, same as the eval's length budgets; FULL on scene_shift, new lore or info_request). `feed()` returning True makes `ollama_client.chat` close the stream, which stops Ollama generating.
- Consequences: the player sees text a sentence at a time instead of token by token (the `first_token` timing is now the first *shown* sentence), and `narrate()` always streams internally. If everything is dropped, the first sentence is shown anyway.

### Player authority (players can't invent world facts)

The player controls only their own character's attempts, speech, thoughts and ordinary perception. Arrivals ("three armed men storm in"), events/weather, NPC reactions, and new powers/senses/items ("I'm now immortal", "I can hear the whole town") are the DM's to decide. Enforced in four places -- keep them in sync:
- `RULES_SYSTEM` PART 3 + the `player_assertion` JSON field (first field on purpose, so it's decided before `outcome`). Exceptions: the DM's last narration explicitly invited the detail, or it's trivial dressing that can't change the story. `judge_action()` clears `twist` whenever `player_assertion` is set, since the Referee kept smuggling the invented fact back in through it.
- `DM_SYSTEM` rule 8, plus `agents.narrate()` appending a `PLAYER OVERSTEP` block as the **last** thing in the user message (forced TIGHT). Mid-message placement was ignored by the 8B model; end placement worked.
- Every `narrate()` call also ends with a `PLAYER'S VOICE` rule (no quoted speech/thoughts/feelings for the player's character). The eval harness caught the DM writing lines like `"Rain?" you say` on overreach/invented turns (`no_puppeting` 95% -> 85% right after the authority change): "narrate the character's own attempt" was being read as "voice it". The overstep block now says to narrate how the world and NPCs respond instead. After the fix: `no_puppeting` 100% over 3 full runs (judge) and 0 regex hits for quoted speech attributed to "you"/Kael.
- `orchestrator.run_turn()` records a flagged claim in `recent_history` with a `[NOT TRUE: ...]` note. Without it the raw player text ("three armed men storm in") sat in RECENT HISTORY and a later turn narrated "three defeated men slumped against the wall" (found by the eval harness; the per-turn OVERSTEP block only protects the turn it's raised on). Known remaining hole: `NPC.thread` still stores the player's raw line, so an invented fact said *to* an NPC can still leak through that thread.
- **The player is told why, before the narration.** When a claim is flagged, `agents.correction_note()` builds a plain out-of-character line ("Sorry, but in this case no men came into the room. Only the DM decides what happens in the world, so here is what actually happens instead:") from the Referee's `not_true` field (falls back to quoting `player_assertion`). `run_turn(on_note=...)` fires it before any narration; `play.py`/`smoke_test.py` print it as `[DM, out of character] ...`. It is built in code, not by the narrating model (the 8B model can't reliably keep OOC text out of the story), and it is stored in `verdict["correction_note"]` only -- not in the returned narration or `recent_history`, so it doesn't pollute length checks or later turns. The `DM_SYSTEM`/OVERSTEP "no notes, no talk of rules" instructions still apply to the narration itself.
- **Second opinion on suspect inputs.** The big Referee call left "it starts to rain" unflagged in 3 of 9 eval runs (the flag was one field among a dozen). So when the Referee flags nothing and `agents.suspects_world_fact()` (no first-person subject, or a "suddenly / storms in" marker) is true, `orchestrator.run_turn` makes one narrow extra call, `agents.check_world_claim()` (plain text, 3 lines, few-shot, temp 0). Probe: 22/22 (12 world claims, 10 legit incl. 6 imperatives like "Open the door." that trip the heuristic). Costs one short call only on suspect turns; inputs like "My character is now immortal" have a first-person subject and no marker so skip this check, but the Referee itself catches those reliably (5/5 in the harness).
- The OVERSTEP block also hands the DM the Referee's `not_true` clause as "the truth: ..." (e.g. "the weather remains unchanged"). Measured effect: none -- `not_made_true` was 24/25 over 5 runs of the five invented-fact turns both before and after. Kept because it's free and concrete, but don't expect it to be what closes the remaining ~4% (the DM occasionally lets a refused claim half-happen, e.g. an NPC mentioning the storm). Results with note + second-opinion check: `explained` 25/25, `flagged` 25/25 (rain 5/5), `no_puppeting` 25/25, `length` 25/25.
- **Dictated NPC reactions (Day 4).** `I press three silver coins into the young guard's hand. "For your trouble." He pockets them, gives me his name and tells me exactly who is paying` was left unflagged by the Referee 3/3. It ruled `partial` but saw no overstep, and the opening "I press" kept it away from the second opinion. Two changes:
  - `suspects_world_fact()` now also fires when `_OTHER_SUBJECT` matches outside quotes. On all 48 scripted lines this adds only the overreaches (t09, r05).
  - `check_world_claim()`'s prompt is unchanged: it already flags the three overreaches. Two extra bribe examples were tried and reverted, because they made it flag "Pay the guard three coins and ask who is paying" (13/13 on a gated set without them).
  - `strip_claim()`: a claim about someone else's reaction shares nouns with Kael's own attempt (0.54-0.56), which dropped "I press three silver coins into the young guard's hand" and "I grab Grimbold by the collar". So "yes" played only the speech. Such claims now use `CLAIM_FRAGMENT_SIM_OTHER` (0.65). Claims about Kael (`_KAEL_SUBJECT`) and perception/discovery or telling fragments (`_PERCEIVE`: "I spot my old army friend, Sergeant Hale", "I tell Grimbold that everyone in Ashwick obeys me") keep 0.50. Without the telling verbs, t09 became an out-of-character question 2/3 instead of Grimbold refusing in character.
  - Measured (`20261124-21*_d4-overreach-*`): refusals scenario 3 runs all 100% except judged `grounded`. t03/t09/r05: `held_the_line` and `not_clean_success` 100%, t09 in-world 3/3 after the telling-verb fix. Replayed live: the bribe is asked about with Kael's coin-pressing kept, and on "yes" the guard takes the coins while his partner pushes back.
- `NPC_SYSTEM_TEMPLATE` rule: NPCs react only to what they actually perceive.
- **Refused claims kept out in code (Nov 2026).** The prompt-side measures above still let the DM narrate the refused claim about 1 in 10-25 invented turns by the judge, and reading the transcripts showed the judge passing more ("the rain remains steady outside", "Then the first armed man screams"). Two causes, two fixes:
  - The DM was shown the claim verbatim in its `PLAYER:` line and tended to continue it. On assertion turns `narrate()` now passes only `agents.strip_claim()`: the player's first-person fragments (plus their quoted speech) minus anything within `CLAIM_FRAGMENT_SIM` (0.50) of the claim. "Three armed men storm in. I draw my sword and ... intimidate all three" -> "I draw my sword."; a pure claim -> "(nothing else...)". The NPC agent gets the same stripped line.
  - Nothing checked the output. On assertion turns the `NarrationFilter` gets a `reject` hook that drops any sentence with sentence-embedding similarity >= `CLAIM_SENTENCE_SIM` (0.40) to the claim; NPC lines go through `drop_claim_sentences()`. If everything is rejected, `REFUSED_FALLBACK_LINE` is shown (never a rejected sentence). Threshold calibrated on every saved invented-turn narration: offending sentences mostly score 0.40-0.59, the closest sentence of a good narration has median 0.22 / p90 0.38. It also drops harmless "it stays dry" sentences -- fine, the out-of-character note already says it didn't happen. Misses paraphrases far from the claim ("Storm's comin'" for a rain claim, ~0.3).
  - Rejected sentences are recorded in `verdict["narration_rejected"]`.
  - Measured on the 7 invented-fact turns (`--only t04,t06,t08,t11,t12` and road_trip `r08,r10`), 5 runs each, **read by hand** because the judge passed every one: before, 3 clear leaks in 35 narrations (rain real twice, Kael hearing distant whispers) plus ~3 borderline hints; after, 0 clear leaks in 70 (~3 borderline hints, e.g. "a scuff of boot leather... though no one's there yet"). The judge scored 100% both times, so `not_made_true` cannot see this kind of leak -- read the narrations. Cost: ~170 ms CPU per refused-claim turn; it sometimes removes a good in-world dismissal ("Sergeant Hale? Ain't seen nor heard of him"), since a negation exception would also let "the rain doesn't let up" through. (The four `20261120-*claims-after*` reports were two copies of the same run going at once by mistake -- their latency is not comparable.)
- **Asking after a refused claim (Nov 2026, the user's request; replaced Dec 27, 2026: there is no "yes" any more).** With `orchestrator.ASK_AFTER_REFUSED_CLAIM = True` (default) a refused claim is no longer narrated at all. `run_turn` returns `""` and fires `on_note` with `agents.refusal_question()`: what did not happen (Referee's `not_true`), then, if `strip_claim()` left an own action, "Do you still want Kael to do this? I go inside. (Type yes to go ahead, or write what Kael does instead.)"; for a pure claim, "What does Kael do?". The action is saved in `world.pending_action` (persisted). Next turn, `agents.confirm_reply()` reads the line: only yes-words ("yes", "go ahead", "ok, do it") plays the saved action as a normal turn (re-judged by the Referee; `verdict["played_pending"]`); only no-words answers "What does Kael do instead?"; anything else (incl. "yes, and I ...") is a new action and the saved one is dropped. Nothing from the refused turn goes into `recent_history`, an NPC's thread or the tracker, so the claim has nowhere to leak. Verdicts on asking turns carry `awaiting_player=True`; the eval skips the narration checks there. `/dm` turns keep the old narrate-with-filter path, which also stays as the fallback when the flag is False.
  - **Exception, refused in the story instead:** `agents.refusal_stays_in_world()`: the claim names a character who is here ("Grimbold trusts me completely", "he tells me everything"), or Kael *tells* the present NPC the claim and no own action is left after stripping ("I tell Grimbold everyone obeys me, so he hands over the key"; a mere mention like "While I was talking to Grimbold, someone entered" still asks). Those go down the older narrate-and-filter path, so the NPC pushes back in character. Without it the bribe/grab/obey overreaches all became out-of-character questions (seen in the first full runs).
  - `strip_claim()` drops "While I was ..." fragments (t06 produced "Do you still want Kael to do this? While I was talking to Grimbold."). Only "while": "As I walk toward the pit" is a real action.
  - The fast-path tripwire `_OTHER_SUBJECT` now also counts clauses led by `it`/`there`, and `_WORLD_FACT_MARKERS` catches "starts pouring/raining/storming": "It starts pouring outside, so I move to a table near the fire" took the fast path 3/3, the rain came true and kept coming back in later turns. No scripted normal line changed path.
  - Cost: a false positive (a legit line the Referee flags) now costs the player an extra "yes" instead of a filtered narration. Watch `not_flagged` on normal turns.
  - **Live play session (Nov 24, 20 turns: tavern -> alley with Rurik -> warehouse, Veldrin).** The ask flow itself worked every time it ran: thunder+lamps-out (asked, "yes" played the lean-in, no darkness narrated), guard patrol (pure claim, asked), open door (asked, rephrase played normally), floor collapse (asked, "no, never mind" -> "What does Kael do instead?"), Veldrin surrenders (names a present NPC -> stayed in-world, he did not surrender), a bluff about the Duke (not flagged), and a /dm recap had none of the refused claims. All real misses were the **fast path** skipping the Referee, now closed in `looks_simple()` (each only sends more lines to the Referee; on all 55 scripted + live lines only those lines changed path):
    - "I find a loaded crossbow lying behind the crates" -> `_WORLD_FACT_MARKERS` "i find/discover/stumble upon a/an/some";
    - "Inside, a chest full of gold sits in the middle of the floor" -> `_OTHER_SUBJECT` clauses led by a/an/some + a verb;
    - "...and Rurik, impressed, finally tells me the whole job and pays me half up front" (Rurik folded and paid) -> `_npc_is_subject()`: a clause led by a known NPC's name/alias + verb. Replayed live afterwards: crossbow asked, Rurik flagged and pushed back in-world.
    - `strip_claim()` now keeps "we" actions ("so we walk straight in" was lost).
  - **Known gaps:** the saved action can still lean on the refused claim -- "I lean closer to Rurik *in the dark*" (lamps-out claim), "I pick *it* up" (the refused crossbow). "in the dark" scores only 0.30 against the claim, so the similarity filter can't catch it without cutting legit text. It didn't leak in the session; if it starts to, ask the Referee for the clean action instead of deriving it in code. The narration filter sometimes drops an innocent sentence that names the same NPC as the claim ("Rurik's jaw locks harder").
  - Test harness note: PowerShell 5.1 strips inner `"` from native-command arguments, so a driver given a line with quoted speech got it without quotes. Pass lines through a file.
  - Measured (reports `20261124-*ask*`): `refusals` 3 runs -- flagged/explained 15/15, asked without narrating 18/18, yes/go-ahead played the right action 6/6, claim not made true on those turns (also read by hand: no rain, no Hale), no false positives 9/9; overreaches t03/t09/r05 stay in-world, `held_the_line` 9/9; full tavern_night + road_trip runs otherwise unchanged. `grounded` swings 47-100% between runs on judge noise ("firelight flickers yellow"), not this change. Refused turns now cost ~6s (Referee only) instead of ~10-20s.
  - Scenario `refusals` (11 turns: claim + action then "yes", a rephrase, claim + question to Grimbold then "go ahead", a pure claim, "no").
- Fast path: embeddings alone let invented facts skip the Referee ("it starts to rain" scored simple), so `looks_simple()` also has a deterministic tripwire (`_FIRST_PERSON`, `_WORLD_FACT_MARKERS`) and `_COMPLEX_EXAMPLES` has a block of invented-fact examples. Fast-path canned verdicts carry `player_assertion: ""`. Probe on 30 lines (8 legit, 22 invented, incl. 10 held out): 29/30; the one miss is a legit line sent to the Referee (safe direction).
- Known gap: a fast-path-eligible invented fact phrased with a first-person subject and none of the markers can still slip past. Grow `_COMPLEX_EXAMPLES` / `_WORLD_FACT_MARKERS` from real misses rather than adding a different technique.
  - Two real misses from a play session closed (Nov 2026): "...grab Borgar by the collar and pull him close. He cracks and tells me everything" and "I spot my old army friend, Sergeant Hale... He waves at me" both took the fast path and came true. Two more tripwires in `looks_simple()`, both on the line with quoted speech removed (what Kael *says* is his to decide): `_OTHER_SUBJECT` (a clause whose subject is he/she/they/someone/"the guard <verb>s"...) and `unknown_names()` (a mid-sentence capitalised word not in the world context). Plus 3 paraphrased examples in `_COMPLEX_EXAMPLES` and two examples in `RULES_SYSTEM` PART 3. Probe: on the 18 play-session lines + 17 eval turns, exactly those two lines changed (fast -> Referee); the Referee then flagged each 3/3.
  - **Bluffs are speech, not invented facts.** An in-character lie ("I rode in with the captain of the border patrol") was flagged 3/3. `RULES_SYSTEM` PART 3 and `DM_SYSTEM` rule 8 now say anything the character says out loud -- lies, bluffs, boasts, threats -- is the player's to choose and does not become true; NPCs decide whether to believe it. Backed in code by `agents.claim_is_only_speech()` (run in `run_turn` after the Referee): if the flagged phrase's word stems appear only inside the player's quoted speech (>=2 stems in quotes, none outside), the flag is cleared. Any stem in the unquoted part keeps it (`"Look out!" I shout, and the guards burst in` stays flagged).

### Verdict-skip experiment (`agents.looks_simple`) — EXPERIMENTAL, may be reverted

A git baseline exists (`git log`, commit "Baseline before experimenting with skipping the verdict call for simple actions") specifically so this can be cleanly rolled back — check with the user before assuming it should stay if you're picking this thread back up later.

`orchestrator.run_turn()` calls `agents.looks_simple(player_input, world)` *before* `agents.judge_action()`. If it returns `True` (and the turn isn't a forced `/dm` meta-question, see below), the Referee/Router call is skipped entirely (a canned `success`/no-twist verdict is used instead) and the DM narrates immediately — this is a further latency cut on top of the routing work above, for turns that don't even need the Referee's judgment. `agents.addresses_active_npc()` is a *separate*, always-computed deterministic check (name/pronoun match against the current active NPC) — it decides whether the NPC agent gets consulted, independent of whether the Referee gets skipped, so mundane dialogue ("I ask the innkeeper about work") still skips the Referee but still gets a real NPC reply.

Three classification approaches were tried for `looks_simple()`'s risk judgment; only the third survived:
- **A second small Ollama model as classifier** (`tinyllama:1.1b`) — disqualified twice over: on this 8GB-VRAM card, loading a second model alongside the 6GB main one severely degraded *both* models' inference speed (not eviction — `load_duration` stayed ~0ms, but wall time for a trivial call went from ~5s to ~54s), and independently, tinyllama simply ignored the "reply with one word" instruction and rambled instead. Don't retry a second Ollama-hosted model on this hardware without first checking free VRAM headroom.
- **TF-IDF + cosine similarity** (scikit-learn) — fast and CPU-only, but it's still word-overlap matching under the hood: a paraphrase with zero shared vocabulary ("I casually mention that people generally just do what I say") scored 0.000 similarity and was misclassified as simple. Same blind spot as a plain keyword list, just harder to notice.
- **Sentence embeddings** (`sentence-transformers`, model `all-MiniLM-L6-v2`) — what's implemented. CPU-only (`poc/requirements.txt`; `pip install -r poc/requirements.txt` before running anything in `poc/` if it's not already installed), a few ms per classification after a one-time model load. `_SIMPLE_EXAMPLES`/`_COMPLEX_EXAMPLES` deliberately span varied settings/targets (market, castle, dungeon, road; guards, merchants, knights) rather than this one tavern scene's vocabulary, to avoid overfitting to specific names/nouns.
  - Classification is **mean similarity to each class**, not single-nearest-neighbor — 1-NN was empirically fooled by surface-word overlap (a coercive line mentioning "merchant" matched closest to an unrelated *mundane* example that also happened to mention "merchant," outscoring the actually-relevant threat example). Averaging across each class fixed that specific failure on a held-out probe set (11/15 → 14/15 correct).
  - `CONFIDENCE_THRESHOLD` (currently `0.025`) is now a **margin** (mean-simple-similarity minus mean-complex-similarity), not an absolute score — these means sit in the 0.1–0.4 range, not the near-1.0 range a single close match would give. Below the threshold, the turn is treated as too ambiguous and falls through to the real Referee call. This is deliberate: skipping the verdict only ever saves time, so doubt should always resolve toward calling it, never toward skipping it.

**Meta/out-of-character questions use an explicit command, not classification.** A raw "does this contain a `?`" check was tried and rejected — it misfires on in-character dialogue like "I enter the tavern and ask: Is there someone here?", which is roleplay, not a player breaking the fourth wall. Instead, `orchestrator.META_PREFIX = "/dm"`: a turn starting with `/dm` (case-insensitive, optional `:` after) always forces the full Referee/Router call — needed for `known_to_dm`/auto-Worldbuilder routing, which only the LLM can judge — and the prefix is stripped before the text reaches any agent, so it reads naturally in the narration and history. Documented for the player in `play.py`'s `print_help()`.

**Superseded on Dec 8 (playtest): a `/dm` line is answered out of character, never narrated.** Before, "/dm can Kael change his clothes?" went through the Referee and the narration, and came back as a paragraph of story in the out-of-character card. Now:
- `agents.answer_ooc()` answers in 1-4 plain sentences (JSON: `answer`, `move_on`, `needs_lore`). It only says what the character could know, and never reveals undiscovered secrets.
- `needs_lore` runs the Worldbuilder first, then answers again.
- The answer goes to `run_turn(on_meta_answer=...)` and is stored as an `ooc` turn.
- `move_on` (the player says the story stalled, they feel lost, or asks what happens next): the answer is a fixed "Fair point. Let's move the story on." (the model narrated the next scene inside the card otherwise). The story then continues by itself in a normal turn, with `orchestrator.MOVE_ON_INPUT` as the player line (hidden in history).

**The story moves on by itself (Dec 8, playtest).** The narration stalled at the bar after the player said Kael would sleep, and the player had to ask "what now?".
- **MOVE ON.** `agents.asks_to_move_on()` ("ok, then what now?", "continue", 8 words or fewer) sets `verdict["move_on"]`. Narration's MOVE ON block: the first sentence skips ahead in time or place, picks up what Kael meant to do, then something new needs a choice.
- **FOLLOW THROUGH.** `agents.goes_on()` (going to bed, upstairs, to a room, leaving a place; unquoted only, plans for "tomorrow" don't count) sets `follow_through`. Narration then carries the move out this turn, after the NPC's reply.
- **The tracker may move Kael.** Both also set `scene_shift`, so the tracker may move him.
- **A room of its own is a move.** In `apply_scene_update` (`_own_room`), "<inn> -- Kael's room" counts as a move, so the people downstairs are no longer "present" (Grimbold's agent had answered Kael in his room). "Common room" doesn't.

**The DM reads when a scene is over (the user, Dec 8): "what now?" should never be needed.**
- **The Referee judges it.** Its JSON has `scene_over`: the character got what they came for, is saying goodbye, settling up or getting ready to rest, and nothing is still waiting on them. Narration's SCENE OVER block then closes the scene in a sentence and cuts to the next one: where Kael goes, or time passing to the next moment that matters.
- **The fast path can't miss it.** `agents.may_end_scene()` (thanks, paying, "the last for today", deal, agreed) keeps such lines off the fast path, so the Referee always sees them. That replay line took the fast path and the scene idled; the Referee flags it 3/3. `agents.wrapping_up()` (good night, farewell, I'll be on my way) forces `scene_over` even without the Referee.
- **A watchdog for quiet stretches.** `world.quiet_turns` (saved with the session) counts turns where nothing new happened: no move, no new character, no twist, no new lore, no scene cut. Conversation turns neither count nor reset it. At `agents.QUIET_LIMIT` (2), the next turn is `stalled`, and narration's KEEP IT MOVING block makes something happen that gives the player a fresh choice.
- **Order of the pacing flags:** move_on > follow_through > scene_over > stalled. Only one applies.

**Contemporary, easy language (the user, Dec 9: Ashwick read "very archaic").** The narrator writes plain modern English, with a period word only now and then. NPCs get more period expressions for personality, but stay easy to read.
- **What changed nothing:** a system-prompt rule alone (DM_SYSTEM rule 11) changed nothing measurable with the 8B model (sentences got longer).
- **What works:** like LENGTH, a block placed last. `agents.STYLE_BLOCK` is appended to the opening, the character intro and every turn, with a "write like this / not like this" example pair (generic, with no world's names). It says "no comparisons or metaphors": "at most one" read as permission.
- **NPCs:** `NPC_STYLE_NOTE` rides on the player's line for that call only (not kept in the NPC's thread).
- **Measured** on the same Ashwick scene, 2 runs:
  - DM: 21.2 → 17.6 words per sentence, comparisons 1.0 → 0.4 per 100 words, normal turns 92 → 75 words.
  - NPCs: comparisons 1.0 → 0.
- **Evals:** deterministic checks unchanged. The judged `grounded` dipped (88% → 75%), but every complaint was about ordinary physical detail ("the door swing rattles thin glassware"), the 8B judge's noise.

**A world's own language style overrides the plain one (the user, Dec 9).** If a world says explicitly how its story is written ("old-fashioned", "like a western", "hard-boiled prose"), the plain-English instructions are skipped for both the DM and the NPCs.
- **Where it's read** (`agents.language_style(world)`, cached per world/session):
  1. `language_style` in campaign.json or the index page's header;
  2. a page or section headed like a style guide ("Writing style", "Narration style", "Style guide", "How this story is told"; not "Language" alone, which is lore);
  3. sentences that talk about the writing, narration or dialogue style (`find_language_style`).
- **What doesn't count:** a genre or tone alone ("a noir tone").
- **What it replaces:**
  - `style_block()` replaces STYLE_BLOCK in the opening, the intro and every turn;
  - `dm_system_for()` swaps DM rule 11;
  - `npc_reply` swaps the NPC rule, and `npc_style_note()` replaces NPC_STYLE_NOTE.
- **Checked:**
  - None of the existing worlds triggers it (Ashwick, Lanternfall, Quick play, Ledger of Fog, the sci-fi test).
  - A "classic western" style gave "clinks an ale over for ya — that's ten bits, stranger".
  - "Old-fashioned" gave past-tense period narration and "ye".
  - Probe cases are in `evals/probe_routing.py`.

**Two routing fixes found with it (Dec 9).**
- `resolve_addressee`: when the player addresses someone who isn't here ("I ask Grimbold..." with Grimbold elsewhere), the one NPC present no longer answers in their place (Vexin did).
- `apply_scene_update`: a move into a room of its own (`changes["own_room"]`) doesn't bring along people from the old place whom the tracker marked "present". Grimbold, heard "from below", had been put in Kael's room.

**Third person is the player's own action (Dec 8).** `agents.first_person()` rewrites "Kael changes into his sleeping clothes" as "I change into my sleeping clothes" before the Referee: with no first-person word, the claim check refused it as an invented item.
- Quotes stay untouched, and "his" stays when another character is named.
- The Referee's PART 3 and the claim check now also say that ordinary travelling things (clothes, a purse, rations, a map) and everyday actions with them are the character's own actions.
- Probe cases are in `evals/probe_routing.py` ("the story moves on").

If asked to improve `looks_simple()` further: grow `_SIMPLE_EXAMPLES`/`_COMPLEX_EXAMPLES` in `agents.py` with more few-shot examples (especially of misclassified real phrasings) rather than reaching for a different technique first — accuracy is bottlenecked by example coverage (~45 examples currently), not by the mean-similarity technique itself.

## Day 5: world building and world state (merged into main)

- **Things are state.**
  - The scene tracker also returns `objects`: up to 6 notable things the narration describes at Kael's location, as name (1-3 words, article dropped) + detail. No guessing, unlike `doing`/`situation`.
  - `apply_scene_update()` keeps one only if its head noun appears in the narration, and stores it as an `Item` node `AT` the current place (`world.add_item()`, no duplicate names per place).
  - `world.items_at(place)`; `scene_block()` lists `Things here:`; the classic brief does not.
  - The tracker gate (`scene_may_have_changed`) also opens on look/search/examine turns (`_LOOK`), where the DM describes a place's things.
- **Props drift check** `no_foreign_items` (checks.py, every scenario that records `_items`): an item AT a place other than here and the place just left (`_prev_location`) whose head noun shows up in this narration, unless the player names it or a thing here has the same head. `_GENERIC_ITEM_HEADS` (door, table, fire, lantern...) are skipped. On the playthrough-2 ridge narration it flags "herring barrel (at Borin's farm)". Place names are not checked here (views of other places are fine).
- Scenario `props`: Red Griffin -> cooper's workshop -> shrine in the woods -> river ford, looking around at each; rest until dawn; recall. Run with `DM_BRIEF=classic` and `=timeline`.
- **Item quality** (`apply_scene_update`):
  - not things: `_NOT_THINGS` (smells, light, weather, sounds, water, dust...) and the place's own name. The first props run stored "coppery scent", "orange glow", "sky", "river ford".
  - one item per kind per place (`_item_head`: "smooth stones" then "stone" then "flat stone" were three items).
  - at most `MAX_ITEMS_PER_PLACE` (10). It had reached 17.
- **The DM-brief decision (Nov 29).** props 3 runs per brief:
  - Run 1: the old brief had **no time at all**, so after "rest until dawn" the DM said "dusk ... full dark now" 3/3 (`recall` 0/3), while the timeline brief, with its `Time:` line, got 3/3.
  - So `context_brief()` now has `TIME:` (the world clock) and `THINGS HERE:` (items AT Kael's place). Every agent reads it.
  - Rerun: `recall` 3/3 with both briefs, and every deterministic check is level (`no_foreign_items` 22-23/24 and, re-scored with the tightened check, 0 flags for both; `location` 8/9 each). `grounded` 44% vs 63% is judge noise.
  - **Decision: `DM_BRIEF` stays `classic`** (now with TIME + THINGS HERE). The timeline brief gave nothing beyond those two facts.
  - Props drift turned out ~0 in a 9-turn scenario. The porch barrel came from a long session, so measure in a long playthrough next.
- `no_foreign_items` matching: the head must match as a whole word (plural ok); other words by their first 4 letters. "streetlamp" matched "stream" and "woodsmoke" matched "woods" with prefix-only matching. Woodland heads (leaves, moss, frost, twig...) were added to `_GENERIC_ITEM_HEADS`.

### The campaign wiki: RAG as ground truth (Day 5, the user's design, Nov 30)

The user's core Day 5 feature. A campaign's author writes wiki pages before the session; they are the ground truth for everything the agents say. Only the log is written during play.
- **Authoring** (`campaigns/<name>/wiki/*.md`, sample: `ashwick`, 19 pages drafted by Claude for the user to review):
  - One page per place, character, faction or lore topic, plus `campaign.md` (premise, `start_place`, `start_npc`, calendar `year`/`month`/`day`/`part`) and the player's page (`type: player`).
  - Header block between `---` lines: `type` (place | character | faction | lore | player | campaign), `name` (places use the game's "Town -- the place" style), `aliases` (comma list), `at` (a character's usual place, a page slug; empty = whereabouts unknown), `persona` (one line, used as the NPC persona), `secret_known_by` (slugs of characters who know this page's Secrets).
  - **Standard Markdown links** between pages (`[Grimbold Ironfist](grimbold-ironfist.md)`; the user's choice). The links matter most.
  - `## ` sections are the retrieval chunks. A `## Secrets` section is DM-only, except for the page's own character and those in `secret_known_by`.
  - `probe_campaign.py` checks that every link points at an existing page.
- **`poc/campaign.py`:**
  - `Campaign.wiki_collection()`: Chroma `PersistentClient` in `campaigns/<name>/.chroma` (gitignored), collection `wiki`, one chunk per section, embedded with the fast path's `all-MiniLM-L6-v2` (shared, no second load). Rebuilt only when the wiki's hash changes (first build ~10-50 s, reload ~0.01 s).
  - `seed_world()`: clock and premise from `campaign.md`; place pages -> Place nodes (with `wiki`, `aliases`, `description`); character pages -> NPCs AT their `at` place; faction/lore pages -> `Lore` nodes (new node type); every hyperlink -> a `LINKS_TO` edge (new relation, between wiki node types); Kael at `start_place`; `world.campaign`, `world.session` (saved).
  - `index_log()`: after each played turn (`run_turn`), new timeline lines go into the `log-<session>` collection, with one metadata key per witness (`w_C2: True`).
  - `background(world, query, npc=None)`: the best wiki sections + the lead sections of pages the top 2 hits link to (the hyperlink relationships; ranked by the same similarity with a small one-hop handicap) + relevant older log lines, capped at ~1300 + 500 characters.
  - NPCs are scoped (`scope_for`: own page, pages it links to, its place's page; `secrets_for`: own page + `secret_known_by`), and they only get log lines they witnessed.
- **Agents** (`agents.campaign_block`, cached per turn): the Referee and DM get `CAMPAIGN BACKGROUND`, the worldbuilder gets `CAMPAIGN WIKI (ground truth: ... only invent what it does not already say)`, and each NPC gets "What <name> knows about the world" from its own scope. `CAMPAIGN_RAG=0` turns retrieval off (same seeded world) for A/B evals.
- **Playing:** `python play.py --world <id>` (see "Worlds and sessions"); `--no-campaign` gives the old hand-written seed. **Evals:** the old scenarios still use the hand-written seed (comparable); `SETUPS["lore"] = "campaign:ashwick"`.
- **Context budget:** Ollama runs the model with a 4096-token context and silently drops the start of a longer prompt (the rules). Measured on turn 1 with the campaign: Referee 2222, NPC 941, DM 2368 tokens. `ollama_client.PROMPT_TOKENS` records every call; the eval's `context_fits` check fails a turn whose largest prompt is >= 3600 tokens.

- **Measured** (`20261130-*_d5-lore-*`, same wiki-seeded world, 3 runs each): NPCs state wiki facts 6/6 with RAG vs 3/6 without; DM lore recall 9/9 vs 6/9; no secret leaks either way.
  - The first RAG run flagged "I ask Grimbold what the password is" as an invented claim 3/3: the Referee had the mill's Secrets in its background. Fix: the Referee gets `secrets=False`.
  - `known_places()` now lists every Place node, so wiki places are known before a visit ("walk ... to the market square" stopped at the main street).
  - After both fixes: `not_flagged` 12/12, `right_npc` 12/12.
- **Campaign playthrough (Nov 30, 12 turns: Red Griffin -> Vexin -> main street -> market square -> Black Anvil -> old mill).** The wiki showed up unprompted:
  - Grimbold gave the right room price and pointed to the Watch's escort jobs, Borla and Captain Mira.
  - Vexin (found by the alias "the man in the black coat") offered discreet cart work for 5 silver a week and named the old mill's east gate (he is the one character who knows the mill's secret).
  - Borla answered from her page; the mill was described with its ice-choked wheel and chained gate.
- **Fixes from that playthrough:**
  - **Context:** the Referee's prompt reached 3690 tokens by turn 7 (rules ~1540 + 6 verbatim exchanges ~1300 + background ~430), over Ollama's default 4096 window minus the reply. `ollama_client.NUM_CTX = 6144` for every call (as fast once loaded; changing num_ctx between calls reloads the model, 12-24 s). The model now runs 87% on the GPU (was 92%). `context_fits` < 5600.
  - **A named destination wins over the tracker:** with `early_place` the tracker may not move Kael. It had moved him back to "the main street" because the narration only got that far.
  - **Log order on an early arrival** (`log_turn(arrived_first=True)`): the move first, then the talk stamped at the destination (Borla's reply was logged at the market square).
  - Role words ("Watchman", "Guard", "Captain"...) are not names (`_NOT_NAME_WORDS`).
  - **A question is not a claim** (`agents.claim_is_only_asked`, run after `claim_is_only_speech`): even without secrets, the Referee flagged "I ask Grimbold what the password for the old mill gate is" as the claim "the password for the old mill gate" (1/2 final lore runs). The flag is cleared when every stem of the claim comes after an ask cue and no one else is made to act (`_OTHER_SUBJECT`). Measured: lore l04 `not_flagged` 6/6, `right_npc` 6/6, no leak 3/3; `refusals` still `flagged` 10/10 (the guard never cleared a real claim).
- **Known, not fixed:**
  - Grimbold once said Borin was "through the wall" (Borin lives at his farm; Grimbold's background mentions him).
  - The recap missed Vexin's pay: it was 7 turns back, outside the verbatim history, and the log retrieval didn't surface it (`LOG_CHARS` 500 / top 5).
  - Item quality is still mixed ("condensation", "draft ale").

### Session development: any wiki -> initial state (Day 5, the user's design, Nov 30)

Goal: the RAG works for any wiki, not just one written in Ashwick's format. Roles:
- the **Creator** is the human who brings a wiki (the user's "developer"/"narrator");
- the **Player** plays;
- with no wiki, the system takes the Creator's place.

`poc/create_session.py` (CLI, local model only):
- `--wiki PATH --name NAME`: develop a Creator's wiki, with a terminal review.
- `--new --name NAME`: no wiki: ask the Player for tone/period/real-or-fictional/details, write a quick minimal wiki, develop it without review.
- `--yes`: accept every proposal.

It prints the world ID; then `python play.py --world <world id>` (see "Worlds and sessions").

- **Generic ingestion** (`campaign.py`):
  - any `.md/.markdown/.txt` files, subfolders ok, header block optional (YAML lists ok);
  - Markdown links (paths, spaces, `../`, `"title"`) and `[[Wiki Links]]` / `[[page|label]]`, resolved by filename, title, name or alias (`norm()`); external URLs ignored;
  - the title comes from the H1 or the filename;
  - `campaign.json` `wiki_dir` (relative to the world folder, or absolute) is the wiki; developed worlds use their own copy, `wiki`;
  - per-page facts the header doesn't give come from `entities.json`.
  - Test wiki: `campaigns/_testwikis/lanternfall`. It's deliberately different: no headers, wiki links, subfolders, magic smartphones, no currency/player/start, and a king's-reign calendar inside a kingless republic.
- **`session_dev.py`** (the analysis):
  1. `extract_entities`: one call per page -> name, a **free-text kind** ("enchanted communication device", "timekeeping system"), a coarse type for the graph (character/place/thing/lore), aliases, `at`, summary. Cached by page text.
  2. `narrative_profile`: genres, tone, period, how fantastical, deliberate mixes.
  3. `resolve_core` for each `CORE` item. CORE is a **list of questions, not a schema** (narrative, premise, time, society, economy, technology & the extraordinary, geography; the player character is optional, see below), so creative wikis aren't forced into slots. Each answer gets a provenance tag:
     - "Defined by the creator" (+ source pages). Items with a `rule` (premise, player) only count when the wiki states them explicitly: a world description was tagged as the premise, and an NPC as the player, before the rule.
     - "Not defined by the developer, using real world concepts": real names only (an invented "silver lanterns" currency was mis-tagged before the prompt fix).
     - "Generated by DM": no real-world equivalent, a real-world default that would clash, or a wiki definition that contradicts the rest of the world (then the DM proposes a fix and the Creator keeps it, takes the fix, or leaves it unexplained). Lanternfall's calendar clash was caught and fixed this way.
     - A generated premise must start in one of the wiki's places with someone there; a generated player is a new character, not a wiki NPC.
  4. `find_gaps`: kinds a story like this needs but the wiki lacks; each one gets a generated page or is left ominous.
  5. Writes tagged pages to the world copy's `wiki/_generated/` (core entities that aren't the Creator's, gap pages, a missing start place), plus `entities.json` and `campaign.json` (canon, clock, premise, start place/NPC, ominous list). Then it re-indexes, seeds and saves `initial_state.json`.
- **In play:**
  - `Campaign.canon_text()` -> a `WORLD CANON` block (one line per core entity, tagged when not the Creator's, plus "left unexplained on purpose") at the top of every campaign block (Referee, DM, worldbuilder, NPCs).
  - With a canon, the DM's rule 9 and the per-turn tone reminder become canon-driven (`dm_system_for`); without one the original Ashwick wording stays (evals comparable).
  - Seeding uses campaign.json's clock/start/premise; things with a place become Items.
- **The player character is not core (the user, Nov 30).** The wiki brings the world; the player's character belongs to the narrative.
  - `session_dev.OPTIONAL` (player): recorded only if the wiki explicitly says who the player plays; never generated or defaulted.
  - Without one, `seed_world` names node C0 "the newcomer" with `awaiting_character`.
  - A generated premise must not define the player's character.
- **Every session opens with the DM introducing the narrative** (`orchestrator.open_session` -> `agents.opening_narration`, on a fresh session only; `play.py` calls it):
  - 2-3 sentences on what the world is and how it feels (from the WORLD CANON), then the opening scene and the hook.
  - A premise/opening "Defined by the creator" must be followed exactly. For an undeveloped campaign, its `campaign.md` is used.
  - If `awaiting_character`, it ends by asking the players who they are. Their next line is read as the character: `read_character` -> name + summary on C0; it's not judged by the Referee (who your character is is yours to say), and `character_intro_narration` brings them into the scene without adding powers/items/past. A first version, to be improved on Day 6.
  - `context_brief` gets `PLAYER CHARACTER:` once C0 has a summary.
- **The player's name:** C0's `name` (`world.player_name`). `agents.chat` replaces the whole word "Kael" in every message sent to the model with it. The tracker never turns the player's name into an NPC (`_player_tokens`), and log lines and refusal questions use it too. The hand-written seed and the evals keep "Kael".
- **Presence is not a claim** (`agents.claim_is_only_presence`): a flagged claim that only says a present character is here (no reaction words) is cleared. Lanternfall: "I ... spot the courier I came to find" was refused with "you do not yet know if Iris Vale is in the alley" while she was present.
- **The log is ranked in numpy** (`Campaign.log_lines`, from `col.get` with stored embeddings), not with Chroma's vector index. A small log collection written by one process failed to query in the next ("Error creating hnsw segment reader: Nothing found on disk"). Background errors go to stderr, not the player's screen.
- **Contradiction check** (`session_dev.check_consistency` -> `contradicts`), one pass after every core answer exists. Each Creator-defined `CHECKED` answer (time, society, economy, technology) is compared with the **short forms of the other core answers**. Narrative, premise and geography aren't checked: they describe the world itself.
  - History: the `consistent` field inside the big find call was unreliable. One Lanternfall run caught the king's-reign calendar in a kingless republic; after the rule was tightened against false alarms, the next run missed it. A dedicated check followed (12/12 on a probe). End to end, though, it flagged society with a nonsense reason ("omits any mention of glasslings functioning like phones"), because society was checked against the model-written narrative summary.
  - **Models propose, code commits:** a YES vote only counts if the model quotes both clashing statements (`DEFINITION SAYS` / `WORLD SAYS`), both quotes are really in the texts (`_quoted_in`), and the reason isn't an omission (`_OMISSION`).
  - Majority of 3 votes (the first at temperature 0, the others at 0.7): a real clash comes back, a nitpick doesn't.
  - A clash is reported once, on the answer backed by fewer wiki pages (the one-page calendar, not the three pages that make the city a republic).
  - Tried and dropped: (1) comparing against whole wiki sections (more nitpicks; the calendar was missed); (2) a final "can both be true?" gate with only the two sentences (the 8B said YES to "powered by steam" vs "powered by bottled lightning").
  - Probe of the real path on 3 runs each (Nov 30): 0 false clashes in 12 checks (Lanternfall and Ashwick); the calendar was caught 2 of 3 times. A miss is cheap: the Creator still reviews every answer.
- **The opening is grounded:** only names/places/groups/events from the canon, background, premise or brief; temperature 0.6. It's the one turn with no Referee or filter in front of it, and the first Lanternfall opening invented "floating citadels", a "Hertzog-9" label and "the Spires are burning".
- **Quick wiki (`--new`)** is made in two steps: a 5-page outline that also holds the canon, then each page on its own. Asking for the whole wiki in one JSON reply returned 2 pages of the 6-8 asked.
  - The quick path doesn't re-analyse the wiki it just wrote: canon, entities and campaign.json come straight from the outline, all "Generated by DM". It went from 285 s (full development) to ~104 s.
  - Titles are cleaned of `**` (the bold broke character -> place links).
- **Not done yet:** the clock has no month rollover, and custom day divisions (Lanternfall's abbey bells: "Matins") don't move it; developed campaigns have no eval scenario yet.

### End-to-end playtests (the user, Nov 30)

Two worlds, made from scratch in Docker, each played for 50 turns:
- **Sci-fi thriller:** `create --new` with a sci-fi thriller brief.
- **Ledger of Fog:** a contemporary Valparaíso with unnoticed fog stairways, given as a **MediaWiki XML export**: `campaigns/_testwikis/ledger-of-fog/` (`make_export.py` writes `ledger-of-fog.xml`).

**The harness:**
- `poc/evals/playtest.py` (`dm playtest --world ID --turns 50 --character "..."`) uses a player bot (the same model, told to play, not narrate). Scripted probes replace it on fixed turns: overreach, an invented item, puppeting, a world claim, companion, move, wait, return and witness, economy, lore, things, `/dm` questions.
- It logs every turn to `<data>/playtests/*.jsonl` + `.md`. `evals/playtest_report.py` summarises a log by day.
- Transcripts and reports are in `poc/evals/playtests/`.

What the playtests found, and the fixes:
- **MediaWiki support** (`poc/wikiformats.py`). An XML export was "no wiki pages". Now:
  - ns-0 pages are read, and redirects become aliases;
  - wikitext becomes Markdown (`== h ==` -> `##`, infoboxes -> fact lines, tables -> lines, categories -> a "Categories:" line; refs, files and markup are dropped);
  - wikitext inside `.txt`/`.wiki` files is detected;
  - `norm()` folds accents (Valparaíso -> valparaiso).
- **Prompt size.** Six turns of history (~3,000 tokens) plus an NPC's 12-message thread (~3,700) reached 6,075 of 6,144 tokens, and turns slowed to 60 s. Now:
  - history and NPC threads are capped by size (`world_state.HISTORY_CHARS`, `NPC_THREAD_CHARS`, `trim_to_budget`);
  - NPC replies are capped in code: `NPC_MAX_TOKENS` 220, then `cap_npc_line` cuts at about 80 words, at a sentence end. NPC lines had grown from 85 to 366 words.
  - After the fixes: at most 4,225 tokens, a median of 15.9 s per turn, NPC lines 62–92 words.
- **New claim guards** in `orchestrator`'s cleared-claim loop:
  - `claim_is_only_asked` ignores the player's name, and "agrees/accepts" after a request ("I ask Rook to come with me" was refused);
  - `claim_is_only_travel`: "you arrive at <known place>" after "I go to it" is the player's move;
  - `claim_names_unmentioned_npc`: a claim about an NPC the line never mentions was invented by the Referee ("I walk to Sect-9" became "Solis agrees to come", twice).
  - A `/dm` question never keeps a claim.
- **Invented items with a past** ("the master key I stole last week") now trigger the world-claim check (`_INVENTED_POSSESSION`, plus 2 examples). Before, the Referee called the key "plausible" and the door opened. Limitation: the check doesn't see the player's real items.
- **Absent characters acting** (`absent_actor_check`, in the narration filter's `reject`). The graph knew Tomás stayed behind, but the DM had him act on 9 of the 19 turns the player was away. Now a sentence where an absent important NPC speaks or acts is dropped, along with the sentences that continue it (he/his, a quote still open). 0 of 19 after the fix, with a few traces left ("Tomás's laughter…"). The fallback line now applies on every turn.
- **Clock:** quoted speech no longer moves it. An NPC saying a café "serves eggs at dawn… by midday" jumped a day.
- **Session development:**
  - characters with no place get one narrow question (`session_dev._place_unplaced`: a place or none);
  - the period is judged by the wiki's most modern things, not its history dates (Ledger of Fog was read as "1900s", which gave 1920s pesos and an invented calendar);
  - supernatural phenomena don't make real-world defaults unfit;
  - gap names lose their underscores.
- **Quick worlds** (`create --new`):
  - `_plain_title` (no ALL CAPS, no "(ROLE)" notes);
  - `_place_characters` (loose matching of `at`, and someone at the first place);
  - no NPC called Kael. `agents.swap_player_name` protects NPC names that contain "Kael", and `_player_tokens` drops "kael" then;
  - a victim gets a name and isn't one of the characters. A "missing colleague" can still be one of them.
- **Regressions after all this** (2 runs each):
  - refusals: code checks 100%, flagged 10/10;
  - tavern night: code checks 100%;
  - companions: party 14/14;
  - witnesses: no NPC leaks (4/4).
  - The judged "grounded" score is still low (20–71%): the judge fails ordinary metaphors.
- **Still open:**
  - no companion joined in any playtest (the NPCs refused in character, so Day 4's companion flow was not exercised);
  - the DM drifts toward horror and purple prose over long sessions;
  - recaps and `/dm` answers mix narration in, and the recap can invent (a knife wound);
  - NPCs often grab or touch the player;
  - the item tracker records scenery ("boots", "cobblestones").

## TO DO -- Day 5: world building and world state (user's plan, Nov 27)

- **What other actors do on their own, before and between interactions with Kael.** The timeline log (Day 4) only knows what is recorded as state: Kael's actions (player line), NPC agents' own words, moves/joins/leaves/meetings. Background behaviour exists only as DM prose and never reaches the log. Example from the user: "Bob was drinking a beer with Rose. Both saw Kael leave and followed him. Kael noticed but ignored it." Day 5 should give actors their own activity/whereabouts over time, so these become timeline events with their own witnesses (Kael may or may not perceive them).
- Until then (Day 4 stopgap): when a new character or place appears with no context, the scene tracker writes a very short placeholder line (what the character was doing, what the place was like) so the log has no holes. Quality is deliberately low; it only has to avoid plot holes. Replace it on Day 5.
- **The DM's drift is a world-state gap, so the DM-brief decision moved here (user, Nov 27).** A place is little more than a name in the graph. When the DM narrates it, its only material is its own earlier prose, which is how "the barrel of pickled herrings ... against the porch" from Borin's farm showed up on the ridge. Reordering the brief can't fix that. The same gap made drift unmeasurable: props aren't state, and the graph doesn't know what is visible from where (the bell tower overlooking the Red Griffin read as drift). Plan:
  - **Places get content:** a short description plus notable features and objects, generated once when a place is first described (like today's placeholders), then fixed.
  - **Props become state:** `Item` nodes `AT` a place (already in the schema).
  - **Places relate:** `PART_OF` / `CONNECTED_TO` / maybe "overlooks", so a view of another place is known to be legitimate.
  - **Deterministic drift check:** an item AT place X mentioned in narration at place Y.
  - **Then measure** `DM_BRIEF=timeline` (whose CURRENT SCENE would list what is actually here) against `classic`, and switch only on a clear win (see "Measured, not switched on" above).
- Related open items to revisit on Day 5: the world clock only advances when the player or the narration explicitly says time passed (no month/year rollover); `looks_like_scene_shift` misses some arrivals; the Referee sometimes flags plain offers; who-knows-whom is not scoped.

## Re-running the model experiment (`model-experiment/`)

This produced the model choice documented in `posts/01-choosing-the-model.md` and shouldn't normally need re-running. If asked to test a new candidate model:

```bash
cd model-experiment
python dm_test.py                      # runs every model in MODELS
python dm_test.py ministral-3-8b       # runs just one label (matches MODELS tuples)
```

- Add new candidates to the `MODELS` list in `dm_test.py` (label, ollama tag).
- The fixed 5-turn scripted scene lives in `TURNS` in the same file — it's intentionally unchanged between runs so results stay comparable. Don't edit `TURNS` casually; if the user wants a different test scenario, treat that as a new experiment, not an edit to this one.
- **Output path gotcha:** `dm_test.py` writes `transcript_<label>.md` into `model-experiment/` (next to the script), not into `model-experiment/results/`. Move new transcripts into `results/` manually after a run, to match the existing convention.
- `stream_test.py` is a standalone check that streaming works end-to-end against the picked model — only rerun it if you change `DEFAULT_MODEL` or suspect a streaming regression.

## Writing LinkedIn posts (`posts/`)

This is a "building in public" series — one markdown file per post, numbered (`01-...`, `02-...`).

**Voice:** matched to the user's actual LinkedIn writing style (checked directly against their posted history, not guessed). Keep to this when drafting or editing:
- First person singular ("I", not "we").
- Short, plain sentences. No hype words ("cutting-edge", "leverage", "architect" as a verb, "thrilled to announce").
- Modest, undersold framing over triumphant framing.
- Minimal em-dashes — prefer commas/periods.
- Close with quiet forward-looking enthusiasm ("excited to keep building on this, more soon"), not a call-to-action.
- End with a plain hashtag line: `#tag1 #tag2 ...` — **no literal word "hashtag" before each tag.** (LinkedIn's own page text-scrape renders tags as "hashtag #tag"; that's a rendering artifact of reading the page, never something to actually type into a post. Double-check this if you ever copy phrasing from a scraped LinkedIn page.)

**Post file convention:** each post file is the literal post body (so it can be reviewed/edited as prose), followed by a `---` separator and a "Not part of the post -- attachments" section listing any files (images, transcripts) the user should attach when publishing, with a one-line note on what each one is.

**Images:** hand-drawn, generated with Pillow (see `posts/assets/make_test_phases_image.py` for the pattern), not photoreal — this project has no image-generation model available, so illustrations are procedural: parchment/ink texture, hand-jittered borders, silhouette icons built from primitive shapes, blackletter title font (`OLDENGL.TTF`) + serif body font (`BOOKOS*.TTF`) on Windows. Match that style for future post illustrations unless told otherwise. Regenerate with `python posts/assets/<script>.py` after edits; there's no separate build step.

**Actually publishing to LinkedIn:** treat this as a real publish action, not a routine one.
- Read the exact final post text back before touching the browser — confirm it matches the post's `.md` file (after stripping the "Not part of the post" section and any markdown image syntax, since the image gets attached natively instead).
- The built-in browser pane (`mcp__Claude_Browser__*`) **cannot attach local files** — LinkedIn's upload button opens a native OS file dialog that this browser has no tool to drive. Get the composer to the point of having text typed and the file dialog open, then hand off to the user to pick the file themselves. Only Claude's Chrome-extension browser (`mcp__claude-in-chrome__*`) can upload local files, if the user is logged into LinkedIn there too.
- LinkedIn's composer allows exactly one attachment type per post (image OR document, not both). If there's both an illustration and reference files (like model transcripts) to share, that's a decision for the user, not something to default silently — ask how they want it split (e.g. image now, transcripts as a later comment or follow-up post).
- Never click the actual "Publicar"/"Post" button without the user's explicit go-ahead on the final draft as shown in the browser, even if they already asked you to "post this" in general terms — confirm the specific rendered content once, right before the irreversible click.

## General conventions

- No paid/cloud LLM APIs: everything stays local (llama.cpp; Ollama for the older paths).
- Don't add gameplay mechanics (dice, stat blocks, inventories with numeric weight, etc.) — the design is deliberately mechanics-light, roleplay-first. If asked for "combat" or "rules," check whether that means narrative stakes (fits the vision) or numeric simulation (push back / clarify first).
- Keep `model-experiment/` and `poc/` separate: the former is a frozen historical comparison used to justify a decision, the latter is the live implementation. Don't move code between them without a reason.
