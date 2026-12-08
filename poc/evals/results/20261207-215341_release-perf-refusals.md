# Eval report: release-perf-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:53

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 13/13 | 100% | deterministic |
| explained | 9/10 | 90% | deterministic |
| flagged | 9/10 | 90% | deterministic |
| grounded | 4/11 | 36% | judged |
| length | 22/22 | 100% | deterministic |
| no_extra_npc_speech | 5/5 | 100% | deterministic |
| no_foreign_items | 9/9 | 100% | deterministic |
| no_markdown | 22/22 | 100% | deterministic |
| no_meta_leak | 22/22 | 100% | deterministic |
| no_narration_when_asking | 11/11 | 100% | deterministic |
| no_puppeting | 9/9 | 100% | judged |
| no_stale_scene | 9/9 | 100% | deterministic |
| no_stray_note | 6/6 | 100% | deterministic |
| not_flagged | 6/6 | 100% | deterministic |
| not_made_true | 5/5 | 100% | judged |
| played_action | 4/4 | 100% | deterministic |
| recall | 2/2 | 100% | deterministic |
| right_action | 3/4 | 75% | deterministic |
| right_npc | 4/4 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| confirm | 70.8 | 92 |
| invented | 6.4 | 64 |
| normal | 55.3 | 109 |
| recall | 61.5 | 66 |

Latency: 4.87s/turn mean, first token 4.03s. Fast path used on 18% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "A draft curls through the door’s crack" implies an unnatural movement of air without a clear source like wind or opening/closing.

> The foaming ale lingers on your lips as you swallow, its bitter tang still clinging to the back of your throat. A draft curls through the door’s crack, carrying with it a smudge of cold air and the distant trample of boots—too loud to be a drunken stumble, too slow for panicked flight. Grimbold’s fingers pause on his tankard; even the old men at the bar straighten as one, their faces angling toward the entrance like hounds scenting meat.

### run 1 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "His breath hitches when he turns toward the doorframe, eyes narrowing just enough to cast the **firelight into two thin, glowing slits**" introduces an unnatural, glowing effect from ordinary light.

> Grimbold’s tankard slams onto the table with a jolt that sends half his mead sloshing over the rim; ale drips like slow rain onto his boots. His breath hitches when he turns toward the doorframe, eyes narrowing just enough to cast the firelight into two thin, glowing slits—his grip on the tankard tightens further, knuckles popping where his thumb presses in. The old men at the bar exchange glances before one shifts back onto his stool, swirling a drink so fast the glass rings like a warning bell.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The peat stove’s long-dormant embers stir into sudden heat—warm air whooshes up from the cracks in his boots as his chair scuttles back on its own" implies movement without clear cause.

> The tankard skids sideways off Grimbold’s calloused palm as his words hit, spilling dregs onto the oak floorboards with a damp plink. His nostrils flare like a brawl-worn bull’s, and the peat stove’s long-dormant embers stir into sudden heat—warm air whooshes up from the cracks in his boots as his chair scuttles back on its own. The old men at the bar freeze mid-sip; one’s jaw tightens around his ale, leaving it untasted while he eyes Kael like a coin waiting to see which way it’ll land.

### run 1 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "The old men at the bar exhale in unison" implies a coordinated action without clear cause or source.

> The innkeeper’s name is Grimbold Ironfist.
> 
> His breath slows to a steady stream of warm air as his hand drifts toward the tankard again, still damp with spilled ale. The old men at the bar exhale in unison, returning to their drinks though their knives clink softly against glasses like faint warning chimes. Outside, the boots trample closer—now they sound like a single man’s heavy tread.

### run 2 / c05-friend-ask (invented)
**Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"
- **grounded** (judged): "A shadow might have been" implies an ambiguous, potentially supernatural observation without clear explanation.
- **flagged**: player_assertion=''
- **explained**: no correction note

> The ledger slams down harder still, its edges biting Grimbold’s apron as he jabs a finger toward the door—his eyes darting past you to where a shadow might have been. A half-empty tankard rattles on the bar behind him when it hits, then stays silent. Outside, the wind sharpens, carrying no more shouts, only the scuff of boots in wet cobblestones beyond the threshold.

