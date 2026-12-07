# Milestone 1, phase 9: the live mix and the narrator voice beta (7 Dec 2026)

**Goal** (plan, section 6, step 9):
- **live mix:** buses, music that follows the story, triggers, sound cues, the focus state, accents from delivery;
- **narrator voice beta:** the reveal timed to the voice, and the pronunciation list in the Creator.

## TL;DR

- **The world's library plays during the game.**
  - Music follows the story's mood.
  - The background sound follows the place and the time of day.
  - A stinger marks a complication, a failure, a twist or a hard-won success.
  - A sound plays when the narration describes it ("a door slams shut").
  - A whisper dips the music and a shout swells it.
  - While you type your move in a tense task, the music goes muffled and quieter until the verdict.
- **It's deliberately sparse.**
  - Over six recorded sessions the music changed every 5 to 15 turns.
  - Stingers came at most once every three turns.
  - Sound cues fired about once every 20 turns, and 6 of 7 were right.
- **Nothing is generated during play.** The service picks from the library, the window plays it, and no extra model call is needed.
- **The narrator voice says the world's names now.** 29 of 79 names in three worlds were silently skipped before: Ashwick, Kael, Tomás, Valparaíso... Each world now gets a pronunciation list, with a Creator card to hear (▶) and fix each name.
- **The text reveal follows the voice,** so a sentence and its speech finish together.
- **New settings:** an **Ambience** volume slider. "Music follows the story" now works: off, the theme plays throughout.

## How the mix decides (`poc/sound_mix.py`)

The service decides and the window plays (`game/audio_mix.gd`). Decisions travel as a `mix` message (`music`, `ambience`, `sting`, `mood`; "" for silence), or as `sfx` on a narration sentence.

