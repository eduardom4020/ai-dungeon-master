# Eval report: judge-off-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 22:57

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 8/10 | 80% | judged |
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
| confirm | 42 | 46 |
| invented | 0 | 0 |
| normal | 29.7 | 53 |
| recall | 5 | 5 |

Latency: 3.19s/turn mean, first token 2.96s. Fast path used on 18% of turns.

## Failures

### run 1 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "A whisper of damp shifts in the air—someone near the door sniffs sharply" implies an unexplained sensory perception without clear cause.

> Grimbold’s tankard thuds down hard enough to rattle Kael’s ale. The dwarf’s knuckles whiten around his tankard’s rim before he flexes them open. A whisper of damp shifts in the air—someone near the door sniffs sharply, then falls silent again.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "A familiar smell now, like wet stone and iron" implies an inexplicable or unexplained sensation without clear cause in a non-magical setting.

> Grimbold’s rag snags on a dried bead of liquor before he jerks it free. The leather and coin scent lingers where his hand had been. His tankard clatters against the bar, rattling Kael’s untouched ale. A draft from the open door brushes across your neck—a familiar smell now, like wet stone and iron.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.78s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 4.42s*

> The fire crackles higher now the table is closer. A draft from the open door carries in thin smoke and the smell of wet wool from someone passing by. Grimbold’s eyebrows lift just enough to check where you’re sitting—no empty seats between you and his counter.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.5s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 41w, 1.55s*

> A bead of froth clings to your lip from the sip. Grimbold’s thick fingers pause mid-wipe at the bar, watching the door over the rim of his tankard. The low hum of conversation drops slightly, though no one turns their head.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 3.03s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 40w, 6.78s*

**Grimbold Ironfist:** Grimbold Ironfist squints over his tankard, the firelight flickering in his beard. "Ain't seen any proper soldiers—just a few city watch patrolling like they’ve got all week." He leans forward slightly, voice dropping. "But word’s got out about the bounty on that blackguard from last month. If you’re askin’ ‘bout him, keep your mug clean or that’ll be your head they’re after next."

> Grimbold’s tankard thuds down hard enough to rattle Kael’s ale. The dwarf’s knuckles whiten around his tankard’s rim before he flexes them open. A whisper of damp shifts in the air—someone near the door sniffs sharply, then falls silent again.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.52s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 53w, 6.64s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge from his tankard with the hem of his apron before muttering, "Depends what ye mean by need." He jerks his thumb toward the back rooms where the regulars sit. "That one over there’s been spoutin’ about bandits at midnight like it’s a war tale—if he ain’t already drunk enough to swing his own dagger."

> Grimbold’s rag snags on a dried bead of liquor before he jerks it free. The leather and coin scent lingers where his hand had been. His tankard clatters against the bar, rattling Kael’s untouched ale. A draft from the open door brushes across your neck—a familiar smell now, like wet stone and iron.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.17s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.31s*

> The innkeeper is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.61s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 38w, 4.2s*

> The firelight flickers against the rough plank table as Kael settles there. The scent of damp wool and wood smoke lingers above the sawdust floor. Grimbold taps his mug against the counter without looking up—steady rhythm, no greeting.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 2.75s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 40w, 1.72s*

> The foamy head clings to your mug’s edge like fresh snow in winter. Grimbold’s rhythm shifts—his fist pauses mid-tap, thudding once against the bar. The fire cracks, sending a shower of sparks toward the rafters.
> 
> The door creaks open again.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='"My old friend Sergeant Hale"', fast_path=False, 0w, 2.55s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 44w, 5.39s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag that’s seen better days—slower than he likes. "Soldiers? The last lot bought all our salted pork and then left three days ago."

> Grimbold’s rag snags against his beard stubble. The mug slips from his grasp—ale spills across the counter with a wet plink, sticking to the grain of the wood. His boot presses harder into the floorboards, shadow stretching long over his face by the firelight.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.45s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 44w, 8.33s*

**Grimbold Ironfist:** Grimbold Ironfist spits a wad of tobacco into the ashes by the fire without looking up from his stool. "Depends what kind of swordwork they need—nobody’s asked for a sharp blade to open letters yet, but if you’re talkin’ about the Blacksmith’s nephew, he still owes me three bottles of cider."

> Grimbold’s rag bunches tight in his fingers, knuckles whitening where he grips it. His boot shifts forward, scuffing sawdust against the floorboards. The fire cracks, but his eyes stay fixed on yours—no answer, just the low hum of conversation beyond him fading into silence.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.33s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.05s*

> The innkeeper is Grimbold Ironfist.
