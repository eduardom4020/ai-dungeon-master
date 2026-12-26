# Playing in any language without a translator

26 December 2026. Decision (the user): on the `multilingual-and-judge` branch, drop the translation layer. The model reads and writes the language the session starts in, and nothing in the code forces English.

## 1. Can a model write the story directly?

Yes, but not equally well. 13 real DM and NPC prompts from an Ashwick session, each answered in Brazilian Portuguese (`evals/native_lang_bench.py`). The texts were shuffled and scored from 1 to 5 before looking at which model wrote them. There was one reader (Claude), so this ranks the options; it isn't a precise measurement.

| | Score | Time per text | GPU memory in use |
|---|---|---|---|
| **Qwen3.5 9B (Q4_K_M), direct** | **4.23** | 2.9 s | 6.5 GB |
| Gemma 4 E4B (QAT Q4_0), direct | 3.77 | 1.2 s | 4.2 GB |
| Ministral 3 8B, English then `language.py` | 3.31 | 2.1 s + 2.1 s | 6.4 GB |
| Ministral 3 8B, direct | 2.69 | 3.1 s | 6.4 GB |

- Ministral invents words and breaks agreement when it writes Portuguese itself ("bigornal", "críe").
- Gemma answered 2 of the 13 partly in English.
- Qwen likes to mark speech with dashes. The code reads double quotes, so the prompt has to ask for them.

## 2. Can a model replace the English patterns?

`reader.py`: one call per turn reads the player's line. `evals/reader_bench.py`: 46 lines that the patterns once got wrong, in English and Portuguese. First draft of the prompt:

| | English | Portuguese | Time per line |
|---|---|---|---|
| Qwen3.5 9B | 37 of 46 | 39 of 46 | 2.3 s |
| Ministral 3 8B | 36 of 46 | 37 of 46 | 3.0 s |

It reads both languages equally well, which is the point. It isn't good enough yet. Qwen's misses are mostly of two kinds:

- **Time** (5 of 10 right): a time that is only spoken about, and "until dawn" read as the next day. Code can reject the first, because the whole line is speech.
- **Yes and no** (missed "ok, do it" and "No, never mind"): these only matter after the DM has asked something, so the prompt should say what was asked.

## 3. What else forces English

- **The embedding model** (all-MiniLM-L6-v2) finds wiki pages for a line and drops narration that repeats a refused claim. A multilingual one is needed; `granite-embedding-97m-multilingual-r2` is Apache 2.0, which would also settle the open MiniLM licence question. Every threshold has to be tuned again. Not tested yet.
- **The narration checks**: absent characters acting, what counts as a thing, time passing.
- **The text the code writes itself**: timeline lines, the DM's fixed answers, the clock.
- **The prompts** that say "plain, contemporary English".
- **The voice** speaks English only.
