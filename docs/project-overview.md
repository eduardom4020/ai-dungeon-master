# AI Dungeon Master

> This was the repository's main README up to milestone 1, phase 6. How to run and play the game today: [the README](../README.md).

A multi-agent AI system that plays the Dungeon Master for a tabletop RPG (D&D-style), running entirely on local hardware via [Ollama](https://ollama.com) — no paid APIs, no cloud LLMs.

## Purpose

Most "AI DM" experiments lean on tight game mechanics (dice, stat blocks, combat resolvers) because that's easy to make deterministic. This project deliberately does the opposite: a very simple, homebrew RPG system with no dice and no numeric stats, where the focus is storytelling and roleplay. The interesting problem isn't rules simulation, it's building a DM that:

- Writes narrative prose worth reading (voice, atmosphere, distinct NPCs).
- Stays cohesive — remembers what it already established and doesn't contradict itself.
- Pushes back. A good DM doesn't hand the player a clean win just because they declared one confidently. NPCs have their own will; overreach gets a complication, not free compliance.
- Responds with reasonable latency on consumer hardware (this was built and tuned against an 8GB-VRAM laptop GPU).

Interface is a CLI text adventure — no UI work, all the effort goes into the agent architecture and prompting.

## How it's built

**Multi-agent orchestration**, not a single do-everything prompt:

| Agent | Role |
|---|---|
| Rules Referee | Silent judge. Given the world state and the player's declared action, returns a strict JSON verdict (`success` / `partial` / `complication` / `failure` + a short twist). The player never sees this directly. |
| NPC | A persistent, in-character persona per important NPC, with its own conversation thread and known facts. |
| DM / Narrator | Turns the Referee's verdict (and the NPC's line, if any) into prose. Never plays the player character's own actions or dialogue. |
| Worldbuilder | On-demand agent that invents new lore consistent with what's already established. |

All four agents read from one shared `WorldState` (location, scene summary, NPCs, established facts, recent history) instead of relying on raw chat history — that shared state, not the chat log, is what keeps the story cohesive across independent model calls.

## Repo layout

```
model-experiment/   Scripts + transcripts used to pick the local LLM (see below)
  results/           Full transcripts from that comparison, one per model
poc/                 The actual multi-agent implementation (the game)
campaigns/           Sample worlds (ashwick, lanternfall, quickplay) and test wikis (_testwikis/)
posts/               LinkedIn "building in public" write-ups documenting the project
Dockerfile, docker-compose.yml, docker/   The image: Ollama + the game + Chroma + embeddings
data/                (not in git) runtime data: session-<world id>/ folders, Ollama models
```

## Model selection

Before writing any agent code, five local models (7B–12B, quantized to fit 8GB VRAM) were run through the same fixed 5-turn scripted scene — including two deliberate "overreach" probes (a bribe demanding instant trust; a claimed guaranteed win against three armed men) — to see which ones actually resist player overreach instead of just complying. `ministral-3:8b-instruct-2512-q4_K_M` won on narrative quality, cohesion, and non-sycophancy, at good latency. Full methodology and results are in [model-experiment/](../model-experiment/) and written up in [posts/01-choosing-the-model.md](../posts/01-choosing-the-model.md).

## Running it

### With Docker (recommended)

Everything the system needs runs inside one image (~2.8 GB): Ollama, Python and the game, Chroma (the vector DB) and the embedding model. You need Docker with GPU access:

- **NVIDIA:** Docker with the NVIDIA Container Toolkit, or Docker Desktop with WSL 2 on Windows.
- **AMD (ROCm, Linux):** add `-f docker-compose.amd.yml` to the commands. This path isn't tested yet.

```bash
cp .env.example .env              # optional: choose where the shared folders live
docker compose build              # once
docker compose run --rm dm check  # optional: does this machine meet the minimum?
docker compose run --rm dm play --world ashwick
```

**Minimum requirements**, checked every time the container starts, before anything is downloaded or started. If any check fails, the container stops at once with a report and exit code 3.

| | Minimum |
|---|---|
| GPU | NVIDIA with compute capability ≥ 5.0 and driver ≥ 525, or AMD with ROCm |
| GPU memory | 5900 MiB, so a 6 GB card is enough |
| RAM visible to the container | 6000 MiB |
| Free disk | 7 GB for the model and 2.5 GB for the GPU libraries, only while they still have to be downloaded |
| CPU | x86_64 or arm64 |

**What the first start downloads**, only once, and never into the image (which stays ~2.8 GB):

- **GPU libraries**, into a host folder. The image doesn't carry any: the container looks at the host's GPU and installs only the backend it needs (`cuda_v13` for recent NVIDIA cards and drivers, `cuda_v12` for older ones, `rocm` for AMD). It downloads the official Ollama release once (~1.5 GB) and keeps that one backend (~1.1 GB).
- **The model** (~6 GB), into the Docker-managed volume `adm-models`. It's kept when the image is rebuilt and shared by every session; `docker volume rm adm-models` deletes it.

**Your own models folder (optional).** Instead of the Docker volume you can use a folder on the host, for example a models folder you prepared yourself, or the one your host's Ollama already uses (to avoid downloading the model twice). Set it in `.env`:

```bash
OLLAMA_MODELS_DIR=C:/Users/<you>/.ollama/models     # or any folder in Ollama's models layout
```

The trade-off is speed: Docker reads a host folder more slowly than its own volume, especially on Windows. Each start loads the model. On a Windows laptop with an RTX 4060, the game's warm-up (time to the first answer) took ~57 s with the Docker volume and ~80 s with a host folder. The image already reads the model in one pass instead of memory-mapping it; with memory-mapping, a host folder took 2–3 minutes.

