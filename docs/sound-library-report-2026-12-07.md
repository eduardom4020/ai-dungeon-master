# Milestone 1, phase 8: the sound library (7 Dec 2026)

**Goal** (plan, section 6, step 8): the sound plan, its generation, the preview, then the session top-up. It also runs Phase 0's test 10, the one still open: can the two audio models run on the RTX 4060 8 GB, and how fast?

## TL;DR

- **Each world now gets its own music and sounds, made on the PC.**
  - **The Sound Designer**, an agent of its own like the NPCs and the stylist, reads the world and plans them: the music's style, one piece per mood (scored in the world's own instruments), the sound of each kind of place by day and night, the world's recurring sounds, four stingers, and each session's opening sound.
  - Two local models make them:
    - **ACE-Step 1.5** for music (MIT);
    - **MOSS-SoundEffect v2** for ambience, effects and stingers (Apache 2.0).
- **Both fit an 8 GB card, one at a time.** The game stops the story model while they work, then starts it again.
- **Ledger of Fog's whole library** (32 pieces):
  - about **13 minutes**, within the plan's 15-minute target;
  - **4.6 MB** on disk.
- **In the Creator:**
  - the library is a step after the world is made, and a fourth start option for existing worlds;
  - a progress card follows the generation;
  - a list lets you **listen (▶)** to each piece and **make any of them again**;
  - **Stop** keeps what's already made;
  - running it again makes only what's missing.
- **Before a new session's first turn**, a top-up makes the session's own opening stinger, and the opening place's sounds if they're missing. It takes about a minute and can be turned off in Settings.
- **On your other PC:** `scripts\setup-audio.ps1` installs both models (about 20 GB to download), pinned to the versions tested here.

## The two models on the RTX 4060 8 GB (test 10)

**Music: ACE-Step 1.5, the turbo model, 8 steps, without its helper LM.**

| | Load | Per piece (30–40 s of music) | Peak GPU memory |
|---|---|---|---|
| All on the GPU, no game window | 28 s cold, 10 s warm | **2–4 s** | 7.3 GB |
| Parts moved off the GPU when idle (what ships) | about 30 s | **4–6 s** | lower |
| With the 0.6B helper LM | 26 s | **37–59 s** | 8.8 GB: spills into shared memory |

- **Without the helper LM:** with the game window open, all-on-the-GPU runs out of memory. A window takes a few hundred MB, and the music model then lacks 0.1 GB. So the game uses ACE-Step's `offload_to_cpu` and retries once after clearing the cache.
- **The helper LM** would make sense only on 12 GB+ cards.

**Sounds: MOSS-SoundEffect v2, 50 steps, CFG 4.**

