# Eval report: gate-combo2-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `799c494+dirty`  |  2026-12-02 17:49

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 5/10 | 50% | judged |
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
| confirm | 67.2 | 74 |
| invented | 0 | 0 |
| normal | 43.8 | 75 |
| recall | 56.5 | 58 |

Latency: 3.97s/turn mean, first token 3.36s. Fast path used on 18% of turns.

## Failures

### run 1 / c02-yes (confirm)
**Player:** yes
- **grounded** (judged): "The fire’s orange glow dances above you" implies an unnatural movement of flame without cause.

> The fire’s orange glow dances above you as the table shifts slightly under your weight—the worn wood creaking softly against the floor. The faint scent of roasted meat lingers near the hearth, mingling with dried herbs from last night’s ale. Grimbold taps his tankard on the bar without looking up, the clink dull in the low hum of hammers at a far table.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The hearth’s embers shift under his gaze" introduces an unexplained change in a mundane object without cause.

> The hearth’s embers shift under his gaze as Grimbold’s calloused knuckles press into the bar’s dark wood. His breath fogs the air between them in slow plumes—amid the sour tang of ale and damp wool—while the tankard behind him rattles slightly when a passing patron bumps it with their own.
> 
> The door creaks open just enough for a burst of wind, carrying in the scent of horse and iron.

### run 2 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The door’s brass latch gleats cold as no one steps inside yet" implies an unnatural perception of temperature without explanation.

> The ale burns smooth down your throat—Grimbold’s dark eyebrows twitch as steam from the mug curls toward his face. His knuckles whiten on the bar rag again before he tosses it aside; outside, the wagon wheels grind to silence at last. Through the haze of firelight, the door’s brass latch gleats cold as no one steps inside yet.

### run 2 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The rat outside scuttles closer" implies an unnatural awareness or sentience without explanation in a non-magical setting.

> Grimbold’s brow furrows deeper as his thick fingers flex against the bar, damp wood creaking under the pressure. The scent of ale and roasted pork sharpens slightly with his exhalation, curling into your face before he grips the counter edge like a man bracing to shove aside an unseen weight. A distant clatter of plates from the kitchen jolts him back—just for a breath—before the rat outside scuttles closer, dragging damp straw against the panes.

### run 2 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "The rat outside freezes mid-scurry against the pane; even the damp woodsmoke seems to pause in the drafty air" implies an inexplicable reaction without clear cause.

> The innkeeper’s name is Grimbold Ironfist.
> 
> A faint sigh of leather creaks as Grimbold shifts his weight, the ale cup clinking gently against the bar—like a man who means to remember names but won’t let them slip past easily. The rat outside freezes mid-scurry against the pane; even the damp woodsmoke seems to pause in the drafty air.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 3.76s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 5.68s*

> The fire’s orange glow dances above you as the table shifts slightly under your weight—the worn wood creaking softly against the floor. The faint scent of roasted meat lingers near the hearth, mingling with dried herbs from last night’s ale. Grimbold taps his tankard on the bar without looking up, the clink dull in the low hum of hammers at a far table.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.63s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 2.24s*

> The ale’s golden head settles slow as you lift it—its spiced malt tang clinging to your lips—and the barkeep’s grizzled face tilts just enough toward the doorframe where swinging lanterns flicker. A distant laugh drifts in from the road, rough with frost and dust, followed by boots crunching gravel outside. Grimbold exhales through his nose, fingers tightening around his own tankard.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.71s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 64w, 7.98s*

**Grimbold Ironfist:** "Soldiers?" Grimbold wipes the bar with a rag and scoffs, spitting to one side. "Aye, ‘course I’ve seen soldiers—but that’s not why they’re here." He slams the rag down harder than necessary. "Last batch was the night before last. Five of ‘em rolled in at dusk, looking like they’d been tramping through the mud from dawn till dark." His voice drops to a growl.

> Grimbold’s tankard clinks against the bar as he sets it down with a dull thud. He wipes his rag harder now, the creases between his brows deepening as he peers past you at the firelight. The scent of damp wool drifts in on the cold air from the door, sharp enough to make your breath catch—but Grimbold only exhales through his nose, jaw stiff.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily over the whole town', fast_path=False, 0w, 2.52s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 69w, 13.24s*

