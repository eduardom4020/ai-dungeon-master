# Milestone 1 research: a playable product (Creator + Play)

**Date:** 2 December 2026 · **Version looked at:** `main` at 20e82a6 (v0.6.0 + the end-to-end playtest fixes)

Goal of the milestone: distribute the game as an actual product that a player can install and use in both modes. Creator makes a world, Play runs sessions in it.

This report answers three questions:

1. Is the current implementation good enough for players to embody a character and role-play, with a consistent story?
2. Do any licences block commercial use?
3. **(Most important)** Can it be released on PS5?

## TL;DR

| Question | Answer |
|---|---|
| 1. Role-play and consistency | **Yes for a closed alpha, not yet for a paid release.** Embodiment, NPC voices, pushback and canon all work over 50-turn sessions. Long-session style drift and a few invented facts are still open. The bigger gap for a product is packaging: today it is a CLI that needs Docker and an NVIDIA GPU. |
| 2. Licences | **No commercial blockers in the code or the LLM.** Everything is MIT, BSD, Apache 2.0, PSF or MPL 2.0, and Ministral 3 8B is Apache 2.0. Watch three things: the embedding model's training data, the product name ("Dungeon Master"), and GPL notices if the Docker image itself is distributed. |
| 3. PS5 | **Technically possible on the hardware, but not with the current stack, and not as a next step.** The PS5 can run an 8B model (a jailbroken PS5 runs a 9B model at about 55 tokens/s), but the official SDK has no Python, Ollama, CUDA or Vulkan. A PS5 version means rewriting the game in C++ inside an engine, porting LLM inference to Sony's own GPU API under NDA, and becoming a licensed PlayStation Partner. **Recommendation: ship on PC (Steam/itch.io) first and design the code so a console port stays possible.** |

## 1. Is the gameplay good enough?

Evidence: the four 50-turn playtests of 30 November (`docs/playtest-report-2026-11-30.md`). Their 14 fixes are merged into `main`, and nothing in the game has changed since, so the report describes the current build.

### What already works (the core of role-play)

