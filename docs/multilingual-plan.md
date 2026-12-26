# Playing in other languages (first: pt-BR)

Branch `claude/multilingual-pt-br`, December 2026.

## The question

What does the game need so a person can play in another language, with the world's wiki translated when the world is built?

## The finding that decided the design

The language model writes good Portuguese. The code around it doesn't read it. The engine makes most of its decisions with English word patterns (who is addressed, whether time passed, whether Kael moved, whether a line invents a fact, how a sentence is spoken, which sound to play) and with an English-only embedding model whose thresholds were tuned on English.

The same 10 lines given to the engine in English and in Portuguese led to the same decision for only **2 of 10**. Even "sim" wasn't read as a yes.

So there were two ways:

| | Everything in the player's language | **English engine, translated at the edge** (chosen) |
|---|---|---|
| Work per language | rewrite and re-tune every pattern, example set and threshold; re-run every eval | one JSON file for the engine, one for the window |
| Evals and past measurements | start again for each language | still valid |
| Cost | none per turn | extra model calls per turn |
| Risk | silent wrong decisions | an awkward sentence |

## What was built

- **`poc/language.py`**: the translator.
  - The player's line becomes English before the engine sees it. Everything sent to the window is translated on the way out.
  - The saved game stays in English, so a session can be resumed in either language.
  - Yes/no, clocks, fixed questions and timeline templates never reach the model.
  - Each sentence is translated once and kept with the session.
  - Names are enforced in code, and glossary links are placed again on the translated text.
  - A reply that is empty, still English, too long or missing its quotes is asked for once more, then the English is shown.
- **`poc/lang/pt-BR.json`** (engine side) and **`game/lang/pt-BR.json`** (window). A new language is these two files.
- **`poc/wiki_translate.py`**: the build step. Names first, then every page, section by section, with links checked. Results go in `<world>/lang/<code>/`.
  - Each name is translated back to English by a second call that can't see the original. Without this, "the Red Griffin" became "Águia Vermelha" (Red *Eagle*).
  - Names that still don't match are listed for the Creator, who can edit `names.json`. A second run only redoes the pages that use a changed name.
- **The service** translates on its own thread, in order, so the DM's stream is never held up. Sentences that wait together go in one call. Panel texts are filled in while the player reads.
- **The window**: a Language choice in Settings. English stays the default.

## How to use it

```
python poc/create_session.py --wiki PATH --name NAME --lang pt-BR    # a new world, translated when it's built
python poc/create_session.py --translate WORLD_ID --lang pt-BR       # an existing world
python poc/play.py --world WORLD_ID --lang pt-BR                     # in the terminal
```

In the game: Settings, Language. A world made in the window's Creator is translated too when the language isn't English. A world that was never translated gets only its names, the first time it's opened.

## Test results

- **Ashwick translated for real** with Ministral 3 8B (Q4_K_M, on a CPU): 19 pages and 56 names. All 92 links between pages survive. The first run lost 10 links and left a "here is the translation" line on a page; both are now fixed in code, and only the 9 affected texts were redone.
- **A real session**: the opening and one turn, typed in Portuguese, through the real service and model. No sentence fell back to English, and the saved game is in English.
- **Quality:** natural and easy to read, with small mistakes: "boots" became "botões" (buttons), "um bigorna rachado" (wrong gender), and a made-up word for bartender ("bármano"). Twelve names were listed for checking.
- `probe_language.py` (71 checks, no model) passes, and so do the older model-free probes and the window's demos.
- **Not tested:** a long session, the frozen `service.exe`, and speed on the RTX 4060. A turn like the tested one adds about 270 generated tokens, so roughly 6 seconds at 45 tokens/s. That's a calculation. The reading order also changes: the first sentence appears when the DM has finished writing, not while it writes.

### On the RTX 4060 (25 Dec 2026)

- The same 12 turns in English and Portuguese: the same decisions in 12 of 12, in two sessions (`evals/lang_play.py`).
- Translation adds about 0.3 s before a turn and 2.7 s after it, spread over the turn's sentences.
- The Portuguese text is readable but not as good as the English: wrong genders ("Os tábuas"), odd words ("o moinho zomba"), and invented ones in Ashwick's names ("forjadoria", "bármano"; fixed on Dec 26 with the pack's `terms`).
- "Começa a chover" was translated as "I start to rain"; the prompt now says that weather has no "I".

- **Names (Dec 26):** given names, surnames and invented place names are never translated; titles, trades and ordinary words are. Enforced in code (`own_words`, `person_words`, `know_people`).

## What is missing

1. **Voice.** Speech is off in pt-BR. The voice model is said to have Portuguese voices, but the usual way to turn Portuguese text into its sounds is espeak-ng, which is GPL and can't ship with this project. It needs a permissive converter.
2. **Speed on the real PC.** Not measured (see the test results). `llama-server` runs with one slot, so translation starts when the DM finishes writing.
3. **The Creator's own screens** are still in English.
4. **A wiki written in Portuguese.** The engine needs English, so it would have to be translated on import.
5. **A pt-BR eval scenario**, so changes to the translation prompts can be measured.