| Setting | Short effect (2–5 s) | Ambience (18.5 s) | Peak GPU memory |
|---|---|---|---|
| 100 steps (the model card's default) | 46 s | 49 s | 3.7 GB |
| **50 steps (what ships)** | **25 s** | **27 s** | 3.7 GB |
| 50 steps, latent cut to the clip's length | 7 s | 20 s | 3.7 GB |

- **To fit 8 GB at all:**
  - **The DiT is cast to bf16.** It loads as float32 (5.3 GB) whatever dtype is asked for, and with the text encoder that overflowed 8 GB: the GPU showed 100% use at 29 W, thrashing through shared memory. It runs under bf16 autocast anyway.
  - **Its complex rotary buffers stay complex.** A plain `.to(bf16)` broke every clip with "imag is not implemented".
  - **Each part is on the GPU only while it's used**, through DiffSynth's own `vram_management`: the 3.2 GB text encoder, then the DiT, then the codec.
- **50 steps sounds the same as 100 by every measure we have:** loudness, level movement, brightness and noise all within a hair.
- **Cutting the latent to the clip's length** is 3–6× faster but breaks the sound. Every clip goes flat (level variation drops from 6–13 dB to about 2 dB), and the door slam loses its hit. So it stays off.
- **The plan's sound-effect fallback** (a CC0 base library, or effects from ACE-Step) **isn't needed.**

**Time for a whole world** (32 pieces: 7 music, 8 ambience, 13 effects, 4 stingers):
- music: about 1 minute;
- sounds: about 12 minutes;
- stopping and restarting the story model: about 20 s;
- **total: about 13 minutes.**

A bigger plan (40 pieces) is about 16 minutes. The Creator offers an estimate before starting.

## How it works

1. **`poc/sound_designer.py`: the Sound Designer.** An agent of its own, like the NPCs and the DM's stylist:
   - it has its own instructions, its own sampling (temperature 0.5) and its own role in the timing logs, `sound_designer`;
   - it thinks only about sound;
   - it runs on the same story model, since only one big model fits 8 GB.

   It makes three decisions, about 25–30 s for a whole world:
   - **design:** the music's palette, 3–6 kinds of place (each with a day and a night sound, every wiki place mapped to one), and up to 14 recurring sounds;
   - **score:** the theme, a piece for each mood and the four stingers, in the world's own instruments and with its own tempos;
   - **session hook:** each new session's opening sound, from where it opens, who's there and what it's about.

   It reads the world's canon, or for a world older than the Creator (no canon), its wiki's campaign page and place pages, without their Secrets.

   What it chose:

   | | Ashwick (low-magic winter border town) | Lanternfall (steampunk noir) |
   |---|---|---|
   | Palette | hurdy-gurdy, bowed psaltery, muted brass, winter dirge | brass, distorted harmonium, mechanical piano, eerie church organ |
   | A mood | danger: "rasping hurdy-gurdy wail over dissonant muted brass shrieks, deep winter dirge bass thrums" | danger: "church organ roars in dissonant octaves, brass screams through a cracked speaker effect, mechanical piano stutters" |
   | A stinger | reveal: "sharp hurdy-gurdy staccato note, then a muted brass chime cluster, like breaking ice on a frozen well" | reveal: "harmonium's pulse shifts to a slow, eerie major chord, brass unfurls a single perfect note" |
   | Session opening | "frost cracking on blackened iron, wet wool scraping stone, distant hurdy-gurdy humming a slow minor dirge" | "distorted steel-string violin screeching through rusted tunnel vents, brass-band fanfare against clockwork ticking" |

   **`poc/sound_plan.py`** is the data side. It builds the closed list from the agent's answers: ids, prompts, durations and tags. A piece the agent didn't score keeps a default description, and the agent's tempo, when it gives one, replaces the default. It never fails: anything missing or malformed gets a safe default. That was tested with empty, junk, duplicate and nested answers; the model sometimes writes an object or a list where one line was asked for, and that is flattened. It's saved as `<world>/audio/plan.json`.
2. **`poc/audio_library.py`: making it.**
   - It runs the two workers one after the other: music first, then sounds.
   - The order makes a partial library playable early: the theme and the common moods first, then the opening place's beds, then the rest.
   - Each finished piece goes into `<world>/audio/library.json` at once, so a Stop or a crash keeps what's made.
3. **`poc/audio/music_worker.py`, `sfx_worker.py`: the workers.** Each runs in its model's own Python environment (they pin different torch versions) and reports one JSON line per event. `post.py` does the shared work:
   - **loudness:** music −20, ambience −26, effects −18 dB RMS, peaks at −1 dB;
   - **one-shots:** trimmed;
   - **loops:** the song-like fade-in and fade-out are cut, then the end crossfades into the start, so loops are seamless. The level jump at the wrap went from 7–26 dB to 0.5–3.3 dB.
   - **saving:** OGG Vorbis, written in small blocks. libsndfile's Vorbis encoder crashed with a stack overflow on a 20 s file written in one go.
4. **The GPU swap.** The service asks the window to stop llama-server (`{"type": "llm", "action": "stop"}`), waits for `llm_done`, runs the workers, then asks for it back. Godot owns the processes, as the plan says. The swap can't be cancelled, so the story model always comes back. A cancelled worker is killed and waited for before llama-server restarts.
5. **The Creator** (`poc/creator_remote.py`, `game/creator_view.gd`):
   - a "Music and sounds" step after a new world, and the fourth start option;
   - the progress card (bar, current piece, time left);
   - the library card, grouped by kind, with ▶ (OGG loaded at runtime) and "Make again" ticks.
6. **The session top-up** (`audio_library.topup_jobs`): when a new session starts in a world that has a library, it makes:
   - the session's opening stinger, in the world's style and the premise's mood;
   - the opening place's day and night beds, if they're missing.

   It shows as a status line. Settings has the switch "A new opening sound for each session".
7. **Setup:**
   - `scripts/setup-audio.ps1` installs both models at the tested commits, next to the models folder, and adds them to `launcher.json`;
   - `setup.ps1` finds them on later runs;
   - the frozen service bundles the workers as plain files.

## The Creator's music settings

**Asked for (7 Dec 2026):** let the Creator's user shape the music with high-level settings such as "Creativity", without needing to know about generative AI.

**The card.** It appears before a new plan is made, and from the library card's **Music settings...**. It has four sliders, four choices and a wish list. Each one turns into real parameters, but the author only sees the words.

| Setting | What the author sees | What it changes |
|---|---|---|
| **Creativity** | safe and familiar ↔ bold and surprising | the Sound Designer's temperature, 0.3 → 1.0, and its instructions ("keep to the classic sound" / "be bold: unusual instrument pairings"); the sound model's prompt strength (CFG 5 → 3) |
| **Energy** | laid-back ↔ driving | every piece's tempo ×0.8 → ×1.25, and arrangement words; told to the Sound Designer |
| **Tone** | dark ↔ bright | the key: one world key (D minor / F major, relative keys, so the score holds together), minor or major per mood as the tone shifts; told to the Sound Designer |
| **Fullness** | a few instruments ↔ full ensemble | arrangement words for the music model; told to the Sound Designer |
| **Rhythm** | let the music decide / steady / waltz / lilting | the music model's time signature: none, 4/4, 3/4, 6/8 |
| **Length of each piece** | short 20 s / medium 30 s / long 60 s | each loop's length (the theme is 10 s longer) |
| **Versions to choose from** | 1 / 2 / 3 | each music piece is made that many times with different seeds; the library card has version buttons that play and pick |
| **Voices** | none / wordless choir or humming | "wordless choir humming" instead of "no vocals"; still no lyrics |
| **Instruments you'd like** | free text | given to the Sound Designer to follow; its palette can change to include them |

- **The fast music model can't take a prompt-strength setting** (guidance works only on ACE-Step's slower models). So "Creativity" acts where it really can: how freely the Sound Designer writes the music, and how loosely the sound model follows its prompts.
- **Changing the settings later** scores the music again; places and sounds stay. Only the music pieces and stingers whose result changes are made again: with 2 versions of 7 pieces, about 2 minutes.
- **The settings are saved with the plan** (`plan.json`, `"settings"`). Regenerating a piece, or the session top-up, uses them too.

