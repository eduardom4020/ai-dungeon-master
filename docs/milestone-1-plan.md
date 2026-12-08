# Milestone 1: the game in Godot, with adaptive text UI and generated audio

**Date:** 2 December 2026 · **Status:** done. Every phase is built and tested, and the release gate passed on 7 December 2026 on one PC, released as **v0.7.0** (`release-gate-report-2026-12-07.md`). The open items carry over to `milestone-2-plan.md`, section 0. Each phase's status and report is in section 6.
**Builds on:** `docs/milestone-1-research.md` (fit check, licences, PC-first decision).

## Scope

1. **Port Creator and Play modes to Godot.** Same game logic, now a real desktop game instead of a CLI in Docker.
2. **Adaptive chat UI** that follows the world's genre:
   - a chat with styled bubbles, shown sentence by sentence with emotion (whisper, shout...);
   - dockable side panels (glossary, timeline, knowledge graph, notes);
   - suggested actions, only during tasks.
3. **AI-generated music and sound effects.** Music stems and sound effects come from local models.
4. **A sound library generated before play.** It's made per world in the Creator and topped up per session before the first turn (a setup screen with the world and how to play covers that wait).
5. **Engine sound mix during play.** Godot mixes the library live and adds sound only at specific moments.
6. **Narrator voice (beta; on by default, the user's decision of 7 Dec 2026).** The DM's narration is read aloud, and NPC lines use a small set of preset voices (section 4a). Expressive voices per character come in a later milestone.

Not in scope (milestone 2): images, 2D animation, the graphics-setting tiers for art.

**The milestone starts with Phase 0 (section 0):** many tests to make the DM narrate and speak as fast as possible. The rest of the milestone starts only when the results are good enough.

## 0. Phase 0: performance first

**Goal:** before building UI and features on top of it, make the DM's turn as fast as it can be on the target hardware (an RTX 4060 8 GB laptop). That means both **the first sentence on screen** and **the first sentence spoken**. Everything in this milestone sits on top of the turn loop, so a slow loop would make every later feature feel slow.

### What we measure

Extend the playtest harness (`poc/evals/playtest.py`) so every turn records a timing for each stage, and the report shows the median, p90 and max of each:

| Metric | What it is | Today |
|---|---|---|
| Model load / warm-up | Start of the game → first answer possible | ~57 s in Docker |
| Router + Referee | Time spent judging before the narration starts | not measured separately |
| NPC line | Time for the NPC agent, when it runs | not measured separately |
| **Time to first sentence** | Player presses Enter → the first complete, filtered sentence is ready for the UI | **not measured: the main number** |
| **Time to first audio** | Player presses Enter → the first sentence starts playing as speech | not measured (no speech yet) |
| Sentence gap | Time between consecutive sentences, text and speech | not measured |
| Full turn | Player presses Enter → the last sentence is done, including the post-narration calls | median 16–25 s, p90 ~25 s |
| Post-narration work | Scene tracker, suggestions, sound cues (runs while the player reads) | not measured separately |

**Every speed change must also pass the quality gate.** The eval suite (refusals, companions, witnesses, tavern_night...) must not regress, and a 50-turn playtest per world must hold. A faster DM that pushes back less or contradicts itself is a failed experiment.

### What we test (one change at a time, measured against the baseline)

1. **Baseline:** today's build (Docker + Ollama), then the same game on **native llama-server**. This separates Docker's overhead from the real cost.
2. **Prompt caching:**
   - Reorder every prompt so the parts that never change (rules, world canon) come first and the turn-specific parts come last.
   - Turn on llama-server's prompt caching and keep one slot per agent, so each agent's fixed prefix stays cached between turns.
3. **Fewer or cheaper calls before the narration:**
   - widen the fast path that skips the Referee on simple turns;
   - merge the router and the Referee into one call where possible;
   - run the NPC agent at the same time as anything it doesn't depend on.
4. **A smaller model for the JSON calls:** Ministral 3 **3B** (Apache 2.0) for the router, Referee, scene tracker and suggestions, keeping the 8B for the DM's and NPCs' prose. Check whether both fit in 8 GB, or whether the 3B should run on the CPU.
5. **Speculative decoding:** the 3B drafts tokens and the 8B checks them, which can speed up the narration. Check that the prose stays identical in quality.
6. **Quantization and runtime settings:**
   - Q4_K_M vs other 4- and 5-bit quantizations;
   - flash attention on/off;
   - context size (the smallest that still passes the evals);
   - KV-cache quantization;
   - CUDA vs Vulkan builds.
7. **Shorter outputs where it doesn't hurt:** tighter generation caps on the JSON calls, and narration length targets (the playtests already show a median of 70–78 words).
8. **Speech pipeline (Kokoro):**
   - CPU vs GPU, and onnxruntime thread settings;
   - synthesize sentence N while sentence N−1 plays;
   - start speaking as soon as the first sentence passes the filter;
   - a shorter first sentence, so the voice starts sooner.
9. **Warm start:** load the models during the title screen, keep them loaded, and measure the native load time from the SSD.
10. **Audio generation and model swaps:**
    - ACE-Step and MOSS-SoundEffect on the 4060: VRAM, seconds per clip, and the quality of 10 test prompts each from the Lanternfall and Ledger of Fog canons;
    - LLM unload/reload time.

    The results decide the sound-effect fallback (CC0 base library) and the Creator's time budget.

### When it's "good enough": proposed targets, to confirm

These are on the RTX 4060 8 GB laptop, measured as medians over a 50-turn playtest, with the quality gate passing.

| Metric | Target |
|---|---|
| Time to first sentence | ≤ 4 s (p90 ≤ 7 s) |
| Time to first audio | ≤ 1 s after the first sentence |
| Gap between sentences | No visible or audible wait: the next sentence is ready before the current one finishes |
| Full turn | ≤ 12 s |
| Warm-up | ≤ 20 s, hidden behind the title screen |

**Status (2 Dec 2026):** tests 1–9 run, see `performance-report-2026-12-02.md`.
- First text on screen: 3.0 s (Ledger of Fog) and 4.6 s (sci-fi world), down from 9.8 and 12.5 s.
- Full turn: 7.1 and 10.2 s. First audio: 0.6 s after the sentence.
- Quality gate passed.
- Every target is met except the sci-fi world's median first text (4.6 s vs 4 s); the decision is in the report.
- Test 10 (the audio generation models): **run on 7 Dec 2026**, see `sound-library-report-2026-12-07.md`. Both fit 8 GB one at a time; music 4–6 s and sounds 25 s per piece; no fallback needed.
- **Decided (3 Dec 2026): accepted as good enough.** The remaining wait is a UI job: make the first seconds feel live (the player's bubble at once, a genre-styled "thinking" beat, sound) rather than make the system faster. The user will tune this after playing the milestone 1 build.

**Exit rule:**
- When the targets are met, Phase 0 ends and the rest of the milestone starts on the winning configuration.
- If the targets aren't met but the gains have levelled off (each new test brings little), we stop and decide together: accept the numbers, or trade something (for example the 3B everywhere on low-end cards).
- The results are written up as `docs/performance-report-<date>.md`, in the same style as the playtest report.

## 1. Architecture

The Python game logic (orchestrator, agents, world state and graph, RAG) is ~300 KB of tuned, eval-tested code. **Don't rewrite it in GDScript.** Godot becomes the client, and the Python code becomes a local service.

```
┌────────────────────────── one installed game ───────────────────────────┐
│                                                                        │
│  Godot 4 app (the window)                                              │
│   UI, input, audio mix, settings, hardware check, process manager      │
│        │  WebSocket on 127.0.0.1 + random session token (JSON messages,│
│        │  narration streamed token by token)                           │
│        ▼                                                               │
│  Game service (Python, frozen into an .exe with PyInstaller)          │
│   orchestrator, agents, world graph, RAG, Creator pipeline            │
│        │  HTTP on 127.0.0.1                                            │
│        ├──► llama-server (llama.cpp, CUDA build + Vulkan build)        │
│        │      Ministral 3 8B, kept loaded during play                  │
│        └──► audio worker (Python + PyTorch), started only to generate │
│               music model + sound-effect model, then exits             │
└────────────────────────────────────────────────────────────────────────┘
```

- **The game service talks to the model through one file.** `ollama_client.py` is replaced by a llama.cpp client with the same interface. Ollama's options (keep-alive, JSON mode, `num_ctx`) map to llama-server's options, including grammar-constrained JSON.
- **Godot starts and stops every process.** It uses `OS.create_process`, waits for a health check and kills the processes on exit. If a process crashes, it restarts it once and shows a clear error the second time.
- **Godot is in charge of GPU memory.** Only one big model is on the GPU at a time on an 8 GB card. Before audio generation, the service tells llama-server to unload, runs the audio worker, then reloads the LLM. On 16 GB+ cards both can stay loaded.
- **Drop Docker, Ollama and Chroma.** Replace Chroma with a numpy vector index; the log ranking already works that way. Replace torch for embeddings with onnxruntime (done in the foundation phase). Swapping the embedding model for Granite Embedding Small English R2 (section 4b) was tried 3 Dec 2026 and parked (`embedding-swap-granite-2026-12-03.md`): MiniLM stays for now, licence question deferred to before the release gate. This is what keeps the install small and the start fast.
- **What the player installs, roughly:**

  | Part | Size |
  |---|---|
  | Godot app | ~0.1 GB |
  | Game service | ~0.3 GB |
  | llama.cpp | ~0.1 GB |
  | LLM | 5.5 GB |
  | Music model | a few GB |
  | Sound-effect model | a few GB |
  | PyTorch with CUDA | ~2.5 GB |
  | **Total** | **≈ 12–15 GB** |

  Everything ships in the Steam download, so the game works offline from the first start. The audio model sizes aren't measured yet.

### Hardware check at start

The `docker/preflight.py` logic moves into the game. It checks the GPU, **free** VRAM (not total), RAM and disk. If the PC is below the minimum, it explains why in plain words, for example "This game needs a graphics card with 6 GB of memory; yours has 4 GB." It never fails silently.

### Linux and Mac (checked 3 Dec 2026, not yet measured)

- **Game code:** nothing Windows-specific; it already runs on Ubuntu in the Docker image.
- **Inference:** llama.cpp has Linux builds (CUDA, Vulkan, ROCm) and a macOS Metal build for Apple Silicon.
- **Voice:** Kokoro (onnxruntime) and misaki have Linux and Mac packages.
- **Packaging:** Godot and GodotSteam export to both. PyInstaller must build on each OS, so we need a Linux and a Mac build machine.
- **Mac:**
  - Apple Silicon only.
  - Speed follows memory bandwidth, so a base M1/M2 is expected at ~10–15 tok/s (too slow). Minimum spec: a Pro or Max chip with 16 GB. To be measured.
  - Shipping needs the Apple Developer Program ($99/year), see "Not free" below.
- **Steam Deck:** likely too slow for the 8B model.
- **Testing:** WSL2 proves the code runs, but it isn't a fair speed test: the GPU goes through the Windows driver, and there's no native Vulkan, audio or Steam client. Measure on Ubuntu booted from USB on the same RTX 4060 laptop, so the numbers compare with Windows, and if possible on a Linux PC with an AMD card for the Vulkan path.
- **Deferred:** the user will test Linux later. Linux comes first, then Mac.

## 2. Adaptive text and gameplay UI

> **Decided (2 Dec 2026):**
> - The UI follows the world's genre.
> - It's a chat prompt with dockable side panels.
> - Text arrives sentence by sentence, as styled bubbles with emotion.
> - Free text input, plus 3 suggested actions only in task situations, never in conversation. The suggestions can be switched off.
>
> Section 2a is the design. Section 2b is the first draft, kept for reference; where they disagree, 2a wins.

## 2a. The decided design

### Layout: a chat with dockable panels

```
┌─[☰ glossary][⏱ timeline][◈ what I know][✎ notes][⚙]──────────────────────────┐
│                                                     ║ ⏱ TIMELINE (docked)    │
│   ┌──────────────────────────────────────────┐      ║  Day 1 night ● arrived  │
│   │ The fog comes up the cerro like a slow    │ DM  ║  Day 2 dawn  ● met Tomás│
│   │ tide.                                     │      ║  Day 2 noon  ● ledger   │
│   └──────────────────────────────────────────┘      ║            ...          │
│   ┌ Tomás ─────────────────────────┐                ║─────────────────────────│
│   │ (whisper, faded, slow)          │                ║ ✎ NOTES (docked)        │
│   │ "the stairs don't know me..."   │                ║  - ask about Ofelia     │
│   └─────────────────────────────────┘                ║                         │
│                       ┌──────────────────────────┐  ║                         │
│                       │ I ask who wrote the last  │ ◄ player                   │
│                       │ line in the ledger        │  ║                         │
│                       └──────────────────────────┘  ║                         │
│  ( Climb the rail )  ( Wait for the fog )  ( Run )   ← only in task situations │
│ ┌──────────────────────────────────────────────────────────────────────────┐ │
│ │ > type what you do...                                                     │ │
│ └──────────────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────┘
```

- **The chat is the centre:** a prompt like today's AI apps, with a free-text box at the bottom.
- **Panels open from icons** on the top bar. **Like VS Code panels, they can be dragged and dropped anywhere**: docked left, right or bottom, stacked as tabs, or floating. The layout is saved per player.
  - Godot has no docking system for game UIs (the editor's docks aren't available at runtime), so we build a small one: drag a panel tab, highlight the drop zones, split containers, and `Window` nodes for floating panels.
  - It's a contained piece of UI work; budget it as its own task.
- **Panels in milestone 1:**

  | Panel | Contents | Source |
  |---|---|---|
  | **Glossary** | People, places, groups and things the *character* has met, plus common knowledge of the world | World graph + wiki canon, filtered (see "What I know") |
  | **Timeline** | The session's events on the world clock: a vertical timeline, or a small time-series view (places visited, who was met, key moments) | Event log + world clock |
  | **What I know** (knowledge graph) | The graph of people, places and links **as known to the character**, with a toggle to also show what the **player** knows but the character doesn't, drawn differently (dashed, dimmed) | World graph + knowledge tags (below) |
  | **Notes** | The player's own notes, saved with the session | Player |
  | Here and now | Place, who's here, companions, items, time | World graph (the side panel from the first draft) |
  | Settings (floating) | Suggestions on/off, effect intensity, text speed, plain font, reduced motion, music adaptation, volume sliders | — |

- **New in the engine: two levels of knowledge.** The world graph already knows what NPCs witnessed (Day 4 witnesses). We add the same for the **player character**.
  - **Character knows:** what they saw or were told in play.
  - **Player knows:** that, plus anything learned out of character (answers to `/dm` questions, recaps).
  - **Neither:** the wiki's *Secrets* and anything never revealed. These **must never appear in any panel**. A test checks that no Secret leaks into the glossary or the graph.

### Genre themes

The Creator already decides the world's genre, period and technology (the canon). That choice picks a **theme pack**, which the creator can override.

| Theme (examples) | Fonts (SIL OFL) | How text arrives | Bubbles and chrome |
|---|---|---|---|
| **Sci-fi** | Monospace / techno, e.g. *Share Tech Mono*, *Orbitron* for titles | Terminal-style: characters typed in with a cursor and scanline flicker; system messages as prompt lines | Hard-edged panels, glowing borders; radio/comm bubbles for remote speakers |
| **Contemporary** | A clean sans, e.g. *Inter* | Movie subtitles: a line fades in at the bottom of the bubble, holds, then settles into the chat | Minimal, like a modern chat app; text-message bubbles for phones |
| **Medieval / fantasy** | Calligraphic display font, e.g. *IM Fell English*; a readable serif for body text | Ink reveal: letters drawn in with a weaving / quill shader | Parchment bubbles, torn edges, wax-seal accents; letters and scrolls for documents |
| Horror, noir, etc. | Added later | — | — |

**Readability rule:** decorative fonts go on titles, names and short lines. Long narration always uses a readable face. A **"plain font"** setting overrides every theme.

### Sentence by sentence, with emotion

1. **The DM's text arrives sentence by sentence.** The narration filter already works one sentence at a time, so each sentence reaches the UI complete, never half-written.
2. **Each sentence gets a delivery tag before it's shown:**
   - speaker (DM narration, NPC name, the player);
   - delivery: normal, whisper, shout, thought, sound, document;
   - emotion and intensity: fear, anger, joy, sorrow, tension, from 0 to 3.
3. **The UI renders the sentence from its tag:**

   | Delivery | Bubble | Text |
   |---|---|---|
   | Narration | Wide, neutral, the theme's narration style | The theme's reveal animation, normal speed |
   | Whisper | Thin border, translucent | Soft, light colour, small, revealed **slowly** |
   | Shout | **Burst / exploded bubble** | Bold, larger, a short **shake**, a quick reveal |
   | Thought / inner voice | Cloud or dotted bubble | Italic |
   | Sound | No bubble | A floating onomatopoeia ("CRACK"), plus the matching sound effect if one is in the library |
   | Document, letter, screen | A styled card (scroll, note, terminal) | The theme's document font |

   Emotion and intensity adjust colour, weight, size and motion. For example, fear makes text tremble slightly and darker, and the strength grows with the intensity.
4. **How sentences get tagged, without slowing turns down:**
   - **First: deterministic rules on each sentence.** These cover quotes and their speaker (we already resolve addressees and NPC lines), speech verbs ("whispers", "hisses", "shouts", "screams"), punctuation ("!", "...", ALL CAPS) and onomatopoeia. They also use the turn's mood and the Referee's verdict. They're instant and cover most cases.
   - **Optional: ask the DM and NPC agents to mark delivery inline** (e.g. `[whisper]`), with the filter stripping the marks from the text. Only adopt it if an eval shows the 8B model does it reliably without hurting the prose.
   - **No extra model call per sentence:** it would add seconds to every turn.
5. **Pacing:** each bubble's reveal speed follows its delivery (whispers slow, shouts fast). The next sentence waits until the current one finishes, so the generation speed never shows. Players can click or press a key to show everything at once.
6. **Accessibility:**
   - **Reduced motion** turns shakes and weaves into simple fades.
   - **Text speed** has a setting.
   - **Effect intensity** can be off, subtle or full.

### Music that follows the text and the situation

Milestone 1's mix (section 4) gets three more drivers:
- **The sentence on screen:** the delivery tag and emotion can nudge the music. A shout adds a hit or a swell. A whisper ducks the music and thins it to its quietest layer.
- **The situation:** in a **task situation** (acrobatics, infiltration, a fight; the same signal that turns on the suggestions), the music goes to a **focus state** while the player types: slower, sparser, with a held tension layer. It resolves when the action is sent and the verdict comes back.
- **The mood:** as before, the turn's mood picks the stem.

### Suggested actions (3 bubbles)

- **When:** only in **task situations**. The router already classifies turns (dialogue / action / information); we add a "challenge" flag when the scene is a physical or risky task: acrobatics, stealth, infiltration, a fight, a chase, a climb.
- **Never** in conversation, bargaining, asking about a subject or any role-play dialogue: suggestions there would break the flow and the immersion.
- **What they are:** three short actions **the player character** could try ("Climb the drainpipe", "Wait for the guard to turn", "Create a distraction").
  - **Never outcomes or claims** ("You climb it easily"), so they never conflict with the Referee.
  - Clicking one puts it in the input box to send or edit; it isn't sent directly.
- **How:** one small JSON call **after** the narration, only in task situations, running while the player reads. The bubbles appear when it's ready; the player can type without waiting.
- **Setting:** on by default, with a switch in the floating settings menu.

## 2b. First draft (superseded by 2a, kept for reference)

### Play screen

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ASCENSOR POLANCO · Valparaíso          Night · 3rd day      ⚙  ☰       │  ← place, clock
├──────────────────────────────────────────────────────┬───────────────────┤
│                                                      │ HERE              │
│  The fog comes up the cerro like a slow tide. Tomás  │  Tomás (operator) │  ← present NPCs
│  doesn't look up from the ledger.                    │                   │
│                                                      │ WITH YOU          │
│  "I don't go where the stairs don't know me."        │  —                │  ← companions
│                                                      │                   │
│  ▌ (narration streams in, sentence by sentence)      │ YOU CARRY         │
│                                                      │  camera, ledger   │  ← items
│                                                      │                   │
│  ─ note ─────────────────────────────────────────    │ ...               │
│  You can't decide what Tomás does. What does Inés    │                   │
│  do?                                                 │                   │
├──────────────────────────────────────────────────────┴───────────────────┤
│  > I ask Tomás who wrote the last line in the ledger_            [Enter] │
│  /dm ask the DM   ·   ↑ history   ·   F1 commands                        │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Narration.** It's a scrolling story column. NPC lines are set apart: name, indent, a slightly different face of the same font. The Referee's notes ("correction notes") appear as a distinct out-of-character card, never mixed into the prose.
- **Side panel.** It's built from the world graph: place, who's here, companions, items, time. It updates after the scene tracker runs.
- **Input.** One line with history. `/dm`, `/state` and the other commands become buttons or a palette (F1), so new players don't need to learn slash commands.

### What adapts, and what drives it

Everything is driven by structured data the game already has, plus one new field. Nothing is guessed from the prose.

| Signal | Source | UI effect |
|---|---|---|
| **Mood** (calm, tense, danger, mystery, sorrow, triumph) | New `mood` field in the scene tracker's existing JSON call | Colour grade of the whole UI (background, accent, vignette strength), music state |
| **Verdict** (success, partial, complication, failure) | Referee | A short accent: a brief edge flash or a subtle shake for complication/failure. This is the moment for sound stingers. |
| **Place change** | Scene tracker `moved` | Header transition and a "chapter" divider in the story column |
| **Time of day** | World clock | Warmer or colder background tint, the night palette |
| **Who's speaking** | Addressee resolution / NPC agent | Speaker label, NPC line styling |
| **Waiting for the model** | Orchestrator timing events | A diegetic "the DM is thinking" indicator (quill, flicker), never a bare spinner |

**Accessibility:** text size, reduced motion (no shakes or flashes), high contrast, and a dyslexia-friendly font option. Fonts are SIL OFL only.

### Creator screens

1. **Start.** Choose to import a wiki (folder or MediaWiki XML), answer the 4 questions, or pick a sample world.
2. **Review.** One card per core entity (story kind, premise, calendar, money, technology, geography...). Each card has a provenance badge (*Defined by the creator* / *Real-world concept* / *Generated by DM*), a Keep / Edit choice and the text. Contradictions show both versions side by side, with three buttons: *Keep mine*, *Use the DM's fix*, *Leave it unexplained*.
3. **Gaps.** A list of the missing pages, each with *Write it* or *Leave it a mystery*.
4. **Sound library.** A progress screen while the world's music and sounds are generated (section 3), with preview buttons for each track and *Regenerate this*.
5. **Done.** The world card with its name, ID and a *Play* button.

### Questions (answered on 2 Dec 2026, see 2a)

1. Look and feel: **follows the world's genre.**
2. Side panel: **dockable panels opened from icons, VS Code style.**
3. Adaptive intensity: **expressive** (colour, weight, size, shaking), with accessibility settings.
4. Narration display: **sentence by sentence, as styled bubbles with emotion.**
5. Input: **free text, plus 3 suggestions only in task situations**, with a switch to turn them off.

## 3. Generated music and sound effects

### Models: commercially clean options only

| Use | Model | Licence | Notes |
|---|---|---|---|
| **Music** (themes, mood stems, loops) | **ACE-Step 1.5** | MIT, per secondary sources. Confirm the repo's LICENSE file. | The official guide asks for ≥4 GB VRAM in DiT-only mode and ≥6 GB with its LM. The RTX 4060 8 GB is listed as a mainstream tier. The XL variants need ≥12 GB, so don't use them. Speed on the 4060 isn't measured yet. |
| **Sound effects and ambiences** | **MOSS-SoundEffect** (v2.0) | Apache 2.0 on its Hugging Face repo | 48 kHz, up to 30 s per clip. A community MLX conversion reports ~14 GB peak memory in bf16, so it needs a quantized build to fit 8 GB. A GGUF conversion exists; its licence and quality are unchecked. **Must be measured before committing.** |
| **UI sounds** (clicks, page turns, typing) | Procedural synthesis in the sfxr/bfxr style, written in Godot, or CC0 packs (e.g. Kenney) | Our code / CC0 | No model needed. They're tiny and instant. |
| ❌ Excluded | MusicGen, MMAudio, Sony Woosh (weights CC-BY-NC); Stable Audio Open / Stable Audio 3 (Community Licence: free only under US$1M annual revenue, registration required, redistribution terms unclear) | | A hit game would break the revenue cap, so don't build on it. |

**Fallback if the sound-effect model is too heavy for 8 GB:** generate ambiences and effects with ACE-Step, which can do textures and soundscapes, but quality needs testing. The other fallback is a **curated CC0 base library**, with generation only for world-specific sounds.

### World library (made in the Creator)

The Creator already reads the wiki and builds the canon, so the audio plan comes from it:

1. **The LLM writes a sound plan:** a closed JSON list derived from the canon.
   - **Music:** a world theme, plus stems for each mood (calm, tense, danger, mystery, sorrow, triumph), all in the world's genre and period. A sci-fi station gets synth drones; a 1900s port gets accordion and strings.
   - **Ambience beds** for each kind of place in the wiki (street, interior, sea, station corridor...), by day and night.
   - **Sound effects** for the world's recurring things: doors, footsteps on the world's surfaces, the funicular, airlocks, crowds, weather, weapons.
2. **The LLM unloads and the audio worker generates everything.** Each clip is tagged (`id`, `kind`, `mood`, `place_kind`, `loop`, `bpm/key` for music) and normalised to a loudness target.
3. **The Creator previews the clips** and can regenerate any of them. Everything is saved in `session-<world id>/audio/`.
4. **Time budget, to be measured:** roughly 20–40 music clips and 30–60 effects. Target **under 15 minutes on an RTX 4060**, with a progress bar and the option to keep playing with a partial library.

### Session top-up (before the first turn)

When a new session starts, the opening is known (place, NPCs, premise), so a small top-up runs before the first turn:
- sounds for the opening place and characters that the world library lacks;
- the session's "hook" stinger.

It's capped at ~2–3 minutes behind a loading screen, and it reuses the world library whenever a tag already matches. On 16 GB+ cards it can also run in the background during play.

## 4. Engine sound mix during play

Nothing is generated during play on 8 GB cards; Godot only mixes the library.

**Buses:** Music, Ambience, Effects, UI, Master. A compressor sidechained from Effects ducks Music by a few dB under important stingers.

**Music:**
- Godot 4's interactive music stream (`AudioStreamInteractive`) moves between mood stems on bar boundaries, with transition clips.
- The synchronised stream (`AudioStreamSynchronized`) fades layers in and out, so tension rises without a hard cut.

**When sound plays.** It's deliberately sparse: "very specific moments", not constant noise.

| Moment | Trigger (from structured data) | Sound |
|---|---|---|
| Mood changes | Scene tracker `mood` | Music crossfades to the new stem on the next bar |
| Place changes | Scene tracker `moved` | Ambience crossfade (2–4 s), a short travel transition |
| Time of day changes | World clock | The day bed swaps for the night bed |
| A complication or failure | Referee verdict | A stinger. Music ducks, then returns. |
| A twist or reveal | Referee twist and a mood jump to mystery/danger | A reveal stinger, a music drop-out, silence for effect |
| A named sound in the story | **Sound cues:** the scene tracker may return `sfx: [ids]` **chosen only from the library's IDs** (a closed list, so it can't invent sounds) | The effect plays when the narration sentence containing it streams in |
| An NPC speaks for the first time | NPC agent | An optional leitmotif (2–3 s) per important NPC, generated in the Creator |
| A shouted or whispered line is shown | The sentence's delivery tag (section 2a) | Shout: a hit or swell. Whisper: the music ducks to its quietest layer. |
| The player is about to act in a task situation | The challenge flag + the input box has focus | Focus state: slower, sparser, a held tension layer. It resolves with the verdict. |

**Rules:**
- At most one stinger per turn.
- A turn with no cue makes no effect sound.
- Every sound respects the player's volume sliders and the reduced-audio option.

## 4a. Narrator voice (beta)

**Decided (2 Dec 2026):** ship a small version in milestone 1. It's labelled **beta** and **switched off by default**, because poor speech breaks immersion more than no speech. Expressive voices per character wait for a later milestone (see "Later" below).

### What ships

- **The DM's narration is read aloud** by one narrator voice per genre theme. The theme suggests it, and the player can change it in settings.
- **NPC lines use a small fixed set of preset voices.** Each important NPC is given one, by gender and age from the world graph, and keeps it for the session. Minor NPCs share a few generic voices.
- **Delivery tags drive simple effects:**
  - **Whisper:** quieter, slower, with a soft filter.
  - **Shout:** louder and faster, with a little saturation.
  - Sound and document sentences aren't spoken.
- **Settings:** voice on/off, narrator only or narrator + NPCs, voice volume (its own bus, ducking the music), speech speed, and skip the current line.

### Model: Kokoro 82M

- **Apache 2.0, commercially usable.**
- It's tiny: 82M parameters, with several built-in voices in 8 languages.
- **It runs on the CPU**, so the GPU stays free for the story model and the audio worker on 8 GB cards. Real-time speed on the target CPUs still needs measuring.
- **Runtime:** ONNX through onnxruntime, which the game service already uses for embeddings. That avoids a second PyTorch dependency for speech.
- **Pronunciation: misaki** (Apache 2.0) with its espeak fallback **off**. Don't use the `kokoro-onnx` package as is: it pulls in phonemizer and espeak-ng, which are GPL-3.0 (section 4b).

### How it fits the pipeline

1. A sentence leaves the narration filter with its delivery tag (section 2a).
2. The speech worker turns it into audio **while the previous sentence is still on screen**, one sentence ahead.
3. The bubble's reveal is paced to the audio's length, so text and voice finish together. With the voice off, the pacing falls back to the delivery-based speeds.
4. A click or key press skips both the voice and the reveal.

### Pronouncing names

- Invented names will be mispronounced ("Echelon-7", "Ofelia", fantasy names).
- The Creator builds a **pronunciation list** from the canon's names: the LLM proposes a respelling or phonemes, and the creator can listen to each one and correct it.
- It's saved with the world, and the speech worker applies it before synthesis.

### Effort

About **1–1.5 weeks**:
- the speech worker and sentence queue;
- timing the voice with the bubble reveal;
- the voice bus and settings;
- the theme voice choice and NPC voice assignment;
- the pronunciation list in the Creator.

### Later (milestone 2 or 3)

- Expressive voices per character with real emotion, on the GPU tiers.
- Possibly voices designed from each character's description.
- These need a bigger model that competes with the LLM for VRAM. Candidates with commercial licences are listed below.

## 4b. Free tools and models we will use (verified)

**The rule:** no fee, no royalty, no revenue share, no revenue cap. The only obligation is credit: ship the licence texts and notices, and credit them in the game's credits screen.

**How it was checked (2 Dec 2026):**
- Each project's official licence, read from GitHub's licence API and the Hugging Face model API.
- **Every Python package each part pulls in**, resolved with `pip install --dry-run --report` in a clean container and read from the package metadata. That covers 72 packages for the game service, 54 for the music worker and 105 for the sound-effect worker.

**Legend:**
- ✅ verified, free with credit only.
- 🟡 free, with a condition we must respect (explained in the table).
- ⛔ found in a dependency and **must be removed** (see "What the check changed").

### What the check changed

1. **The Kokoro helper package (`kokoro-onnx`) can't ship as is.**
   - It requires **phonemizer** and **espeak-ng**, both GPL-3.0. GPL code inside our game would oblige us to release the game's source.
   - **Fix:** use the Kokoro model (Apache 2.0) with onnxruntime and **misaki** (Apache 2.0) for pronunciation, with misaki's espeak fallback **turned off**. `kokoro-onnx`'s own code is MIT, so we can reuse its small inference part without its dependencies.
   - Words misaki doesn't know go through our pronunciation list from the Creator (section 4a), which this makes more important.
2. **Nuitka changed licence:** it's now **AGPL-3.0 with a runtime exception**. Nuitka says compiled programs aren't affected, but I haven't read the exception text yet.
   - **Default: PyInstaller.** It's GPL-2.0 with an exception that explicitly allows closed, commercial apps.
   - Nuitka stays an option once the exception is read.
3. **Embedding model: IBM Granite Embedding Small English R2 was the plan; tried 3 Dec 2026 and parked (`embedding-swap-granite-2026-12-03.md`): MiniLM stays for now, licence question deferred to before the release gate.**
   - Apache 2.0, 47M parameters, 384 dimensions (the same as today's model), and an 8,192-token context.
   - IBM's card says it was trained **only on permissively licensed data and explicitly not on MS MARCO**. That removes the training-data doubt about all-MiniLM-L6-v2.
   - The swap was measured: most thresholds calibrate cleanly, but the fast-path classifier gets much weaker on Granite (it sent almost every turn to the Referee, hurting NPC routing and recall). Details in the findings page.
4. **A few LGPL libraries are in the audio and speech stack:**
   - libsndfile (inside `soundfile`);
   - soxr (via `librosa`);
   - frozendict (LGPL-3.0, via the music worker's dependencies);
   - num2words (via misaki, for reading numbers aloud).

   LGPL is free for commercial use, with conditions:
   - each library ships as a **separate, replaceable file** (a DLL, or plain `.py` files, not frozen into our `.exe`);
   - we include its licence;
   - we point to its source.

   num2words is easy to replace with our own number speller if we'd rather avoid it.
5. **FFmpeg** is needed by `torchcodec` (music worker). Ship only an **LGPL build** of FFmpeg, as separate DLLs. A GPL build is ⛔.
6. **Leave the demo and training extras out of the shipped build.** The audio models pull in Gradio, TensorBoard, IPython, Lightning, PEFT, ModelScope and flash-attn. Their licences are permissive, but the game doesn't need them, and dropping them saves size.

### Shipped with the game

| Tool / model | What it does for us | Licence (source checked) | What we owe |
|---|---|---|---|
| **Godot 4** (engine + export templates) | The game: UI, audio mix, process manager | ✅ MIT (GitHub) | Licence text + Godot's third-party notices (COPYRIGHT.txt) |
| **GodotSteam** | Steam integration (achievements, overlay, cloud saves) | ✅ MIT (Godot asset store and repo listing; its LICENSE file couldn't be fetched) | Licence text |
| **Steamworks SDK** (redistributable DLL) | Talks to Steam | ✅ Valve's SDK terms, free for Steam games | Valve's terms |
| **llama.cpp / ggml** (`llama-server`) | Runs the story model on the GPU (CUDA and Vulkan builds) | ✅ MIT (GitHub) | Licence text |
| **Ministral 3 8B Instruct 2512** (official GGUF) | The story model: DM, NPCs, Referee, Creator | ✅ Apache 2.0 (HF, both the model and the official GGUF) | Licence text + attribution to Mistral AI |
| all-MiniLM-L6-v2 (in use) | RAG search over the wiki and the event log, fast path, claim filter | ⚠️ Apache 2.0 weights; training data includes MS MARCO (non-commercial). Kept for milestone 1 (user, 7 Dec 2026); decide before any commercial release | Licence text + attribution. Granite R2 (Apache 2.0, no MS MARCO) was tried and parked, see `embedding-swap-granite-2026-12-03.md` |
| **ACE-Step 1.5** (code and weights) | Music: world themes, mood stems, leitmotifs | ✅ MIT (GitHub LICENSE + HF) | Licence text |
| ↳ nano-vllm (bundled in ACE-Step) | ACE-Step's language-model step | ✅ MIT (its LICENSE file) | Licence text |
| **MOSS-SoundEffect v2.0** | Sound effects and ambiences | ✅ Apache 2.0 (HF model + GitHub package) | Licence text |
| ↳ Qwen3-1.7B (its text encoder) | Reads the sound prompts | ✅ Apache 2.0 (HF) | Licence text |
| ↳ DAC audio codec (its VAE) | Turns the model's output into audio | ✅ MIT (descript-audio-codec, GitHub); the weights ship inside the Apache 2.0 model repo | Licence text |
| **Kokoro 82M** (ONNX weights + voices) | Narrator and NPC voices (beta) | ✅ Apache 2.0 (HF: the model and the ONNX build) | Licence text |
| **misaki** | Text-to-phonemes for Kokoro (espeak fallback **off**) | ✅ Apache 2.0 (GitHub) | Licence text |
| ↳ spaCy + en_core_web_sm | Grammar analysis for misaki | ✅ MIT (PyPI, HF) | Licence text |
| **CPython** | Runs the game service and the audio worker | ✅ PSF | Licence text |
| **numpy, networkx, scipy, numba** | Vector index, world graph, audio maths | ✅ BSD | Licence text |
| **onnxruntime** | Embeddings and Kokoro on the CPU | ✅ MIT (PyPI) | Licence text |
| **tokenizers, transformers, diffusers, safetensors, accelerate** | Model loading in the audio worker and the embeddings | ✅ Apache 2.0 (PyPI) | Licence text |
| **PyTorch, torchaudio, torchao, torchcodec** | Audio generation worker | ✅ BSD (PyPI) | Licence text + PyTorch's third-party notices |
| The other Python dependencies (about 200 across the three parts) | Helpers | ✅ MIT, BSD, Apache 2.0, ISC, PSF; MPL 2.0 for certifi and tqdm, which is fine unmodified | One generated notices file |
| **libsndfile, soxr, frozendict, num2words** | Audio file I/O, resampling, a helper, numbers read aloud | 🟡 LGPL (2.1 / 3.0) | Ship as separate replaceable files, include the licence, point to the source |
| **FFmpeg** (LGPL build only) | Audio decoding for torchcodec | 🟡 LGPL 2.1 build; ⛔ never the GPL build | Same as above |
| **NVIDIA CUDA runtime** (redistributable files only) | GPU support on NVIDIA cards | 🟡 NVIDIA CUDA EULA, free to redistribute the files on its list | Ship only listed files, keep NVIDIA's notice |
| **Fonts:** Share Tech Mono, Orbitron, Inter, IM Fell English | Genre themes | ✅ SIL OFL 1.1 (google/fonts repo) | Ship OFL.txt with the fonts. Don't sell the fonts on their own. A modified font must be renamed: "Share" and "Orbitron" are reserved names. |
| **Kenney sound packs** | UI sounds and fallback effects | ✅ CC0 (kenney.nl) | Nothing (credit is optional) |
| Our own procedural UI sounds | Clicks, page turns, typing | Ours | — |
| ⛔ ~~kokoro-onnx as is, phonemizer, espeak-ng / espeakng-loader~~ | — | GPL-3.0 | Removed: see "What the check changed" |
| all-MiniLM-L6-v2 | — | Apache 2.0, but non-commercial training data | **Still in use** (see above); replacing it is deferred |

### Used to build the game (not shipped)

| Tool | Use | Licence |
|---|---|---|
| **PyInstaller** (default) | Freezes the Python service into an `.exe` | ✅ GPL-2.0 with the bootloader exception (allows closed, commercial apps) |
| Nuitka (alternative) | Same, compiled to C | 🟡 AGPL-3.0 with a runtime exception; read the exception before using it |
| **Godot editor** | Building the game | ✅ MIT |
| **Python + pip** | Development, evals, playtests | ✅ PSF / MIT |
| **Docker** | The licence scans, the current dev image | ✅ Docker Engine is Apache 2.0. Docker Desktop is free only for small companies (under 250 employees and US$10M revenue); not shipped. |
| **Git / GitHub** | Version control | ✅ GPL-2.0 (tool use only) / free tier |

### Not free, for the record (needed to sell, not tools)

These are costs of selling the game, not tool licences, but they shouldn't surprise anyone:
- **Steam:**
  - $100 per game (Steam Direct), paid back once the game earns $1,000.
  - **Valve's 30% store cut on sales through Steam**, lower above high sales tiers. That's the store's fee, not a tool's revenue share.
- **itch.io:** you choose the revenue share, from 0% to 100%.
- **Code-signing certificate:** a yearly cost, so Windows and antivirus software don't flag the `.exe`.
- **Apple Developer Program** (only if we ship on Mac): $99 per year, to sign and notarize the app so macOS will open it.
- **Trademark search** for the product name: optional, but recommended.

## 5. Licences: review for milestone 1

✅ free to use and sell · 🟡 OK with a condition or still to confirm · ❌ not allowed / avoid

| Component | Licence | Status |
|---|---|---|
| Godot 4 engine and export templates | MIT. Its bundled third-party libraries (FreeType etc.) are permissive and listed in Godot's COPYRIGHT file. | ✅ Ship Godot's licence and third-party notices. |
| GodotSteam (Steam integration) | MIT | ✅ |
| Steamworks SDK | Valve's SDK licence. It allows redistribution in Steam games. | ✅ |
| llama.cpp / ggml (llama-server) | MIT | ✅ |
| Ministral 3 8B Instruct 2512 | Apache 2.0 (official) | ✅ |
| Embedding model (all-MiniLM-L6-v2 today) | Apache 2.0, but trained partly on non-commercial data (MS MARCO, GooAQ) | ⚠️ **Open. Kept for milestone 1** (user, 7 Dec 2026, at the release gate); to settle before any commercial release. Granite Embedding Small English R2 (Apache 2.0, no MS MARCO) was tried and parked: `embedding-swap-granite-2026-12-03.md`. |
| Python, CPython runtime | PSF | ✅ |
| PyInstaller (freezing the service, **default**) | GPL 2 with the bootloader exception, which allows commercial apps | ✅ |
| Nuitka (alternative) | **AGPL-3.0 with a runtime exception** (it changed from Apache 2.0). Nuitka says compiled programs aren't affected. | 🟡 Read the exception text before using it. |
| numpy, networkx, onnxruntime, PyTorch | BSD / MIT / BSD | ✅ |
| NVIDIA CUDA runtime libraries | NVIDIA CUDA EULA: the runtime libraries listed as redistributable may ship with apps | 🟡 Ship only the redistributable files and keep NVIDIA's notice. |
| ACE-Step 1.5 (music) | MIT: code (GitHub LICENSE) and weights (HF), plus the bundled nano-vllm (MIT) | ✅ Verified on 2 Dec 2026 |
| MOSS-SoundEffect v2.0 (effects) | Apache 2.0 (HF + GitHub); text encoder Qwen3-1.7B Apache 2.0; DAC codec MIT | ✅ Verified. If we use a quantized build, make it ourselves from the official weights. |
| LGPL pieces in the audio stack (libsndfile, soxr, frozendict, num2words, FFmpeg LGPL build) | LGPL 2.1 / 3.0 | 🟡 Ship as separate replaceable files with their licences; never a GPL FFmpeg build. |
| phonemizer, espeak-ng (pulled in by `kokoro-onnx`) | GPL-3.0 | ❌ Don't ship. Kokoro runs with misaki instead (section 4b). |
| Generated audio (outputs) | No licence is attached by these models. Purely AI-made audio usually can't be copyrighted. | ✅ Selling the game is fine. We just can't stop others reusing generated clips. |
| UI sounds | Our own synthesis, or CC0 packs | ✅ CC0 only. Avoid CC-BY-NC and avoid "royalty-free" packs without reading the terms. |
| Fonts | SIL Open Font Licence | ✅ |
| FMOD / Wwise | Not used (Godot's audio is enough) | — Not needed |
| Stable Audio Open, MusicGen, MMAudio, Woosh | Revenue-capped or non-commercial | ❌ Excluded |
| **Kokoro 82M** (narrator voice) | Apache 2.0: the model, the ONNX build and the voices (HF) | ✅ Verified. Use it with misaki (Apache 2.0), not with `kokoro-onnx`'s GPL dependencies. |
| Later expressive voices: Qwen3-TTS, MOSS-TTS | Apache 2.0 | ✅ Candidates for later milestones |
| Chatterbox | MIT | 🟡 Usable, but reportedly retired with no support |
| Orpheus TTS | Apache 2.0, but built on Meta Llama 3.2 | 🟡 Check whether the Llama licence adds conditions. |
| Piper | Engine GPL 3.0; each voice has its own licence | 🟡 Avoid unless we keep it as a separate program and every voice is cleared. |
| XTTS-v2, F5-TTS | Non-commercial weights | ❌ |
| Fish Speech | Community licence with a revenue cap | ❌ |
| Name "Dungeon Master" / D&D | Trademark risk | 🟡 Clear a product name before the Steam page goes up. |

**Release tasks:**
- Generate a third-party notices file covering Godot, Python packages, llama.cpp, the models and the fonts.
- Write the Steam AI disclosure: live-generated text and audio, and their guardrails.
- Keep `ANONYMIZED_TELEMETRY=False`, or remove Chroma entirely.

## 6. Plan and order of work

1. **Phase 0: performance first (section 0).**
   - Add the stage timings to the playtest harness.
   - Measure the baseline, then run the test list one change at a time: native llama-server, prompt caching, fewer calls, the 3B for the JSON calls, speculative decoding, quantization, the Kokoro speech pipeline, warm start, audio generation and model swaps.
   - It includes the numpy index instead of Chroma and the Granite embeddings, since they affect the turn time.
   - It ends when the targets are met, or when the gains level off and we decide together. Write up the performance report.
2. **Status (3 Dec 2026): built and tested.** See `foundation-report-2026-12-03.md`: the Godot window → frozen service → llama-server chain, 50 turns per world, Phase 0 speeds held, and the gate passed. Open: the voice's slow tail. The Granite embedding swap was tried and parked (`embedding-swap-granite-2026-12-03.md`); MiniLM stays, and its training-data licence question is deferred to before the release gate.

   **Foundation on the winning configuration:** the service in a frozen `.exe` (PyInstaller) and a bare Godot window that streams a turn sentence by sentence and speaks it. Check that the Phase 0 numbers hold end to end through Godot.
3. **Status (3 Dec 2026): built and tested.** See `play-mode-report-2026-12-03.md`: tagged bubbles, one-at-a-time reveal, `/dm` cards, start screen and resume; tagger 100% delivery and 54% emotion on held-out sentences.

   **Play mode in Godot:**
   - the chat with bubbles (sentence by sentence), the input, notes, `/dm`, save and resume;
   - the sentence tagging rules (delivery and emotion), with an eval set of tagged sentences from the playtest transcripts.
4. **Status (4 Dec 2026): built and tested.** See `panels-report-2026-12-04.md`:
   - five panels docked VS Code style (left, right, bottom, as tabs, or floating), with the layout saved per player;
   - the panels built only from what the character saw and heard, plus common knowledge, with what only the player knows (`/dm` answers) behind a toggle;
   - names stay hidden until they're said;
   - glossary links in the bubbles and on speakers' names;
   - the Secrets-leak test, scripted and on sessions played with the model.

   **Dockable panels:**
   - the docking system;
   - Glossary, Timeline, What I know, Notes, Here and now;
   - character vs player knowledge tags in the world graph, with the Secrets-leak test;
   - **glossary shortcuts (asked for by the user, 4 Dec 2026):**
     - Speakers' names above their bubbles can be clicked.
     - Inside the bubbles, names, places, important items, facts and anything else that has a Glossary entry get a discreet underline and can be clicked.
     - A click opens the Glossary on that entry, docked wherever the player keeps it. A closed Glossary opens as a floating panel.
     - The service marks the links on each sentence it sends, and on history (`links: [{start, end, entry}]`), using the glossary's own entries and their aliases. So **only what the character knows is ever linked**: a name the character hasn't learned stays plain text, because underlining it would give it away, and the Secrets-leak test covers links too.
     - Only the first mention in each message is linked, so the text doesn't fill with underlines.
     - The underline's colour and line (solid or dotted) are set by the theme, under a new `links` key.
5. **Status (4 Dec 2026): done.** Each theme now has its own reveal (typewriter, subtitle, ink, glitch, emerge), and there's a Settings panel: text speed and size, plain font, effects off/subtle/full, reduced motion, voices and volumes, and the switches for later phases. See the last section of `ui-themes.md`. Before that, it was **mostly done, ahead of order** (asked by the user after phase 3). See `ui-themes.md`: 15 themes (scifi, medieval, contemporary, victorian, noir, horror, cyberpunk, post-apocalyptic, western, nautical, east-asian, fairy tale, mythic, elemental, romance) styling the whole UI, matched from the canon or the wiki, and a wiki `theme.json` template. Styles are data: each theme describes its bubbles and window as layer lists that `style_painter.gd` and `backdrop.gd` interpret, documented for people in `game/themes/README.md`; the Creator can make a custom style (keep, another built-in, colours, described in words, or the Creator's own SVG frame) and saves it as the world's `theme.json`. Themes can use SVG artwork (9-sliced frames, placed drawings, wallpaper), recoloured to the theme; romance is drawn entirely in SVG. Characters and groups can have a look of their own: set by the Creator, or given during play by the DM's stylist (a separate agent) to new characters who matter. (That early version still lacked the per-theme reveals and the plain-font setting; both came with the phase itself.)

   **Genre themes:** sci-fi, contemporary and medieval packs (fonts, reveal shaders, bubble styles), picked from the canon; plus the accessibility settings.
6. **Status (4 Dec 2026): built and tested.** See `suggestions-report-2026-12-04.md`:
   - up to three numbered cards beside the prompt (hidden while typing), in action moments (practical tasks, tense tasks, a stalled scene), never in role play (talk, persuasion, planning, emotional moments); a click fills the prompt, never sends;
   - a free keyword check, then one 1.4 s call after the reply;
   - the "challenge" flag is decided after the narration rather than in the router;
   - eval: no suggestions in 32 of 32 role-play runs, suggestions in 32 of 32 action runs, no outcomes among 93 suggestions.

   **Suggested actions:** the challenge flag in the router, the post-narration suggestion call, the settings switch. Eval: no suggestions on dialogue turns, and no suggestion is ever an outcome.
7. **Status (6 Dec 2026): built and tested.** See `creator-report-2026-12-06.md`:
   - "Create a world..." on the start screen: a new world from four questions, a world from a notes folder, or a new look for a world;
   - every question is a card: review cards with provenance badges, contradictions side by side, missing pages;
   - live style previews, Stop at any point, and Play it now at the end;
   - the same Creator code as the command line, through a remote Interviewer.

   **Creator in Godot:** the import, review, gaps and done screens.
8. **Status (7 Dec 2026): built and tested.** See `sound-library-report-2026-12-07.md`:
   - ACE-Step 1.5 (music) and MOSS-SoundEffect v2 (sounds) both run on the RTX 4060 8 GB, one at a time, while the story model rests;
   - a world's whole library (32 pieces) in about 13 minutes, 4.6 MB;
   - the Sound Designer, an agent of its own like the NPCs: it designs each world's sound, scores its music in the world's own instruments, and writes each session's opening sound;
   - a progress card, ▶ previews and "make again", Stop keeps what's made;
   - a top-up before each new session (its opening stinger);
   - `scripts/setup-audio.ps1` installs the models.

   **Sound library:** the sound plan, generation, preview, then the session top-up.
9. **Status (7 Dec 2026): built and tested.** See `live-mix-report-2026-12-07.md`:
   - the world's library plays during the game: music by mood (embeddings, with hysteresis), ambience by place and time, stingers on verdicts, sounds cued by the narration, whisper/shout accents, the focus state;
   - the narrator says the world's names (a pronunciation list per world, with a Creator card), and the reveal follows the voice.

   **Live mix:** buses, interactive music, triggers, sound cues, focus state, delivery-driven accents.
   - **Narrator voice (beta):** Kokoro on onnxruntime, the one-sentence-ahead queue, reveal timing, the voice bus and settings, the pronunciation list in the Creator.
   - Its speed and pipelining are settled in Phase 0.
10. **Status (7 Dec 2026): passed on this PC, with open items.** See `release-gate-report-2026-12-07.md`:
   - 50 turns in each of three worlds through the game window, with 0 errors;
   - the eval suite at the foundation gate's level;
   - a fresh clone installed and played, after fixing Godot's import step;
   - `THIRD_PARTY_NOTICES.txt` and `ai-disclosure.md` written;
   - a setup screen while a session starts.

   Still open:
   - the second PC (AMD, Vulkan), which needs the user;
   - content guardrails before any Steam page;
   - MiniLM's licence before a commercial release.

   **Release gate:**
   - a 50-turn playtest per world through the Godot UI;
   - the eval suite green;
   - a clean install on a second PC (ideally an AMD card, Vulkan path);
   - the notices file and the AI disclosure written.

## Sources

- ACE-Step 1.5: [install guide (VRAM tiers)](https://github.com/ace-step/ACE-Step-1.5/blob/main/docs/en/INSTALL.md), [musician's guide](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/ace_step_musicians_guide.md), [overview](https://andrew.ooo/posts/ace-step-open-source-music-generation/)
- MOSS-SoundEffect: [v1 model card](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect), [v2.0 model card](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0), [MLX memory report](https://huggingface.co/mlx-community/MOSS-SoundEffect-v2.0-bf16), [GGUF build](https://huggingface.co/ilintar/moss-soundeffect-gguf)
- Excluded models: [Sony Woosh (CC-BY-NC weights)](https://github.com/SonyResearch/Woosh), [MMAudio licence notes](https://invideo.io/blog/open-ai-voice-audio-models/), [Stability AI licence](https://stability.ai/license), [music model licences overview](https://soundgen.ai/ai-music-models)
- Licence verification (2 Dec 2026):
  - GitHub licence API: godot, llama.cpp, ACE-Step-1.5, MOSS-TTS, kokoro, kokoro-onnx, misaki, espeak-ng, phonemizer, Nuitka, tokenizers, descript-audio-codec.
  - Hugging Face model API: Ministral 3 8B (+ GGUF), Ace-Step1.5, MOSS-SoundEffect v2.0, Qwen3-1.7B, Kokoro-82M (+ ONNX), Granite embedding R2, en_core_web_sm.
  - PyPI metadata from `pip --dry-run --report`.
  - Pages: [Granite Embedding Small English R2 card](https://huggingface.co/ibm-granite/granite-embedding-small-english-r2), [Nuitka commercial/licence page](https://nuitka.net/doc/commercial-license.html), [GodotSteam on the Godot asset store](https://store.godotengine.org/asset/godotsteam/godotsteam-gdextension/), [Kenney interface sounds (CC0)](https://kenney.nl/assets/interface-sounds), [google/fonts OFL folders](https://github.com/google/fonts/tree/main/ofl)
- Speech (TTS) licences: [Cartesia: open-source TTS by licence](https://www.cartesia.ai/learn/open-source-tts), [AssemblyAI: free and open-source TTS (2026)](https://www.assemblyai.com/blog/free-open-source-text-to-speech), [AI Voice Base: open-source TTS for commercial use](https://www.aivoicebase.com/blog/best-open-source-text-to-speech-models)
- Audio middleware (not needed): [FMOD licensing](https://fmod.com/licensing), [Wwise pricing](https://audiokinetic.com/pricing/for-games)
