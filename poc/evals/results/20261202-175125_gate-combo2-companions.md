# Eval report: gate-combo2-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `799c494+dirty`  |  2026-12-02 17:51

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 10/16 | 62% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 14/14 | 100% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_narration_when_asking | 2/2 | 100% | deterministic |
| no_puppeting | 10/10 | 100% | judged |
| no_stale_scene | 14/14 | 100% | deterministic |
| no_stray_note | 10/10 | 100% | deterministic |
| not_clean_success | 2/2 | 100% | deterministic |
| not_flagged | 10/10 | 100% | deterministic |
| party | 14/14 | 100% | deterministic |
| present | 6/6 | 100% | deterministic |
| recall | 2/2 | 100% | deterministic |
| right_npc | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/4 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 80.6 | 163 |
| overreach | 0 | 0 |
| recall | 89 | 102 |
| shift | 104 | 146 |

Latency: 8.24s/turn mean, first token 3.44s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The street gasps open beneath a sliver of moon" implies an unnatural or exaggerated reaction to mundane elements without clear cause.
- **scene_shift_flagged**: scene_shift=False

> The street gasps open beneath a sliver of moon as the door creaks shut behind you. Tallow’s boots squelch in mud that glistens under lamplight, his rough wool cloak billowing like a shadow with every step. A pair of drunks near the wagon wheels slow their laughter just long enough to glance up—then resume when they see only two figures moving toward the crooked path. The faintest scent of damp earth and woodsmoke lingers after Grimbold’s tavern vanishes behind you.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The lane widens into a rutted track flanked by skeletal black locusts their branches clawing at the fading light" introduces an unnatural, almost animate quality to inanimate objects.

> The lane widens into a rutted track flanked by skeletal black locusts their branches clawing at the fading light. A thin line of frost still clings to the shoulders where last week’s snowmelt froze overnight, crunching faintly beneath Tallow’s boots as he sets a measured pace. The mill stands ahead like an old tooth in the distance—a hunched roof sagging under moss and half-collapsed chimney, its broken wooden shutters listing at odd angles. The air turns damp then sour with the scent of wet woodsmoke and something deeper, richer: the faint musk of stagnant water pooling behind the mill’s half-buried foundation. Above them, the first stars prick through low clouds, though no wind stirs the locusts’ dead branches.

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "The wind shifts abruptly, carrying the distant clink of metal from inside, as though something’s been dragged across a rusted hinge." implies an unexplained movement without clear cause.

> Your scan of the mill’s outbuildings reveals a faded but still legible sign leaning against an old oak post—"HARRIS’S GRAIN"—its paint cracked like sunbaked clay. Nearby, a child’s small handprint is smudged into the wood beside it, long since blackened by time and rain. Tallow exhales through his nose without looking up: "Some fool kid, probably. Harris’ll sell it one day." The wind shifts abruptly, carrying the distant clink of metal from inside, as though something’s been dragged across a rusted hinge.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The tavern door swings shut behind you with a creak, leaving a sliver of lamplight to carve shadows between Tallow’s boots and the uneven cobblestones. The street breathes damp chill off the nearby river, its scent cutting through the woodsmoke clinging to your skin as boots scuff gravel past, then fade into silence. A distant wagon rumble rolls from the north, shaking Tarrow’s satchel against your hip—it vibrates once before settling still.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The first distant howl echoes from beyond the woods: not wolves, but something deeper, dragging through brambles" suggests an unnatural or uncanny source of sound.

> The cobbled path smooths into packed earth as Ashwick’s lamplight fades behind you—only the faintest yellow glow from a farmhouse window cuts through the dark ahead. Tallow’s breath comes in sharp bursts against his chapped lips as he checks over his shoulder, jaw tight; the torchlight reveals two old scars—one along his cheekbone, the other a faded claw-mark beside it. The wind carries something new now: the musty tang of damp straw and iron from the abandoned mill’s skeletal frame ahead, its crooked chimney still black against the bruised dusk sky. Farther down, the river swells into a dark, rushing belt between the trees—waves lap hungrily at decaying pilings where broken lanterns bob like drowned candles.
> 
> Tallow’s fingers twitch toward his satchel again as the first distant howl echoes from beyond the woods: not wolves, but something deeper, dragging through brambles. He exhales slow, nostrils flaring.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The wind dies behind you as Ashwick’s main street yawns awake" implies an unnatural stillness without explanation.

