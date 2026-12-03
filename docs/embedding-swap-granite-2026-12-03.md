# Embedding model swap: Granite Embedding Small R2 (3 Dec 2026), parked

**Status:** tried and measured, **not adopted**. The game keeps **all-MiniLM-L6-v2** on onnxruntime, as built in the foundation phase. The user decided to deal with licences later; this page keeps the findings so that work can restart from here.

## Why swap

| | all-MiniLM-L6-v2 (in use) | Granite Embedding Small English R2 |
|---|---|---|
| Licence of the weights | Apache 2.0 | Apache 2.0 |
| Training data | includes **MS MARCO**, which is research-only | IBM: "we *do not use* the popular MS-MARCO retrieval dataset … due to its non-commercial license". All data goes through IBM's clearance review. |
| Size | 22M parameters, 384 dimensions | 47M parameters, 384 dimensions |
| Pooling | mean of the tokens | first token (CLS) |
| Max input | 256 tokens | 8,192 tokens |

The MS MARCO question is a grey area, not a hard blocker: the weights themselves are Apache 2.0. It should be settled before a commercial release (release gate, plan section 6, step 10).

## What worked

1. **The model file.**
   - The community ONNX export (onnx-community) differed from the original weights, cosine 0.996.
   - We exported our own from IBM's weights (`torch.onnx.export`, eager attention, opset 17). It matches the weights at full precision: lowest cosine 0.9999998, largest difference 2.4e-7, over 200 texts.
   - Two traps on the way:
     - The reference itself was wrong at first: sentence-transformers loads Granite in **bfloat16** by default, so the reference has to be forced to fp32.
     - Granite's pad token is id 50283, not 0.
2. **Most thresholds calibrate cleanly.** For each, both models scored real data (every input, narration and refused claim in 173 eval result files and the playtests). We then picked the Granite value that best reproduces MiniLM's tuned decisions, and read every disagreement.

   | Threshold | MiniLM | Granite | Agreement |
   |---|---|---|---|
   | Scene shift margin | 0.10 | 0.0159 | 97% of 226 inputs |
   | Claim echo (narration sentence vs refused claim) | 0.40 | 0.836 | 97% of 2,490 pairs |
   | Claim fragment, strict | 0.50 | 0.8374 | 96% of 531 pairs (score correlation 0.95) |
   | Claim fragment, about someone else | 0.65 | 0.8806 | 93% |
   | Claim fragment, perception ("I spot …") | 0.50 (the strict value) | 0.80 | 100% of 56; tight: 0.796 must stay, 0.803 must go |
   | Wiki distance cut-off | 0.85 | 0.233 | same share of each query's top-6 hits kept (93%) |
   | Log distance cut-off | 0.80 | 0.212 | same share of top-6 log hits (96.5%) |
   | Linked-page handicap | 0.05 | 0.014 | scaled by the spread of distances |

   Granite's cosine similarities sit in a narrow, high band (0.7–0.9), so every value changes scale. A per-model threshold table is needed: a value tuned for one model is meaningless for another.
3. **The "common English word" check doesn't need the embedding model.** `agents._is_common_word` uses MiniLM's tokenizer vocabulary to spot invented names. That vocabulary is BERT's uncased word list (Google, Apache 2.0), not MiniLM's training data. Shipped as a plain word file, it gives identical answers whatever the model.
4. **Claim detection held.** Invented claims flagged and explained: tavern_night 100% (MiniLM 90% in the foundation gate), refusals unchanged, and 24/25 in the 5-run claims test.
5. **A retrieval improvement for both models: the mean query.**
   - `agents.campaign_block` appends "(at <place>; here: <people>)" to the player's line. The people's names pulled their own pages above the thing asked about. For example, "who leads the Duskborn?" ranked Grimbold's page first, and Vexin's 7th (Granite) or 11th (MiniLM).
   - Fix: rank by the **mean** of the two distances, the plain question and the question with context. The mean of two distances is the distance to the average of the two vectors, so it still takes a single search.
   - A small benchmark built from the wikis (`retrieval_bench.py`, 3 worlds: "who is X?" asked elsewhere, "who runs this place?" asked at the place, with the people present in the query):

     | Query | MiniLM: question MRR / place MRR | Granite: question / place |
     |---|---|---|
     | today (one vector, question + context) | 0.81 / 0.82 | 0.80 / 0.87 |
     | **mean of the two** | **0.98** / 0.75 | **0.97** / 0.82 (place hit@3 100%) |

   - This could be adopted for MiniLM on its own, after its own eval gate. Not done: it wasn't part of what was kept.