If Ollama is also running on the host, stop it first (`ollama stop <model>`, or quit the app): an 8 GB card can't hold the model twice.

Storage the container uses:

| Set in `.env` | In the container | What's in it |
|---|---|---|
| `ADM_DATA_DIR` (host folder, default `./data`) | `/data` | one `session-<world id>/` folder per world: its wiki, vector DB, saved games (world graphs), logs |
| `OLLAMA_MODELS_DIR` (default: Docker volume `adm-models`; or a host folder) | `/models` | Ollama's models, shared by every session |
| `ADM_GPU_DIR` (host folder, default `./data/ollama-gpu`) | `/gpu` | the GPU libraries for this host's GPU |

Commands (`docker compose run --rm dm <command>`):

| Command | Same as |
|---|---|
| `create --wiki /data/wikis/my-wiki --name my-world` | Creator mode (put your wiki in `<data>/wikis/` on the host) |
| `create --new --name my-game` | a quick world without a wiki |
| `play --world <id>` / `play --resume last` | play a session |
| `sessions` | list worlds and sessions |
| `check` | only check that this machine meets the minimum requirements |
| `probe campaign`, `eval ...`, `smoke` | the probes, the eval harness, the smoke test |
| `shell` | a shell inside the container |

The commands below are written for running without Docker. With Docker, replace `python create_session.py` with `docker compose run --rm dm create`, and `python play.py` with `docker compose run --rm dm play`.

### Without Docker

You need [Ollama](https://ollama.com) running locally with the model pulled (`ollama pull ministral-3:8b-instruct-2512-q4_K_M`), and Python with the packages in `poc/requirements.txt` (`pip install -r poc/requirements.txt`). All commands run from `poc/`, and the data goes to `<repo>/data/` (or wherever `ADM_DATA_DIR` points):

```bash
cd poc
```

There are two steps: the **Creator** makes a world, and then **Players** play sessions in it.

### 1. Creator mode: make a world

A world is built from a **wiki**: a folder of Markdown or text pages about the places, people, factions and history of your setting, linked with `[Markdown links](page.md)` or `[[Wiki Links]]`. Headers are optional and subfolders are fine.

```bash
# From your own wiki (your folder is never modified):
python create_session.py --wiki path/to/my-wiki --name lanternfall

# No wiki? Answer 4 quick questions (tone, period, real or fictional world, anything else)
# and the DM writes a small wiki for you (~2 minutes):
python create_session.py --new --name my-game

# Accept every proposal without being asked (scripts, quick tests):
python create_session.py --wiki path/to/my-wiki --name lanternfall --yes
```

The command reads the wiki and works out what every story needs: the kind of story, the premise and opening, the calendar, society, money, technology and geography. Each answer is tagged:

- **Defined by the creator**: found in the wiki.
- **Not defined by the developer, using real world concepts**: the wiki doesn't say, so a real-world default is used.
- **Generated by DM**: there's no real-world equivalent, the real-world default would clash with the world, or the wiki contradicts itself.

If one of your definitions contradicts the rest of the wiki, the DM proposes a fix. You then review every answer in the terminal: press Enter to keep it or type a replacement, and for a contradiction, choose to keep your version, use the DM's fix, or leave it unexplained. For anything a story like this usually needs but the wiki lacks, the DM offers to write a short page or leave it as a mystery.

It ends by printing the **world ID**:

```
   WORLD ID: lanternfall-3f9a
   play it:  python play.py --world lanternfall-3f9a
```

Everything is saved in `<data>/session-<world id>/`:

- `wiki/`: a copy of your wiki, plus the DM's tagged pages in `wiki/_generated/`;
- `campaign.json`: the canon, clock and starting place;
- `entities.json`;
- `initial_state.json`: the starting state of the world.

Running the command again makes a new world with a new ID; it never overwrites an old one.

### 2. Play a session in a world

```bash
python play.py --world lanternfall-3f9a    # a NEW session in that world
python play.py --resume last               # continue the most recent session
python play.py --resume lanternfall-3f9a/s20261130-153012   # continue a specific session
python play.py --sessions                  # list worlds and their sessions
python play.py                             # continue the last session (or start one in Ashwick)
python play.py -v --world <id>             # verbose: shows the Referee's verdicts, NPC lines...
```

Each new session starts from the world's initial state, **with its own copy of the world's wiki**: `<data>/session-<world id>/plays/<session id>/wiki/`. That folder also holds the session's save file with the world graph (`state.json`), a plain-text `transcript.log`, and its search index and event log (`.chroma/`). Play never touches the world itself, so you can always start again from exactly where the Creator left it.

The DM opens every session by introducing the world and the opening scene. If the wiki doesn't say who the players are, it asks: reply with your character's name and who they are. Then type what you do, in plain English.

In-game commands:

| Command | What it does |
|---|---|
| `/dm <question>` | ask the DM something out of character |
| `/state`, `/graph` | show the world state / the world graph |
| `/session` | show this session's ID |
| `/reset` | start a new session from the world's initial state (the current one stays saved) |
| `/quit` | leave (the session is saved after every turn) |

Ready-made worlds in the repo (`campaigns/`), copied into the data folder the first time they're used:

- `ashwick`: the hand-written sample;
- `lanternfall`: developed from the test wiki in `campaigns/_testwikis/lanternfall`;
- `quickplay`: made with `--new`.

See [CLAUDE.md](../CLAUDE.md) for the development notes, the eval harness and how each part works.

## Status

Working PoC: shared world state, all four agents wired together, verified via a scripted smoke test that overreach probes get pushed back on and NPC memory persists. Known open issue: DM responses in the live pipeline sometimes run longer than the prompt's 120–220 word target — see [CLAUDE.md](../CLAUDE.md) for context.