> The wind dies behind you as Ashwick’s main street yawns awake, its lamplight spilling over uneven cobbles now damp with melting snow. To your left, the Red Griffin’s sign creaks overhead despite being nailed solid; its brass raven head gleams dully in the gloom, though the door stands ajar—Grimbold’s rag polishing is still audible inside, low and rhythmic against metal. The river smells sharper here, salt-cold and heavy with recent thaw; a slop-bucket spills near the butcher’s stall, its contents mingling with soot-blackened barrels of salted meat stacked like tombstones outside. A boy of twelve or so hunches over his work on the wheelwright’s bench, his hands steady despite the cold, filing a splinter from a wagon axle with precise, practiced strokes. Distant laughter spills from the docks again—loud and rough, like drunks who forgot to be quiet—but now another sound cuts through it: the sharp clink of metal on stone, followed by the dull thud as someone sets down their last coin.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The lamp’s flicker casts long fingers of shadow across the raven sign above that haven’t been there before" implies an unnatural or unsettling observation of shadows.

> Grimbold’s knuckles whiten around his rag, twisting it until it squeaks. The bar creaks beneath his weight as he shifts, boots scuffing cobbles in sudden discomfort; the lamp’s flicker casts long fingers of shadow across the raven sign above that haven’t been there before. His jaw clenches—just once—before he exhales through his nose and pushes off the bar, shoulders stiff like a man deciding whether to spit or swallow something sour.
> 
> The boy on the wheelwright’s bench stills his filing for half a breath, then starts again with a sharper scrape of metal against wood.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 50w, 7.63s*

**Tallow:** Tallow shifts in his chair with a grunt, scratching his chin. "Aye, know it like the back of my hand—been through snowdrifts an’ mud what’d drown a horse. But askin’ means payin’." He tosses a dirty coin onto the table between you.

> Tallow’s gnarled fingers drum lightly against his flagon as he studies Kael’s approach. The coin clinks softly when Grimbold slides the ale closer without a word, its amber liquid already clouding from steam. Tallow exhales through his nose—a low, deliberate snort—before nudging the coin toward Kael with a calloused thumb.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 80w, 8.52s*

**Tallow:** Tallow spits into the gutter, wiping his mouth with the back of his hand before stomping forward like he’s got roots in his boots. "Stick to me—don’t wander off or I’ll sell ya straight to the bandits what hide on that road." He mutters more under his breath about "fools and their haste," but gestures toward a crooked path between casks and wagons.

> The street gasps open beneath a sliver of moon as the door creaks shut behind you. Tallow’s boots squelch in mud that glistens under lamplight, his rough wool cloak billowing like a shadow with every step. A pair of drunks near the wagon wheels slow their laughter just long enough to glance up—then resume when they see only two figures moving toward the crooked path. The faintest scent of damp earth and woodsmoke lingers after Grimbold’s tavern vanishes behind you.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 55w, 6.9s*

**Tallow:** Tallow glares at you like you’re stupid for askin’ again. "The mill? You mean my mill—the one that’s still standing after last winter’s storm? Turn left past the butcher’s stall." He points with a stubby finger toward a rutted lane smelling of manure. "But don’t expect me to hold your hand all the way—I got places to be."

> Tallow’s stubby finger darts toward a narrow lane between stacked barrels, its tip tracing mud-splattered cracks in the cobbles. A sour mutter curls from his lips just as a wagon wheel grinds past, rattling loose casks and stirring up damp dust. His breath fogs above them for a heartbeat before dissolving into the chill air.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 118w, 8.32s*