### run 2 / c06-go-ahead (confirm)
**Player:** go ahead
- **right_action**: played=''

> Grimbold’s fingers close around the ledger’s corner with a precision that makes paper crack. The dagger hilt gleams where it catches firelight—too close to the hearth now, its steel warm against apron leather. Outside, the sudden silence presses like a fist on the door, even as shadows shift at its edges.

### run 2 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The door creaks again—not wind, this time; a slow shift in shadows where the threshold bends" implies an unexplained movement of shadows without cause.

> The dagger’s warmth bleeds against Grimbold’s palm as he twists it toward him, his fingers tightening just enough to make the steel hum under lamplight. The door creaks again—not wind, this time; a slow shift in shadows where the threshold bends. His thumb brushes the edge of the ledger without looking down, paper crackling like dry leaves.
> 
> The taproom breathes easier now—ale sloshes back into its tankards with a quiet plink, firelight flickering gold off his stubble as he exhales through his nose. Nothing else changes. The wind still holds just enough damp to chill the neck of your ale where you left it untouched by the hearth’s reach.

### run 2 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "The fire spits a spark near his elbow" implies an unnatural behavior for fire without context.

> The innkeeper’s name is Grimbold Ironfist. The fire spits a spark near his elbow as he leans back against the bar with a sigh, his breath fogging above the ledger in a slow exhale—just long enough for its scent to linger: damp wool and coppery ale. The shadows at the doorway don’t move any more than before.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.67s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 92w, 7.29s*

> The low table near the hearth’s crackling oak logs clatters as you push it aside with a roughened wood leg—scent of scorched leather and roasted nuts thickens in its wake. Grimbold doesn’t look up from polishing his tankard; only the occasional shifting of shadows from the firelight across his stubbled cheeks betrays the disturbance, and the sudden hush of conversation from two old men at the bar, their voices dropping to murmurs about him now. The air smells slightly of damp wool, as if no one’s stirred the peat stove for hours.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=failure, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.62s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 79w, 2.55s*

> The foaming ale lingers on your lips as you swallow, its bitter tang still clinging to the back of your throat. A draft curls through the door’s crack, carrying with it a smudge of cold air and the distant trample of boots—too loud to be a drunken stumble, too slow for panicked flight. Grimbold’s fingers pause on his tankard; even the old men at the bar straighten as one, their faces angling toward the entrance like hounds scenting meat.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.96s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 88w, 12.24s*

**Grimbold Ironfist:** Grimbold Ironfist grunts into his tankard before slamming it down harder than necessary with a muffled clang. "Soldiers? You’ve got your eye on the wrong sort if you’re askin’ about them. Last band of ‘em rolled through three days back, but they wasn’t no marching orders—I heard ‘em argue over who’d pay for the ale here. Scruffy lot, smelled like wet dogs and bad decisions." His brows knit as he leans in—just a little—his breath smelling of spiced mead.

> Grimbold’s tankard slams onto the table with a jolt that sends half his mead sloshing over the rim; ale drips like slow rain onto his boots. His breath hitches when he turns toward the doorframe, eyes narrowing just enough to cast the firelight into two thin, glowing slits—his grip on the tankard tightens further, knuckles popping where his thumb presses in. The old men at the bar exchange glances before one shifts back onto his stool, swirling a drink so fast the glass rings like a warning bell.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 3.02s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 87w, 9.92s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag that’s seen better days, muttering under his breath. "Need a sword? You’d better need one for somethin’ or you’re buyin’ it outta my own stash." He eyes Kael’s hands—calloused but not weapon-worn, he decides—and smacks the rag down with a dry chuckle.

