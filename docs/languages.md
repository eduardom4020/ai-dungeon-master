# Languages

The game is played in the language its session starts in. The model reads the player's line and writes the story in that language directly. **Nothing is translated during play.**

- Complete today: **English** and **Brazilian Portuguese**.
- Choose it in Settings > Language. It applies to the next new game; a game that is continued stays in the language it began in.

## What each model can do

A language can be played well only if the first two models know it. Without a voice, it is played in silence.

| Job | Model | Licence | Languages |
|---|---|---|---|
| Story, judge, reader | Qwen3.5 9B (Q4_K_M GGUF) | Apache 2.0 | 201 languages and dialects, by its model card. The card's text we could read doesn't list them; Portuguese and Spanish were played here. |
| Search (all but English) | Granite Embedding 97M Multilingual R2 | Apache 2.0 | Trained for retrieval in 52: Albanian, Arabic, Azerbaijani, Bengali, Bulgarian, Catalan, Chinese, Croatian, Czech, Danish, Dutch, English, Estonian, Filipino, Finnish, French, Georgian, German, Greek, Hebrew, Hindi, Hungarian, Icelandic, Indonesian, Italian, Japanese, Kazakh, Khmer, Korean, Latvian, Lithuanian, Malay, Marathi, Norwegian, Persian, Polish, Portuguese, Romanian, Russian, Serbian, Slovak, Slovenian, Spanish, Swahili, Swedish, Telugu, Thai, Turkish, Ukrainian, Urdu, Uzbek, Vietnamese. 200+ with less quality. |
| Search (English) | all-MiniLM-L6-v2 | Apache 2.0 (trained partly on non-commercial data: still open, see `milestone-1-plan.md`) | English |
| Voice (all but English) | Supertonic 3, on the CPU | OpenRAIL-M: free, commercial use allowed, no royalty. **Its use restrictions must be passed on to the players.** | 31: Arabic, Bulgarian, Croatian, Czech, Danish, Dutch, English, Estonian, Finnish, French, German, Greek, Hindi, Hungarian, Indonesian, Italian, Japanese, Korean, Latvian, Lithuanian, Polish, Portuguese, Romanian, Russian, Slovak, Slovenian, Spanish, Swedish, Turkish, Ukrainian, Vietnamese |
| Voice (English) | Kokoro 82M, on the CPU | Apache 2.0 | English here. Its other languages need espeak-ng, which is GPL and can't ship. |

Not covered yet: Chinese has no voice, and languages written without spaces (Chinese, Japanese, Thai) or from right to left (Arabic, Hebrew, Persian, Urdu) were never tried in the window.

## How it works

- **`poc/understanding.py`** answers what the player's line means: who is addressed, where the character goes, whether time passes, what was made up. The turn loop never looks at words itself. It has two implementations:
  - `EnglishRules`: the patterns in `agents.py`, tuned on months of English play. **Used only in English**, so English isn't affected by the other languages.
  - `ModelReading`: `judge.py`, then one small call to `reader.py`. Used for every other language.
- **`poc/judge.py`** decides what is an invented fact. It is the same in every language. The model labels the parts of the line and code decides; a line about to be refused gets a second, separate look.
- **The prompts stay in English.** `agents.write_in_language()` asks for the reply in the session's language, and `agents.writing()` holds the sampling for each.
- **A world is translated once**, when the Creator makes it or the first time it is played in a language (`poc/wiki_translate.py`, about two minutes for Ashwick). The session's names, places, lore and timeline are then all in that language. Given names, surnames and invented place names are never translated; titles, trades and ordinary words are.
- **The Creator speaks the window's language**, and what it makes depends on what it starts from:
  - A new world from a few questions, or notes already written in the language, are **written in it from the start**. `campaign.json` says so (`"lang"`), and nothing is translated. `create_session.writing_in()` sets it up.
  - Notes in English are developed in English, then translated once, as above.
  - The world's look is chosen by the model (`create_session.pick_look`), because `ui_theme.py` matches English words.
  - The step for how the narrator says names is only for the English voice. In the other voices, a name from another language is said with that language's sounds ("Ironfist" as in English), and an invented one by the spelling of the story's language. The model says which language each name is from, once; the answers are in the world's `lang/<code>/name_languages.json`, where the author can correct them (`"en"`, `"pt"`, `"es"`, `"fr"`, `"de"`, `"it"`, or `""` for invented).
  - A world written in Portuguese can't be translated into English yet: played in English, its names and notes stay in Portuguese.