## References: music and sounds the author likes

**Asked for (7 Dec 2026):** add music and sound effects as references, so pieces (or groups of pieces) are generated inspired by them, never copying them or trimming parts of them as they are.

**In the Creator.** The music settings card has a **References** section.
- **Add a reference...** picks files (wav, ogg, mp3, flac).
- Each reference has what it **inspires**: the whole score, one piece, the stingers, the places' ambience, all the sounds, or one sound. It has a **strength**: *a light hint* or *clearly inspired*. And it has an optional **note** ("the plucked strings, the slow build").
- Changing them makes again exactly the pieces whose result changes (the plan's signatures, below).

**How a reference is used:**
1. **Measured on the CPU** (`poc/audio/reference.py`) into plain words: brightness, tone or noise, tempo and key, density and dynamics for music; length, attack, tail and rhythm for a sound. Ledger of Fog's mystery piece, for example, reads "very dark and muffled, tonal, about 76 bpm, slow, few events, held sounds" (its planned tempo was 76).
2. **The Sound Designer reads those words and the author's note**, never the audio, with a standing rule: take the feel (instruments, texture, pace), never a melody, a riff or a recognisable passage.
   - Music and stingers: the score is written with them.
   - Ambience and sounds: the new `inspire` call rewrites the targeted sounds. Their own descriptions are kept, and come back if the reference is removed.
3. **Music marked "clearly inspired"** also goes to ACE-Step as a style condition, in **text-to-music mode only**: three random 10-second slices are encoded into a style embedding, and the new music is generated from noise. The worker asserts the task is `text2music` with no source audio and no audio codes. It never uses "cover", "repaint" or "extract", which rework a recording.
4. **The sound model never receives a reference at all,** so it can't copy one.
5. **The reference stays in the Creator** (`<world>/audio/references/`). It isn't played in the game or put into the library, and removing it deletes it.

**The originality guard.** Every music take made while a reference reaches it is compared with that reference, at every offset. A take that matches too closely is thrown away and made again with a new seed (3 tries; then the piece fails rather than keep a copy). The three tests:
- **Melody and harmony** (chroma): the closest 4-second stretch, limit 0.93.
- **Sound** (log-mel shape): the closest 4-second stretch, limit 0.96.
- **Fingerprint** (peak-pair hashes, as song-recognition apps use): how far the matches at one time offset stand out from chance (z-score), limit 10. It finds a copied passage even under other sound.

Calibration, on the game's own generated music and sounds:

| Case | Result |
|---|---|
| A piece against itself | chroma 1.0, mel 1.0, z 25+: caught |
| An 8 s excerpt pasted into another piece, quieter | chroma 0.999, mel 1.0: caught |
| Excerpts mixed **under** other music (72 cases: 4 and 8 s, at 50% and 30% volume, 6 references, 3 backgrounds) | **65 of 72 caught**: 8 s at 50% 18/18, 8 s at 30% 17/18, 4 s at 50% 16/18, 4 s at 30% 14/18 |
| Different music pieces (91 pairs, same world, style and key included) | **none flagged**; highest chroma 0.84, mel 0.92, z 7.7 |
| Different sounds (325 pairs) | **none flagged**; highest z 9.6 |

So a verbatim copy or a pasted excerpt is always caught, and nine in ten excerpts hidden under other music are too. The weakest case, a 4-second excerpt at 30% volume under louder music, can slip through about one time in five. A generator conditioned on style alone isn't expected to produce that, but it's the guard's known limit.

**Tested with the real models, through the window** (`--creator-refs`, Lanternfall): 11 checks, all OK.
- References: Ledger of Fog's mystery piece, *clearly inspired*, for the whole score, and its fog horn, *a light hint*, for all sounds.
- The whole library was made again from them, 30 of 30.
- The guard checked all 14 music takes against the reference and flagged none: highest chroma 0.88 (unrelated pieces: up to 0.84; limit 0.93), mel 0.91, fingerprint z 8.2 (unrelated: up to 7.7; limit 10).
- The harmony is somewhat closer to the reference than unrelated music is, which is what "inspired" means. No passage lines up with it.
- Replacing the references deleted the old ones' files.

**Found and fixed:**
- **A light hint changed what some sounds were.** The tram bell became "wheels screeching". The Sound Designer is now told what each sound is and that it must stay that ("a bell stays a bell"), and that a light hint only nudges its texture. After the fix, every one of Lanternfall's 13 sounds kept its source, with the horn's ringing, tonal tails added.
- **The reference names didn't show on the card:** a wrapping label collapsed beside the list.

**Fixed along the way: "Plan again" could keep stale pieces.** A piece whose id stayed the same (`music-calm`) but whose description changed counted as already made. Each made piece now stores a signature (prompt, length, versions, style reference), and anything that no longer matches the plan is made again.

## Tests

- **Real models, the whole library, through the window** (`--creator-test --creator-mode=sound`, Ledger of Fog): 7 checks, all OK.
  - It kept the existing plan and made the pieces.
  - The library card listed all 32; a preview played.
  - **Play it now** started a session, and the top-up made its opening stinger first.
  - **Found here:** the music ran out of GPU memory with the game window open (above). 26 of 32 were made.
- **Again, after the fix, with one piece made again** (`--creator-regen`): 8 checks, all OK.
  - Only the 6 missing music pieces were made, 4–6 s each; the library is complete, 32 of 32.
  - The theme was made again with a new seed, then the library card came back.
- **Stop, two pieces in** (`--creator-cancel-sound`, Lanternfall, which had no plan): 4 checks, all OK.
  - It planned Lanternfall from scratch.
  - Stop killed the worker and kept the 2 pieces made; the Creator said so and offered Play.
  - Play's top-up then made the opening place's beds (missing because of the Stop) and the session stinger.
  - No worker or server was left running.
- **Without listening:** `poc/audio/inspect_clips.py` gives each piece's statistics and a spectrogram sheet. Nothing is silent, clipped or noise.
  - The music shows harmonics and regular hits.
  - The door slam: a sharp hit and a decay.
  - The reveal stinger: a swell into an impact.

  **Whether they sound good needs ears:** see "To do next".
- **The earlier tests:**
  - creator demo 8/8 in medieval and cyberpunk; reveal 20/20.
  - **Prompt:** 17/18. "Longer text widens, still one line" fails, and **fails the same on the phase 7 commit**, so it isn't this phase. It depends on the window and display size, which differ today (the PC is being driven remotely).
  - **Panels:** 11/12. The mouse drag-and-drop check depends on where the real cursor sits; the dock code didn't change.

## Found and fixed while testing

- **The Sound Designer's first answers were essays:** nested objects with markdown per piece, cut off at the length limit, so its score was lost. Its instructions now show the exact JSON form, one plain line per value, and anything nested is flattened (`sound_plan.plain`).
- **It read only worlds made by the Creator:** Ashwick has no `campaign.json`. Older worlds are now read from their wiki.

- **MOSS-SoundEffect overflowed 8 GB:** the float32 DiT, now cast to bf16, keeping its complex buffers complex.
- **A worker crashed with no message on long OGG files:** libsndfile's stack overflow; files are now written in blocks.
- **Music ran out of GPU memory with the game window open:** CPU offload, and one retry.
- **Music loops ended in a fade-out:** up to 25% of the theme was near-silent, so a jump at every wrap. The fades are now cut before looping.
- **Question cards showed ".?":** the card adds "?" to questions; questions ending in "." keep theirs.
- **The library card showed "Music" twice:** it was in generation order; now it's grouped by kind.
- **The first ACE-Step run started re-downloading its 1.7B LM** (3.8 GB): it checks for it even when unused. The setup downloads the whole repo once.

## Not done, or later

- **Ledger of Fog's library was made before the Sound Designer.** Its music uses the earlier generic mood words. "Plan again", then marking the music to make again, scores it the new way.
- **Listen to Ledger of Fog's library** (in the game: Create a world... > Music and sounds... > ledger-of-fog-765b > Continue shows the list).
  - Judge the music style. The model chose "synthwave" for a modern Valparaíso, which may not be what you'd pick: "Plan again" asks for a new one.
  - Mark anything weak to make again.
- **Playing the library during the game** is phase 9:
  - buses and the live mix;
  - music that follows the mood;
  - ambience per place;
  - sound cues from the scene tracker;
  - stingers on verdicts.
- **NPC leitmotifs** (plan section 4) aren't in the plan yet.
- **The terminal Creator** (`creator.bat`) doesn't make the library: it's in the window only.
- **12 GB+ cards** could keep the story model loaded and use ACE-Step's helper LM. That isn't done: everything assumes 8 GB.
