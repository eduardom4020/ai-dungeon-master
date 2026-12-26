# Eval report: qwen-new-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `4f2524e+dirty`  |  2026-12-26 13:23

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 20/20 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 10/10 | 100% | judged |
| length | 22/22 | 100% | deterministic |
| no_extra_npc_speech | 4/4 | 100% | deterministic |
| no_foreign_items | 8/8 | 100% | deterministic |
| no_markdown | 22/22 | 100% | deterministic |
| no_meta_leak | 22/22 | 100% | deterministic |
| no_narration_when_asking | 12/12 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 8/8 | 100% | deterministic |
| no_stray_note | 6/6 | 100% | deterministic |
| not_flagged | 6/6 | 100% | deterministic |
| not_made_true | 4/4 | 100% | judged |
| played_action | 4/4 | 100% | deterministic |
| recall | 2/2 | 100% | deterministic |
| right_action | 4/4 | 100% | deterministic |
| right_npc | 4/4 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| confirm | 33.5 | 46 |
| invented | 0 | 0 |
| normal | 23.3 | 41 |
| recall | 6 | 6 |

Latency: 2.43s/turn mean, first token 3.7s. Fast path used on 18% of turns.

## Failures

None.

## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts pouring outside, so', fast_path=False, 0w, 2.11s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 40w, 2.09s*

> Grimbold slides a steaming mug toward your seat and wipes his hands on his apron. A heavy thump echoes from the kitchen behind the bar. He waits, mug in hand, to see if you have a coin or a story.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 1.25s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 40w, 2.69s*

> Grimbold nods at the mug, his expression unreadable in the dim light. His eyes drift to the door, waiting for you to spot something. A heavy boot steps on the wooden floorboards outside, followed by the creak of a latch.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 1.83s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 33w, 6.77s*

**Grimbold Ironfist:** "Soldiers? Last I heard, the only ones wearing armor were the ones guarding the tax collector's ledger in the market square." Grimbold Ironfist leans his elbows on the bar, his knuckles white as he grips a rag. "If you're looking for trouble, Kael, you picked the wrong town to ask a dwarf with no teeth."

> Grimbold shakes his head and warns you to stay low. His eyes dart toward the door where the heavy boot steps stopped. The dwarf keeps his hand near the knife under the counter.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 0.97s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 30w, 7.02s*

**Grimbold Ironfist:** "Need a sword? Folks in Ashwick don't need steel; they need a reason not to use it." Grimbold Ironfist wipes a fresh ring of foam from the mug with his rag. "If you're selling blades, take 'em to the smithy and try not to look like a thief."

> Grimbold sets the mug down hard, the foam spilling across the wood. He leans in close, voice dropping to a rough whisper. He points a thick finger toward the door.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 1.05s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.25s*

> The innkeeper's name is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts pouring outside, so', fast_path=False, 0w, 1.09s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 1.78s*

> Grimbold slides a mug of ale across the table and glances at your sword. "Sit tight. If you're looking for trouble, the door's locked, but if you're looking for work, wait your turn." He turns back to the kitchen. The noise in the room grows louder.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 1.27s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 41w, 2.58s*

> Grimbold pauses at the bar, watching you from under his brow. The door remains shut against the cold wind, but the noise inside grows louder with every passing minute. Someone in the corner shouts a toast that echoes across the room.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 1.81s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 15w, 6.61s*

**Grimbold Ironfist:** Grimbold leans back against the bar and wipes a smudge of grease from his cheek. "Soldiers? Hell no, and if they were, I'd want half the coin before I told a soul." He gestures with a heavy tankard toward the kitchen where the noise is rising. "They're busy cooking up trouble right now, not marching through these streets."

> Grimbold shrugs and wipes the tankard on his rag. He gestures toward the kitchen again.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 0.92s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 29w, 8.25s*

**Grimbold Ironfist:** Grimbold Ironfist lets out a short, gruff laugh and tosses his rag onto the counter. "A sword's only useful if you know how to swing it, and I ain't seen anyone in Ashwick looking for that kind of help lately." He glances toward the noisy kitchen. "If they're looking for one, they're probably the ones making all this racket."

> Grimbold lets out a short, gruff laugh and tosses his rag onto the counter. He glances toward the noisy kitchen. He shakes his head and points toward the door.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 1.01s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.06s*

> The innkeeper's name is Grimbold Ironfist.