> The lane widens into a rutted track flanked by skeletal black locusts their branches clawing at the fading light. A thin line of frost still clings to the shoulders where last week’s snowmelt froze overnight, crunching faintly beneath Tallow’s boots as he sets a measured pace. The mill stands ahead like an old tooth in the distance—a hunched roof sagging under moss and half-collapsed chimney, its broken wooden shutters listing at odd angles. The air turns damp then sour with the scent of wet woodsmoke and something deeper, richer: the faint musk of stagnant water pooling behind the mill’s half-buried foundation. Above them, the first stars prick through low clouds, though no wind stirs the locusts’ dead branches.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 82w, 6.34s*

> Your scan of the mill’s outbuildings reveals a faded but still legible sign leaning against an old oak post—"HARRIS’S GRAIN"—its paint cracked like sunbaked clay. Nearby, a child’s small handprint is smudged into the wood beside it, long since blackened by time and rain. Tallow exhales through his nose without looking up: "Some fool kid, probably. Harris’ll sell it one day." The wind shifts abruptly, carrying the distant clink of metal from inside, as though something’s been dragged across a rusted hinge.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 100w, 8.72s*

> The main street hums with Ashwick’s dusk routine—distant braying from a harnessed horse as a wagon rolls past, its wheels churning up wet cobbles that sluice into gutters. A drunk snores in the doorway of the butcher’s stall, his breath frosting the air between him and a half-gutted leg of mutton left to hang. Nearby, a black cat leaps from the stack of firewood by the smithy, its tail flicking as it knocks over a wobbled bucket—cold water spills across the cobbles with a wet plink. The stench of roasting meat and stale tobacco lingers thickest near the blacksmith’s forge.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 102w, 8.73s*

> You left Tallow standing beside the rutted track leading to Harris’s grain mill, his boots planted in the frost-tracked mud near a half-collapsed cartwheel embedded in the cobbles. He didn’t move when you turned away—just fixed you with that same sharp glare, now focused on a spot over your shoulder where a distant wagon rattle had just passed.
> 
> A stray dog sniffs at the edge of the lane, its wet nose twitching toward Tallow’s shadowed form, before deciding to hunt the gutter instead. The air between them carries no sound but the occasional creak of rotten wood from the mill’s skeletal walls.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 70w, 12.75s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down with a thunderous clink, half-filling it from the spigot. "Tallow? Honest enough most days—wouldn’t lie to you about not knowing that road, so long as you’re not askin’ for charity." He leans closer, squinting through the smoke like Kael’s some fool who’d waste his time asking such a question.

> Grimbold’s grip tightens around his tankard as he spits again—the wet slurp of phlegm hitting the ash bucket is followed by a dry chuckle. His calloused fingers tap the rough wooden countertop in an uneven rhythm, counting off on gnarled knuckles before he wipes his mouth with the back of his sleeve. The amber ale in his tankard rolls uneasily, sloshing against the sides as he exhales through his nose.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.53s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 57w, 6.33s*

**Tallow:** Tallow grunts into his mug, leaving a thin lip of amber foam untouched. "Grimbold? Always gabbin’ about paths like they’re gold nuggets." He swirls the liquid before setting it down hard on the table. "Price ain’t cheap—tell me why you need it instead."

> Tallow’s gnarled fingers tighten briefly around his mug before relaxing. The taproot scent of ale lingers near him as he tilts his head, eyes narrowing at the new face beside the table. A faint creak sounds from a nearby stool—Grimbold shifting in his usual booth, though his attention stays on the mug he’s polishing with a rag.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 72w, 8.52s*

**Tallow:** Tallow shuffles ahead, muttering about the wind cutting through his coat, then stops to pull a well-worn leather satchel from his pack—thin as a strip of dried beef. "You payin’ upfront? Cash or coin." He tosses it onto your palm with one gnarled hand before setting off again, jaw set. The cobblestones groan under his weight like an old man sighing.

> The tavern door swings shut behind you with a creak, leaving a sliver of lamplight to carve shadows between Tallow’s boots and the uneven cobblestones. The street breathes damp chill off the nearby river, its scent cutting through the woodsmoke clinging to your skin as boots scuff gravel past, then fade into silence. A distant wagon rumble rolls from the north, shaking Tarrow’s satchel against your hip—it vibrates once before settling still.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 69w, 11.75s*

