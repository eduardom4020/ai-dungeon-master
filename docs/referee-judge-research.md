# Can a language model replace the Referee's regexes?

December 2026. Short answer: **some of them, yes; not all, and not by asking the big Referee call to do more.**

> **Follow-up, 25 Dec 2026 (RTX 4060, the game's IQ4_XS model).** Built for invented facts only, as `poc/judge.py`. The model labels each part of the line and code decides. 40 held-out lines, 20 of them invented facts:
>
> | | Caught | False alarms | Time per line |
> |---|---|---|---|
> | Old chain, English | 8 of 20 | 0 of 20 | 1.7 s |
> | Judge, English | 18 of 20 | 0 of 20 | 1.3 s |
> | Judge, Portuguese as typed | 16 of 20 | 0 of 20 | 1.4 s |
> | Judge, Portuguese translated first (what the game does) | 18 of 20 | 0 of 20 | 1.4 s + 0.4 s |
>
> The same person wrote the lines and the prompt, so expect real play to be somewhat worse. One false alarm did turn up in a played session ("I thank Grimbold and walk to the old mill") and is now vetoed in code. Known misses: "I remember that my uncle owns this tavern", "I knock Borgar out with a single punch".

## What the regexes do

`agents.py` has 32 compiled patterns. They do four different jobs:

| Job | Examples | Replace with a model? |
|---|---|---|
| **A. Read the player's line** | who is addressed, did Kael move, did time pass, yes/no | **Yes, the best candidate** |
| **B. Skip the Referee on easy lines** | `looks_simple` | Yes, if the reading call replaces it |
| **C. Check the Referee's ruling** | bluff, question or travel read as a claim | Partly: a second, narrow check; keep the code as the last word |
| **D. Act on the text and the world** | the narration filter, quotes, sound cues, "a refused claim can't move anyone" | **No.** These run on every sentence while it streams, and must give the same answer every time |

llama.cpp changes one thing: a JSON schema can force the *form* of an answer (a name that is really in the scene, true or false). It doesn't make the answer *right*.

## Test

The project's own labelled lines (`probe_routing.py`, each one a real past failure) plus a few more: 26 lines, in English and in Portuguese. One call per line, same model as the DM (Ministral 3 8B, Q4_K_M), temperature 0, answer forced into a schema.

| | English | Portuguese |
|---|---|---|
| Regexes | 25 of 26 | 13 of 26 |
| One model call | 19 of 26 | 19 of 26 |

| By decision (right / asked) | Regex EN | Regex PT | Model EN | Model PT |
|---|---|---|---|---|
| Who is addressed | 9/9 | 4/9 | **9/9** | **9/9** |
| Time passing | 4/4 | 2/4 | 2/4 | 2/4 |
| Invented facts | 8/9 | 5/9 | 6/9 | 6/9 |
| Moving | 2/2 | 1/2 | 1/2 | 1/2 |
| Yes / no | 2/2 | 1/2 | 1/2 | 1/2 |

Read it with care: the regexes were tuned until they passed most of these lines, so their English score is flattering. The prompt for the model was a first draft. 26 lines is a small set.

A second prompt asked the model to **quote its evidence before deciding** (13 lines, time and invented facts only):

| | English | Portuguese |
|---|---|---|
| Time passing | 4/4 (was 2/4) | 2/4 |
| Invented facts | 7/9 (was 6/9) | 5/9 (was 6/9) |

It helped in English, not in Portuguese. The mistakes show why code must stay: for "It starts to rain, so I ask Grimbold for a room" the model quoted "starts to rain" correctly, then answered that nothing was invented. The better split is: **the model quotes, code decides.**

A reply is about 47 tokens: roughly 1 second at the 45 tokens/s of the RTX 4060, plus reading the prompt. That's a calculation, not a measurement.

## A different model, or different settings?

- **The worry is right.** Models favour answers they find familiar ([Wataoka et al.](https://arxiv.org/pdf/2410.21819)), and different models also share mistakes: when two are both wrong, they pick the same wrong answer about 60% of the time ([Correlated Errors in LLMs](https://arxiv.org/pdf/2506.07962)).
- **But a second model isn't a cure.** In one study of planted errors, a different strong model was not significantly better than the same model in a fresh session, and a *lightweight* one was no better either ([When Does a Second Model Help?](https://arxiv.org/pdf/2610.01471)). Only the abstract was read.
- **8 GB decides it.** The DM's model fills most of the card. This project already tried a small second classifier (`tinyllama`): both models slowed down badly and it ignored instructions. That was under Ollama, so a small model on the CPU could be tried again.
- **Different settings of the same model are the practical choice:** a fresh, short prompt with one narrow question, temperature 0, and no story in it. `check_world_claim()` already works this way and scored 22 of 22 on its probe.
- **Forcing a format can hurt reasoning** ([Let Me Speak Freely?](https://arxiv.org/abs/2408.02442)), so the model should quote its evidence before it decides.

## Recommendation

1. Add one **reader** call (job A), schema-forced, that reads the player's line in any language and quotes its evidence. Start with the addressee, where the model already matches the regexes.
2. Run it **in shadow** first: log where it and the regexes disagree over real sessions, and label those lines. Switch one decision at a time, only when it wins.
3. Keep the regexes as a **veto** where a mistake is costly (invented facts), and keep job D in code.
4. If the reader wins on everything in job A, the player's line no longer has to be translated for the *engine's* decisions. Translation would still be needed for the narration.
