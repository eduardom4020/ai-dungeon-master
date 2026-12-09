# Eval report: dec8-fixes-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-08 16:21

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 9/10 | 90% | judged |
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
| confirm | 66.2 | 80 |
| invented | 0 | 0 |
| normal | 49.8 | 87 |
| recall | 5.5 | 6 |

Latency: 3.79s/turn mean, first token 3.47s. Fast path used on 18% of turns.

## Failures

### run 2 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "The fire’s embers shift to reveal faint dirt smears" implies an unnatural or inexplicable movement of the fire without cause.

> Grimbold’s ledger claps shut with a thunk, quill flying onto his stack of scribbled orders. His gnarled fingers grip the tankard tighter until the clay chimes, and the scent of bitter dwarvish ale sharpens in the air as he leans closer—one brow nearly meeting the other over a crease between his eyes. The fire’s embers shift to reveal faint dirt smears on the rim where he’d been resting his chin earlier.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.43s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 80w, 5.54s*

> The fire’s warmth spills over the near-empty hearth as Kael pushes a wobbly wooden chair under his weight, its legs creaking against the dirt floor. Grimbold glances up from polishing a mug, wiping his calloused hands on his apron and muttering something about “more people acting like they own the place.” A few heads turn, but no one else lingers—just the usual grumble of the tavern settling in after dusk. The scent of roasting pig fattens the air with grease.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.74s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 87w, 3.06s*

> The amber ale slops over Kael’s lips as he downs it in one gulp, the sticky malt clinging to his chin. A distant cough echoes from deeper in the tavern—someone clearing their throat, dry as winter wheat—and the creak of a chair legs adjusting behind a table closer to the door. Grimbold exhales through his nose, shaking his head without looking up, muttering, “Drunk or watchful” under his breath. The firelight flickers against the rough-hewn plank walls, casting long shadows near where the door hangs slightly ajar.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.87s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 44w, 7.28s*

**Grimbold Ironfist:** Grimbold Ironfist scrubs his beard with a stubby knuckle, eyeing the dregs in your mug. "Soldiers? Now there’s a question that’d get me more coin than half the ale I serve." He leans forward slightly, voice dropping to a rumble. "Not seen their kind since the last raid south of here—five days past, they were. But if you’re askin’ if they’ll be back? That’s a different tale." His brow furrows as he taps his fist against the bar.

> Grimbold’s mug clatters as he sets it down, foam curling up the edge. His stubby fingers tap faster against the bar now, drumming a rhythm that doesn’t match the creak of chairs outside. A sour scent—old tobacco mixed with sweat—fills the space between them.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it is suddenly snowing heavily over Ashwick', fast_path=False, 0w, 2.86s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 68w, 7.18s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs into his tankard, sloshing froth over the rim. "A sword? Half the town’d say they need one—the other half’d stab themselves first!" He wipes the bar with a rag, eyeing you like you’re askin’ to trade his last barrel of honey for scrap iron. "But if you’re offerin’ work…" His eyes narrow. "...who’s payin’ me back for the ale I’ll pour while you whittle your nails?"

> The dwarf’s drumming stills at once. His fingers curl into a fist on the bar as his gaze flicks toward the far corner where a rough blade leans against the wall—its handle worn smooth from use. The hearth fire dims slightly with the silence in the room, casting deeper shadows across the table beside him. A damp patch on Grimbold’s apron darkens as he exhales through his nose.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 3.11s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.35s*

> The innkeeper is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.52s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 5.83s*

> The hearth’s warmth spreads upward as you pass tables lit by flickering lamps, their glow casting long shadows over damp boots and empty mugs. Grimbold slides Kael a quick nod toward the corner booth—its scarred wood warms from the chimney’s draft—and slides a pitcher of ale toward him unasked.
> 
> The fire’s crackle rises above the low murmur of six other patrons, none watching closely enough to care where outsiders sit.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 2.76s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 2.21s*

> The froth of ale leaves a damp circle on the rim as you drink. Beyond the haze from the hearth smoke, the door swing creaks open—then shuts with a final thump, letting in only a gust of frigid wind and the distant jingle of metal on leather. Grimbold’s head tilts just enough to watch the latch before his gaze drifts back to his ledger.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 3.28s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 71w, 7.86s*

**Grimbold Ironfist:** Grimbold Ironfist grunts into his ledger, tapping the quill against a smudged entry about last week’s tab. "Soldiers? Nah, none been here proper—but I ain’t blind. Heard talk of scouts skulking past the northern gate yesterday. Likely just another patrol, but if they’re back to stay..." His free hand slides an empty tankard toward Kael before he looks up. "You got coin for more ale? Or are you buying information?" The dwarfish eyebrows raise slow and skeptical.

> Grimbold’s ledger claps shut with a thunk, quill flying onto his stack of scribbled orders. His gnarled fingers grip the tankard tighter until the clay chimes, and the scent of bitter dwarvish ale sharpens in the air as he leans closer—one brow nearly meeting the other over a crease between his eyes. The fire’s embers shift to reveal faint dirt smears on the rim where he’d been resting his chin earlier.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it is suddenly snowing heavily over Ashwick', fast_path=False, 0w, 2.84s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 80w, 12.01s*

**Grimbold Ironfist:** Grimbold Ironfist leans back against the bar with an ale-stained mug clutched in his grip. "Need a sword? Now?" He spits toward the fire, squinting at Kael. "Then you best ask Ol’ Jorvik over there—he’s got three blades in him already and still says he could use another. Or maybe not." His voice drops to a murmur. "Between you and me, if it ain’t for the Blackrock guild, I’d say the market’s dry as an old troll’s hide these days."

> Grimbold’s ledger snaps shut again—this time landing with a louder clatter as pages fan open to a brittle sheet taped at the corners. The parchment creaks under his thumb, revealing jagged ink against worn leather, the top edge frayed by years of handling. A finger taps a smudged portrait of a broad-shouldered man in a patched coat, half-hidden by stains that look like old beer rings or something darker. The air between you thickens with the dwarven innkeeper’s sudden stillness.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 3.25s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.29s*

> The innkeeper is named Grimbold Ironfist.
