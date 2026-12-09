# Eval report: dec9-style-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-09 08:45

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
| confirm | 49.8 | 68 |
| invented | 0 | 0 |
| normal | 33.5 | 70 |
| recall | 5.5 | 6 |

Latency: 3.95s/turn mean, first token 2.94s. Fast path used on 18% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The door swing rattles thin glassware" implies an unnatural movement without a clear physical cause.

> Grimbold’s stubbled chin rests against his tankard as he watches, untouched. The door swing rattles thin glassware at the next table—someone’s boots scrape mud onto the floorboards. Outside, wind bites through gaps near the hearth.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "dusting orange powder onto the bar like someone jolted awake" implies an unexplained, unnatural movement without cause.

> Grimbold’s tankard thuds against the bar with a flat clink—harder than before. The sound jerks his beard forward for half a heartbeat, then he slams it back down slower, fingers flexing on the warped doorknob as if testing its grip. A spice shaker rattles loose on the shelf behind him, dusting orange powder onto the bar like someone jolted awake.

### run 2 / c02-yes (confirm)
**Player:** yes
- **grounded** (judged): "The barkeep’s calloused fingers leave **no smear on the mug’s lip**" implies an unnatural lack of friction or residue without explanation.

> You duck beneath the low wooden lintel and claim a table nearest the brazier’s crackling flames. The scent of roasting meat thickens in your face. A nearby merriment drifts toward you—two burly men arguing over dice at a rough-hewn table, their voices booming like hammers on anvil. Grimbold slides Kael’s tankard across the warped wood without pause.
> 
> The barkeep’s calloused fingers leave no smear on the mug’s lip.

### run 2 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The clink of glass... echoes too loud—too loud—for the sudden tension" implies an unnatural amplification of sound without explanation.

> Grimbold’s hands still entirely. His thumb hovers just above the bar. The clink of glass in the next booth echoes too loud—too loud—for the sudden tension. Outside, the leatherjackets’ footfalls stop. Dirt crumbles beneath one boot.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 4.16s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 55w, 4.75s*

> The firelight casts jagged shadows along the benches as you push through the low crowd. Grimbold’s fingers tighten around his tankard—no one else has taken that seat for years—before he swirls it half-heartedly on the bar. The clink of cutlery and raucous talk from the next table drifts closer, a reminder you’re not alone yet.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.05s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 35w, 1.59s*

> Grimbold’s stubbled chin rests against his tankard as he watches, untouched. The door swing rattles thin glassware at the next table—someone’s boots scrape mud onto the floorboards. Outside, wind bites through gaps near the hearth.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.96s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 44w, 9.05s*

**Grimbold Ironfist:** Grimbold Ironfist snorts into his ale, spluttering a bit before wiping his lip. "Soldiers? Last I saw was that green-jerseyed fool who lost a wager to old Mabel last week—got drunk on her pickled herring and swore he’d find himself a job if there wasn’t coin in it."

> Grimbold’s tankard bangs down hard enough to rattle the glass spice-dish nearby. His guttural laugh cuts off midword—just a rasped cut before his eyes dart to the hearth, lingering on the doorknob’s warped metal. The firelight flickers, making his beard bristle like stiffened straw.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to snow heavily over Ashwick', fast_path=False, 0w, 3.13s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 60w, 6.94s*

**Grimbold Ironfist:** Grimbold Ironfist leans back from the bar, swirling his ale thoughtfully. "Aye, plenty need blades, but that don’t mean they’re buying—unless you’ve got a name, or proof of who you fight for." His calloused fingers tap impatiently against the wood.

> Grimbold’s tankard thuds against the bar with a flat clink—harder than before. The sound jerks his beard forward for half a heartbeat, then he slams it back down slower, fingers flexing on the warped doorknob as if testing its grip. A spice shaker rattles loose on the shelf behind him, dusting orange powder onto the bar like someone jolted awake.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.63s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.36s*

> The innkeeper’s name is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.4s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 68w, 5.65s*

> You duck beneath the low wooden lintel and claim a table nearest the brazier’s crackling flames. The scent of roasting meat thickens in your face. A nearby merriment drifts toward you—two burly men arguing over dice at a rough-hewn table, their voices booming like hammers on anvil. Grimbold slides Kael’s tankard across the warped wood without pause.
> 
> The barkeep’s calloused fingers leave no smear on the mug’s lip.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.16s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 8.41s*

> The mug clinks as Kael sets it down. Grimbold’s mustache twitched—not anger, but curiosity—then he scrunched his eyebrows toward the swinging door, where a flicker of torchlight spilled into the dim. The dice-thumping ceased, replaced by a scrape of bench legs against floorboards.
> 
> Two men in tanned leather jackets stand abruptly. Their boots press hard into the packed earth outside now; the scent of damp wool and gunpowder sneaks inside.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 3.27s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 32w, 8.86s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag. "Soldiers? Not proper town guards—more like bandits in cheap livery near the western gate. Askin’ too many questions for honest folk." His knuckles white on the wood.

> Grimbold’s grizzled beard tightens further around the edges. His calloused thumb taps the bar twice—once, twice—as his jaw clenches. The leather-jacketed figures outside shift against the wall, boots scuffing the dirt unsteadily.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to snow heavily in the whole town', fast_path=False, 0w, 3.07s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 36w, 8.53s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, polishing a tankard harder than he needs to. "Depends. Beggars can’t be choosers—but if they’re after pay, not just coin, they’d best bring their own luck." His thumb taps the bar once, twice, eyes narrow.

> Grimbold’s hands still entirely. His thumb hovers just above the bar. The clink of glass in the next booth echoes too loud—too loud—for the sudden tension. Outside, the leatherjackets’ footfalls stop. Dirt crumbles beneath one boot.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 2.77s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.11s*

> The innkeeper is Grimbold Ironfist.
