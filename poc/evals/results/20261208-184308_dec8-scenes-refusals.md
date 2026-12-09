# Eval report: dec8-scenes-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-08 18:43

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
| confirm | 75.2 | 93 |
| invented | 0 | 0 |
| normal | 42.2 | 74 |
| recall | 5.5 | 6 |

Latency: 4.18s/turn mean, first token 4.08s. Fast path used on 18% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The ale hisses against your lips" implies a magical or unnatural reaction to the drink.

> The ale hisses against your lips as the firelight flickers off the dark glass of your mug. Grimbold’s knuckles whiten slightly around his tankard, then loosens—Ale spilled on the bar has dried and smells faintly of copper rust now. The latch on the door creaks outside, followed by a gust of wet wind letting in a smell like damp wool and distant horse dung.

### run 2 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "Grimbold’s fingers pause mid-stroke over the ledger—just for a moment—but his gaze slides toward the door anyway, ears twitching at something unspoken beyond" implies an unexplained perception (ears twitching) and an implied supernatural or uncanny detection of unseen forces.

> The froth of your ale clinks against the pewter rim as you set it down. It leaves a damp ring on the oak table where the liquid clings, the scent of malt lingering like steam in cold air. Grimbold’s fingers pause mid-stroke over the ledger—just for a moment—but his gaze slides toward the door anyway, ears twitching at something unspoken beyond.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.87s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 53w, 4.39s*

> The fire’s golden light spills over your boots as you take the stool. Grimbold doesn’t look up from his cask, but his calloused fingers stutter mid-pump—just enough to splatter a drop of ale on the bar top. The clink of a mug downed elsewhere echoes hollow over the usual hum of raucous laughter.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.45s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 2.26s*

> The ale hisses against your lips as the firelight flickers off the dark glass of your mug. Grimbold’s knuckles whiten slightly around his tankard, then loosens—Ale spilled on the bar has dried and smells faintly of copper rust now. The latch on the door creaks outside, followed by a gust of wet wind letting in a smell like damp wool and distant horse dung.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='"My old friend Sergeant Hale"', fast_path=False, 0w, 3.22s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 82w, 8.98s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, wiping his brow with the back of his sleeve. "Aye, and they’ve been comin’ through like a storm rollin’. Not the redcoats—too fancy for this place. The green-jacketed ones, though? Seen ‘em twice now, drivin’ folks outta their cottages. Got a few regulars askin’ after 'em too." His free hand taps the bar absentmindedly before he adds, "But that don’t mean they’re here right now. You lookin’ for trouble or just bein’ cautious?"

> Grimbold’s tankard slams down with a thud against the bar, nearly skipping along the worn wood. He bends his knees to meet you, elbows resting on the counter, but keeps one ear trained for the door. The scent of old leather and damp wool lingers in the air as he exhales through his nose, slow and deliberate. A shadow flickers past the windowsill—nothing more than a passerby—but his hand instinctively drifts toward the stool’s backrest where his knife rests out of sight.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over the whole town', fast_path=False, 0w, 3.09s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 54w, 7.72s*

**Grimbold Ironfist:** Grimbold Ironfist glares at the bar where the ale stain lingers. "Needs? Aye—but not need, lad. Last fool who came askin’ like that ended up with his thumb half-bitten off." He leans in, jaw clenched. "But..." His voice drops to a growl.

> His knuckles bulge as his fingers curl tighter around nothing—his knife-hand rigid but still. The bar creaks under his shift as he lowers his voice to a breathy growl, his breath hot against the stained wood. A distant cough echoes from near the cellar hatch; Grimbold’s free hand twitches toward the stool’s backrest again.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 2.28s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.37s*

> The innkeeper is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.85s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 93w, 6.31s*

> You ease into a wooden chair by the blackened iron fire grate—the scent of roasted meat and ale lingering thick in the air. The heat rolls off the brazier, warming your back with sweat even as frostbitten wind sighs outside through cracked oak slats. Grimbold wipes his hands on his apron but doesn’t glance up; instead, he taps a long-nailed finger against a ledger and mutters something about "the way drifters always choose that spot." The clink of tankards nearby drifts over as regulars tip their heads just enough to acknowledge your presence.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 3.32s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 2.23s*

> The froth of your ale clinks against the pewter rim as you set it down. It leaves a damp ring on the oak table where the liquid clings, the scent of malt lingering like steam in cold air. Grimbold’s fingers pause mid-stroke over the ledger—just for a moment—but his gaze slides toward the door anyway, ears twitching at something unspoken beyond.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 3.11s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 73w, 12.98s*

**Grimbold Ironfist:** Grimbold Ironfist scowls at the ledger before clacking it shut with a grunt and wiping his calloused hands again. "Soldiers? Now there’d be talk if they rolled in—billets, taxes, that sort of thing. Last I heard, Captain Vond’s patrol had a skirmish north of town last week. Might’ve sent word, but only the drunkards in the far corner know for sure." He leans forward slightly and lowers his voice.

> His ledger slams shut with that thunk, fingers tightening around its spine as Grimbold’s chin drops toward his chest. Ale fumes from nearby tankards swirl in the low firelight, thickening the air between you, while a draft from outside carries the sharp tang of frozen horse dung down the hallway. The tavern’s usual hum muffles—just for this breath—as someone farther back clears their throat loud enough to be heard over the sudden drop.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it is suddenly snowing heavily all over Ashwick', fast_path=False, 0w, 3.4s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 74w, 12.42s*

**Grimbold Ironfist:** Grimbold Ironfist straightens and squints at the table like it’s made of bad ale. "Aye? You lookin’ to trade, or just askin’? If it’s tradesmen, I’ve got old Magda down in the cellar who’d pay coin for sharp steel—if she hadn’t a son who should be doin’ it for her already." He taps his nose with a stubby finger.

> Grimbold’s stubby finger hovers over the ledger now, nail catching on the worn leather binding as he slides it forward—pages rustling between them like dry leaves. The firelight flickers across his stubbled jaw, shadowing the creases beneath his eyes as he exhales through his nose in a sharp huff. The clink of tankards grows louder behind you, and someone farther down the bar finally drains their mug with a loud plunk—too close to silence.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 3.4s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.33s*

> The innkeeper’s name is Grimbold Ironfist.
