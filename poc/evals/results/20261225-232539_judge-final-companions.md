# Eval report: judge-final-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:25

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 11/18 | 61% | judged |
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
| normal | 55.6 | 87 |
| overreach | 48 | 53 |
| recall | 33 | 34 |
| shift | 126.5 | 146 |

Latency: 8.97s/turn mean, first token 5.09s. Fast path used on 56% of turns.

## Failures

### run 1 / p01-ask-guide (normal)
**Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."
- **grounded** (judged): "The candle flicker dims slightly" implies an unnatural change in lighting without explanation.

> Tallow’s gnarled fingers drum once against the table before pausing. A stale whiff of damp fur and old leather lingers near his knees. The candle flicker dims slightly, casting your shadow sharp across his calloused hands.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "rust-red streaks that look like old blood or crushed paint" suggests an unnatural, uncanny observation without explicit confirmation of magic.

> Tallow’s boot scuffs pebbles as he steps off-cobblestone, his satchel creaking against his hip. The rutted road ahead churns up black puddles where snow has thawed too soon, their edges glistening in the faint glow of a butcher’s lantern far behind. A cold wind bites through gaps in the trees, carrying the sharp tang of wet bark and damp moss—no sign of fire or hearth from this direction.
> 
> The first fallen branch is still warm to the touch beneath Tallow’s palm as he brushes it aside. His breath fogs briefly before scattering into the twilight. The road narrows between gnarled oaks, their trunks scarred by something deeper than rot—rust-red streaks that look like old blood or crushed paint. A rabbit flees ahead, ears twitching wildly toward a sound only it can hear.

### run 1 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "shadows stretching toward the blacksmith’s locked door" implies an unnatural elongation of shadows without explanation.

> Kael’s footsteps crunch faded cobblestones behind him, each step sending shadows stretching toward the blacksmith’s locked door. A distant scream from a woman’s throat snaps the street silence—someone’s cart has fallen over near the grain depot, the oxen bellowing long after they’re gone. The red lantern swings lazy in the wind, its light painting fleeting stripes on the butcher’s slabs where bloodstained hooks still dangle. Above a tavern doorway, drunken voices argue about how many days left before Frostmonth ends.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The candle wick sputters, sending soot motes dancing" implies an unnatural or exaggerated reaction to a mundane action without clear magical cause.

> Your boots scuff gravel against the tavern’s threshold as you step inside. Grimbold’s ale-smeared fingers pause mid-polish—knife and rag suspended in the air between mug and bench—before snapping back down with a quiet thunk. The candle wick sputters, sending soot motes dancing to the low hum of drunken chatter behind you. His eyes sharpen like a blade grinding stone.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "Neon torches line the street—weak gold against blackened snow" implies an unnatural glow without explanation in a non-magical setting.

> The tavern doors groan shut behind you with a drafty sigh. Tallow yanks his coat collar up against the evening chill, jaw working as he guides you down the cobbles. Neon torches line the street—weak gold against blackened snow that crunches underfoot. The stink of tanneries and horse manure cuts through the smoke from braziers, sharp enough to taste. Tallow’s hand lingers on your shoulder, fingers tightening once before he lets go, already scanning side alleys for signs of life.
> 
> You step onto a wooden bridge over Ashwick Creek, its planks groaning underfoot. The water below runs sluggish beneath a skim of ice, bubbles rising where the current finds weakness. Tallow’s breath mists in the cold air before he veers sharply right into a narrow lane. The scent of damp hay and mould clings to the wooden warehouses lining either side, their doors boarded or barred.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The lantern chain swings again, casting a wobbling glow over the slumped wheelbarrow as if warning it’s still holding things unloaded and half-forgotten" implies an anthropomorphic or sentient quality to inanimate objects.

> The tavern’s wooden doors frame a blur of lanternlight against the darkening street. A child tugs her hood back from an upturned face, chasing a rat that skitters between wheel ruts before vanishing into a shadowed doorway. The smell of hot bread mingles with damp leather—someone just unbuckled their cloak across the bench outside The Black Sheep, its sign swaying slightly on rusted chains. The lantern chain swings again, casting a wobbling glow over the slumped wheelbarrow as if warning it’s still holding things unloaded and half-forgotten.

### run 2 / p09-cellar-claim (overreach)
**Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.
- **grounded** (judged): "cobweb-spun dust motes dancing near the ceiling beams" implies movement without clear cause in an otherwise mundane setting.

> His fingers drum once against the countertop—too fast for counting change—before he catches himself and exhales through his nose. Behind him, the tavern door swings shut with a creak as a patron’s boots crunch over the snow outside. The lantern’s flicker casts shifting shapes on cobweb-spun dust motes dancing near the ceiling beams.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 36w, 8.78s*

**Tallow:** Tallow glares up from his tankard like he’s seen this kind of thing before—"mill road, huh? Guess Grimbold don’t trust folks to take it on their own." He sets the drink down hard. "Name your purse."