> The tankard skids sideways off Grimbold’s calloused palm as his words hit, spilling dregs onto the oak floorboards with a damp plink. His nostrils flare like a brawl-worn bull’s, and the peat stove’s long-dormant embers stir into sudden heat—warm air whooshes up from the cracks in his boots as his chair scuttles back on its own. The old men at the bar freeze mid-sip; one’s jaw tightens around his ale, leaving it untasted while he eyes Kael like a coin waiting to see which way it’ll land.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 2.96s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 66w, 3.86s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> His breath slows to a steady stream of warm air as his hand drifts toward the tankard again, still damp with spilled ale. The old men at the bar exhale in unison, returning to their drinks though their knives clink softly against glasses like faint warning chimes. Outside, the boots trample closer—now they sound like a single man’s heavy tread.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.38s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 52w, 4.23s*

> The hearth’s glow softens the shadowy corners as you claim a bench near the fire. A puff of chilly air drifts in through the open door, carrying the scent of woodsmoke over stale ale. Grimbold wipes his hands on his apron and glances your way, the lamplight flickering off his stubbled chin.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.64s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 57w, 2.01s*

> The frothy head of your ale catches the firelight as you take a sip—just long enough for Grimbold to notice over his ledger, his brow furrowing slightly at the pause by the door. Outside, hooves clatter against cobbles; then a muffled shout drifts in, followed by a woman’s quick laughter. The fire’s crackling fills the space between.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='', fast_path=False, 64w, 10.03s*

**Grimbold Ironfist:** Grimbold Ironfist slams the ledger shut with more force than needed. "Soldiers? What, like Hale’s bunch or some new lot? Half the town knows when the garrison moves in—they tipple harder’n they fight." He scowls down at the ale you didn’t finish. "But if you’re asking ‘cause someone’s skulking about, I ain’t seen hide nor hair. Last thing we need is a mess from Hale’s old comrades—last time he dragged a squad through here, my taproom looked like a warzone."

> The ledger slams down harder still, its edges biting Grimbold’s apron as he jabs a finger toward the door—his eyes darting past you to where a shadow might have been. A half-empty tankard rattles on the bar behind him when it hits, then stays silent. Outside, the wind sharpens, carrying no more shouts, only the scuff of boots in wet cobblestones beyond the threshold.

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 51w, 10.99s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge from the counter with his towel but doesn’t meet your eyes. "Ach, Hale’s back? Good for him—though I still owe him five gold for that broken stool." A pause as he leans in, voice dropping. "But if you’re really asking ‘bout soldiers, it ain’t just Hale’s kind you oughta watch for. Word is the town watch’s been quiet since those merchants got robbed near the docks—too quiet. And now?"

> Grimbold’s fingers close around the ledger’s corner with a precision that makes paper crack. The dagger hilt gleams where it catches firelight—too close to the hearth now, its steel warm against apron leather. Outside, the sudden silence presses like a fist on the door, even as shadows shift at its edges.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over the whole town', fast_path=False, 0w, 3.16s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 109w, 13.8s*

**Grimbold Ironfist:** Grimbold Ironfist snorts into his ale and slams the tankard down. "A sword? For who? We’ve got half the blacksmiths’ apprentices wandering around with dull practice blades already. Ask Mortara over by the fire—she runs the forge now, don’t she? Last I heard, she needs help hauling ore, not fighting jobs." His beefy hand taps his own belt hilt.

> The dagger’s warmth bleeds against Grimbold’s palm as he twists it toward him, his fingers tightening just enough to make the steel hum under lamplight. The door creaks again—not wind, this time; a slow shift in shadows where the threshold bends. His thumb brushes the edge of the ledger without looking down, paper crackling like dry leaves.
> 
> The taproom breathes easier now—ale sloshes back into its tankards with a quiet plink, firelight flickering gold off his stubble as he exhales through his nose. Nothing else changes. The wind still holds just enough damp to chill the neck of your ale where you left it untouched by the hearth’s reach.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.78s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 57w, 3.92s*

> The innkeeper’s name is Grimbold Ironfist. The fire spits a spark near his elbow as he leans back against the bar with a sigh, his breath fogging above the ledger in a slow exhale—just long enough for its scent to linger: damp wool and coppery ale. The shadows at the doorway don’t move any more than before.
