# Phase 0 performance report: 2 Dec 2026

Milestone 1 starts with Phase 0 (see `milestone-1-plan.md`, section 0): make the DM narrate and speak as fast as possible on the target hardware before building anything on top of the turn loop.

**Hardware:** Acer laptop, RTX 4060 Laptop GPU 8 GB, on mains power, Windows 11. Windows and the open apps already use ~1.7 GB of VRAM, so the game gets ~6.5 GB. That's realistic for a player's PC.

## TL;DR

- **The turn got 2–3× faster at the same quality.** Median time to the first text on screen fell from 9.8–12.5 s to **3.0–4.6 s**, and the full turn from 16.7–18.4 s to **7.1–10.2 s**.
- **The narrator's voice is fast enough on the CPU alone.** Kokoro (int8) has the first clause of a sentence ready to play **0.6 s** after the sentence arrives, at about 6× faster than real time. It runs next to the LLM without slowing it down.
- **What did it**, in order of effect:
  1. llama.cpp's own server instead of Ollama, with the whole model on the GPU. Ollama had spilled 13% of the model to the CPU.
  2. The NPC's line streamed sentence by sentence.
  3. A slightly smaller quantization (IQ4_XS).
  4. The Referee stopping before its unused `rationale` field.
  5. Prompts reordered so the fixed parts stay in the prompt cache.
- **Targets:**
  - Met: full turn, warm-up, gap between sentences and first audio.
  - First text on screen: met on one world (3.0 s), just over on the other (4.6 s vs 4 s). The p90 target (≤ 7 s) is met on both.
  - **Decision needed:** accept and move on, or keep going. See "What's left".
- **Quality gate passed.** On the eval suite and the invented-claims check, the new setup matches or beats the old. One thing to watch: a name was left out of 2 of 16 recall answers.

## Method

- **Instrumented harness:**
  - `poc/evals/playtest.py` now records, for every turn:
    - the time of each stage;
    - the time each sentence came out;
    - one entry per model call: role, prompt tokens, cached tokens, generated tokens, and timings.
  - `--replay <log>` replays the player inputs of an earlier playtest, so every configuration plays the same 50 turns. The Nov 30 playtests are the input source.
  - `poc/evals/perf_report.py` summarises a log: the median, p90 and max of each stage, then the same split by kind of turn, then the model calls by role.
- **Splitting by kind of turn matters.** Even with the same inputs the story diverges: one run had 22 NPC turns, the next 34, and an NPC turn costs ~2× a turn without one. Whole-run medians mostly measured how many NPC turns a run happened to get. Comparisons below are within each kind of turn.
- **One change at a time:**
  - Server settings go through `model-experiment/phase0/llama-server.ps1`.
  - Code changes sit behind `ADM_PERF=<name>` flags, off by default.
  - `run_test.ps1` runs one test: it starts the server, plays the replay, and stops the server.
  - `queue*.ps1` hold the exact sequences that were run.
- **Quality gate:**
  - the Nov 30 eval suite (refusals, companions, witnesses, tavern_night) through `run_test.ps1 -Eval`;
  - then the invented-claim and recall turns, 5 runs each, against a control.
- **First text on screen** is whatever the player sees first: an NPC's first sentence, an out-of-character note, or the DM's first sentence.

## Results

### Before and after, both worlds (50 replayed turns each)

Median, with p90 in brackets.

| Stage | Ledger of Fog: before → after | Sci-fi thriller: before → after | Target |
|---|---|---|---|
| **First text on screen** | 9.8 (18.1) → **3.0 (5.3)** | 12.5 (17.8) → **4.6 (5.7)** | ≤ 4 (p90 ≤ 7) |
| First DM sentence | 12.5 (23.0) → 5.1 (8.9) | 13.7 (24.2) → 6.2 (10.3) | — |
| **Full turn** | 16.7 (30.7) → **7.1 (13.2)** | 18.4 (28.0) → **10.2 (15.3)** | ≤ 12 |
| Largest gap between sentences | 1.3 → 0.8 | 1.4 → 0.9 | no visible wait |
| Warm-up (model ready) | 11.0 → ~4 | 7.3 → ~4 | ≤ 20 |
| Generation speed | 29 → 45 tok/s | 29 → 45 tok/s | — |

