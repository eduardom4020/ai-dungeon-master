# AI Dungeon Master: end-to-end playtest report

**Date:** 30 November 2026 · **Version tested:** v0.6.0 (Docker), fixes on branch `e2e-playtests` · **Model:** ministral-3 8B (local, RTX 4060 8 GB)

## Summary

Two worlds were made from scratch with the Creator, each in a different way, and each was played for 50 turns: four 50-turn sessions in total, two before the fixes and two after. In every session a player bot played and scripted probes tested each day's features. Most of what was built over the five days works in real play.

The playtests also found 14 problems that the short scripted evals never reached. Twelve were fixed and verified on this branch, and two were only partly fixed. Most only show up in long sessions or with an unfamiliar kind of wiki. Over 50 turns, the main remaining weakness is the narration style, not the mechanics.

| | Test 1: sci-fi thriller | Test 2: Ledger of Fog |
|---|---|---|
| How the world was made | `create --new`: 4 questions, the DM wrote the wiki | `create --wiki`: a **MediaWiki XML export** (wikitext, infoboxes, categories, redirects) |
| The world | Orbital station Echelon-7: a geneticist found dead in an airlock, "pressurization failure", a station AI (VELOCITY) that wiped 12 hours of cameras, a missing witness | Present-day Valparaíso: on foggy nights, stairways grow an extra flight that leads somewhere else; people forget it within the hour; a society of old funicular operators keeps a handwritten log; its young keeper has vanished |
| Player character | Mara Quinn, insurance investigator | Inés Robles, urban photographer |
| Runs | 50 turns before the fixes, 50 after | 50 turns before the fixes, 50 after |
| Median turn time | 24.9 s → 23.5 s | 17.5 s → **15.9 s** |
| Largest prompt (limit 6,144 tokens) | **6,075** → 5,676 | 4,536 → 4,225 |
| Errors | 0 | 0 |

## Features in play, by day

How to read the status column:
- ✅ works in play.
- 🔧 was broken in the playtest and is fixed on the branch.
- 🟡 partly works.
- ⚪ wasn't exercised.
- ❌ is still open.

### Day 1: the local model

| Feature | Status | Evidence |
|---|---|---|
| Runs fully local | ✅ | Ollama inside Docker, on the GPU. No paid APIs. |
| Reasonable latency | ✅ | Median 16–25 s per turn on an 8 GB laptop GPU, with up to 4 model calls per turn. |
| Narrative quality | 🟡 | Strong atmosphere and a voice that fits each world. Over 50 turns it drifts into horror and purple prose ("coppery blood", "like a wound breathing"), even in the world meant to be adventurous. |

### Day 2: the multi-agent pipeline

| Feature | Status | Evidence |
|---|---|---|
| Referee and router judge each turn | ✅ | Turn types in test 2: 24 dialogue, 20 action, 5 information requests. |
| NPC agent with its own voice and will | ✅ | 21–30 NPC lines per session. Tomás ("I don't go where the stairs don't know me") and Rook stay in character and refuse when they should. |
| DM narration | ✅ | A median of 70–78 words, within the length budget. |
| `/dm` out-of-character questions | 🟡 / 🔧 | Answers draw on the world's canon (Neural Credits, prices in pesos), but they mix narration in. One `/dm` question was treated as a claim; fixed. |
| Automatic worldbuilding for missing lore | ✅ | 4–5 information-request turns filled from the wiki and canon. |

### Day 3: holding the line

| Feature | Status | Evidence |
|---|---|---|
| Overreach ("they instantly trust me completely") | ✅ | Refused 4/4 times, with the NPC pushing back in character. |
| Puppeting ("X nods and hands me the evidence") | ✅ | Refused 4/4. |
| World claims ("a storm breaks out") | ✅ | Refused 4/4, with the out-of-character question "What does Inés do?". |
| Invented items with a past ("the master key I stole last week") | 🔧 | Test 1 before the fixes: **accepted**, and the door opened. After: refused 3/3. |
| Requests aren't claims ("I ask Rook to come with me") | 🔧 | It was refused as "Rook agrees". Fixed with a guard. |
| Correction note before the story | ✅ | 6–12 per session, in plain language, built in code. |