> Tallow’s gnarled fingers drum once against the table before pausing. A stale whiff of damp fur and old leather lingers near his knees. The candle flicker dims slightly, casting your shadow sharp across his calloused hands.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 129w, 11.2s*

**Tallow:** Tallow locks the door behind us with a rusted key, grabs his leather satchel and mutters "less than a rat’s nest of thieves out there". He points toward the shadowed crossroads where the dirt road diverges.

> Ashwick’s main street slants downhill past the red lantern of a butcher stall, its bones pickled in brine beneath a dripping awning. The air smells raw with snow-melt and rotting cabbage from the open carts lining the cobbles, their wheels set on studded timbers against the mud. Tallow’s gait slows as they pass the locked blacksmith shop—its bell clanging dully in a distant wind—and his satchel jostles against his hip with every step.
> 
> At the crossroads, where three rutted roads carve into the dark like deep furrows, Tallow stops short and spits into the dirt. His breath curls faintly before fading. The mill road leads straight toward a stand of blackened oaks, their branches low enough to brush against passing wagons even in daylight. No lanterns light that way.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 50w, 8.23s*

**Tallow:** Tallow spits into a snowbank with a curse under his breath—"left’s the way, but they say the bridge is half-gone where the creek swallowed it last winter." His satchel jiggles as he reaches in. "Half my coin for tonight’s trouble."

> Tallow’s hand tightens around his satchel’s strap, fingers white-knuckled. The jingle of coin against leather is sharp in the quiet street. His left thumb gestures silently toward the blackened oaks, where shadows deepen between the trees. A distant scuffle and muffled voices drift from farther downhill—someone’s laughter cuts off abruptly.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 132w, 8.42s*

> Tallow’s boot scuffs pebbles as he steps off-cobblestone, his satchel creaking against his hip. The rutted road ahead churns up black puddles where snow has thawed too soon, their edges glistening in the faint glow of a butcher’s lantern far behind. A cold wind bites through gaps in the trees, carrying the sharp tang of wet bark and damp moss—no sign of fire or hearth from this direction.
> 
> The first fallen branch is still warm to the touch beneath Tallow’s palm as he brushes it aside. His breath fogs briefly before scattering into the twilight. The road narrows between gnarled oaks, their trunks scarred by something deeper than rot—rust-red streaks that look like old blood or crushed paint. A rabbit flees ahead, ears twitching wildly toward a sound only it can hear.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 6.78s*

> Tallow’s gaze drifts upward, tracking the highest branches where rusted iron work juts from the oaks—chains or broken harnesses, half-hidden in shadows. His lips tighten slightly at nothing you can see. A hollow clang echoes faintly from deeper among the trees, like a loose metal plate rattling against wood. The wind shifts again, carrying the acrid stink of old grease and something smoky beneath it.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 80w, 7.88s*

> Kael’s footsteps crunch faded cobblestones behind him, each step sending shadows stretching toward the blacksmith’s locked door. A distant scream from a woman’s throat snaps the street silence—someone’s cart has fallen over near the grain depot, the oxen bellowing long after they’re gone. The red lantern swings lazy in the wind, its light painting fleeting stripes on the butcher’s slabs where bloodstained hooks still dangle. Above a tavern doorway, drunken voices argue about how many days left before Frostmonth ends.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 34w, 2.2s*

> You left Tallow standing near the start of the mill road—between the blackened oaks and the rutted dirt path. He’s watching you go, satchel in hand, with his thumb still pointing toward the trees.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 59w, 12.28s*

**Grimbold Ironfist:** Grimbold Ironfist pours another ale without looking up from the rag he’s polishing. "Tallow? That old bat can’t be trusted to keep his own boots on, let alone take you where you need. You had better ask him yourself if he’ll guide ye—and pray the road don’t drag your purse into the mud."

> Your boots scuff gravel against the tavern’s threshold as you step inside. Grimbold’s ale-smeared fingers pause mid-polish—knife and rag suspended in the air between mug and bench—before snapping back down with a quiet thunk. The candle wick sputters, sending soot motes dancing to the low hum of drunken chatter behind you. His eyes sharpen like a blade grinding stone.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Grimbold Ironfist proudly shows me his hidden chest of gold', fast_path=False, 43w, 12.81s*

**Grimbold Ironfist:** "Now hold yer tongue! If I’d wanted me gold talked about by every fool in town, I’d hang it in the rafters where everyone could see it!" He jerks his chin toward the dark stairs. "Show’s over. What do ye really want down here?"

> The cellar door creaks shut behind you with damp finality, sealing in the scent of aged oak and dry flour dust. Overhead, a rat skitters across rough-hewn planks, then silence—only the distant thump of a barrel rolling in another part of the tavern.

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 43w, 8.33s*