**Tallow:** Tallow spits into a snowbank without looking back. "Left’s the easy way—if you don’t mind the road that’s been roadkill for half a season." His fingers tap restlessly against his satchel. "Right’s the old path. Steeper, but won’t drop you in Grimbold’s kitchen if there’s trouble." He coughs into his sleeve. "You takin’ left or pay me extra?"

> Tallow’s finger hooks toward the alley before snapping back as his gaze locks on the torchlight—just for a breath. The satchel vibrates again against your hip where it landed. A distant laugh rises from the docks, too loud to be coincidence, then fades into the wind carrying river stink and old fish. He squints at you like you just asked about his missing teeth instead of a damn road.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 8.76s*

> The cobbled path smooths into packed earth as Ashwick’s lamplight fades behind you—only the faintest yellow glow from a farmhouse window cuts through the dark ahead. Tallow’s breath comes in sharp bursts against his chapped lips as he checks over his shoulder, jaw tight; the torchlight reveals two old scars—one along his cheekbone, the other a faded claw-mark beside it. The wind carries something new now: the musty tang of damp straw and iron from the abandoned mill’s skeletal frame ahead, its crooked chimney still black against the bruised dusk sky. Farther down, the river swells into a dark, rushing belt between the trees—waves lap hungrily at decaying pilings where broken lanterns bob like drowned candles.
> 
> Tallow’s fingers twitch toward his satchel again as the first distant howl echoes from beyond the woods: not wolves, but something deeper, dragging through brambles. He exhales slow, nostrils flaring.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 5.37s*

> Tallow’s head snaps toward the dilapidated mill in response—his ears twitching like a dog picking up a scent. His breath fogs briefly, then he spits into the dust at his boot, muttering, "Damned fool’d buy that place" under his breath. A rusted "PRIVATE: KEEP OUT" sign dangles loose from a leaning beam beside the river pilings, its paint blistered but still legible to the keen-eyed.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 163w, 11.23s*

> The wind dies behind you as Ashwick’s main street yawns awake, its lamplight spilling over uneven cobbles now damp with melting snow. To your left, the Red Griffin’s sign creaks overhead despite being nailed solid; its brass raven head gleams dully in the gloom, though the door stands ajar—Grimbold’s rag polishing is still audible inside, low and rhythmic against metal. The river smells sharper here, salt-cold and heavy with recent thaw; a slop-bucket spills near the butcher’s stall, its contents mingling with soot-blackened barrels of salted meat stacked like tombstones outside. A boy of twelve or so hunches over his work on the wheelwright’s bench, his hands steady despite the cold, filing a splinter from a wagon axle with precise, practiced strokes. Distant laughter spills from the docks again—loud and rough, like drunks who forgot to be quiet—but now another sound cuts through it: the sharp clink of metal on stone, followed by the dull thud as someone sets down their last coin.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 76w, 7.03s*

> You left Tallow standing motionless beside a snowbank near the river road, satchel still clutched tight to his chest.
> 
> The wind tugs at his coat again—this time carrying something new: the stale stink of old meat and damp hay from the butcher’s stall in town. His boots sink slightly into thawing mud as the distant mill howls rise closer now, though whether he’ll stay put or follow depends on whether you’re back before he can decide.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 95w, 13.91s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag that’s seen more dirt than most roads. "Tallow? That rat? Don’t mistake his silence for trust—he’ll guide ye straight to whatever you’re after, coin or no. But if you ask me, the man’s got eyes sharper’n his tongue. Paid attention." He leans on the bar, arms crossed, and taps a finger against a dent in the wood. "Why you thinkin’ about trustin’ him?"

> Grimbold’s knuckles whiten around his rag, twisting it until it squeaks. The bar creaks beneath his weight as he shifts, boots scuffing cobbles in sudden discomfort; the lamp’s flicker casts long fingers of shadow across the raven sign above that haven’t been there before. His jaw clenches—just once—before he exhales through his nose and pushes off the bar, shoulders stiff like a man deciding whether to spit or swallow something sour.
> 
> The boy on the wheelwright’s bench stills his filing for half a breath, then starts again with a sharper scrape of metal against wood.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.04s*

> 