**First text on screen, by kind of turn:**

| Kind of turn | Ledger before → after | Sci-fi before → after |
|---|---|---|
| NPC speaks | 10.1 → **1.9** | 16.5 → **4.6** |
| Referee, no NPC | 11.9 → **4.7** | 12.5 → **4.9** |
| Fast path (no Referee, no NPC) | 4.7 → **1.7** | 4.1 → **1.9** |

- "Before" is today's build on native Windows Ollama 0.40.17. The Nov 30 Docker playtests had a median of 16–25 s per turn, a bit slower than that.
- Ledger's NPC turns are so fast because 12 of its 23 NPC turns skipped the Referee (the fast path), so the NPC's line started at once.
- **Gaps between sentences:** a new sentence arrives about every 0.9 s, while reading or hearing one takes 3–9 s. The player never waits mid-narration.
- **Post-narration work:** the scene tracker, 2–4 s, runs after the last sentence while the player reads. It only costs time when the player answers within a few seconds.

### Every test, one change at a time (sci-fi world)

First text on screen, median in seconds, NPC turns / Referee turns.

| # | Test | NPC / Referee turns | Verdict |
|---|---|---|---|
| 0 | Ollama native (baseline) | 16.5 / 12.5 | 13% of the model ran on the CPU (6.3 GB with a 6144 context doesn't fit next to Windows) |
| 1 | **llama-server (llama.cpp b12923), CUDA, everything on the GPU** | 9.7 / 6.4 | **kept**, the biggest win: 29 → 41 tok/s |
| 2 | KV cache q8_0 | 8.8 / 6.3 | same speed, saves ~0.4 GB of VRAM; **kept as an option** for when VRAM is short |
| 3 | **Referee stops at `rationale`** (`referee_cut`) | 8.4 / 5.7 | **kept**: the last JSON field, read by nothing; cutting it can't change the earlier fields. −0.8 s per Referee call |
| 4 | **NPC line streamed** (`npc_stream`) | **6.4** / 6.1 | **kept**: the first NPC sentence shows ~3 s sooner, and generation stops at the 80-word cap instead of being cut after |
| 5 | n-gram speculative decoding (no draft model) | 10.0 / 5.7 | no gain (40.5 tok/s), **dropped** |
| 6 | 3B as a draft model (speculative decoding) | — | **dropped**: both models don't fit in 8 GB (200–340 s turns), and only 10–25% of drafted tokens were accepted |
| 7 | combo1 = 1 + 3 + 4 | 5.3 / 5.5 | the new reference |
| 8 | combo1 on Vulkan | 6.2 / 5.5 | 36 tok/s and a 13.7 s warm-up: **CUDA for NVIDIA**, Vulkan stays the fallback for AMD and Intel |
| 9 | **combo1 + IQ4_XS** (4.5 GB instead of 5.2 GB) | 5.2 / **4.5** | **kept**: 41 → 45 tok/s |
| 10 | **combo2 = 9 + prompt order** (`prompt_order`) | **4.6** / 4.9 | **kept**: ~0.2 s less to each call's first token |

What `prompt_order` does:
- The world canon moves from the per-turn block to the end of each system prompt.
- The NPC prompt puts its fixed rules before the changing context.
- Fewer prompt tokens have to be re-read every call: the NPC's first token now comes after 0.82 s (was 1.07), the DM's after 1.18 s (was 1.34).

### Narrator voice (Kokoro 82M via onnxruntime, CPU)

The test sentences are 40 real narration sentences from the combo2 playtest (`model-experiment/phase0/tts_bench.py`). Phonemes come from misaki with **no espeak fallback**: espeak-ng is GPL, see the plan.

| Model | Whole sentence ready after (median / p90) | **First clause ready after** (median / p90) | Real-time factor |
|---|---|---|---|
| fp32 (310 MB) | 1.96 / 2.99 s | 0.73 / 1.48 s | 0.20–0.23 |
| fp16 | 1.80 / 2.72 s | — | 0.21 |
| **int8** (quantized) | 1.62 / 2.55 s | **0.59 / 1.24 s** | **0.16–0.19** |
| int8, while the LLM runs a playtest | 1.63 / 2.58 s | **0.64 / 1.14 s** | 0.16–0.19 |

- **Speak clause by clause.** A narration sentence is ~9 s of audio and takes 1.6 s to make. Splitting at commas, semicolons and dashes (at least 4 words per chunk) starts the voice in 0.6 s. After that, synthesis stays ~5× ahead of playback, so there are no gaps.
- **No competition with the LLM.** The LLM is on the GPU and Kokoro on the CPU. With both running, the LLM's first text stayed at 4.7 s (vs 4.6 s alone) and Kokoro's numbers didn't move.
- **Names misaki can't pronounce:**
  - Sci-fi: 0.8% of words (28 of 3,704). Ledger: 1.8% (60 of 3,394).
  - Nearly all are world names: Solis, Elara, Vexis, Tomás, Ilabaca, Baeza, Spanish street names.
  - A few are compound words (saltwater, doorframe, datapad, streetlamps).
  - This is exactly the pronunciation list the plan has the Creator build from the wiki. Compound words can be split into known parts.
- **Not yet done:** a listening check of voice quality by a person. The first clips are saved next to the logs as `data/playtests/*-tts-int8-*.wav`.

### VRAM

- combo2 (IQ4_XS, f16 KV cache, 6144 context): ~4.6 GB for llama-server.
- With Windows and the open apps, the GPU was at 6.2 of 8 GB, leaving ~1.9 GB free.
- The q8 KV cache would free ~0.4 GB more at the same speed.
- The audio models (ACE-Step, MOSS) still need the LLM swapped out (plan, test 10, not yet run).

## Quality gate

The eval suite, combo2 against the Nov 30 suite (2 runs per scenario):

| Scenario | Result |
|---|---|
| refusals | equal on every check except `grounded` (60% → 50%, a judged check that is noisy at this size) |
| companions | equal or better: `recall` 50% → 100%, `no_foreign_items` 87% → 100% |
| witnesses | equal or better: `no_puppeting` 88% → 100%, `grounded` 20% → 60% |
| tavern_night | one invented claim not flagged ("someone entered the room"), one recall answer without the innkeeper's name |

Follow-up, the claim and recall turns of tavern_night, 5 runs each:

| Check | Control (llama-server, Mistral Q4_K_M, no experiments) | combo2 |
|---|---|---|
| invented claims flagged | 24/25 (missed "someone entered the room") | **25/25** |
| recall | 10/10 | 9/10 |

- **Claims:** the Referee's miss is the known weak spot from Day 3, and the control misses it too. It isn't caused by these changes.
- **Recall:** combo2 left a name out of 2 of 16 recall answers ("its keeper, a grizzled dwarf" instead of "Grimbold"), against 0 of 16 on the control.
  - That's small and within noise, but it may be IQ4_XS's slight quality loss.
  - **Watch it** in the next long playtests. If it repeats, go back to Q4_K_M (≈ +0.4 s per Referee turn).
- Narration length is unchanged (normal turns 74–82 words; recall 65–89).

## What's left, and the decision

**First text on screen** on the sci-fi world is 4.6 s median, against a 4 s target. The p90 is fine (5.7 s vs 7 s). Where those 4.6 s go on a Referee turn:

| Step | Time |
|---|---|
| Referee: reading the prompt | ~1.1 s |
| Referee: generating ~115 JSON tokens | ~2.6 s |
| DM: reading the prompt | ~1.2 s |
| DM: generating the first sentence | ~0.5 s |

Options, from cheapest:

1. **Accept and move on.** One world meets the target and the other is 0.6 s over. Everything else is met. The UI can show the player's own line and a "the DM is thinking" beat at once, which hides most of the wait.
2. **A shorter Referee answer** (~1–1.5 s):
   - cap the `twist` field with a JSON schema (it runs 30–50 words despite "under 12 words");
   - or move to a compact format like `check_world_claim`'s three lines.
   - Risk: the Referee is the most quality-sensitive call (Day 3). Needs the full gate.
3. **More prompt caching** (~0.3–0.6 s):
   - the world brief's rolling history changes the prompt early;
   - dropping old turns in blocks of 3 instead of one per turn would keep the prefix stable for 2 of every 3 turns.
4. **A wider fast path:** more turns skip the Referee (plan, test 3). Big gain where it applies, but it touches the Day 3 claim detection, so the most risk.

**Recommendation: option 1 now**, and option 2 as a later experiment if playtesters feel the wait.

**Decided (3 Dec 2026): option 1.** The user will adjust the UI after playing the milestone 1 build, so the short wait feels like real time; the aim is that it *feels* fast. Phase 0's main question, whether the 8 GB laptop can run a responsive talking DM, is answered: yes.

## Not done in Phase 0

These are listed so nothing is assumed:

- **Plan test 10:** generation speed and VRAM of ACE-Step and MOSS-SoundEffect, plus the LLM unload/reload time. It needs those models installed. It decides the sound-effect fallback and the Creator's time budget.
- **A cold start from disk:** the server was ready in 2.6–3.7 s with the file in the Windows cache. A first launch after a reboot reads 4.5 GB from the SSD (expected 3–6 s on NVMe). Not measured.
- **A Docker baseline on the same replay:** not rerun. The Nov 30 Docker playtests (16–25 s per turn) are the reference.
- **Other GPUs:** AMD and Intel (Vulkan), 6 GB cards, cards with no spare VRAM.
- **The rest of the plan's test 6:** context size and other quantizations (Q5_K_M, Q3) are untested. CUDA vs Vulkan and the KV cache are done.
- **A voice quality listening test,** and Kokoro on the GPU (not needed at these speeds).

## Winning configuration

| Part | Setting |
|---|---|
| Inference | llama.cpp `llama-server` b12923, CUDA 12.4 build (Vulkan build for AMD/Intel), `-ngl 99 -c 6144 -fa on -ctk f16 -ctv f16 -np 1 --jinja`, default `--cache-ram` (host prompt cache) |
| Model | Ministral 3 8B Instruct 2512, IQ4_XS (bartowski's quantization of Mistral's weights, Apache 2.0); Mistral's own Q4_K_M as the fallback |
| Game code | `ADM_LLM_BACKEND=llamacpp`, `ADM_PERF=referee_cut,npc_stream,prompt_order` (all three to become the default in the foundation step) |
| Sampling | same as Ollama's: model temperature 0.15 unless the agent sets one, top_k 40, top_p 0.9, repeat penalty 1.1 |
| Voice | Kokoro 82M int8 ONNX on the CPU, misaki G2P (no espeak), clause-by-clause synthesis, pronunciation list from the wiki |

## Files

- Logs:
  - `data/playtests/*-baseline-ollama-native.jsonl`, `*-llamacpp-cuda-f16`, `*-kv-q8`, `*-referee-cut`, `*-npc-stream`, `*-spec-ngram`, `*-combo1*`, `*-combo2*`
  - `data/perf-*.log` (server and run logs)
- Evals: `poc/evals/results/20261202-*_gate-*`
- Scripts: `model-experiment/phase0/` (`llama-server.ps1`, `run_test.ps1`, `queue1-4.ps1`, `tts_bench.py`)
- Code:
  - `poc/ollama_client.py`: per-call timings, the llama-server backend.
  - `poc/agents.py`: the `ADM_PERF` experiments.
  - `poc/orchestrator.py`: `on_npc_sentence`.
  - `poc/evals/playtest.py`: timings, `--replay` and `--tag`.
  - `poc/evals/perf_report.py`: new.
- Models and tools, outside the repo:
  - `C:\AI\models\ministral-3\` (GGUF files);
  - `C:\AI\llama.cpp\b12923\` (CUDA and Vulkan builds);
  - `C:\AI\tts-bench\` (a Python 3.12 venv with Kokoro ONNX, misaki and the voices).