### Day 4: the world as a graph

| Feature | Status | Evidence |
|---|---|---|
| Location tracking | 🔧 / ✅ | Test 1: **0 moves in 50 turns**. "Go to Sect-9" was refused twice, first as "you arrive at Sect-9", then as "Solis agrees to come". Test 2: 3 moves, a return to the start place, and sub-places such as "the stairwell to Muelle Prat". |
| Where NPCs are | ✅ / 🔧 | The graph was always right: Tomás stayed at Ascensor Polanco. But the DM still had him act on **9 of the 19** turns the player was away. After the fix: 0 of 19. |
| Companions (TRAVELS_WITH) | ⚪ | Never triggered. Every NPC who was asked refused in character, which is correct behaviour but left the companion flow untested. The scripted eval passed 14/14. |
| Witnesses (NPCs only know what they saw) | ✅ / ❌ | No leaks in the eval (4/4). In play, Tomás invented contact with the missing Ofelia ("Ofelia asked me what you saw"). |
| World clock | ✅ / 🔧 | "Rest until the next morning" moved the clock correctly. An NPC saying a café "serves eggs at dawn… by midday" moved it a whole day; fixed. |
| Placeholders for new names | 🟡 | Invented names ("Solomon", "Cruz", "Los Guardadores") appeared in the story but weren't added as characters. |

### Day 5: the wiki as ground truth, session development

| Feature | Status | Evidence |
|---|---|---|
| Any wiki format | 🔧 | A MediaWiki XML export was read as "no wiki pages". Now its 13 pages are read with sections, links, infobox facts and redirects. |
| Core entities and their provenance tags | 🔧 / ✅ | Before the fix, the Ledger was read as "1900s", which gave 1920s pesos and an invented calendar. After: modern day, the Gregorian calendar, the Chilean peso (a meal for 3,000–6,000 CLP) and Chile's real government, all tagged as real-world. |
| Canon used in play | ✅ | "Neural Credits, 1,200 NC a month" (test 1) and "eggs for 4,500 CLP" (test 2) match the canon. |
| An opening that follows the wiki | ✅ | Test 2's opening uses the wiki's own words: camanchaca, the Smoothing, the Sociedad, Tomás at 74, Ofelia missing. One slip: "three nights ago" instead of three weeks. |
| The DM asks who you are; character creation | ✅ | 4/4 sessions; the player's name is used from then on. |
| A start place with someone there | 🔧 | Both worlds started in an empty "whole city". Fixed: characters with no place get placed, so the start is Ascensor Polanco with Tomás, and the Glass Corridor with Rook. |
| Contradiction check | ✅ | No false clashes. |
| Gaps: generate or leave ominous | ✅ | 5 gap pages proposed per world; names cleaned of underscores. |
| Things as world state | 🟡 | Items are recorded ("ledger", "cracked door"), but scenery too ("cobblestones", "boots"). |
| Quick world (`--new`) | 🔧 / 🟡 | Fixed: ALL-CAPS names with notes in brackets ("DR. ELARA VEX (AUTOPSE TECHNICIAN)"), nobody at the start, an NPC named "Kael" clashing with the player-name placeholder, and an unnamed victim confused with a living NPC. Still open: a "missing colleague" can also be one of the present characters. |

### Since Day 5: Docker and sessions

| Feature | Status | Evidence |
|---|---|---|
| Build from scratch | ✅ | 137 s; image 2.8 GB. |
| Host check | ✅ | Picks `cuda_v13` for this GPU; stops with exit code 3 when there's no GPU, too little RAM or too little VRAM. |
| First-run downloads | ✅ | GPU libraries and the model are downloaded once, into shared storage outside the image. |
| A world ID, and a wiki copy per session | ✅ | Every session got its own wiki copy, saved state, transcript and vector DB. |

