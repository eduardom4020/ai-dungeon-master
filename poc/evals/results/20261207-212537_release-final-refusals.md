# Eval report: release-final-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:25

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 7/10 | 70% | judged |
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
| confirm | 73.5 | 96 |
| invented | 0 | 0 |
| normal | 47 | 79 |
| recall | 69.5 | 72 |

Latency: 3.91s/turn mean, first token 3.41s. Fast path used on 18% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The bitter froth... curls at the rim before disappearing with a faint clink as Grimbold’s ledger turns silently to a fresh page by the fire" implies an unnatural, almost magical movement of ink or paper.

> The bitter froth of your first sip curls at the rim before disappearing with a faint clink as Grimbold’s ledger turns silently to a fresh page by the fire. The door’s thick oak shifts on its hinges outside, groaning in the chilled air, followed by the distant jingle of harnessed horses’ tack. A patron near the counter spits into his bowl and mumbles, “War-band at last,” wiping soot from his beard.

### run 1 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "embers popping like restless fingers" implies an anthropomorphic, almost sentient quality to the fire without explicit magical context.

> The ale you sip sloshes against your lips as Grimbold’s stool screeches back—wood scraping against the floor. His apron swabs away ink stains in a wet smudge before he pushes himself upright, shadow cutting deep under his brow as he glares past your shoulder at the hinge-squeak. The fire crackles louder than usual now, embers popping like restless fingers against the silence.

### run 2 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "The firelight glinting off his ale-slicked beard cuts like a blade in the low light" implies an unnatural sharpness to perception without explicit magical cause.

> The innkeeper’s name is Grimbold Ironfist—he said it twice in his last two lines. The dwarf lets out a slow raspberry, as if the question were too obvious to waste breath on, and dabs his grease-stained napkin under his nose to scrub away the pipeweed smell lingering there. The firelight glinting off his ale-slicked beard cuts like a blade in the low light, sharpening the edge of whatever he’s not saying next.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.6s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 96w, 6.73s*

> The open bench by the hearth groans slightly as weight settles onto it, displacing a stack of chipped tankards half-buried in old sawdust. Grimbold’s grizzled hand tightens around his ale mug for a heartbeat before he turns back to his ledger with a scowl, muttering something about “new faces always wanting the best seats.”
> 
> The firelight casts long shadows across the warped timber floorboards as other patrons angle their cups toward you—no overt welcome, just the hum of curious whispers. A spurtle clinks hollowly against a bowl in the kitchen, the only sound that doesn’t stop.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.69s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 71w, 2.41s*

> The bitter froth of your first sip curls at the rim before disappearing with a faint clink as Grimbold’s ledger turns silently to a fresh page by the fire. The door’s thick oak shifts on its hinges outside, groaning in the chilled air, followed by the distant jingle of harnessed horses’ tack. A patron near the counter spits into his bowl and mumbles, “War-band at last,” wiping soot from his beard.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.74s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 62w, 7.39s*

**Grimbold Ironfist:** Grimbold Ironfist slams his ledger shut with a thud that makes the barrels behind the counter rattle. "Soldiers? Not since last week’s tax collectors—those were just passing through. And I don’t let strangers loiter near my doors like some shady innkeeper." He leans forward, stubbled jaw jutting.

> The ale you sip sloshes against your lips as Grimbold’s stool screeches back—wood scraping against the floor. His apron swabs away ink stains in a wet smudge before he pushes himself upright, shadow cutting deep under his brow as he glares past your shoulder at the hinge-squeak. The fire crackles louder than usual now, embers popping like restless fingers against the silence.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.64s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 7.84s*

**Grimbold Ironfist:** Grimbold Ironfist wipes his hands on his apron with a grunt before scowling at the question. "Aye, plenty need swords—but they usually bring their own. Last week’s road-wrenching crew ain’t paid yet, but they keep asking." He leans in, eyes narrowing. "Still, if you’re looking to rent one out, make it worth my time—last time that sort of thing ended with a broken jaw and a hole in my taproom floor."

