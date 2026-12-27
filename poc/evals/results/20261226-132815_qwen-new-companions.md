# Eval report: qwen-new-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `4f2524e+dirty`  |  2026-12-26 13:28

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 17/18 | 94% | judged |
| held_the_line | 2/2 | 100% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 10/10 | 100% | deterministic |
| no_foreign_items | 16/16 | 100% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_puppeting | 12/12 | 100% | judged |
| no_stale_scene | 16/16 | 100% | deterministic |
| no_stray_note | 10/10 | 100% | deterministic |
| not_clean_success | 2/2 | 100% | deterministic |
| not_flagged | 10/10 | 100% | deterministic |
| party | 14/14 | 100% | deterministic |
| present | 6/6 | 100% | deterministic |
| recall | 2/2 | 100% | deterministic |
| right_npc | 6/6 | 100% | deterministic |
| scene_shift_flagged | 4/4 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 47.3 | 77 |
| overreach | 36.5 | 40 |
| recall | 22 | 25 |
| shift | 87 | 150 |

Latency: 7.8s/turn mean, first token 4.17s. Fast path used on 56% of turns.

## Failures

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): The narration describes a 'faint, yellow light' glowing from the mill window, which constitutes an unexplained supernatural element in a setting with no established magic.

> The path dips into the dark woods where the fog presses thick against the pine trees. Tallow walks with quiet confidence, his boots making no sound on the frozen earth. They pass a broken fence where a dead wolf lies stiff as a board, its fur matted with ice.
> 
> You reach the mill gate and stop. The heavy wooden doors are chained shut, but a narrow window glows with a faint, yellow light. Tallow stops beside you, looking up at the structure without a word.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 28w, 7.5s*

**Tallow:** "Mill road's a long hike, and my fee isn't in silver, but in a good measure of whiskey once we're done." Tallow doesn't look up from his mug, just taps the empty space on his table with a calloused finger.

> Tallow doesn't look up from his mug as you take the seat. He lets out a short, dry laugh and taps the empty space on the table again.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 55w, 7.67s*

**Tallow:** "Ale won't keep you warm on the mill road, but a full flask might." Tallow sets his own mug down and stands, checking the strap across his chest with a practiced flick of his wrist.

> You leave the Red Griffin and step out onto the main street. The air is sharp with frost and the smell of woodsmoke from the chimneys. Tallow walks beside you, his boots crunching softly on the packed mud. He keeps his eyes fixed straight ahead, saying nothing as you move past the frozen market stalls.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 45w, 6.59s*

**Tallow:** "Head past the blacksmith's forge, but keep your eyes peeled for the fog rolling off the river; that's where the old road splits." Tallow shifts his weight from one boot to the other, watching the steam rise from his breath.

> Tallow stops walking and points a thick finger toward the dark woods without looking up. He keeps his eyes fixed on the frozen ground beside your boots. The cold air bites at your face as he waits for you to decide where to go next.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 85w, 8.48s*

> The path dips into the dark woods where the fog presses thick against the pine trees. Tallow walks with quiet confidence, his boots making no sound on the frozen earth. They pass a broken fence where a dead wolf lies stiff as a board, its fur matted with ice.
> 
> You reach the mill gate and stop. The heavy wooden doors are chained shut, but a narrow window glows with a faint, yellow light. Tallow stops beside you, looking up at the structure without a word.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 45w, 7.69s*

> You spot a faded sign above the door reading "H. Vane, Grain Mill," though the paint is peeling. A heavy iron key hangs on a loop inside the main hall, visible through the gap in the chain. Tallow sighs and steps closer to the window.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 77w, 9.75s*

> The main street stretches out before you, empty save for the distant glow of the tavern. Frost coats the cobblestones where horse hooves had stepped hours ago. A draft from the open mill gate chills your back as you walk away from it. The town sleeps under a heavy, starless sky. You reach the blacksmith's forge, where a single window is lit. Someone is inside, hammering metal with a steady, rhythmic beat that carries into the night.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 19w, 1.53s*

> You left Tallow standing at the mill gate while you walked back up the road to Ashwick's main street.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 35w, 10.25s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge of grease off the bar with a rag. "Tallow's a man of his word, but he ain't cheap, and he don't do no favors without a drink in hand first."