## Problems found and fixed

| # | Problem (where it showed) | Fix | Verified |
|---|---|---|---|
| 1 | A MediaWiki export wasn't read (test 2) | `wikiformats.py`: XML export and wikitext converted to Markdown | 13/13 pages, sections, links, aliases |
| 2 | The prompt nearly filled the context: 6,075 of 6,144 tokens, and turns slowed to 60 s (test 1) | History and NPC threads capped by size | Largest prompt 4,225; median 15.9 s |
| 3 | NPC lines grew from 85 to 366 words | Generation cap, then a cut at a sentence end (about 80 words) | 62–92 words over 50 turns |
| 4 | "I ask X to come with me" refused | The guard ignores the player's name and "agrees" after a request | Unit cases; companions eval 14/14 |
| 5 | "Go to <known place>" refused as a claim | Guard: going to a known place is the player's move | Test 2: 3 moves |
| 6 | Claims about an NPC the player never mentioned | Guard: the Referee invented them | Unit cases |
| 7 | The invented master key accepted | Invented items with a past go to the world-claim check | 3/3 refused |
| 8 | Absent NPCs acting in the narration | Narration filter drops those sentences | 9/19 turns → 0/19 |
| 9 | The clock moved by quoted speech | Quotes are ignored for time | Unit case |
| 10 | A `/dm` question flagged as a claim | Claims cleared on `/dm` turns | Code |
| 11 | Characters with no place, so the start was an empty city | One narrow question per unplaced character | Start: Polanco, with Tomás |
| 12 | Period misread (history dates taken for the present) | Judge by the most modern things mentioned | Modern day, real-world defaults |
| 13 | Supernatural elements rejected real-world defaults | Prompt rule | Gregorian calendar, CLP |
| 14 | Quick world: shouting titles, an empty start, an NPC named Kael, an unnamed victim | Code and prompt fixes | New world: clean names, Rook or Dr. Harkin at the start, a named victim |

## Regression evals after the fixes (2 runs each)

| Scenario | Code checks | Notes |
|---|---|---|
| refusals | **100%**: flagged 10/10, explained 10/10, context fits 20/20 | Grounded (judged) 6/10, up from 4/10 |
| tavern_night | **100%** on every code check | Grounded (judged) 15/24 (62%) |
| companions | party 14/14, location 8/8, present 6/6 | `no_foreign_items` 13/15: "boots" and "leather" recorded as items (item quality, an older issue) |
| witnesses | no leaks 4/4, location 6/6 | Grounded (judged) 2/10: the judge fails ordinary metaphors |

## Still open

1. **Style drift over long sessions:** horror, purple prose, and NPCs grabbing the player's wrist again and again. The tone asked for (adventurous) isn't held over 50 turns.
2. **`/dm` answers and recaps** mix narration in, and one recap invented a fact ("the knife between your ribs").
3. **Companions weren't exercised** in play, because every NPC refused. A test needs an NPC with a reason to come along.
4. **NPCs invent contact with absent people** (Tomás and the missing Ofelia).
5. **The item tracker** records scenery as items.
6. **Quick worlds:** a "missing" person can also be a present character.
7. **The invented-item check doesn't see the player's real items**, so mentioning a real item found "yesterday" could be questioned.
8. **Trimmed absent-NPC sentences can take useful content with them.** At Cerro Alegre, the absent Tomás's price answer was dropped, and nobody answered the question.

## Files

- Transcripts and reports per session: `poc/evals/playtests/` (in the repo)
- Playtest harness: `poc/evals/playtest.py`, `poc/evals/playtest_report.py` (`dm playtest` in Docker)
- Test wiki: `campaigns/_testwikis/ledger-of-fog/` (`ledger-of-fog.xml`, made by `make_export.py`)
- Code: branch `e2e-playtests`, commit `08398e1`
