# Milestone 1, phase 3: play mode in Godot (3 Dec 2026)

**Goal** (plan, section 6, step 3):
- the chat with bubbles, sentence by sentence;
- the input, notes, `/dm`, and save and resume;
- the sentence tagging rules (delivery and emotion), with an eval set of tagged sentences from the playtests.

Panels (phase 4), genre themes (phase 5) and suggested actions (phase 6) come next.

## TL;DR

- **Each sentence is a bubble drawn from its tag.**
  - Narration: wide and neutral.
  - A character's line: a rounded bubble under their name.
  - Whisper: translucent, small, italic, revealed slowly.
  - Shout: a jagged burst, bold, larger, with a shake, revealed fast.
  - Thought: a dotted border, italic.
  - Sound: no bubble, one big word.
  - Document: a paper card.
  - `/dm` answers: a grey out-of-character card. The DM's notes on refused claims: a gold card.
  - Emotion tints the text, and fear makes it tremble.
- **One sentence reveals at a time, in arrival order**, at its delivery's pace, so how fast the model writes never shows. A click shows everything.
- **The tagger is plain rules, with no model call.** On the held-out sentences: **delivery 100%** (2/2 whispers, 1/1 shout, 2/2 documents, no false alarms); **emotion 54%** (the "always tension" baseline is 36%); **intensity within ±1, 100%**.
- **A start screen** offers "Continue (last session)" and a new game per world. A resumed session shows its recent history as bubbles at once, then play goes on.
- **Tested through the real window:**
  - 13 turns with the UI checks;
  - 3 more turns on a resumed session;
  - every check passed, and speed is unchanged (first text 5.0 s, voice 0.2 s later).
- **A bug found and fixed on the way:** the sentence splitter broke at "Dr." ("…and Dr." / "Solis' hand…"). In the old text log it went unnoticed; with a bubble per sentence it showed, and the voice paused there too. Titles before names no longer end a sentence.

## What was built

| Part | File | What it does |
|---|---|---|
| Sentence tagger | `poc/delivery.py` | Deterministic rules, one `Tagger` per message. **Delivery:** speech verbs counted only with actual speech (a door that "hisses" isn't a whisper); an announcement ("His voice drops to a whisper.") carries to the next quoted line; ALL-CAPS runs and written words make a document; onomatopoeia makes a sound; the DM's "You wonder…" makes a thought. **Emotion:** word lists with intensifiers; a line with no cue keeps the message's mood. |
| Eval set | `poc/evals/delivery_gold.jsonl`, `tag_eval.py` | 160 real sentences from the playtests, hand-labelled (delivery, emotion, intensity): 110 dev, used to tune the rules; 50 test, held out. Plus 19 written cases for the deliveries real play rarely produces, and for traps. |
| Service | `poc/service.py` | Every sentence carries `tag`; `/dm` answers carry `ooc`. `resume` (by session or `last`) sends the recent history as tagged messages. `worlds` names the last session for "Continue". |
| Bubbles | `game/bubble.gd` | Draws each delivery's shape, the emotion tint and tremble, and the reveal at the delivery's pace. `--reduced-motion` turns shakes and trembles off; `--text-speed` scales the pace. |
| Chat | `game/chat.gd` | Messages grouped by speaker, the player's lines on the right, a reveal queue (one at a time, in order), and click to show everything. |
| Client | `game/main.gd` | The start screen, the history on resume, the voice buttons in each message's header. `--demo-bubbles` (every style, no model needed). `--ui-test` checks, and a `--screenshot` at the end of an autoplay. |
| Splitter fix | `poc/agents.py` (`NarrationFilter`) | "Dr.", "Mr.", "Sgt." and other titles no longer end a sentence. All probes still pass. |

## Tests and results

### 1. The tagger (`python poc/evals/tag_eval.py --split test`)

| | Dev (110, used to tune) | **Test (50, held out)** | Baseline |
|---|---|---|---|
| Delivery accuracy | 99.1% | **100%** | 90–93% ("always normal") |
| Rare deliveries found | whispers 5/5, documents 3/3 | whispers 2/2, shout 1/1, documents 2/2 | — |
| False alarms | 1 whisper (arguable: "His voice drops." then a quote) | 0 | — |
| Emotion accuracy | 63.6% | **54%** | 36–53% ("always tension") |
| Intensity within ±1 | 96.4% | **100%** | — |
| Written cases | 19/19 | — | — |

**About the emotion score:**
- Most misses are fear vs tension and tension vs none. These are judgement calls (they're my labels), and they look alike on screen (a cool tint vs a warm one).
- If it matters in play, the plan's optional step is for the DM and NPC agents to mark emotion inline, adopted only if an eval shows it doesn't hurt the prose.

**About the labels:** I labelled the sentences myself, not a person. The file lists my conventions, and it's open for you to review.

**What real play produces:** mostly normal sentences and whispers (86 normal, 5 whisper in the 13-turn run). Shouts, sounds and thoughts are rare in this model's prose, so the written cases test them.

### 2. Every style rendered

`--demo-bubbles` draws one of each, with no model running. The screenshots were checked by eye:
- The shout burst first had its text running into the edge of an elliptical shape; it's now a spiky rectangle.
- A sound word wrapped after every letter; it no longer wraps.
- The "show everything" click left one sentence half shown, because finishing the current bubble started the next one; the queue is now emptied first.

### 3. Through the real window (13 turns, `--ui-test`, sci-fi world)

| Check | Result |
|---|---|
| One bubble per sentence | 13/13 |
| Never more than one sentence revealing at once | 13/13 |
| Every bubble fully revealed by the end of the turn | 13/13 |
| A click shows everything at once (tested mid-turn, every 3rd turn) | 3/3 |
| A `/dm` answer is drawn as an out-of-character card | 1/1 (5 sentences) |
| First text / voice after it / full turn, median | 5.0 s / 0.2 s / 12.8 s (the foundation phase: 4.9 s / 0.7 s / 9.4 s) |

The full turn is longer here because the turns in this run had more NPC lines (8 of 11), not because of the UI.

### 4. Save and resume (`--resume=last`)

- The last session reopened, and 15 history items were drawn at once.
- 3 new turns played on top, with every check passing.
- The session file and the "last session" marker stayed the same session.

## Known gaps

- **History can't tell which old turns were `/dm` questions.** The game stores the question without its `/dm` prefix, so resumed history shows those answers in the normal style. Live `/dm` answers are marked.
- **The turn's mood isn't used by the tagger yet.** The Referee's outcome isn't sent to the service until the turn ends; the tagger supports it (`mood`) for when it is.
- **Settings are command-line flags for now:** `--reduced-motion`, `--text-speed`. The settings panel comes with the panels (phase 4).
- **Fonts and colours are the defaults.** Genre fonts, reveal effects (typewriter, subtitles, ink) and bubble art come in phase 5.