- **The code's own lines** (the timeline, the panels, the DM's fixed answers) come from the language's pack, through `agents.say()`. No model call.

## Adding a language

1. Check the table above.
2. With llama-server running, draft the files: `python poc/lang_pack.py es "Español" "Spanish"`. It writes two files and never overwrites what is already in them:
   - `poc/lang/<code>.json`: the code's own lines, the Creator's questions, the voice, and word lists for the bubbles' effects, the music's mood, who is speaking, and the phrases that move time or introduce someone (`night_falls`, `day_breaks`, `time_skips`, `introduces`, `you`).
   - `game/lang/<code>.json`: the window's labels.
3. Have someone who speaks the language correct the draft. `python poc/lang_pack.py es --check` lists what is missing.
4. Play it: `python poc/play.py --world ashwick --lang es`.
5. Measure it. Add a column for the language to `evals/judge_lines.json`, `evals/reader_bench.py` and `evals/native_play.py`.
6. Rebuild `service.exe`.

Only `code`, `name` and `english_name` are required in a pack. Without the rest, the story is still in the language; the code's own lines stay in English, and the effects stay neutral.

Tried with Spanish on 26 Dec 2026: drafted in about two minutes, then a short session was played correctly with no change to the code. It isn't shipped, because nobody has corrected it.

## Measurements (26 Dec 2026, RTX 4060 Laptop, Qwen3.5 9B)

**The judge**, on 40 lines never used for tuning, 20 of them invented facts (`evals/judge_bench.py --set final`). The same person wrote the lines and the prompt, so real play is likely to be somewhat worse.

| | Caught | False alarms |
|---|---|---|
| Before, English (Ministral, patterns and Referee) | 9 of 20 | 0 of 20 |
| Now, English | 19 of 20 | 0 of 20 |
| Now, Portuguese | 18 of 20 | 0 of 20 |

It misses ordinary-looking items ("I take out three sticks of dynamite") and, in Portuguese, one transformation ("Eu me transformo em um gato").

**The reader** was tuned on 46 lines and checked on 24 others: about 44 and 23 in English, 41 and 23 in Portuguese (`evals/reader_bench.py`).

**Speed**, the same 16 turns played three times in each language (`evals/native_play.py`):

| | English | Portuguese |
|---|---|---|
| First words on screen | 2.34 s | 2.50 s |
| Whole turn | 5.81 s | 5.25 s |
| Words per turn | 65 | 50 |
| Decisions as expected | 46 of 48 | 45 of 48 |

**Writing**, scored blind from 1 to 5 by one reader, Claude (`evals/writing_bench.py`):

| | Score |
|---|---|
| English, Ministral 3 8B (before) | 2.2 |
| English, Qwen3.5 9B | 4.3 |
| Portuguese, Qwen3.5 9B | 4.1 |

**The voice**: speech recognition understood about 95% of the Portuguese words. It starts 1.1 s after the text (English: 0.7 s) and was never silent between sentences while a turn was being generated. Whether it sounds pleasant, or Brazilian, has not been judged by a person.

## Decisions

- **Direct writing instead of translating (26 Dec).** The first version kept the engine in English and translated every turn. Direct writing by Qwen scored higher in a blind comparison (4.2 against 3.3), and Ministral writing directly scored lowest (2.7), which is why the model changed.
- **The judge on its own.** In one call with everything else about the line, the same model caught 33 of 43 invented facts; alone, 40.
- **No penalty on repeated words.** It punishes the small words Portuguese needs ("de", "a", "o"), and invented words came out in their place.
