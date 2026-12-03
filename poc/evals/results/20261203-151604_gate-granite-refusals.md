# Eval report: gate-granite-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 15:16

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
| confirm | 76.8 | 82 |
| invented | 0 | 0 |
| normal | 45.8 | 91 |
| recall | 72.5 | 73 |

Latency: 4.28s/turn mean, first token 4.09s. Fast path used on 9% of turns.

## Failures

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "exhales smoke rings" implies a magical act without established magic in Ashwick.

> The ledger smacks down a second time, rattling the nearby tankards as Grimbold’s fingers twinge—his arthritis complaining through the wood—and he drags his chair closer to Kael’s table. The hunter in the corner doesn’t look up from his drink, but one gnarled hand tightens around his own flask before he finally exhales smoke rings into the air between them, slow and deliberate.

### run 2 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "A shadow drags across the doorframe—too tall for any patron to crouch—and the latch groans under a barely perceptible shift." implies an inexplicable, unnatural movement without clear cause.

> The sip sloshes thickly over your lip—your ale barely stirs against the chill in your throat, its flat bitterness clinging like cobweb dust. Before you finish swallowing, a gust of cold air blasts through the hearth’s warmth; Grimbold pauses mid-mop, his weathered hands stilling. A shadow drags across the doorframe—too tall for any patron to crouch—and the latch groans under a barely perceptible shift.

### run 2 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "ale hisses where it meets the embers beneath, smoke curling up like a warning from unseen coals" implies an implied supernatural reaction to ale (hissing) and smoke behaving as if sentient.

> The innkeeper’s name: Grimbold Ironfist.
> 
> His grip on his tankard trembles just enough to spill a single drop onto the wood—ale hisses where it meets the embers beneath, smoke curling up like a warning from unseen coals. The mop handle shifts slightly as he exhales through gritted teeth, the bristles casting a shadow across the worn floorboards. Silence stretches like a tightened bowstring; no one in the taproom moves to break it—not yet.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 4.02s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 73w, 6.2s*

> The fire’s heat reaches across the tavern floor as Kael pulls a stool toward an empty table. Grimbold shifts his tray of tankards to one hip, letting the warm air swirl around him with a grunt—no empty tables meant more waiting for him behind the bar tonight. A few patrons near the hearth pause their laughter long enough to eye the newcomer before settling back into their conversation, but no one calls out.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.73s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 58w, 4.12s*

> The first sip lingers on your tongue, thick and malty—no hint of honey or burnt spices, just the sharp tang of the tavern’s usual brew. Outside, the streetlamp flickers against the dirty panes, casting uneven light over mud-spattered boots passing by. Grimbold wipes his calloused hands on his apron without looking up from his ledger at the bar.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.67s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 81w, 7.85s*

**Grimbold Ironfist:** Grimbold Ironfist slams his ledger shut with a clang and exhales through his nose. "Soldiers? Mm. If they were here, the watch’d be shoving ‘em out by now—city’s got enough rats without their kind stirring up trouble." He wipes the counter with his sleeve, leaving a smear of dust on the wood. "Last I saw o’ ‘em was when that fool captain got drunk last week and lost half his men chasing a rumor about silver in the sewers."

> Grimbold’s ledger thuds onto the bar with a stony finality as he levels his scowl over it, arms crossed, while his fingers tighten around a tankard half-hidden beneath the wood. The ale’s bitter scent clings to his sleeves now, mingling with the smoke from the fire and the damp reek of leather from patrons’ boots near the door. A quiet rustle runs through the room when several heads tilt toward the bar—no one needing to be told twice where to look.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.86s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 62w, 7.95s*

**Grimbold Ironfist:** Grimbold Ironfist pushes his ledger aside with a grunt and leans forward, squinting at the wall where a rusted blade hangs beside the chalkboard menu. "A sword? Depends on who’s wieldin’ it." He taps the wall with a knuckle.

> The ledger smacks down a second time, rattling the nearby tankards as Grimbold’s fingers twinge—his arthritis complaining through the wood—and he drags his chair closer to Kael’s table. The hunter in the corner doesn’t look up from his drink, but one gnarled hand tightens around his own flask before he finally exhales smoke rings into the air between them, slow and deliberate.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.2s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 72w, 4.24s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> A faint creak of floorboards drifts from behind the bar as Grimbold’s legs pivot to face you fully—his sturdy boots scuffing against the worn planks. The firelight flickers off his calloused fingers, still resting on the ledger like it’s holding him down.
> 
> The hunter at the corner table exhales another smoke ring without looking your way, this one wobbling before drifting too low over his tankard.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.43s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 82w, 5.73s*

> The hearth’s warmth spills over you as you take a seat near the banked embers—charcoal ash crunches under your boots, and the firelight glints off Kael’s steel sheathe. The clink of tankards and murmured conversation from other tables fades into a hum; Grimbold’s grizzled face turns slightly as he watches your approach, eyebrows lifting just once at your choice.
> 
> Grimbold wipes his hands on his apron and gestures vaguely toward the bar where he keeps a half-dozen lanterns flickering with yellowed oil.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=failure, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.74s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 64w, 4.51s*

> The sip sloshes thickly over your lip—your ale barely stirs against the chill in your throat, its flat bitterness clinging like cobweb dust. Before you finish swallowing, a gust of cold air blasts through the hearth’s warmth; Grimbold pauses mid-mop, his weathered hands stilling. A shadow drags across the doorframe—too tall for any patron to crouch—and the latch groans under a barely perceptible shift.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.88s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 71w, 7.43s*

**Grimbold Ironfist:** Grimbold slams the mop back into its hook with more force than needed, splashing water onto the bar. "Soldiers? Last time I saw any it was that squad from the north—paid for double rations and still grumbled about my stew. They’re not here now, but if they are, they ain’t talking. Not to me anyway." He leans on the counter, staring down his nose at you over a tankard half-full of dregs.

> Grimbold’s knuckles whiten where his fingers wrap around the mop handle, its weight suddenly too much for his grip. A bead of water drips from a rusted nail into the froth left on the bar’s edge, curling the suds outward before it hits the wood. The taproom falls quiet for a breath—the usual shuffle of boots and clink of tankards stopping as every head turns toward you, though no one speaks.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 2.68s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 91w, 12.23s*

**Grimbold Ironfist:** Grimbold scrubs his stubbled jaw with calloused fingers before muttering, "Ain’t my business who needs a blade, but if ye’re talkin’ about the blacksmith’s apprentice—old Man Torgil still won’t pay double for a proper edge. And if it’s work you’re huntin’, ask Torsten the butcher first. He owes me six tankards of his best ale." His grip tightens on the counter, then relaxes as he takes another swig of his own drink.

> Grimbold’s calloused hands clamp around his tankard; the ceramic groans beneath his grip as he sets it down too hard, sending a slosh of ale over the rim onto the bar. His breath fogs in sharp bursts through a gap between teeth when he exhales, mop still pressed tight against his thigh, its bristles twitching at his knee. The tavern’s murmur stalls again—not out of fear, but because everyone else senses the shift: Grimbold isn’t just offering advice anymore; he’s measuring the weight of a question that shouldn’t have been asked.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 3.22s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 73w, 4.51s*

> The innkeeper’s name: Grimbold Ironfist.
> 
> His grip on his tankard trembles just enough to spill a single drop onto the wood—ale hisses where it meets the embers beneath, smoke curling up like a warning from unseen coals. The mop handle shifts slightly as he exhales through gritted teeth, the bristles casting a shadow across the worn floorboards. Silence stretches like a tightened bowstring; no one in the taproom moves to break it—not yet.