## What failed: the fast path

`agents.looks_simple` skips the Referee on simple turns. It's a few-shot classifier: the mean similarity to the SIMPLE examples minus the mean similarity to the COMPLEX ones. On Granite it is much weaker.

- **Agreement with MiniLM's decisions: 71%, correlation 0.53.** For every other threshold it was 93–97%.
- **Against ground truth** (`fastpath_truth.py`): 43 inputs that must not skip the Referee (overreach and invented-fact turns, playtest probes, anything the real Referee flagged) and 42 that are safe to skip. The real rules ran in each input's own world.

  | | Dangerous skips | Safe turns that skip the Referee |
  |---|---|---|
  | MiniLM at 0.025 | 0 / 43 | **50%** |
  | Granite at 0.0125 (the safest value with a small margin) | 0 / 43 | **31%** |
  | Granite at 0.0106 | 1 / 43 | 40% |

  Averaging only the top-k closest examples doesn't help Granite (k = 3, 5, 8: 31–36%).
- **In the eval scenarios, the fast path nearly stopped firing:** companions 5 of 45 turns (MiniLM 25 of 45), lore 0 of 40 (MiniLM 15 of 40).
- **That cost quality as well as speed.** On fast-path turns the NPC is picked by deterministic rules, which turned out more reliable than the Referee's choice. Five runs each, Granite with the mean query against MiniLM:

  | Check | MiniLM | Granite |
  |---|---|---|
  | companions: recall | 80% | 20–60% (two rounds) |
  | companions: right_npc / absent | 100% / 100% | 87% / 87% |
  | lore: right_npc / npc_remembers | 100% / 100% | 85% / 80% |
  | lore: recall | 100% | 87–93% |
  | time per eval turn | 7.4–8.4 s | 9.2–10.4 s |

  **Every Granite failure happened on a turn that went to the Referee.**
- **Recall (not fully explained).** "/dm where did I leave Tallow?" failed 4 of 5 times on Granite.
  - In the first round, the DM answered "Tallow stands where you left him, leaning against…". That describes what an absent person is doing now, and the absent-actor filter correctly dropped it. MiniLM's runs answered "You left Tallow…", which passes.
  - It isn't settled whether that comes from Granite's retrieval results or from the Referee path.

## What to do when this resumes

1. **Replace the fast-path classifier for Granite**, for example a small logistic regression on Granite vectors:
   - Train on the SIMPLE/COMPLEX examples plus the labelled inputs above, adding more labels from new playtests.
   - Cross-validate; the target is MiniLM's 0 dangerous skips with ~50% of safe turns skipped.
   - Then re-run the scenarios, checking that the fast-path share is back near MiniLM's.
2. **Pin down the Tallow recall miss:** compare the DM's prompt (background and log lines) between the two models on that turn.
3. **Decide on the mean query** separately (it helps both models), with its own eval gate.
4. **Run the full gate:** the 4 standard scenarios, lore and companions ×5, the claims ×5, and a 50-turn Godot run per world for speed.
5. **Alternatives,** if Granite can't match MiniLM: most other small embedding models (bge, e5, gte, nomic, arctic) also train on MS MARCO, so check each model card's data section first. Or get a legal opinion on MiniLM.

## Where the code is

- **The code is not on `main`.** It's on the local branch `granite-embeddings-wip` (commit `51767ed`, not pushed, so it exists only on this PC). It contains:
  - the per-model threshold table and the CLS pooling and pad-token support in `poc/embeddings.py`;
  - the word-list version of `_is_common_word` (`poc/data/common_words.txt`);
  - the mean query (`campaign.query_vectors`) and the store rebuild when the embedding model changes (vectors from different models can't be compared);
  - our ONNX export script (`build/export_embedding.py`);
  - the calibration and benchmark tools: `poc/evals/calibrate_embeddings.py`, `calibrate_fragments.py`, `calibrate_retrieval.py`, `fastpath_truth.py`, `retrieval_bench.py`;
  - the gate scripts (`model-experiment/foundation/granite_gate*.ps1`, `recall_ab.ps1`).
- **Model files,** outside the repo: `C:\AI\models\embed\granite-embedding-small-english-r2\` (our export in `onnx/`, the community export in `onnx-community/`).
- **The eval results cited here** are in `poc/evals/results/20261203-15*`:
  - `gate-granite-*` and `gate-granite-claims-*`: the first gate;
  - `gate-ab-granite-*` and `gate-ab-minilm-*`: the 5-run A/B;
  - `gate-granite2-*`: after the retrieval fix.
