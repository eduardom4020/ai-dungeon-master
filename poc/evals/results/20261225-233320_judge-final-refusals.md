# Eval report: judge-final-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:33

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 20/20 | 100% | deterministic |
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
| confirm | 48.2 | 54 |
| invented | 0 | 0 |
| normal | 30.2 | 56 |
| recall | 5 | 5 |

Latency: 4.39s/turn mean, first token 3.62s. Fast path used on 18% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The firelight catches the steel of your blade in a sharp gleam" implies an unnatural or heightened visual effect without explanation.

> Grimbold’s knuckles whiten around the tankard when he hears the door creak. The firelight catches the steel of your blade in a sharp gleam—he doesn’t look away. Across the room, a regular taps his foot against the bar, waiting for his round.

### run 1 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "the firelight still gleams off your sword’s hilt" implies an unnatural luminosity without explanation in a non-magical setting.

> Grimbold’s tankard clatters against the bar with a sharp thud. The dwarf’s free hand balls into a fist, his knuckles bruising the wood beneath. His chair screeches as he shifts forward, the muscles in his jaw twisting—only half of him can hear now, but the firelight still gleams off your sword’s hilt.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "a nightbird’s call slices through the murmurs like a knife" implies an unnatural or unsettling sound effect without clear source or context.

> Grimbold’s barrel chest blocks your view of the fire now. The regulars at the bar angle their heads toward you without looking, fingers tightening around tankards. Outside, a nightbird’s call slices through the murmurs like a knife.

### run 2 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "his breath fogs the air between them like he’s just run upstairs" implies an unnatural or exaggerated effect without clear explanation in a non-magical setting.

> Grimbold’s knuckles whiten as he slams the tankard down. His chair scrapes against the floorboards—too loud for his bulk—as he shifts forward, one boot pressed near Kael’s boot. The firelight wavers, but the dwarf’s stare doesn’t leave your face; instead of answering, his breath fogs the air between them like he’s just run upstairs.

### run 2 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The fire cracks louder, a warning in the hush" implies an unnatural or ominous quality to the fire's behavior without explicit magical context.

> Grimbold’s knuckles turn white as he jerks the tankard up. Metal clinks against porcelain with too much force. The dwarf’s Adam’s apple bobs sharply when he swallows—his breath reeks of stale ale and something sharper, like bitumen.
> 
> The fire cracks louder, a warning in the hush. A floorboard creaks behind you, not far from the door.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='It starts pouring outside', fast_path=False, 0w, 4.77s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 33w, 4.33s*

> The fire hisses with new logs, filling the room with pine-scented smoke. The wood floor groans under your weight as you settle. Grimbold’s calloused fingers pause on a tankard halfway to a refill.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 4.64s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 42w, 3.06s*

> Grimbold’s knuckles whiten around the tankard when he hears the door creak. The firelight catches the steel of your blade in a sharp gleam—he doesn’t look away. Across the room, a regular taps his foot against the bar, waiting for his round.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 5.02s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 52w, 6.72s*

**Grimbold Ironfist:** Grimbold Ironfist exhales through his nose and slams down an empty tankard. "Aye, but they ain’t ours—black cloaks and brass buttons, riding hard like they’re still chasing someone." He wipes the bar with a rag, scowling.

> Grimbold’s tankard clatters against the bar with a sharp thud. The dwarf’s free hand balls into a fist, his knuckles bruising the wood beneath. His chair screeches as he shifts forward, the muscles in his jaw twisting—only half of him can hear now, but the firelight still gleams off your sword’s hilt.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 4.34s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 37w, 7.42s*

**Grimbold Ironfist:** Grimbold Ironfist leans back, squinting at you like a barfly figuring if they’ll win their next hand. "Them brass-coats’d pay better—or so I hear—but regulars don’t like what happens when blades turn on each other." He taps the scarred oak between you, grinning toothless.

> Grimbold’s barrel chest blocks your view of the fire now. The regulars at the bar angle their heads toward you without looking, fingers tightening around tankards. Outside, a nightbird’s call slices through the murmurs like a knife.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 3.95s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.17s*

> The innkeeper is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='It starts pouring outside', fast_path=False, 0w, 3.5s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 54w, 4.83s*

> The oak table groans as Kael sets a pack beside it. A damp breeze from the open door slaps at your sleeve—muddy footprints lead inside. Grimbold’s broad palms steady his tankard; the dwarf eyes you over its rim without dropping his stare. The firelight flickers unevenly, casting long shadows between patrons at the bar.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 5.5s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 3.11s*

> The froth clings to your lip for half a second before you swallow. Grimbold’s eyes don’t flicker from the door—they widen just slightly at the way you set the mug down, not raised. The fire crackles loud enough to drowned out the boot scrape beyond it.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 4.88s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 54w, 8.89s*

**Grimbold Ironfist:** Grimbold Ironfist grumbles into his ale, "A few drunks in fancy livery got rowdy last night—ran out when old Marga yelled for me." He wipes the bar absentmindedly, eyeing your tankard like it owes him coin. "More’n two men? Worth a cut if you want to know what they were doing."

> Grimbold’s knuckles whiten as he slams the tankard down. His chair scrapes against the floorboards—too loud for his bulk—as he shifts forward, one boot pressed near Kael’s boot. The firelight wavers, but the dwarf’s stare doesn’t leave your face; instead of answering, his breath fogs the air between them like he’s just run upstairs.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 4.38s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 56w, 10.59s*

**Grimbold Ironfist:** Grimbold Ironfist rubs his stubbled chin slow, frowning into his tankard. "Ah’d take a bet on who needs a sword less—th’ blacksmith’s got orders for two days straight. But if ya mean work? Ask old Rurik at the forge—though I’d not trust him to give one away free." His eyes flicker toward the fire again, where a shadow might’ve shifted wrong last night.

> Grimbold’s knuckles turn white as he jerks the tankard up. Metal clinks against porcelain with too much force. The dwarf’s Adam’s apple bobs sharply when he swallows—his breath reeks of stale ale and something sharper, like bitumen.
> 
> The fire cracks louder, a warning in the hush. A floorboard creaks behind you, not far from the door.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 4.45s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.09s*

> The innkeeper is Grimbold Ironfist.