- **Embodying a character.** The DM opens every session by introducing the world, asks who the player is, and uses their name from then on (4/4 sessions). The player only declares their own actions. The DM never plays the player character, and "puppeting" other characters is refused (4/4).
- **A world that pushes back.** Overreach, puppeting and invented world facts ("a storm breaks out") were refused 4/4 each, in character. Invented items with a past ("the key I stole last week") are refused after the fixes (3/3).
- **NPCs with their own voice and will.** 21–30 NPC lines per session, in character, and they refuse when they should.
- **Consistency.** The world graph always knew where everyone was. Absent NPCs no longer act in the narration (9/19 turns → 0/19). The canon from the wiki shows up correctly in play (currencies, prices, the opening's details). The clock moves only when time really passes.
- **Creator mode.** It works from a Markdown wiki, a MediaWiki export, or 4 questions (`--new`). It tags every answer with its provenance, checks for contradictions, and proposes pages for the gaps.
- **Performance.** A median of 16–25 s per turn on an 8 GB laptop GPU, with the narration streamed, and 0 errors in 200 turns.

### What still breaks immersion

From the report's "Still open" list, by impact on a player:

| Problem | Why it matters for players |
|---|---|
| **Style drift over long sessions** (horror and purple prose, NPCs grabbing the player's wrist again and again, the tone asked for not held over 50 turns) | It's the first thing a player notices after 30 minutes. It's the main quality gap. |
| **Invented facts in recaps and NPC lines** (an NPC invents contact with a missing person; a recap invents "the knife between your ribs") | It breaks the "the story is consistent" promise directly. |
| **Companions never exercised in real play** (every NPC refused) | Taking someone along is a basic role-play move, and it's untested outside the scripted eval (14/14). |
| `/dm` answers mix narration in | It confuses out-of-character questions with the story. |
| Scenery recorded as items, and a "missing" person who is also present in quick worlds | Smaller consistency slips. |

### What a product needs beyond the story

These are not story problems, but they decide whether strangers can play:

1. **Install.** Today the player needs Docker with GPU access and an NVIDIA card (AMD is untested), plus a ~6 GB model download and a ~57 s warm-up. A product needs a normal installer (for example, a Windows `.exe` with an embedded Python or a packaged app that bundles llama.cpp/Ollama), with the model download handled inside the app.
2. **Interface.** Both modes are terminal programs. The Creator's review in particular (Enter to keep, type a replacement, pick a fix) needs a real UI: a desktop window or a local web UI.
3. **Hardware reach.** The game needs 6 GB of VRAM. A large part of the Steam audience has that, but laptops with integrated graphics and Macs don't (Mac/Metal is untested). Decide whether to support a smaller model or an optional cloud mode.
4. **Save and resume.** This already exists (a session is saved every turn, `--resume`). It needs to be exposed in the UI.

### Verdict

The story engine is good enough for a **closed alpha with real players**: people will embody a character, role-play, and meet a world that pushes back and remembers. Before a **paid release**, two story items need work: style drift over long sessions and invented facts in recaps/NPC lines. Packaging also needs work: an installer and a UI.

Suggested milestone 1 scope, in order:
1. A desktop/local-web UI for Play and Creator, over the existing orchestrator.
2. A one-click installer for Windows with the model download in the app.
3. Style-drift fix + a 50-turn regression playtest as the release gate.
4. A playtest built around a companion who has a reason to come along.

## 2. Licences: commercial blockers?

Checked on 2 December 2026: every Python package installed in the `ai-dungeon-master:0.6.0` image (read from the package metadata inside the container), plus the binaries and models.

### Models

| Component | Licence | Commercial use |
|---|---|---|
| **Ministral 3 8B Instruct 2512** (the LLM) | Apache 2.0 | ✅ Allowed, including modification and redistribution. All Ministral 3 sizes and variants are Apache 2.0 ([Mistral announcement](https://mistral.ai/news/mistral-3), [model card](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512)). |
| **all-MiniLM-L6-v2** (embeddings for RAG) | Apache 2.0 | 🟡 The model is Apache 2.0, but its training data includes MS MARCO and GooAQ, whose terms are non-commercial. A [community question on the official repo](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/discussions/34) about this has no answer. Lawyers usually treat model weights as separate from training-data terms, but this is unsettled. **Low-cost fix: swap it for an embedding model trained on commercially clean data** before a paid release. Several are Apache 2.0 or MIT and small enough for the CPU. Re-run the RAG evals after a swap. |

### Runtime and binaries

| Component | Licence | Notes |
|---|---|---|
| Ollama (and llama.cpp/ggml inside it) | MIT | ✅ Keep its licence notice. The Dockerfile currently **deletes** `*LICENSE*` and `*NOTICE*` files from Ollama's folder. Put them back, or ship them in a third-party-notices file. |
| NVIDIA CUDA / AMD ROCm libraries | NVIDIA's CUDA EULA / ROCm licences | ✅ Not redistributed by us. The container downloads the official Ollama release at first start, on the player's machine. If a future installer bundles the CUDA runtime, it's allowed under NVIDIA's redistribution terms for runtime libraries, but check the current EULA then. |
| Python | PSF | ✅ |
| tini | MIT | ✅ |
| Ubuntu 24.04 base image | Mixed, including GPL packages | 🟡 Fine to use. **If we distribute the Docker image itself** (for example, on Docker Hub), GPL components carry source-availability obligations. The usual practice is to point to Ubuntu's source packages. A native installer instead of the image avoids this. |

### Python packages (97 in the image)

All are permissive or weak copyleft. **No GPL, AGPL or non-commercial licence.**

- **Permissive (MIT, BSD, Apache 2.0, ISC, PSF, 0BSD, Zlib, CC0):** chromadb, sentence-transformers, transformers, tokenizers, torch (CPU), numpy, scipy, scikit-learn, networkx, onnxruntime, huggingface_hub, pydantic, httpx, requests, uvicorn, the opentelemetry packages, kubernetes (a chromadb dependency), and the rest.
- **MPL 2.0 (weak, file-level copyleft):** certifi, tqdm, orjson (dual). ✅ No obligation while their files are unmodified. Ship their licence text.

What to do for a release:
- Generate a **third-party notices file** (all licence texts) and ship it with the game. MIT, BSD and Apache require it.
- Chroma is a dependency of a dependency for kubernetes and opentelemetry. They're unused, but they ship. `ANONYMIZED_TELEMETRY=False` is set in the image. Keep it in any new packaging, so nothing reports home.

### Non-software risks (not licences, but commercial blockers too)

- **The name.** "Dungeon Master" has been used as a trademark (TSR / Wizards of the Coast for D&D, and the 1987 game *Dungeon Master*). Avoid "Dungeon Master", "D&D" and "Dungeons & Dragons" in the product name and store page until a trademark search clears it. "AI Game Master", "Narrator" or an original name are safer. This is a flag, not legal advice: do a proper trademark search before choosing a name.
- **Store AI disclosure.** Steam requires disclosing AI-generated content players see or hear, and live-generated content is disclosed too. This game is that by design, so disclose it plainly.
- **Player-written wikis.** The Creator lets players import any wiki, including copyrighted settings. That's the player's responsibility, but the terms of use should say so. Don't ship sample worlds based on someone else's IP.

## 3. Can it be released on PS5?

### The hardware can do it

- The PS5 has 16 GB of GDDR6 shared by the CPU and GPU (448 GB/s) and an RDNA 2 GPU of ~10 TFLOPS. About 12.5 GB is reported to be available to games (third-party estimates; Sony doesn't publish the figure).
- The game's model at Q4 is ~5–6 GB plus context, so it fits, leaving ~6 GB for the game itself.
- **There's proof it runs:** the homebrew project [PS5LM](https://github.com/cobanov/PS5LM) runs llama.cpp on a **jailbroken** PS5's GPU. It reports ~55 tokens/s for a 9B Q4_K_M model on a PS5 Slim and ~20 tokens/s for a 27B model ([coverage](https://startupfortune.com/a-jailbroken-playstation-5-is-now-running-a-27-billion-parameter-ai-model/)). That's faster than our RTX 4060 laptop. These figures are project-reported, not verified by us.

So the GPU is capable enough.

### But PS5LM is not a path to release

- It needs a jailbreak: an exploit on firmware 7.00–13.60, closed by later firmware. It uses a community Vulkan driver (a port of the RADV driver), not Sony's SDK.
- It's GPL-3.0.
- Sony would never certify anything built on it. It only proves the hardware can do it.

### What an official PS5 release would require

1. **Become a PlayStation Partner.** Register a legal entity; Europe also accepts sole traders. You need a company email domain and a project pitch, then approval. Sony's [Development Hardware Loan Program](https://sonyinteractive.com/en/news/blog/complimentary-development-hardware/) lends a dev kit and a test kit for free to newly licensed partners. Check the current terms; the program dates from 2022. Portugal should be a supported country, but confirm on the Partners site.
2. **Rewrite the game for the PS5 SDK.** The SDK is C/C++ on Sony's own OS with Sony's own GPU API (AGC). There is no Python, no Docker, no Ollama, no CUDA and no Vulkan. Concretely:
   - The game logic (orchestrator, agents, world state, world graph, RAG) moves from Python to C++ or C#. The practical route is Unreal Engine or Unity, which both ship on PS5 and give you UI, input and certification tooling.
   - **LLM inference has to be ported to AGC.** I found no off-the-shelf PS5 LLM runtime: no shipped console game runs an on-device LLM yet, and plugins such as LLM for Unity list no console support. The work means porting llama.cpp's GPU kernels to Sony's compute shaders under NDA. It's doable for an experienced graphics engineer, but it's the riskiest part, and nobody can share code with you because of the NDA.
   - Chroma, sentence-transformers and networkx all need C++ replacements: a small vector index, an embedding model in the same runtime, and a simple graph.
3. **Pass Sony's certification (TRC)**, rate the game in every region (PEGI/IARC), and moderate generated text. Free-form text generated live is a known certification and rating risk: the model can produce content above the rating. You'll need content filters, and Sony's AI-content rules are under NDA (there's no public policy).
4. **Text input on a controller.** The game is typing-heavy. On PS5 that means the on-screen keyboard, a USB keyboard, or speech-to-text, which is another model to run. It's a UX design problem, not just a port.

### Alternative: a cloud-backed PS5 version

The PS5 client could be thin, with the LLM on a server. That removes the inference port, but it adds a per-player server cost and an online requirement. It also gives up the project's "fully local, no paid APIs" identity, so it's a business decision.

### Recommendation

1. **Ship on PC first** (Steam and/or itch.io): it's the same stack, it has the largest audience with 6–8 GB GPUs, and it doesn't need anyone's approval.
2. **Keep the console door open** while building milestone 1:
   - Put the game logic behind a clean API (the orchestrator already is one), so a C++/engine client can replace the CLI.
   - Keep inference behind `ollama_client.py`, so it can be swapped for llama.cpp directly or for an engine runtime.
   - Keep memory under ~10 GB in total.
3. **Revisit PS5** once the PC version has traction. Then register as a PlayStation Partner, apply for the free dev kit, and budget the inference port as its own project. A playable PC release also makes the pitch to Sony much stronger.

## Sources

- Playtest evidence: `docs/playtest-report-2026-11-30.md`, `poc/evals/playtests/`
- Licences: package metadata inside `ai-dungeon-master:0.6.0` (2 Dec 2026); [Mistral 3 announcement](https://mistral.ai/news/mistral-3); [Ministral 3 8B Instruct model card](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512); [Ministral 3 8B docs](https://docs.mistral.ai/models/ministral-3-8b-25-12.md); [all-MiniLM-L6-v2 card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [licence discussion](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/discussions/34)
- PS5 hardware and homebrew: [PS5LM research notes](https://github.com/cobanov/PS5LM/blob/main/docs/RESEARCH.md), [PS5LM wiki](https://github.com/cobanov/PS5LM/wiki), [Startup Fortune](https://startupfortune.com/a-jailbroken-playstation-5-is-now-running-a-27-billion-parameter-ai-model/), [Wikipedia: PlayStation 5](https://en.wikipedia.com/wiki/PS5), [Beyond3D memory-reservation thread](https://forum.beyond3d.com/posts/2092629/)
- PlayStation partnership: [Complimentary PlayStation development hardware](https://sonyinteractive.com/en/news/blog/complimentary-development-hardware/), [80.lv](https://80.lv/articles/sony-loaning-out-ps5-dev-kits-to-developers-free-of-charge), [Push Square](https://www.pushsquare.com/news/2022/07/sony-strengthens-indie-bond-by-loaning-ps5-devkits-to-smaller-studios)
- AI content on stores: [AI disclosure rules by store, 2026](https://assetforgeindex.com/guides/platform-ai-policies), [Push Square on PS Store AI labels](https://www.pushsquare.com/news/2026/10/ps-store-must-copy-steam-if-pc-players-campaign-against-ai-content-succeeds), [The Conversation](https://theconversation.com/are-video-game-developers-using-ai-players-want-to-know-but-the-rules-are-patchy-274850)
- On-device LLMs in games: [LLMUnity](https://github.com/undreamai/LLMUnity), [inZOI / NPC SLMs overview](https://neocortex.link/blog/games-with-ai-npcs)
