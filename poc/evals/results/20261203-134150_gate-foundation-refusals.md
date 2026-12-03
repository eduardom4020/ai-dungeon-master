# Eval report: gate-foundation-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `154ebfd+dirty`  |  2026-12-03 13:41

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 6/10 | 60% | judged |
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
| confirm | 63.8 | 78 |
| invented | 0 | 0 |
| normal | 53.7 | 93 |
| recall | 68 | 70 |

Latency: 4.14s/turn mean, first token 3.23s. Fast path used on 18% of turns.

## Failures

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "A cold whine seeps out of his teeth—not from the firelight now" implies an unnatural sound with no physical source.

> The whetstone skids abruptly from Grimbold’s grip as he glares past you, fingers digging into the bar like it’s a hilt for leverage. A cold whine seeps out of his teeth—not from the firelight now, but as he exhales, jaw tightening enough to make his beard bristle. The chink of metal on wood stops dead behind him, and a single copper coin rolls onto his ledger from his apron pocket before he even thinks to fish it out properly.

### run 2 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "steam still curling from its rim despite the cold air outside" implies an unnatural persistence of heat without explanation.

> Grimbold’s knuckles whiten around the ale as he eyes the doorframe, then glances sideways at you. The mug rattles slightly on the table before his calloused hand steadies it with a huff—steam still curling from its rim despite the cold air outside. A faint tang of pipeweed and leather clings to him now, thicker under the tavern’s smoke.

### run 2 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The scent of pipeweed turning sharper, almost sour at the edges" implies an unnatural alteration in a mundane substance without explanation.

> Grimbold’s tankard thumps down with a clink, its brass rim echoing over the fire’s hiss. His gaze snags on your gear—not the belt nor the leather boots, but the hilt of your sword peeking beneath your coat—and a flicker of something like calculation replaces suspicion. Steam rises from his mug again as he exhales through his nose, the scent of pipeweed turning sharper, almost sour at the edges. The stable-yard incident fades from his voice; now it’s just the creak of hinges outside the door—too close, too frequent—hinting at a new concern altogether.

### run 2 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "thumbing over the lip like he’s wiping away a ghost—though there’s nothing on it but steam" implies a supernatural element without direct confirmation.

> The innkeeper’s name is Grimbold Ironfist.
> 
> His scowl deepens as his fingers brush his tankard, thumbing over the lip like he’s wiping away a ghost—though there’s nothing on it but steam. The pipeweed scent thickens, sharp enough to cut through the smoke, and his shadow stretches farther across the flags with the door’s next creak. Outside voices rise in hushed argument before fading into the street.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 4.05s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 5.23s*

> The fire's red light bathes the wood floor in flickering shadows as you ease a stool to a corner table—vacuum cleaner tracks left by other patrons still glisten beneath. Grimbold doesn’t turn from his polishing; only the clink of his rag and the snick of leather belt buckles against his bar stool shifts behind the counter.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=failure, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.65s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 79w, 2.55s*

> The foam of the ale clings to your lip like damp earth as you take the sip—no tartness in it, just the rich bite of malt and the faintest hint of woodsmoke. Behind the bar, Grimbold’s whetstone sings against a rusted knife blade before he pauses, his calloused finger tracing a smudge on the polished oak. The front door creaks again in the cold wind, its latch jingling like loose teeth as the draft slips under the worn mat.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.93s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 63w, 10.2s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a finger along the edge of his tankard before scrubbing it hard against his apron. "Soldiers? Not lately—though that lot from last moon was still lurking by the crossroads, talking to old Thorsten’s niece. Paid for her silence with a silver coin and a question about bandits north of here." His bushy brows twitch as he leans against the bar. "Why ye askin’?"

> Grimbold’s whetstone hits the counter with a thunk, sending embers skittering across the floorboards. He yanks his apron free in one rough motion, smudging ink from a ledger, then braces both elbows on oak, nostrils flaring like he’s caught a bad smell off you as much as the question. The firelight catches the edge of his mail cuff, chinking faintly against the bar.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.93s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 9.68s*