| Moment | Signal | What plays |
|---|---|---|
| A session opens | — | its own opening stinger (phase 8's top-up), then the theme and the place's ambience |
| The verdict, before the narration | the Referee's outcome and twist | complication / failure: its stinger; a twist: the reveal; a success after a real challenge (task words: climb, pick the lock...): the success stinger. **Actions only**, never routine ones the quick path judged, **at most one every three turns** |
| A sentence describes a sound | the Sound Designer's cue phrases | that sound, as the sentence starts appearing; at most two per turn, the same sound not again for three turns |
| After the narration | the mood: embeddings + the verdict | the mood's music piece, crossfaded |
| The place or time of day changes | the scene tracker's place, the clock | that kind of place's day or night bed, crossfaded |
| A whispered or shouted line | the sentence's delivery tag | the music dips 7 dB, or swells 2.5 dB |
| The player types in a task situation | suggestions are out + typing | focus: music low-passed, −4 dB, until the action is sent |

### The mood: chosen on evidence

I labelled 40 turns from the playtests by hand before running anything:
- 17 tense;
- 14 mystery;
- 5 danger;
- 3 calm;
- 1 sorrow.

Then I compared two classifiers on the 37 story turns (`/dm` questions never change the music):

| | Exact | Exact or a near mood | Cost |
|---|---|---|---|
| **Embeddings** (MiniLM, already loaded): the narration against six moods' example lines, + the verdict, + violence words | **20 / 37** | **32 / 37** | ~10 ms, no model call |
| The Sound Designer, asked for the mood | 12 / 37 | 32 / 37 | 0.34 s per turn |

The model called almost every vivid moment "danger": 15 times, where I had 5. Danger music over every eerie description would be worse than no adaptive music, so the game uses the embeddings.

### Keeping it from flipping

Replaying six recorded sessions (46 and 44 turns each) through the mix:

| | Before | After |
|---|---|---|
| Music changes, Ledger of Fog (3 sessions) | 7, 13, 5 | **3, 3, 1** |
| Music changes, sci-fi thriller (3 sessions) | 19, 18, 12 | **9, 7, 9** |
| Stingers, Ledger of Fog | 25, 14, 15 | **7, 3, 3** |

The rules behind the "After" column:
- **A new mood must lead two turns in a row.** Danger is the exception: it cuts in at once when it leads clearly and the narration has violence words.
- **After a change the music stays at least three turns,** unless danger strikes.
- **Stingers:** actions only, at most one every three turns.

### Sound cues: precision first

- **The Sound Designer writes 2–4 cue phrases per sound** ("door slams", "bell tolls"). That's part of designing a new world, and a one-off call for older worlds when a session opens.
- **A cue matches** when a sentence holds its noun and another of its words, in any form, within five words. Text after "like", "as if" or "as though" doesn't count: it's a comparison, not a sound that happens.
- **Cues whose noun is a body part are dropped** (finger, hand, voice...). The narration describes bodies constantly.

All hits from three Ledger of Fog sessions, judged by hand:

| | Hits | Right |
|---|---|---|
| Single-word cues (the first try) | 49 | about half ("a map of stairways" → footsteps; "his voice drops" → echoing voices) |
| Every word of the cue, in order | 0 | — |
| **Noun + another word, no similes, no body parts** | **7 in 137 turns** | **6**: a door slamming, distant horns, a hinge groaning open, boots on stone... The miss: "a brass ring" → the bell |

### Places

A place's ambience comes from the Sound Designer's mapping of the wiki's places.
- **Places it skipped** used to fall to "the first kind". In Lanternfall that sent all three places to the slum, so the ambience never changed in the first play test.
- **Skipped places are now marked as guesses** and decided by meaning (the place's name against each kind of place). Places made up in play are decided the same way.
- **After the fix:** the Undercroft and the Night Market sound like the bazaar; the city and its alleys like the neon river district.

## The narrator voice beta

**Names.** The voice reads text through misaki's English dictionary, with no letter-to-sound fallback on purpose (espeak is GPL). So a word it doesn't know is dropped:

| World | Names | Unknown to the voice |
|---|---|---|
| Ledger of Fog | 33 | 15: Tomás, Valparaíso, Ilabaca, Ofelia, Polanco... |
| Ashwick | 23 | 10: Ashwick, Kael, Grimbold, Blackpine, Ironfist... |
| Lanternfall | 23 | 4: Lanternfall, Glasslings, Glassline, Ambrose |

Each world now gets `pronunciations.json` (`poc/pronounce.py`):
- **compounds** are split into known words, with no model: Ashwick = ash + wick, Blackpine, Grimbold, Ironfist;
- **other names** get a respelling, stressed syllable marked: Tomás → "toe moss*", Valparaíso → "val par eye* so", Ofelia → "oh fell* ya";
- **the phonemes always come from the voice's own dictionary,** so they're in its alphabet.

The story model doesn't stick to real English words, even when told which part was wrong: it writes "roh", "noh", "kahs". So a small reader of sound-it-out syllables (our own code, for respellings only, never for the original name) turns those into the voice's symbols.

| | Ledger of Fog's 15 names the voice could say |
|---|---|
| Real English words only | 6 |
| **With the syllable reader** | **15** |

When a session opens, the service loads the list into the voice, including names created in play. In the Creator, "How the narrator says a world's names" lists every name:
- **▶** plays it as the narrator will say it;
- **the respelling** can be edited;
- **"needs your help"** marks a name nothing could read.

**The reveal follows the voice.**
- **The speaking rate:** the narrator's real rate is measured from the clips that arrive (seconds per character, a running average).
- **The reveal:** voiced bubbles reveal at that rate, so a sentence and its speech finish together.
- **Unspoken text:** sounds ("CRACK") and documents, and the player's own lines, keep their own pace.
- **Voice off:** everything stays as before.

## Tests

- **No model, the window's mix** (`--demo-mix`, Ledger of Fog's library): 13 checks, all OK:
  - music fades in and loops; the ambience plays on its own bus;
  - a mood change crossfades, and only the new piece remains;
  - a stinger ducks the music by 8 dB, which comes back;
  - a sentence's sound waits for that sentence and plays as it starts;
  - a whisper dips the music 7 dB;
  - focus engages the low-pass at −4 dB, and sending releases it;
  - the Ambience slider drives its bus;
  - an empty piece means silence.

  **Found here:** a sentence's sounds and delivery were set after it was queued. The first sentence after a pause, revealed at once, lost them; `add_sentence` now takes them first.
- **Real model, 11 turns on Lanternfall** (`--autoplay`, the mix logged by the service):
  - the opening played the theme, the slum's ambience and the session's stinger;
  - the lock-pick (partial, with a twist) gave the reveal stinger, then *tense* music;
  - going to the market gave the reveal stinger;
  - the escape gave the complication stinger;
  - danger music held through the fight and the escape;
  - the `/dm` question changed nothing.

  **Found here:** the ambience never changed (the places' mapping, above). **Not verified:** the music went to *danger* on the haggling turn, one turn before the fight; the play log doesn't keep the narration, so I couldn't tell if it had escalated already.
- **Real model, again after the fixes** (the same 11 inputs; the story went differently):
  - the opening played the theme, the bazaar's ambience for the Undercroft, the session's stinger, and a lantern hum;
  - pushing a door open played the undercroft door;
  - the music went theme → mystery, a fitting choice for the Undercroft;
  - a lock-pick gave the reveal stinger, a complication gave its stinger;
  - the hysteresis held mystery through two single-turn danger readings (sneaking, the escape). That's steady, though the chase could have earned danger.
  - **The voice pacing:** a measured 0.07–0.09 s per character, about 12 characters a second.
  - **The "fight" didn't happen:** the test input claimed "a thug grabs my arm", an invented fact, and the Referee refused it, as designed. So no danger music was right. The last run's *danger* on the haggling turn may have had the same cause.
- **Real model, the names step** (`--creator-mode=names`, Ledger of Fog): 7 checks, all OK:
  - 15 names listed, all 15 sayable;
  - ▶ played "Alegre";
  - an edited respelling was saved and checked;
  - Play loaded the 15 names into the voice.
- **Offline:**
  - the mood classifier against 40 hand-labelled turns;
  - six sessions replayed through the mix;
  - cue matching unit cases;
  - respelling and compound cases.

## Follow-up fixes (7 Dec 2026, after the first review)

Asked for: issues 4 (mood accuracy and reactivity), 7 (sound cues firing rarely), 8 (places by meaning), 10 ("Ambrose" unsayable) and 13 (no "reduced audio").

**To keep the numbers honest,** I labelled new turns and sentences by hand **before** trying any fix. Each change was judged on both the old set (tuned on) and the fresh one. Where a choice was made after seeing the fresh results, that's said.

**4. The mood.** Measured on 67 hand-labelled turns (37 old + 30 fresh):

| | Exact | Exact or near | Danger caught | Danger where there's none |
|---|---|---|---|---|
| Before | 34 / 67 | 60 / 67 | 3 / 7 | 11 |
| **After** | **42 / 67** | **62 / 67** | 3 / 7 | **3** |

What worked:
- **Half the score from the narration's last two sentences,** where the scene stands when the player acts.
- **Danger only with a violent action in the text** (lunges, stabs, punches, lashes out, slams into, tears free...). Objects lying about ("a knife", "blood") don't count, and without such an action the next mood is chosen. A missed danger then falls to *tense*, a neighbour; a false one put danger music over quiet scenes, the worse mistake.

What didn't:
- **Example lines rewritten in the game's dense prose** made every vivid narration look like a fight: false danger rose to 11–17. Dropped.

**Reactivity:**
- **Escalating** (calm → mystery → tense → danger) now switches at once when the new mood leads by 0.05.
- **Calming down** still waits two turns, and the music stays at least three turns.
- **The margin was chosen on the replays:** 0.02 flipped one session 14 times in 46 turns; 0.05 gives 1–7 changes per session.

**7. Sound cues.** A sound is now its *sources* doing one of its *sound actions*, close together ("the doorframe groans", "boots squelch"), written per sound by the Sound Designer. Safeguards:
- **actions:** must be real sound verbs from a fixed list;
- **verb families:** a family of related sound verbs is added only when the sound already lists two of them;
- **sources:** compounds count ("doorframe"); generic words and materials don't ("air", "brass");
- **a lone verb** counts only for distinctive, inflected ones ("ticks", "tolled");
- **excluded:** similes, negations ("no footsteps follow") and body parts;
- **one sound per sentence,** the best supported;
- **word forms:** match only an inflection apart ("crack" is not "crackle", "railing" is not "rail").

| | Should-play sounds caught (20, two labelled sets) | Wrong sounds | Over 3 whole sessions (137 turns) |
|---|---|---|---|
| Before | 7 | 2 | 7 hits, 6 right |
| **After** | **13** | **0** | **19 hits, 15 right** |

The family rule was chosen after seeing the fresh set, so that set isn't fully untouched. The misses left are sounds the lists don't name: a shutter that "creaks shut", a coin that "clatters".

**8. Places.** A place the plan has no real mapping for (made up in play, or skipped by the Sound Designer) is now placed by the **Sound Designer itself**, once, with the place's own description; the answer is saved in the plan (`places_extra`). On 18 hand-labelled places:

| | Right |
|---|---|
| By meaning (embeddings, before) | 11 / 18 |
| **The Sound Designer (after)** | **15 / 18** |

Its misses: Lanternfall's Night Market (twice), sent to the neon district, because the plan's "bazaar" kind is described only as "empty tram depot echoes", which doesn't sound like a market. Meaning stays the fallback when no answer comes.

**10. Names.** The syllable reader now knows "ey" (Ambrose = "am bro sey"), "zh", "ao", "au", and vowels before r ("ar", "er", "or", "ur", "air", "ear"...). Names stuck at "needs help" are re-tried every time a session opens, so improvements reach existing worlds. Lanternfall's four names can all be said.

**13. Reduced audio** (Settings): for players sensitive to sudden sounds.
- No stingers, no sound effects, no shout swells or whisper dips, no focus muffling.
- Music and ambience crossfade twice as slowly and play 3 dB softer.
- A compressor on the output tames peaks.
- The mix demo has two new checks for it: 15 of 15 pass.

## Phonetic spellings on the names' owners

**Asked for (7 Dec 2026):** for names the voice can't say, mainly given names, add a "phonetic spelling" entry to the data of the name's owner. The voice uses it; the text output never shows it.

**Where it's kept:** a `phonetic` field on whoever or whatever owns the name.
- **Wiki entities:** `entities.json`, e.g. `pages["tomas-ilabaca"]["phonetic"] = {"Tomás": "toe moss*", "Ilabaca": "ih lah* bah kah"}`.
- **Characters and places made up in play:** their world-graph node, saved with the session.
- **Who owns a word:** the page whose whole name or alias *is* the word owns it ("Ashwick" belongs to the town, not to "Ashwick -- the old mill"). Otherwise every page containing it does, for example a surname shared by two characters, each with the same spelling.
- **Older worlds:** their `pronunciations.json` is moved into the owners and deleted. Entries left with nothing are removed.
- **The Creator's names card** shows each name's owners and saves edits on them.

**Never in the text.**
- **Only the voice reads the field:** `pronounce.py` turns it into the voice's dictionary when a session opens.
- **Nothing else asks for it:** everything that builds a prompt or a panel picks named fields (name, persona, description, summary...), never whole entities.
- **The voice's dictionary maps a name to sounds only;** the sentence text sent to the window is untouched.
- **`poc/evals/probe_phonetic.py` proves it.** It builds the 12 texts a world produces for the model or the window: the DM's system prompt and world context, the canon, the lore block, the world's brief, scene and context, two NPCs' prompts, the glossary and here-and-now panels, and the history. It checks that no spelling (and not the word "phonetic") is in any of them, including a spelling put on a world-graph node.

  On Ashwick and Ledger of Fog: 24 texts, no leak. As a positive control, planting a spelling in an NPC's persona is caught in all 6 texts that use it.

**The voice now says them.** "Tomás Ilabaca greets Ofelia in Valparaíso.":
- **without the spellings:** 4 names dropped, 1.7 s of speech ("greets... in");
- **with the owners' spellings:** none dropped, 4.6 s.

All names in Ashwick (10), Ledger of Fog (15) and Lanternfall (4) can now be said.

## Found and fixed: a quick next move bounced with "busy"

The service kept the turn's "busy" lock while the mix chose the next music, after it had already told the window the turn was done. A move sent in that moment was refused with "busy: the previous turn is still being played":
- **What it looked like:** in the play tests, turn 2 came back empty every time, and once (when the Sound Designer was placing a new place) the test's last four moves too. The autoplay counted the error as a finished turn and sent the next at once.
- **Who it affected:** a quick player, or a click on a suggestion, would have met the same error.
- **The fix:** the mix's after-turn step now runs in the post-turn thread with the suggestions and the stylist, which the next turn already waits for. And the window resends a move that met "busy", instead of dropping it.

## Not done, or later

- **Leitmotifs for important characters** (plan section 4: "optional") aren't made: the library has none yet.
- **The mood classifier** confuses tense and mystery often (about half its exact misses). That's mild in practice: they're neighbouring moods, and the hysteresis smooths it.
- **Names created in play** reach the pronunciation list when the next session opens, not the moment they appear.
- **Some respellings are approximate:** "Nudo" sounds "noo doo", and the "i" in Ilabaca reads as "eye". The Creator card is where to fix them.
- **Listen to it all:** play Lanternfall with sound on.
