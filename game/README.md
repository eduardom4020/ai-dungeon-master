# The Godot client (milestone 1 foundation)

A bare window that:
- starts llama-server and the game service;
- streams each turn sentence by sentence;
- plays the narrator's voice (Kokoro) as it arrives.

The architecture is in `docs/milestone-1-plan.md`, section 1.

## What it needs

| Part | Where | Notes |
|---|---|---|
| Godot 4.7.2 | godotengine.org | the editor binary runs the project directly |
| llama.cpp `llama-server` | github.com/ggml-org/llama.cpp releases | CUDA build for NVIDIA, Vulkan build otherwise |
| Models folder (`ADM_MODELS_DIR`) | see below | not in the repo |
| The game service | `build/dist/service/service.exe` | built from `build/service.spec` (below); in development, `python poc/service.py` works too |

The models folder holds:
- `ministral-3/<the GGUF>`: Ministral 3 8B, IQ4_XS or Q4_K_M;
- `embed/all-MiniLM-L6-v2/{onnx/model.onnx, tokenizer.json}`;
- `kokoro/{onnx/model_quantized.onnx, tokenizer.json, voices/*.bin}`.

## Build the service

Build it in a Python 3.12 venv with `build/requirements-service.txt`. That venv must not have torch, chromadb, sentence-transformers or misaki's `[en]` extra, which is GPL.

```
python -m PyInstaller build/service.spec --noconfirm --distpath build/dist --workpath build/work
```

## Run

1. Copy `launcher.example.json` to a local file outside the repo (it holds your machine's paths) and fill it in.
2. Run:

```
Godot_v4.7.2-stable_win64.exe --path game -- --config=<launcher.json> --world=<world id>
```

- Without `--world`, a start screen offers "Continue" (the last session) and a new game per world. `--resume=last` (or a session id) continues one directly.
- `--reduced-motion` turns shakes and trembles off; `--text-speed=1.5` speeds up the reveal.
- `--demo-bubbles=<png>` draws one bubble of each kind and saves screenshots, with no model needed.
- Themes: the world's theme comes from the service (`docs/ui-themes.md`). `--theme=<name>` forces one, `--theme-file=<json>` uses a theme file (a wiki's, or one being written); `--demo-themes=<dir>` renders every theme. Making your own style, with layers or SVG artwork, and characters' own looks: `themes/README.md` (`--demo-speakers=<png>` previews them).
- Logs go to `<ADM_DATA_DIR>/logs/` (`service.log`, `llama-server.log`).

**The voice.**
- Each message plays by itself.
- The last `ADM_VOICE_HISTORY` messages (default 10) have Play/Pause and Replay buttons.
- Replay waits until a message's audio is complete.
- Sending a message fades the voice out.
- `--voice-test` (with `--autoplay`) presses the buttons and checks each of these rules.

**The bubbles.** Each sentence arrives tagged (delivery, emotion; `poc/delivery.py`) and is drawn by `bubble.gd`. `chat.gd` reveals one sentence at a time; a click on the story shows everything. `--ui-test` checks the reveal order, click-to-reveal and the `/dm` cards each turn; `--screenshot=<png>` saves the window at the end of an autoplay.

**Autoplay (tests).** This replays a playtest's inputs and logs what the player would see and hear, per turn. The window is muted unless `--audible` is given.

```
... -- --config=<launcher.json> --world=<id> --autoplay=<playtest.jsonl> --turns=50 --log=<out.jsonl>
python poc/evals/godot_report.py <out.jsonl>
```

`model-experiment/foundation/godot_autoplay.ps1` runs it for the two test worlds.