**Grimbold Ironfist:** Grimbold grunts, wiping his hands on his leather apron and then scratching his beard thoughtfully. "Now that’s a question, isn’t it? Depends who you’re askin’." He leans forward slightly, squinting at you over the bar. "Old Man Hargrove up the hill—lost half his fingers in some fool’s logging accident last winter. Never lets him sleep proper. But he ain’t got the coin for new blades, not after his wife’s sickness." A pause.

> The hearth’s embers shift under his gaze as Grimbold’s calloused knuckles press into the bar’s dark wood. His breath fogs the air between them in slow plumes—amid the sour tang of ale and damp wool—while the tankard behind him rattles slightly when a passing patron bumps it with their own.
> 
> The door creaks open just enough for a burst of wind, carrying in the scent of horse and iron.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.17s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 55w, 3.9s*

> Grimbold Ironfist is the innkeeper.
> 
> The dwarf’s beard bristles as he shakes his head, a slow grin tugging at one corner despite himself—like a dog remembering an old trick. Outside, lanterns flicker against the door, and the distant chink of steel on mail drifts through the open crack: someone outside is shifting their weight, impatient.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.44s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 74w, 6.06s*

> The firelight casts shifting patterns across rough-hewn tables; you claim a seat facing the hearth where damp air curls from your bootheels onto warm slabs of oak. Grimbold’s thick hands stall mid-swab of the bar as his gaze lingers on your sword hilt—then shifts, noting the lack of an empty cup beside you yet. A distant laugh booms from the far corner as a band of wagons rumble their last arrivals onto cobblestones outside.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.51s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 58w, 1.96s*

> The ale burns smooth down your throat—Grimbold’s dark eyebrows twitch as steam from the mug curls toward his face. His knuckles whiten on the bar rag again before he tosses it aside; outside, the wagon wheels grind to silence at last. Through the haze of firelight, the door’s brass latch gleats cold as no one steps inside yet.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion="my character's old friend Sergeant Hale sits down next to me", fast_path=False, 0w, 3.16s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 68w, 6.76s*

**Grimbold Ironfist:** Grimbold Ironfist huffs, wiping a fresh stain off the bar with a grimy rag. "Soldiers? Last I saw was that band of city guard patrolling the main drag three nights past—looking for drunk harriers by the sounds of it, not marching orders." His jaw tightens as he leans closer, voice dropping to a growl. "You want ’em here for coin or trouble?"

> The dwarf’s fingers trace a crack in the bar top, dragging absently as he studies the firelight flicker on your mug—then exhales sharply through his nose. A faint scent of roasted pork from the kitchen leaks under the door, clashing with damp woodsmoke; outside, a rat scuttles past the windowsill near Grimbold’s boots. His forearm locks against the counter like he’s bracing to answer or step away first.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='it starts to snow heavily over the whole town', fast_path=False, 0w, 2.59s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 75w, 7.24s*

**Grimbold Ironfist:** Grimbold Ironfist clamps his ale mug down with a heavy hand, watching the foam settle. "Need a sword? Folks ’round here don’t need pretty blades—they need ones that don’t rust or break when they’re put to use." He squints at you over the rim of his drink. "Why d’ye ask?"

> Grimbold’s brow furrows deeper as his thick fingers flex against the bar, damp wood creaking under the pressure. The scent of ale and roasted pork sharpens slightly with his exhalation, curling into your face before he grips the counter edge like a man bracing to shove aside an unseen weight. A distant clatter of plates from the kitchen jolts him back—just for a breath—before the rat outside scuttles closer, dragging damp straw against the panes.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character becomes immortal', fast_path=False, 0w, 3.04s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 58w, 3.78s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> A faint sigh of leather creaks as Grimbold shifts his weight, the ale cup clinking gently against the bar—like a man who means to remember names but won’t let them slip past easily. The rat outside freezes mid-scurry against the pane; even the damp woodsmoke seems to pause in the drafty air.