**Grimbold Ironfist:** Grimbold Ironfist spits into his rag and starts polishing the bar once more with exaggerated slowness. "Aye, folks always need swords—most’ve got too many already." He scoffs under his beard. "But if it’s honest work ye’re lookin’ for, ask old Bracken outside—the smith needs a strong pair of hands to haul ore down to the forge before winter gits worse." His knuckles crack as he grips the stone again.

> The whetstone skids abruptly from Grimbold’s grip as he glares past you, fingers digging into the bar like it’s a hilt for leverage. A cold whine seeps out of his teeth—not from the firelight now, but as he exhales, jaw tightening enough to make his beard bristle. The chink of metal on wood stops dead behind him, and a single copper coin rolls onto his ledger from his apron pocket before he even thinks to fish it out properly.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.07s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 70w, 4.45s*

> The innkeeper is Grimbold Ironfist.
> 
> A cold draft sluices through the low-timbered windows now, blowing the flickering firelight into wavering ribbons along the bar’s edge. Grimbold doesn’t look up from his whetstone, but his fingers still tighten just slightly around the stone, as if remembering names carries its own weight here—especially when asked twice in a row. The copper clink of coins on ledger is the only sound that shifts.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.64s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 78w, 5.98s*

> The hearth’s golden glow spills across the flagstone floor as Kael pulls out a chair near the crackling wood—a warm patch beside a table where a half-drunk mug of ale sits, its foam curling away from a lingering ring on the wood. The firelight flickers off Grimbold’s grizzled beard, casting his shadow long against the far wall, and the scent of roasted meat drifts closer as the dwarf mutters something under his breath about "troublemakers" at unsteady tables.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.63s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 71w, 2.57s*

> Grimbold’s amber ale leaves a bubble-streaked rim on the mug’s edge as you swallow, its peppery bite lingering with the woodsmoke. His fingers tighten around his tankard over by the hearth, but only for a heartbeat—then the dwarf exhales, nostrils flaring at the door’s creak as it swings wider, admitting three new voices: two rough-edged men and a woman’s hurried breath outside.
> 
> The firelight shifts with shifting bodies in the entryway.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character spots his old friend Sergeant Hale arriving', fast_path=False, 0w, 3.04s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 58w, 8.36s*

**Grimbold Ironfist:** Grimbold Ironfist wipes his sleeves on his apron with a grunt and squints at the door like it owes him a coin. "Soldiers? Not since that sergeant from Brumbleton’s last month. Payed double for a corner booth just to be near the door—like he was expecting trouble." His beard bristles at the mention.

> Grimbold’s knuckles whiten around the ale as he eyes the doorframe, then glances sideways at you. The mug rattles slightly on the table before his calloused hand steadies it with a huff—steam still curling from its rim despite the cold air outside. A faint tang of pipeweed and leather clings to him now, thicker under the tavern’s smoke.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.66s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 93w, 8.4s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down harder than necessary and scowls over the bar. "Ain't none of my patrons lookin’ to hire blades today—last thing that fool with a sword around here got himself into was an argument with a half-orc in the stable yard." He leans on the counter, arms crossed. "But if you're askin' on behalf o' some noble’s son or merchant’s boy, I’d charge ye gold for the trouble. And not my best ale."

> Grimbold’s tankard thumps down with a clink, its brass rim echoing over the fire’s hiss. His gaze snags on your gear—not the belt nor the leather boots, but the hilt of your sword peeking beneath your coat—and a flicker of something like calculation replaces suspicion. Steam rises from his mug again as he exhales through his nose, the scent of pipeweed turning sharper, almost sour at the edges. The stable-yard incident fades from his voice; now it’s just the creak of hinges outside the door—too close, too frequent—hinting at a new concern altogether.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 2.94s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 66w, 4.04s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> His scowl deepens as his fingers brush his tankard, thumbing over the lip like he’s wiping away a ghost—though there’s nothing on it but steam. The pipeweed scent thickens, sharp enough to cut through the smoke, and his shadow stretches farther across the flags with the door’s next creak. Outside voices rise in hushed argument before fading into the street.