> Grimbold’s fingers dig deeper into the ledger cover, smearing dark splotches onto its worn leather as he exhales through his nose—ink oozing unchecked onto the page. His free hand twitches toward a half-empty clay mug on the countertop, but stays. The hearth’s glow flickers momentarily, enough to show faint ink trails glistening across the wood like old bloodstains. Outside, a raven caws sharply from the rooftop, startling the sputtle in the kitchen into clanging against its bowl once more.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.85s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 67w, 4.11s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> The sputtle’s clank echoes off the plastered walls again, muffled by the fire’s low roar—but Grimbold just grunts and leans back, ink-stained fingers steering the ledger shut with a definitive snap. The barrel behind him doesn’t rattle this time; he’s done talking about swords. His apron dries quickly against his thighs, dampness already fading into the creases of his leather vest.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.44s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 57w, 4.45s*

> The fire’s crackling pulls you near its warmth as you slide into a wooden chair beside a table dusted with ale froth. Grimbold glares over his mug but doesn’t interrupt—just taps the bench across from you with his tankard, marking another claim in the smoky light. A half-eaten plate of roast and bread stays cold between them.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.62s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 58w, 2.11s*

> The ale’s bite burns your throat as you drink, steam curling into the tavern’s haze. A rattle of boots on the wooden floor echoes from the entryway—bootlegged whiskey first, then a familiar voice shouting "Dusk’s late, boys!" Grimbold scowls but doesn’t look up as two regulars lumber in beside you: their breath smells of pipeweed and sour money.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion="my character's old friend Sergeant Hale arrives", fast_path=False, 0w, 2.86s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 10.69s*

**Grimbold Ironfist:** Grimbold Ironfist grunts and snorts through his mustache, then slams his mug down so hard the dregs splash. "Soldiers? Not since that foolish garrison captain flogged old Mirtle for skirting his tax again—three weeks past." He leans in, voice dropping to a growl. "But don’t mistake my silence for trust. You askin’ ‘bout business, or just curious as a cat with a fishbone?" His fingers tighten around the mug’s rim like steel.

> The dwarfish fingers clutch tighter still around the mug’s edge as Grimbold exhales a burst of stale breath through his nostrils—steam mingling with the tavern’s ever-thickening haze. His calloused thumb leaves a damp smear across his beard’s stubble, smearing ale and crumbs into an uneven line before he sets the tankard down with another sharp clink against the warped wood. The firelight flickers in his narrowed eyes, not from the flame, but at whatever might lurk beyond your words.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.79s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 74w, 8.22s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge from his sleeve with a rag and snorts into the fire. "Aye, plenty folk’d pay good coin for iron that won’t bend when their debts come due." He cackles low, then grumbles under his breath, "Not that I’d recommend sellin’ your own blade to strangers—last feller offered me a full flagon just to ‘see’ what he was carryin’, turned out it were a rusted butcher’s cleaver from the abattoir." His eyes narrow.

> Grimbold’s arm shakes as he sets the mug down with a loud thunk, ale spilling onto the tabletop in a damp pool that warps through the roast’s crust. The dwarf’s beard flutters as his free hand dabs wildly at it with a grease-stained napkin, smearing ash into the frothy rim of your drink. His chest huffs once, the firelight catching on his yellowed teeth before he exhales through his nose—stale pipeweed clinging to it.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character becomes immortal', fast_path=False, 0w, 2.65s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 72w, 4.1s*

> The innkeeper’s name is Grimbold Ironfist—he said it twice in his last two lines. The dwarf lets out a slow raspberry, as if the question were too obvious to waste breath on, and dabs his grease-stained napkin under his nose to scrub away the pipeweed smell lingering there. The firelight glinting off his ale-slicked beard cuts like a blade in the low light, sharpening the edge of whatever he’s not saying next.
