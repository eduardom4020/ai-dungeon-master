# Milestone 2: generated images and 2D animation, with graphics settings

**Date:** 2 December 2026 · **Status:** draft for review
**Builds on:** milestone 1 (v0.7.0: Godot client, Python game service, llama-server, sound library; release gate passed 7 Dec 2026). Its open items are in section 0.

## Scope

1. **Generated art** for characters, places and key items, in the world's style. It's made in the Creator, plus during play depending on the graphics setting.
2. **"Animated comic" presentation** in Godot: still images brought to life with 2D engine tricks, no video models.
3. **Graphics settings (Minimal / Medium / High)**, gated by the PC's graphics memory. The game explains what's disabled and why.
4. **Research: LLM-made pixel art instead of an image model** (section 5).

## 0. Carried over from milestone 1

Milestone 1 passed its release gate on 7 December 2026 (v0.7.0, `release-gate-report-2026-12-07.md`). These were left open, and some belong before or alongside this milestone:

| Item | Why it matters | Where it's written up |
|---|---|---|
| **A clean install on a second PC**, ideally an AMD card (llama.cpp's Vulkan build) | Only this PC (NVIDIA, CUDA) has run the game | release gate report, §5 |
| **Content guardrails**: a rule in every agent's prompt, a check on the player's input and the narration, an eval scenario | Needed before any Steam page (Steam's live-generated AI disclosure). This milestone's image safety classifier (section 6, step 8) should share the same lines. | `ai-disclosure.md`, §3 |
| **The embedding model's licence** (all-MiniLM-L6-v2 was trained partly on non-commercial data) | Before any commercial release; Granite R2 was tried and parked | `embedding-swap-granite-2026-12-03.md`; milestone 1 plan, section 5 |
| **The voice's slow tail**: a third of turns start speaking more than 1 s after their text | Kokoro on the GPU is the likely fix, and it competes for the same memory as the image model | `foundation-report-2026-12-03.md` |
| **Leitmotifs** for important characters | The sound library has none; a natural pair with their character art | `live-mix-report-2026-12-07.md` |
| **The terminal Creator** doesn't make the sound library | The window does; the terminal Creator would need the same step | `sound-library-report-2026-12-07.md` |
| **How often sounds are cued** in play (19 of 50 turns in Lanternfall's test) | Check it doesn't feel busy in real play | release gate report, §1 |
| **Known story weak spots**: companions' recall ("where did I leave Tallow?"), an invented "old friend" occasionally accepted, the DM's drift over long sessions | Predate milestone 1 | `CLAUDE.md` ("TO DO -- Day 5") and the eval reports |

## 1. Graphics settings

**The rule: the story is identical on every setting. Only how much is drawn changes.**

| | Minimal | Medium | High |
|---|---|---|---|
| Characters, places and items from the wiki, drawn in the Creator | ✅ | ✅ | ✅ |
| **Stock cast**: generic characters and places drawn in the Creator, matched to newcomers during play | ✅ | ✅ shown at first | fallback only |
| New pictures during play | ❌ | **Only for newcomers that matter:** queued, drawn at quiet moments, swapped in. A stock character who turns important gets upgraded. | **Everything, when it's needed**, plus extra story panels (an action moment, an item close-up) |
| Image model and story model | take turns | take turns | both stay loaded |
| Animation effects (parallax, particles, transitions) | ✅ (separate setting, cheap) | ✅ | ✅ |

**Gating:**
- Measure free VRAM at start.
- Settings the PC can't run are greyed out, with the reason and the effect on play. For example:
  > **High requires 16 GB of graphics memory (your GPU has 8 GB).** The story is the same on every setting. On Minimal, characters and places that appear during play are shown with the closest match from your world's cast.
- An **advanced "unlock at your own risk"** switch is available.

**The thresholds come from measurement, not guesses** (first task, section 6). Draft numbers:
- Minimal from 6–8 GB.
- Medium from 8–12 GB. **It may fit 8 GB** if a model swap at a scene change takes only a few seconds; 8 GB is the largest Steam group, about 27%.
- High from 16 GB.

### The stock cast (Minimal and Medium)

- **The roles come from the world.** The LLM reads the canon and writes a casting list. A port city gets dockworkers, a fishmonger, a policeman and an old operator. A space station gets technicians, security and an administrator.
- **There are 2–3 variants per role**, with a mix of ages and genders, and 4–6 expressions each.
- **Places get the same treatment:** generic street, interior, shop, nature, transport, each by day and night.
- **Matching:** compare the embedding of the newcomer's description (from the scene tracker) with the stock entries' tags.
- **Once given, a portrait stays with that character** for the session. It's stored in the world graph.
- **Never the same face for two characters in one scene.**
- **A poor match shows a silhouette, not a wrong face.**
- **On Minimal the Creator draws a bigger stock cast**, and tells the creator how long it will take.

## 2. Image generation

### Model and runtime

- **FLUX.2 klein 4B. Apache 2.0, so free to use and sell.** The 9B klein models are non-commercial; don't use them.
  - It is already in use in local-imagen: ~9 s per image on the RTX 4060 8 GB, with the LLM unloaded.
  - Black Forest Labs quotes ~13 GB of VRAM at full precision. On 8 GB it runs quantized.
- **Runtime: stable-diffusion.cpp** (MIT, the same ggml family as llama.cpp). It supports FLUX.2 klein 4B through GGUF files, which avoids shipping PyTorch for images. The audio worker still needs PyTorch, unless the audio models get ggml ports too.
- **Consistency:** each world gets a style reference and a character sheet per important character, and later images are drawn with those references. This is the same workflow as local-imagen's style guide.
- **Cut-outs:** BiRefNet (MIT) separates characters from the background so they can be layered. Don't use BRIA RMBG-2.0: it's built on BiRefNet but non-commercial.
- **Depth:** Depth Anything V2 **Small** (Apache 2.0) makes a depth map for parallax and lighting. Its Base, Large and Giant versions are CC-BY-NC, so don't use them.
- **Content safety:**
  - Every prompt is built from the world graph, not from raw player text.
  - A negative prompt and an image safety classifier filter the output. The classifier is still to be chosen, with a permissive licence.
  - The Steam AI disclosure describes these guardrails.

### What gets drawn, and when

| Moment | Minimal | Medium | High |
|---|---|---|---|
| **Creator:** world style reference, wiki characters (sheets and expressions), wiki places (day and night), key items | ✅ | ✅ | ✅ |
| **Creator:** stock cast and stock places | ✅ (larger) | ✅ | ✅ (smaller) |
| **Session start:** the opening scene's characters and place if missing | ✅ behind the loading screen | ✅ | ✅ |
| **During play:** important newcomer | stock / silhouette | queued, swapped in | at once |
| **During play:** story panels (action, close-up) | ❌ | ❌ | ✅ |

**Rough Creator budget:**
- 10 characters × 5 expressions + 15 places × 2 + stock ≈ 100–150 images.
- At ~9 s each that's 15–25 min, or up to about an hour if the creator picks from 3 candidates.
- Show the progress, allow playing before it finishes, and draw the most important things first.

## 3. 2D engine animation: the "animated comic"

Image-to-video models are far too heavy for a game PC, so the movement comes from Godot working on still images.

| Effect | How in Godot | Needs |
|---|---|---|
| **Depth parallax** (the scene "breathes" as the camera drifts) | A shader that offsets pixels by the depth map, plus slow `Camera2D` moves | Depth map (Depth Anything V2 Small) |
| **Layered scenes** | Background, character cut-outs and foreground on separate `Sprite2D` layers, moving at different speeds | BiRefNet cut-outs |
| **Life in characters** | A small idle "breathing" scale/skew shader, a blink overlay, swapping expressions with the NPC's mood | Expression set from the Creator |
| **Weather and atmosphere** | `GPUParticles2D` (rain, fog, dust, snow, sparks), fog and vignette shaders driven by mood and time of day | — |
| **Light** | `PointLight2D` with normal maps estimated from the depth map: lamps flicker, lightning flashes | Depth → normals (shader or a small offline step) |
| **Comic staging** | Panel layouts (one wide panel for a new place, 2–3 panels for dialogue), speech bubbles holding the streamed NPC lines, panel-to-panel transitions | `Control` + `AnimationPlayer` |
| **Verdict and mood accents** | Panel shake or zoom on a complication, a colour-grade shift on a mood change | Milestone 1's UI signals |

**Trigger rules:** they're the same structured signals as milestone 1's audio mix (mood, verdict, place change, time, speaker). The picture and the sound always change together.

## 4. Pixel art as the style (and the research question)

### The question

Instead of a powerful image model, could the language model generate pixel art on the fly? Or will it never match a pure image generation model?

### Findings

1. **A language model drawing pixel by pixel won't match an image model, especially not ours.**
   - Two benchmarks from 2026 ask language models to write a pixel grid as text: *Pixel Art Bench* and *PixelBench* (arXiv 2611.02540 and 2611.20628).
   - Large frontier models produce recognisable art at 16×16 to 64×64.
   - Small open models do badly: in the Pixel Art Bench write-up, the Llama and SmolLM families "fail to produce any successful pixel art renderings". Our story model is a small 8B model.
   - **It's also slow:** a 64×64 sprite is 4,096 cells, so thousands of tokens per image. At our speed that's roughly a minute or more per sprite (estimate). A 9 s diffusion image is far faster and far better.
   - **It also takes the story model's time.** Every sprite delays the next turn.
2. **But pixel art is a great *style* for this game.** One PixelBench paper makes the key point: diffusion "pixel art" imitates the look but its pixels aren't clean cells. That's easy to fix after generating:
   - **Diffusion + pixel post-processing:**
     1. Generate small with FLUX.2 klein, for example 512 px, which is faster than full size.
     2. Snap the image to a real grid (nearest-neighbour downscale).
     3. Lock it to the **world's palette** of 16–32 colours, with one palette shared across a character's frames so colours don't shimmer.
     4. Run a cleanup pass.
   - This is cheap code we can write ourselves. Several open tools do the same (ComfyUI pixel-art nodes, `proper-pixel-art`, MakeItPixel); check their licences before copying any code.
   - **Pixel art hides AI flaws.** Hands, text and small details matter less at low resolution, and a shared palette makes every image look like one game.
3. **The language model's real strength is art direction, not drawing.** It can work as the *art director* for **assembled pixel characters**:
   - In the Creator, draw (or post-process) a **parts library**: bodies, heads, hair, clothes, hats, held items, in the world's palette.
   - During play, the LLM returns a small JSON list choosing parts and palette swaps for a newcomer ("old dockworker: heavy coat, cap, grey beard, net"). Godot composes the sprite instantly.
   - **That's on-the-fly characters on Minimal, with no image model during play.** It upgrades the "stock cast" idea from *matching* a pre-made portrait to *assembling* a new one.
   - Avoid the popular LPC sprite library as a base: its CC-BY-SA/GPL terms add share-alike conditions. Draw our own parts.
4. **Classic pixel-art animation is cheap in Godot:** palette cycling (water, fire, neon), frame-based idle loops on assembled sprites, and parallax layers.

### Conclusion

- **The LLM can't replace the image model** for drawing. Pixel-by-pixel output from an 8B model would be slow and poor.
- **Pixel art as a style is a strong option.** It makes generated art cheaper and more consistent, and with LLM-directed part assembly it makes new characters on the fly possible even on Minimal.

**Decided (2 Dec 2026):**
- The creator picks the art style per world.
- **Pixel art is not the default.** The image model system ships a set of default art styles, to be defined and refined when milestone 2 starts.
- Pixel art (with post-processing and part assembly) stays a documented option, not a commitment.

## 4b. Free tools and models we will use

These are added to milestone 1's list (`milestone-1-plan.md`, section 4b), with the same rule: **no fee, no royalty, no revenue share, no revenue cap.** The only obligation is credit: the licence text and notices, plus a line in the credits. 🟡 = confirm against the official source before shipping.

| Tool / model | What it does for us | Licence | What we owe |
|---|---|---|---|
| **FLUX.2 klein 4B** | Image generation: characters, places, items, stock cast, panels | Apache 2.0 | Licence text + attribution to Black Forest Labs |
| **FLUX.2 klein's text encoder** (a Qwen3 model) 🟡 | Reads the prompts for the image model | Apache 2.0 (confirm the exact file) | Licence text |
| **stable-diffusion.cpp** | Runs the image model (GGUF), no PyTorch needed for images | MIT | Licence text |
| **BiRefNet** 🟡 | Cuts characters out of their backgrounds for layering | MIT (confirm in the official repo) | Licence text |
| **Depth Anything V2 Small** | Depth maps for parallax and lighting | Apache 2.0 | Licence text |
| **Image safety classifier** (to be chosen) | Filters generated images | Must be Apache 2.0 / MIT | Licence text |
| **Godot 2D** (shaders, particles, lights, AnimationPlayer) | The animated comic | MIT (already in milestone 1) | — |
| Our own pixel post-processing and parts library (optional style) | Pixel-art style, if a world picks it | Ours | — |

**Don't use**, as they need payment, a revenue cap or are non-commercial:
- FLUX.2 klein 9B;
- Depth Anything V2 Base / Large / Giant;
- BRIA RMBG-2.0;
- LPC sprite assets (share-alike).

## 5. Licences: review for milestone 2

✅ free to use and sell · 🟡 OK with a condition or still to confirm · ❌ not allowed / avoid

| Component | Licence | Status |
|---|---|---|
| FLUX.2 klein **4B** (and base 4B) | Apache 2.0 (official model card) | ✅ |
| FLUX.2 klein **9B** | FLUX Non-Commercial Licence | ❌ |
| FLUX.2 klein's text encoder (a Qwen3 model) | Apache 2.0 | 🟡 Confirm the exact file we ship. |
| stable-diffusion.cpp | MIT | ✅ |
| Community GGUF conversions of klein 4B | Inherit Apache 2.0 | 🟡 Prefer converting it ourselves from the official weights. |
| BiRefNet (cut-outs) | MIT (model card metadata) | 🟡 Confirm the LICENSE in the official repo, for the exact checkpoint. |
| BRIA RMBG-2.0 | Non-commercial without an agreement | ❌ |
| Depth Anything V2 **Small** | Apache 2.0 (official) | ✅ |
| Depth Anything V2 Base / Large / Giant | CC-BY-NC 4.0 | ❌ |
| Image safety classifier | To be chosen | 🟡 Permissive licence required. |
| Pixel post-processing | Our own code | ✅ Or check each tool's licence before reusing code. |
| Pixel parts library | Our own generated or drawn parts | ✅ Avoid LPC (CC-BY-SA / GPL) and any asset pack without commercial terms. |
| Godot 2D features (shaders, particles, lights) | MIT (engine) | ✅ |
| Generated images (outputs) | Apache 2.0 places no restriction on outputs. Purely AI-made images usually can't be copyrighted. | ✅ Selling the game is fine, but we can't stop others reusing generated art. |

**Release tasks:**
- Add the image models to the third-party notices.
- Extend the Steam AI disclosure to live-generated images and their guardrails.

## 6. Plan and order of work

1. **Measurement spike (first):** on the RTX 4060 8 GB, measure:
   - LLM unload/reload time;
   - klein 4B in stable-diffusion.cpp: VRAM, seconds per image at 512 and 1024 px;
   - BiRefNet and Depth Anything Small timings.

   On a 16 GB card if possible, check that both models fit together. These numbers set the tier thresholds.
2. **Art style decision** (painted / pixel / per world) and the pixel post-processing prototype.
3. **Creator art pass:** style reference, character sheets and expressions, places, stock cast, progress and regenerate UI.
4. **Scene composition in Godot:** layers, panels, speech bubbles.
5. **Animation:** parallax shader, idle and blink, particles, lights, accents tied to mood and verdict.
6. **Graphics settings:** detection, greyed-out tiers with explanations, the advanced unlock, Medium's queue and High's live generation.
7. **Pixel assembly** (if pixel art is chosen): parts library in the Creator, the LLM's part-picking JSON, sprite composition.
8. **Release gate:** a 50-turn playtest on each tier, a check of art consistency over the session, and the safety classifier tested against prompts built from adversarial player input.

## Sources

- FLUX.2 klein: [announcement](https://bfl.ai/blog/flux2-klein-towards-interactive-visual-intelligence), [4B model card](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B), [base 4B card](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B), [VentureBeat on its licences](https://venturebeat.com/technology/black-forest-labs-launches-open-source-flux-2-klein-to-generate-ai-images-in)
- stable-diffusion.cpp and FLUX.2: [DeepWiki: FLUX.2 models](https://deepwiki.com/leejet/stable-diffusion.cpp/6.1.5-flux.2-models), [klein base 4B GGUF](https://huggingface.co/leejet/flux.2-klein-base-4b-gguf)
- Cut-outs and depth: [BiRefNet on Replicate (MIT)](https://replicate.com/sprited/birefnet), [RMBG-2.0 (non-commercial)](https://huggingface.co/briaai/rmbg-2.0), [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)
- LLM pixel art: [PixelBench: Evaluating Language Models for Pixel-Art Creation](https://arxiv.org/html/2611.20628), [PixelBench: Can LLMs Understand and Generate Images Pixel by Pixel?](https://arxiv.org/html/2611.02540), [Pixel Art Bench write-up](https://huggingface.co/blog/AINovice2005/pixel-art-bench), [Asset Forge](https://matthewdeaves.github.io/assetforge/)
- Pixel post-processing: [How to tame your AI pixel art](https://dev.to/jenissimo/how-to-tame-your-ai-pixel-art-3pk5), [ComfyUI PixelArt Detector](https://github.com/dimtoneff/ComfyUI-PixelArt-Detector), [proper-pixel-art](https://pypi.org/project/proper-pixel-art/), [MakeItPixel](https://www.github.com/MiguelMJ/MakeItPixel)