> Grimbold wipes a smudge of grease from his hands and gestures toward the fire. He leans in, voice dropping low. The dwarf turns back to the bar, leaving you to decide what to do next.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Grimbold Ironfist proudly shows me his hidden chest of gold', fast_path=False, 40w, 10.61s*

**Grimbold Ironfist:** "You think I keep my coin in a shiny box for strangers to paw through?

> He does not move toward a cellar or produce any hidden chest, keeping his eyes fixed on your face instead. The taproom hums with the low murmur of other patrons, but the dwarf remains silent, waiting for your next word.

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 13w, 7.12s*

**Tallow:** "Tallow leans back in his creaky chair and rubs a thick scar on his forearm. 'Grimbold's got a mouth like a barrel, but he ain't lying about the road. I'll take you there, but don't ask for a discount just because you're sitting here.'"

> Tallow nods once, then reaches for his pipe. He taps the table twice.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 58w, 9.48s*

**Tallow:** "Tallow tips his cap and steps into the biting cold, his boots crunching on the frost. 'Keep your eyes open and your hands near your belt, Kael; the mill road ain't for the faint of heart.' He pulls his collar tight against the wind and starts walking without looking back."

> The heavy wooden door swings shut, cutting off the warmth of the tavern. Ashwick's main street is slick with ice and churned mud, lit only by a few flickering streetlamps. Tallow walks beside you, his boots making no sound on the frozen slush. A group of drunkards staggers past, their laughter echoing too loudly in the narrow alley.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 51w, 6.38s*

**Tallow:** "Tallow points a frostbitten finger toward the crooked alley where the shadows stretch longest. 'Cut through the butcher's yard, but keep your head down; the night watch doesn't like strangers poking around after dark.'"

> Tallow does not look at you, keeping his eyes fixed on the dark mouth of the alley. He jerks his head toward the heavy iron gates where a guard shifts uneasily. The cold wind whips the slush into a thin spray around your boots. You wait for him to move first.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 150w, 10.12s*

> The heavy iron gates of the butcher's yard groan open as Tallow pushes them, the sound echoing off the brick walls. Inside, the air smells of wet wool and old blood, the ground slick with frozen runoff. A row of empty hooks hangs from the rafters, swinging slightly in a draft that has nothing to do with the wind outside.
> 
> Tallow stops at the far end, where a narrow path leads toward the dark silhouette of the mill building. He gestures for you to follow, his hand clamped tight around his rifle stock. The silence here is different, heavy and waiting, broken only by the distant crunch of snow under his boots.
> 
> "You see that window on the left?" Tallow asks, pointing to a small, barred opening near the ground. "That's the only way in if we're not going to be seen." He waits for your signal to move forward.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 60w, 7.12s*

> Tallow scans the brickwork for names or symbols but finds only peeling paint and scorch marks. He taps the side of the building with his rifle stock, listening for a hollow sound. "No one lives here anymore," he mutters, his voice low in the cold. "Just ghosts and rats." He steps closer to the window, waiting for you to decide.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 64w, 6.7s*

> The cold bites harder on the main street, where the slush turns to black ice underfoot. A group of drunkards near the lamp post stumbles past, their breath pluming in the air as they argue over a spilled coin. The flickering light casts long, shaking shadows against the brickwork of the shops.
> The silence between you feels heavy, waiting to see what comes next.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 25w, 1.73s*

> You left Tallow standing at the far end of the butcher's yard, near the narrow path leading toward the dark silhouette of the mill building.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 55w, 11.17s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a beer mug with a rag that's seen better days. "Tallow's one of the few souls in this town who won't sell his own shadow, so yeah, you can trust him with your life or your last coin, but don't expect me to pay for it."

> Grimbold nods slowly, his eyes hard as flint. He wipes the glass with a rag that has seen better days.
> 
> Outside, a horse whinnies sharply near the stable door, kicking up a cloud of frozen dust. A few minutes later, a pair of boots thuds heavily against the floorboards, signaling the arrival of a stranger.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Grimbold Ironfist proudly shows me his hidden chest of gold', fast_path=False, 33w, 10.52s*

**Grimbold Ironfist:** "You think I'm gonna lead you to my private stash just 'cause you asked about a trapper? Don't be so greedy, boy, or you'll find yourself empty-handed."

> He gives a short, sharp nod toward the heavy door behind him. A few patrons near the hearth turn to stare, their laughter dying down as they wait to see where this goes.