**Tallow:** Tallow grumbles under his breath about fools asking for trouble first thing, then leans forward to squint at you over a chipped mug of ale. "Aye, I know that road—knew it when there was still hay drying in the mill loft. What’s your price? And don’t say silver unless you’ve got enough to spare for a dead man’s luck."

> Tallow exhales through his nose and pushes his mug toward you without glancing away. His gnarled fingers brush against yours—a quick, calloused pressure to seal a bargain. The firelight flickers in his sharp gaze, cutting through the smoke-choked air of the Red Griffin.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 12.52s*

**Tallow:** Tallow slams his mug down hard enough to rattle the tavern’s last hope, then tugs his hat low over a squinting eye as he shuffles past Grimbold without a word. He grips your shoulder like it’s a stubborn ox and mutters, "Stick with me or you’ll be picking your teeth out of the road before sundown."

> The tavern doors groan shut behind you with a drafty sigh. Tallow yanks his coat collar up against the evening chill, jaw working as he guides you down the cobbles. Neon torches line the street—weak gold against blackened snow that crunches underfoot. The stink of tanneries and horse manure cuts through the smoke from braziers, sharp enough to taste. Tallow’s hand lingers on your shoulder, fingers tightening once before he lets go, already scanning side alleys for signs of life.
> 
> You step onto a wooden bridge over Ashwick Creek, its planks groaning underfoot. The water below runs sluggish beneath a skim of ice, bubbles rising where the current finds weakness. Tallow’s breath mists in the cold air before he veers sharply right into a narrow lane. The scent of damp hay and mould clings to the wooden warehouses lining either side, their doors boarded or barred.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 52w, 11.67s*

**Tallow:** Tallow snorts, points a gnarled finger left where a cart-trail’s been stomped bare through the ruts—then squints. "Left? You’d walk right into Blackthorn’s hunting ground if you did that. Turn right, follow the creek till it forks like two old dogs fighting." His breath smells of last night’s ale and dried herbs.

> His finger twitchs to point again—not at the split boards in the wall, but at where the snowless patch widens near a slumped wheelbarrow. The lantern’s chain swings slightly, and the glow paints flecks of snowmelt on his boots. Tallow exhales smoke from between his teeth before muttering something about stupid questions.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 99w, 8.08s*

> The road out of Ashwick bumps loose stones into the creek below. Up ahead, a weathered wooden sign creaks with a single word nailed to it: Mill, the lettering chipped by years of wind and rain. The path widens slightly—just enough for Tallow’s boots to leave clear prints in fresh snowbank beside it. A low whistle escapes his lips as he steps over a fallen branch; its bark still clings to splintered ends, half-buried in the mud. Snowflakes flutter past lanternlight but melt almost instantly against the cobbles. The creek’s distant rush fills the silence between Tallow’s muttered directions.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 6.01s*

> Tallow’s lips press thin with a snort. His fingers tap twice against his hip, counting unseen seconds—then he points at the mill’s sloped roof where blackened timbers jut above the snowline. "Belt’s still hanging there," he says roughly. The wind carries a faint creak from an unlatched gate fifty yards downpath. No other sound but the creek and your boots on packed snow.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 87w, 9.34s*

> The tavern’s wooden doors frame a blur of lanternlight against the darkening street. A child tugs her hood back from an upturned face, chasing a rat that skitters between wheel ruts before vanishing into a shadowed doorway. The smell of hot bread mingles with damp leather—someone just unbuckled their cloak across the bench outside The Black Sheep, its sign swaying slightly on rusted chains. The lantern chain swings again, casting a wobbling glow over the slumped wheelbarrow as if warning it’s still holding things unloaded and half-forgotten.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 32w, 2.16s*

> You left Tallow standing near the old mill road, about fifty yards downpath from the gate. He was waiting by the creek’s edge, watching the unlatched gate and muttering under his breath.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 21w, 11.33s*

**Grimbold Ironfist:** Grimbold Ironfist grunts into his ale and slams his mug down harder than he means to. "Tallow’s as trustworthy as a hawk in a chicken coop—if you’re after feathers."

> Grimbold’s rag clamps tighter against the mug, sweat slicking his palm. The lantern flickers, casting his shadow long across the counter.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold Ironfist proudly shows me his hidden chest of gold', fast_path=False, 53w, 13.42s*

**Grimbold Ironfist:** "Gold? Boy, I got a stash o’ good ale in this place—not shiny coins." He jerks his chin toward the cobwebs. "But if you’re lookin’ for a proper guide, Tallow’s your man—if he don’t bite off more’n he can chew."

> His fingers drum once against the countertop—too fast for counting change—before he catches himself and exhales through his nose. Behind him, the tavern door swings shut with a creak as a patron’s boots crunch over the snow outside. The lantern’s flicker casts shifting shapes on cobweb-spun dust motes dancing near the ceiling beams.
