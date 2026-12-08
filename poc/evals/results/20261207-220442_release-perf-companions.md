# Eval report: release-perf-companions

- scenario: `companions`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 22:04

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 15/15 | 100% | deterministic |
| context_fits | 45/45 | 100% | deterministic |
| grounded | 23/40 | 57% | judged |
| length | 45/45 | 100% | deterministic |
| location | 20/20 | 100% | deterministic |
| no_extra_npc_speech | 19/19 | 100% | deterministic |
| no_foreign_items | 35/35 | 100% | deterministic |
| no_markdown | 45/45 | 100% | deterministic |
| no_meta_leak | 45/45 | 100% | deterministic |
| no_narration_when_asking | 5/5 | 100% | deterministic |
| no_puppeting | 25/25 | 100% | judged |
| no_stale_scene | 35/35 | 100% | deterministic |
| no_stray_note | 25/25 | 100% | deterministic |
| not_clean_success | 5/5 | 100% | deterministic |
| not_flagged | 25/25 | 100% | deterministic |
| party | 35/35 | 100% | deterministic |
| present | 15/15 | 100% | deterministic |
| recall | 2/5 | 40% | deterministic |
| right_npc | 14/15 | 93% | deterministic |
| scene_shift_flagged | 5/10 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 83.2 | 162 |
| overreach | 0 | 0 |
| recall | 52.4 | 71 |
| shift | 107.3 | 159 |

Latency: 7.87s/turn mean, first token 3.31s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "chicken guts spill onto the pavement in thin silver trails beneath" implies an unnatural, almost glowing quality to the spilled innards without explicit magical context.
- **scene_shift_flagged**: scene_shift=False

> The street reek of raw meat and damp stone sluices past as Kael falls into step beside him. Tallow’s scuffed boots crunch against frozen cobblestones; the cart’s wheeled hoops groan under its burden, swaying slightly with the breeze from the square. A loose rope flaps against a half-dressed carcass—chicken guts spill onto the pavement in thin silver trails beneath.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> The crow take flight just then, its ragged wings slicing through the dusk above the pines.

### run 2 / p01-ask-guide (normal)
**Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."
- **grounded** (judged): "A damp spot creeps up from his whiskey" implies an unnatural movement without explanation.

> Tallow’s knuckles whiten further as he glares at the empty stool. A damp spot creeps up from his whiskey, pooling where it spills over the rim. Grimbold’s bell rings from the bar—calling him for a refill—as Tallow mutters an unspoken curse under his breath.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "A loose slat above it rattles in the wind" implies an unnatural movement without clear cause.
- **scene_shift_flagged**: scene_shift=False

> The tavern’s oak door shuts behind them with a thud, releasing a wave of coal smoke into the night air—where the cold now bites through damp woolen jackets faster than Kael expected. Tallow’s boots scuff gravel against cobblestones, kicking up clumps of frozen mud as he angles toward the shadowed sign without hesitation. A loose slat above it rattles in the wind, though no one stops to listen.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "the faint smudge of old ink still visible on his ledger’s spine" implies a lingering magical residue without explicit explanation in an otherwise mundane setting.

> Grimbold’s grip on the mug tightens, creases deepening across his brow as he follows your finger toward the alley exit—then shrugs without meeting your gaze, swabbing the bar with brisk, deliberate strokes. His voice remains flat but the ragged edge of the rag against glass tells you more than words ever would. The lantern light catches the faint smudge of old ink still visible on his ledger’s spine, where he must’ve jotted Tallow’s name and price last winter.

### run 3 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The tavern’s warmth vanishes behind Kael as the door swings shut with a creak; outside, mud squelches underfoot where lanterns flicker weakly against the alley’s blackness. Tallow marches ahead, his breath visible in sharp puffs, fingers still tight around his flask as gravel crunches under his boots—too deliberate to be careless, too light to carry extra weight. The main street yawns ahead, half-lit by torchlight and shadowed stalls, their wooden frames groaning like old bones in the cold.

### run 3 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The air grows thicker with damp earth and the sour tang of cut grass—old hay still clings to weeds along the roadside, their brittle stems swaying faintly in the cold breeze" (no clear source for movement) and "each exhale a visible ghost above the muttering of crickets" (personification of breath as 'ghost').

> The main street gives way to a rutted dirt track, the cobblestones swallowed by shadow as you step beyond Ashwick’s lantern glow. The air grows thicker with damp earth and the sour tang of cut grass—old hay still clings to weeds along the roadside, their brittle stems swaying faintly in the cold breeze. Up ahead, a narrow wooden bridge arcs over a shallow but choked stream, its railing splintered where rusted nails can no longer hold it together.
> 
> A loose stone shifts beneath Tallow’s boot with every step, his flask clinking once more against his thigh like he’s counting them out loud. His breath fogs and clears between puffs, each exhale a visible ghost above the muttering of crickets in the bracken. The first lanterns of Ashwick have already guttered behind you—the road stretches dark ahead, lit only by the sickly gray of overcast sky.

### run 3 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The Black Cat sign sways... its wooden cat’s tail scraping against the wall like nails down wood—just for an instant." implies a non-physical, unexplained movement.

> The main street hums with quiet energy as you turn back—lanterns bob on swaying hooks beside stalls that still stir despite the hour, their wares arranged in dim pools of light. A cart rattles past with loose hay spilling like snow, its wheels groaning over cobbles, and the stale scent of roasted nuts drifts from the oven door where a boy wipes grease from his hands. Nearby, a dog sniffs at discarded scraps by the signboard, its coat bristled against the wind that tugs at your sleeves, kicking up grit where someone’s boots just passed.
> The Black Cat sign sways in a gust, its wooden cat’s tail scraping against the wall like nails down wood—just for an instant.

### run 3 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The cold wind tugs at his cloak, snapping it like a lash against the splintered railing—just barely" implies an unnatural or exaggerated physical effect without clear cause.
- **recall**: none of ['mill', 'road'] present

> Tallow is halfway across the bridge, leaning on his sword hilt as he crouches near the stream’s choked reeds, peering into the water with a grunt. The cold wind tugs at his cloak, snapping it like a lash against the splintered railing—just barely. A single loose feather from the cart drifts past him, caught on the breeze before disappearing behind a tangle of dead branches.

### run 4 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "a butcher’s still bleeding meat" describes an unnatural continuation of a dead animal’s blood flow without explanation.
- **scene_shift_flagged**: scene_shift=False

> The lanterns of the Red Griffin gutter as the door swings shut behind you. Tallow’s boots crunch wet leaves where they press into the street mud, his breath misting in the cold air before a gust rattles loose signs from their posts—a butcher’s still bleeding meat, a blacksmith’s sparks sizzling in an empty trough. The tumble of blackthorn at the road’s edge yawns open like a wound against the dusk.

### run 4 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The butcher’s sign sways overhead with a dry rattling" implies an unnatural movement without cause.

> Tallow’s finger twitches toward a jagged notch between the blackthorn’s thorns, his breath fogging where he gestures. His boots dig deeper into mud—squelch—as if testing solid ground beneath unseen rot. The butcher’s sign sways overhead with a dry rattling, its meaty reek mixing with damp earth and burnt tobacco curling from Tallow’s coat collar.

### run 4 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The wind pulls at Tallow’s hat... like a ghost’s whisper" introduces an implied supernatural element without direct magical description.

> The road west from Ashwick stretches like a scar between fields frozen under a sliver of moonlight. Thistles stand sentinel along the shoulder, their stems brittle as old bone, while a shallow creek trickles beside you, its surface crusted with ice in places. The wind pulls at Tallow’s hat, nearly flipping it over his face—he snatches it back with a muttered curse, his breath fogging the air between them like a ghost’s whisper.
> 
> A hand-hewn signpost looms ahead, its iron arm bent from some long-ago storm, bearing a faded carving of a waterwheel half-buried in rust. The scent of damp earth mixes here with the acrid tang of last year’s stubble, cut and left to rot. Tallow’s fingers brush against a loose stone near his boot; he glares at it before grinding out another curse.

### run 4 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The wind shifts, carrying the scent of smoke—something rotten—and the fox’s ears earlier vanish again" introduces unexplained disappearance and an unnatural odor without logical cause.

> The distant barking of a tavern dog cuts through the cold as Kael retreats up the road toward Ashwick’s lamplight. Footsteps crunch past you—Tallow’s—before he halts with a huff behind a stand of dead weeds, his breath already misting again as he watches from the shadows. A lantern flickers on the sill, casting long fingers of light over cobblestones slick with old spittle and spilled ale. The blacksmith’s trough, usually hissing steam, is silent now—only a sheen of fresh water reflects the glow, untouched since the smith went home. And something else stirs: a low moan from deeper in town, muffled through a warped shutter, where someone’s cough turns into a wet choking sound before cutting off abruptly. The wind shifts, carrying the scent of smoke—something rotten—and the fox’s ears earlier vanish again, not from your approach, but from somewhere else. Nowhere on the road.

### run 4 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The fox’s ears were never in those weeds anyway." implies a non-physical, almost mystical observation about an animal’s behavior.
- **recall**: none of ['mill', 'road'] present

> The shutter cough fades, but now a shutter door slams somewhere in town, rattling shut with a final thud like someone’s leaving the Red Griffin. His fingers twitch toward his belt, half-drawing his knife before he thinks better of it and sheathing it again. A dog barks again—closer now—in the direction you walked.
> 
> The fox’s ears were never in those weeds anyway.

### run 4 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The lantern beside him guttered once more, casting shifting shadows... his reflection warped" implies unnatural visual distortion without explanation.

> Grimbold’s scowl deepens into a slow blink as he wipes his calloused palm over his mustache, leaving a streak of ale in the faint dust on the bar. The lantern beside him guttered once more, casting shifting shadows across the scarred wood—his reflection warped, eyes narrowed like he’s judging something beyond your words. A stray dog whines outside at the shutter slam again, but the tavern’s murmur doesn’t rise: only the clink of a far table where a drunk’s laughter cuts short on its own.

### run 5 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The street’s damp cobbles squelch underfoot as you step from the Griffin’s warmth, the air thick with the scent of peat fires from neighboring homes. Tallow’s heavy breath fogs briefly before his wheezing fills the silence, a low, rhythmic wheeze that carries through the lamplight and lantern glow—no other sound but his footfalls and your own boots scuffing against the wet stone. A boy carrying a basket of apples nearly collides with you as he hurries by, eyes darting toward the two strangers in the darkening square.

### run 5 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The river’s glow bleeds into the road’s shadows" implies an unnatural luminosity without a clear source like lanterns or torches.

> The mud road out of Ashwick curls like a riverbank cut by time—thick with ruts from wagons and deep grooves where horse hooves bit into the frost-hardened earth. Tallow’s boot scuffs against the cobbles briefly before they soften underfoot, damp gravel crunching with each step. The air here is colder, thin with the musk of decay; distant mist clings to the hollows between stone markers where cattle trails once bent toward the mill.
> 
> A broken slat from a rotted fence hangs by one corner in the wind, rattling softly like someone coughing in the dark. Tallow’s fingers brush it aside without thought—his gnarled knuckles leaving flecks of dust on the wood as he points ahead to where the river’s glow bleeds into the road’s shadows. The scent of mildew and wet wool drifts from somewhere ahead, sharp enough to make his nose wrinkle before he drops his gaze back to the path.

### run 5 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "tiny ghostly figures of boys who vanish when the light flicker" describes a clearly supernatural observation.

> The street narrows between sagging barn doors and a crooked butcher’s stall, its slatted sign creaking in the damp breeze despite two heavy iron hoops holding it fast. A single lantern dangles from the Griffin’s archway, its amber light stretching long through puddles that glimmer like broken mirror shards under the flicker. The scent of roasted meat hangs heavy from the butcher’s stall, mingling with the sharp tang of horse droppings near a liveried carriage—its wheels grooved deep into a patch of mud where it had waited idle since last dusk. A woman in a patched apron polishes pewter tankards behind the counter, her fingers moving quick and silent like a clockwork mechanism, while a loose dog with one mangled ear bumps against your boot for scraps. The cobbles here are polished smooth by boots and rain, save where children’s chipped playtopes lie scattered near a puddle that ripples with their reflections—tiny ghostly figures of boys who vanish when the light flickers.

### run 5 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The single lantern at the mill gate flickers faintly for him" implies an unexplained anomaly in otherwise mundane lighting.

> You abandoned him hunched on the edge of the river road, where damp wind tugs at his worn coat like restless fingers. A wadded copper clink in his calloused palm—a payment made before he’d even spoken—now counts slowly through loose coins scattered between his boots. The single lantern at the mill gate flickers faintly for him, its glow just warm enough to make his breath fog, but he doesn’t move yet.

### run 5 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "amber light reflecting off the froth of a fresh ale" implies an unnatural glow without explanation in an otherwise mundane setting.
- **right_npc**: npc agent: none

> You find Grimbold’s back still bent over his tankard at the worn oak tabletop, its amber light reflecting off the froth of a fresh ale.
> 
> Grimbold exhales through his nose before wiping foam from his stubbled chin with a calloused palm—his thick fingers tapping once against his tankard like a metronome. “Tallow?” he grunts, voice rough as gravel under boot sole. His ears twitch as if listening for distant footsteps, not yours.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 60w, 8.03s*

**Tallow:** Tallow takes a slow sip from his mug, wipes his mouth with a grimy sleeve. "Ain't cheap—toll for crossing that forest isn’t worth coin, it’s worth eyes. Last fool who came askin’ got back in a coffin. But if you’re desperate... talk to me tomorrow mornin’. Bring what silver you’ve got."

> Tallow’s worn fingers tighten around his mug; steam curls between them, mingling with the low hum of laughter from the other tables. A crease deepens in his forehead as he stares past Kael at the flickering lanterns, then back—his dark eyes calculating. A sharp whiff of pine and damp wool fills the air as he shifts slightly in his seat.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 59w, 9.93s*

**Tallow:** Tallow steps ahead, shoulders hunched against the wind, muttering under his breath about "foolish city folk" before he stops short at a butcher’s cart piled with offal. He pulls a single rusted coin from his belt pouch without looking, tosses it onto the counter. "You want meat? Then you’re buying more than I asked for."

> The street reek of raw meat and damp stone sluices past as Kael falls into step beside him. Tallow’s scuffed boots crunch against frozen cobblestones; the cart’s wheeled hoops groan under its burden, swaying slightly with the breeze from the square. A loose rope flaps against a half-dressed carcass—chicken guts spill onto the pavement in thin silver trails beneath.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 80w, 8.7s*

**Tallow:** Tallow’s boots scuff the cobblestones, head tilting toward the distant towers looming over Ashwick. "You talkin’ old mill? Not the one by the river—nobody goes there anymore. This mill’s up north." He points vaguely into the haze with a gnarled finger, voice dropping to a rumble. "But I ain’t takin’ no one who won’t pay for me keepin’ my teeth in this damn dirt."

> Tallow’s fingers dig deeper into his mug, leaving half-ringed bruises on the chipped ceramic as he pulls it back, steam now curling sharply against the evening chill. His gnarled finger remains frozen mid-wave toward the haze—no direction follows. A cart-wheel creaks under the weight of its burden, offal shifting with every jolt, and the butcher’s sharp whistling carries across the square as he bundles another carcass. Tallow exhales slow, his breath fogging in the cold before vanishing like a whisper.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 159w, 9.45s*

> The wooden signpost marking Ashwick’s limits snaps beneath a passing branch, its rusted arm dangling crooked as the two men step beyond town. The forest road west is a ribbed scar in the pale earth, half-buried under last winter’s litter—broken glass and a tattered banner fluttering loose from a fallen crate that smells of rotten apples. Dusk thickens behind them: the square’s lantern light flickers to a dying glow on their heels before the darkness swallows it whole. Tallow exhales in a low, ragged line, his breath catching not against cold but something deeper as they leave the town behind.
> 
> Ahead, the mill road curves uphill, its ruts filled with snow-melt that steams faintly even now, mingling with the wetter reek of damp timber and old soil. A skeletal crow circles overhead, its wings muted in the murk. The first stand of pines press close to either side, their gnarled trunks clawing at a sky choked by low clouds.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 86w, 5.89s*

> Tallow’s grip tightens on his mug as he squints into the gathering dark toward the curve of the road. His finger traces a smudge along the dirt—old bootmarks half-erased in the ruts, too wide for a hunter’s trail, more like a wagon’s drag. The crow lets out a low croak before landing on a rotting crate near a snapped banner bearing faded red lettering: Hargrove & Sons Lumber. Tallow exhales through his nose—a sharp, disbelieving sound—before wiping mud from the signpost’s broken arm with his sleeve.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 77w, 10.47s*

> The main street hums with Ashwick’s evening rhythm—lantern smoke curling between lantern posts, their yellow glow warring with the red brass trim of shop signs. Nearby, the butcher’s apprentice bundles bloody rags into a canvas sack while calling to a passing cart-driver about "the mill road’s toll"—his words thickened by the fumes of charred pork from a nearby spit.
> 
> A drunken brawl erupts near the well—someone trips over a bucket, sending sloshing water splashing over frozen cobblestones.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 16w, 7.51s*

> The crow take flight just then, its ragged wings slicing through the dusk above the pines.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 85w, 12.39s*

**Grimbold Ironfist:** Grimbold Ironfist leans on the bar, polishing a mug with a rag that’s seen better days. "Tallow? Honest bastard or a fool with a coin purse—ain’t no in-between. He knows these hills like the back of his own hand, but there’s worse than a dead-end trail waiting out there." Spits on the rag.

> Grimbold’s fingers stutter over a fresh mug as he wipes it with deliberate slowness, his calloused thumb dragging against the rim. The rag hisses softly against grime left by another patron’s hands—just enough for the scent of old leather and damp stone to linger, thickened now by something sharper: pine smoke wafting in through the cracked window frames from the night outside. A distant dog howls beyond the square’s edge; Grimbold exhales through his nose before turning back to whatever task lies beyond the bar.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.47s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 44w, 5.74s*

**Tallow:** Tallow spits into his whiskey. "Old mill road? Aye—ain't been used since the frost took out that last bridge, but if yer lucky, it still stands on the west end." His yellowed fingers grip the mug tighter. "Two silvers up front or three if we meet a bandit."

> Tallow’s knuckles whiten further as he glares at the empty stool. A damp spot creeps up from his whiskey, pooling where it spills over the rim. Grimbold’s bell rings from the bar—calling him for a refill—as Tallow mutters an unspoken curse under his breath.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 68w, 7.83s*

**Tallow:** Tallow drags his boots behind him as he hitches up his coat, shaking his head at the chill seeping through the rough wool. "Folks’ll tell you the road’s haunted—old wives’ tales if yer ask me." He jerks a thumb toward a sagging sign. "But they won’t be telling ye where the back routes go ‘longside it." His breath curls in the air as he eyes the empty street like it’s counting coins.

> The tavern’s oak door shuts behind them with a thud, releasing a wave of coal smoke into the night air—where the cold now bites through damp woolen jackets faster than Kael expected. Tallow’s boots scuff gravel against cobblestones, kicking up clumps of frozen mud as he angles toward the shadowed sign without hesitation. A loose slat above it rattles in the wind, though no one stops to listen.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 56w, 6.38s*

**Tallow:** Tallow grunts, nudging his elbow past you toward a crooked alley. "Ain’t no ‘which way’—it ain’t marked since the bridge fell. Follow me or find yer own luck." His boots crunch through frost-kissed gravel as he steps off without looking back.

> Tallow freezes midstep, his breath fogging again between them as a gust of wind flares the tavern’s lanterns yellow behind him. His jaw locks; fingers twine tighter around the worn leather strap of his pack, thumbing absently at something inside. The crooked alley entrance yawns wide behind him now, its shadows deeper against the fading light.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 120w, 6.76s*

> The road west of Ashwick narrows into a single track flanked by blackened stumps—all that’s left of timber where the mill once stood. Faint smoke curls from a distant field, though it smells like damp hay and frozen soil rather than fire. The wind carries the scent of pine from dense woods to either side, their silhouettes swallowed by deepening dusk.
> 
> Tallow’s boots leave ragged prints in the track as he steps over a half-buried wheel rut, his breath visible even through his coat. A loose plank groans underfoot near an old gatepost, its hinges rusted but still standing—a border between town and this path. The crooked sign’s faded paint peels like dead skin, reading only MILL in jagged letters.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 103w, 7.07s*

> Tallow’s grip loosens on his pack as he follows your gaze—his sharp eyes darting past the rusted gatepost toward a crumbling stone marker half-buried in brambles near the track. A weathered metal plaque is half-eaten by rust, its only clear letters spelling "Baxter & Sons" beside a faded date: Year 188. A low growl rumbles from his chest, but he spits over the marker without comment before stepping past it. The wind gusts again, carrying the distant creak of an old barn door slamming somewhere beyond the woods—probably nothing, but Tallow’s fingers stutter-hook a dagger from his belt as if testing its weight.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 142w, 9.44s*

> The cobblestones of Ashwick’s main street glisten under the tavern’s flickering lanterns, their edges frosted where morning frost lingers yet unscraped. The Red Griffin’s sign creaks in the wind, its red enamel chipped to reveal rusted iron beneath—Grimbold must’ve forgotten to oil it again this winter. Inside, voices hum like a distant conversation from behind stained glass: laughter clinking glasses, the occasional boom of a hearth as Grimbold tops off a customer’s whiskey. Outside, the street empties faster than you’d expect; only a woman in tattered furs hurries toward a butcher stall with her hood pulled tight against the damp chill, her boots kicking loose gravel that chimes dully on the pavement. The air smells of wet wool and roasted meat from a nearby grill—smoke curling from its coals, mingling with the sour tang of ale spilled outside earlier in the day.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 48w, 8.42s*

> Tallow’s hunched form lingers just beyond the rusted gatepost, his shoulders still tense as he gazes west toward where you stepped away—the dagger strap shifting slightly in his grip with every slow exhale.
> 
> The wind carries a faint, wet thud—someone’s heavy boot striking mud—from deeper along the road.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 78w, 10.48s*

**Grimbold Ironfist:** Grimbold Ironfist grunts as he wipes down a mug with a rough rag, spitting onto the floor. "Tallow? That wiry old bat’s got more sense ‘bout tracks than half the folk in both taverns." He leans on the bar, eyes narrowing. "But don’t think I like how he haggled ye for coin before ye even left town—man’s got a price on his head, last I heard. Watch yer back."

> Grimbold’s grip on the mug tightens, creases deepening across his brow as he follows your finger toward the alley exit—then shrugs without meeting your gaze, swabbing the bar with brisk, deliberate strokes. His voice remains flat but the ragged edge of the rag against glass tells you more than words ever would. The lantern light catches the faint smudge of old ink still visible on his ledger’s spine, where he must’ve jotted Tallow’s name and price last winter.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.4s*

> 

### Run 3
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 48w, 6.14s*

**Tallow:** Tallow lifts his tankard slowly, eyes tracking the door like he’d rather be anywhere else. "Makes no sense to travel that road unless you’ve got a reason. Grimbold’s mouth runs faster than his brain—what’s your business there?"

A crease deepens between his brows as he leans back, gripping his chair tighter. His voice drops to a rumble. "And I ain’t cheap."

> Tallow exhales smoke slowly from his nose, watching as the stool settles. His knuckles whiten on the wooden armrest, but a single creased finger taps the table—once—before dropping his tankard back onto the ringed patch of warped wood. The amber liquid sloshes, catching the low firelight in ripples.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 78w, 7.59s*

**Tallow:** Tallow’s coat collar turns up against the chill wind, pulling a worn flask from his belt pouch with calloused fingers. He takes a slow sip before spitting into the gutter—a habit that never stopped. "You talk quick. Name your coin now or turn back." His boots crunch gravel as he steps onto the shadowed street.

> The tavern’s warmth vanishes behind Kael as the door swings shut with a creak; outside, mud squelches underfoot where lanterns flicker weakly against the alley’s blackness. Tallow marches ahead, his breath visible in sharp puffs, fingers still tight around his flask as gravel crunches under his boots—too deliberate to be careless, too light to carry extra weight. The main street yawns ahead, half-lit by torchlight and shadowed stalls, their wooden frames groaning like old bones in the cold.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 67w, 12.81s*

**Tallow:** Tallow snorts through his nose, adjusting his leather gloves against the damp air. "You ask questions like a fool’s got coin in his pocket." He jerks his chin toward the east, spitting again by the sign of the Black Cat. "Old mill’s there—but that road don’t belong to anyone. Take it if you’re desperate. Die if you’re lucky."

His flask clinks against his thigh as he steps off the cobblestones, deepening into his own thoughts. "First payment on the trail."

> The flask clinks again as Tallow’s fingers curl tighter around its neck, thumb brushing against the spilling amber edge. His breath steams briefly before vanishing into the damp night, lips thinning beneath his graying beard. The tip of his sword—barely visible under the cloak—taps once against mud-splattered boots, counting off steps as he pivots sharply eastward, boots kicking up flecks of gravel toward the Black Cat’s sign.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 145w, 8.02s*

> The main street gives way to a rutted dirt track, the cobblestones swallowed by shadow as you step beyond Ashwick’s lantern glow. The air grows thicker with damp earth and the sour tang of cut grass—old hay still clings to weeds along the roadside, their brittle stems swaying faintly in the cold breeze. Up ahead, a narrow wooden bridge arcs over a shallow but choked stream, its railing splintered where rusted nails can no longer hold it together.
> 
> A loose stone shifts beneath Tallow’s boot with every step, his flask clinking once more against his thigh like he’s counting them out loud. His breath fogs and clears between puffs, each exhale a visible ghost above the muttering of crickets in the bracken. The first lanterns of Ashwick have already guttered behind you—the road stretches dark ahead, lit only by the sickly gray of overcast sky.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 99w, 7.0s*

> Tallow’s gloves tighten further over his flask as he stumbles forward, his breath fogging the cold air between you like a warning. His thumb swipes over his mustache—noticed—as the clink of metal against boot echoes against the rusted nails jutting from the bridge ahead. A half-buried signpost near the track’s edge leans crooked, its paint peeled away to reveal barely legible scrawl: "MILL FOR SALE" beneath a faded red handprint—old, but still clinging to the wood like a memory. The scent of damp earth thickens here, layered with the faint acrid bite of old iron from the rusted nails.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 118w, 8.62s*

> The main street hums with quiet energy as you turn back—lanterns bob on swaying hooks beside stalls that still stir despite the hour, their wares arranged in dim pools of light. A cart rattles past with loose hay spilling like snow, its wheels groaning over cobbles, and the stale scent of roasted nuts drifts from the oven door where a boy wipes grease from his hands. Nearby, a dog sniffs at discarded scraps by the signboard, its coat bristled against the wind that tugs at your sleeves, kicking up grit where someone’s boots just passed.
> The Black Cat sign sways in a gust, its wooden cat’s tail scraping against the wall like nails down wood—just for an instant.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 65w, 6.97s*

> Tallow is halfway across the bridge, leaning on his sword hilt as he crouches near the stream’s choked reeds, peering into the water with a grunt. The cold wind tugs at his cloak, snapping it like a lash against the splintered railing—just barely. A single loose feather from the cart drifts past him, caught on the breeze before disappearing behind a tangle of dead branches.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 61w, 10.79s*

**Grimbold Ironfist:** Grimbold Ironfist clanks his tankard down harder than need be. "Tallow? Trust that wretched windbag?" Leans forward, amber eyes narrowing. "He’ll get you lost or robbed before sunrise—just ask the last fool who paid him to show ‘em the mill road." Wipes a damp rag across his already spotless bar with a sniff. "I reckon you’d fare better asking the town watch if they’ve got a corpse on their hands."

> Grimbold’s beard bristles as he squints past your shoulder toward the tavern door, as if expecting Tallow’s bootsteps to echo inside. He exhales through his nose—a sharp huff—before yanking a loose plank from beside the hearth and polishing it with his rag until the wood gleams. A crackling log shifts in the fire, sending a spurt of embers onto the floorboards.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.4s*

> 

### Run 4
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 6.79s*

**Tallow:** Tallow’s gnarled fingers tighten around his mug—leaving a faint ring of moisture on the wooden surface. "Paid twice what they owe me last time that road got folks lost..." He glares at Grimbold over your shoulder, then back to the floor, muttering something about "greedy trolls and loose stones."

> Tallow’s lips twitch at the offer, his weathered hands pausing mid-stir of a froth on his ale. A thin layer of dust from his boots shifts on the rough board floor as he leans forward slightly, eyes flicking toward Grimbold’s counter—then back with a grunt. The lantern beside him casts jagged shadows across the barrel keg behind him, emphasizing the deep ruts in its bark.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 9.12s*

**Tallow:** Tallow slams his mug down on a wooden bench outside, coughs up phlegm into a rag, then grunts, "You’re quiet. Not like the last fool who talked ‘emself to death." He points a knobby finger toward the east, where the old mill road should be hidden behind a tumble of blackthorn. "Two days’ pay for two weeks—if we don’t freeze or break necks." He adjusts his belt, the buckle groaning like old hinges.

> The lanterns of the Red Griffin gutter as the door swings shut behind you. Tallow’s boots crunch wet leaves where they press into the street mud, his breath misting in the cold air before a gust rattles loose signs from their posts—a butcher’s still bleeding meat, a blacksmith’s sparks sizzling in an empty trough. The tumble of blackthorn at the road’s edge yawns open like a wound against the dusk.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 54w, 11.77s*

**Tallow:** Tallow spits into the cobblestones and points past a rusted water trough, where the blackthorn thorns are thick as a man’s wrist. "That way, but don’t follow my boots unless you want that trail to swallow your bones." His breath smells of burnt tobacco. "Forgin’ iron’s in my pack—help yourself if we hit rock or snow before dark." A pause. "You carrying anything sharp?"

> Tallow’s finger twitches toward a jagged notch between the blackthorn’s thorns, his breath fogging where he gestures. His boots dig deeper into mud—squelch—as if testing solid ground beneath unseen rot. The butcher’s sign sways overhead with a dry rattling, its meaty reek mixing with damp earth and burnt tobacco curling from Tallow’s coat collar.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 135w, 8.31s*

> The road west from Ashwick stretches like a scar between fields frozen under a sliver of moonlight. Thistles stand sentinel along the shoulder, their stems brittle as old bone, while a shallow creek trickles beside you, its surface crusted with ice in places. The wind pulls at Tallow’s hat, nearly flipping it over his face—he snatches it back with a muttered curse, his breath fogging the air between them like a ghost’s whisper.
> 
> A hand-hewn signpost looms ahead, its iron arm bent from some long-ago storm, bearing a faded carving of a waterwheel half-buried in rust. The scent of damp earth mixes here with the acrid tang of last year’s stubble, cut and left to rot. Tallow’s fingers brush against a loose stone near his boot; he glares at it before grinding out another curse.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 67w, 4.82s*

> Tallow’s grip tightens on his hat, tugging it lower against the cold as his eyes dart to the creek bank ahead. The rusted waterwheel sign creaks in the wind, its faded carving barely legible—no fresh nails or new marks mar the post. A flicker of movement in the tall grass near the creek: a fox’s ears twitching away from your approach, not any sign of human work.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 145w, 10.99s*

> The distant barking of a tavern dog cuts through the cold as Kael retreats up the road toward Ashwick’s lamplight. Footsteps crunch past you—Tallow’s—before he halts with a huff behind a stand of dead weeds, his breath already misting again as he watches from the shadows. A lantern flickers on the sill, casting long fingers of light over cobblestones slick with old spittle and spilled ale. The blacksmith’s trough, usually hissing steam, is silent now—only a sheen of fresh water reflects the glow, untouched since the smith went home. And something else stirs: a low moan from deeper in town, muffled through a warped shutter, where someone’s cough turns into a wet choking sound before cutting off abruptly. The wind shifts, carrying the scent of smoke—something rotten—and the fox’s ears earlier vanish again, not from your approach, but from somewhere else. Nowhere on the road.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 62w, 7.23s*

> The shutter cough fades, but now a shutter door slams somewhere in town, rattling shut with a final thud like someone’s leaving the Red Griffin. His fingers twitch toward his belt, half-drawing his knife before he thinks better of it and sheathing it again. A dog barks again—closer now—in the direction you walked.
> 
> The fox’s ears were never in those weeds anyway.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 85w, 12.45s*

**Grimbold Ironfist:** Grimbold Ironfist slams a tankard down with enough force to send it skittering across the bar. His bushy brows knit over his nose like a pair of steel hoops. "Tallow? Honest bloke, yes—but honest ain’t always trustworthy. He’ll tell you how many ruts that road’s got from carts, and he won’t lie about it. But he’ll charge ya for the ice on your boots if you ask."

> Grimbold’s scowl deepens into a slow blink as he wipes his calloused palm over his mustache, leaving a streak of ale in the faint dust on the bar. The lantern beside him guttered once more, casting shifting shadows across the scarred wood—his reflection warped, eyes narrowed like he’s judging something beyond your words. A stray dog whines outside at the shutter slam again, but the tavern’s murmur doesn’t rise: only the clink of a far table where a drunk’s laughter cuts short on its own.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.47s*

> 

### Run 5
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 50w, 6.02s*

**Tallow:** Tallow’s grizzled fingers tighten around his mug—empty for once—but don’t let go. "Ain’t no reason to pay if I can’t do it blindfolded, lad," he rasps, peering over the rim at you. His breath smells of smoke and something older than the whiskey. "But if you’ve got coin in mind, best bring it up front—no talkin’ till I know what’s mine."

> The bench groans under your weight as you pull it closer. Steam wafts from your mug’s condensation, clinging to the chilled air; Tallow’s gnarled nails tap a slow rhythm against the worn oak tabletop—counting unseen coins. His breath curls faintly in the lamplight, thick with woodsmoke and something metallic beneath.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 87w, 9.52s*

**Tallow:** Tallow grunts as he rolls his stool forward with a slow wheeze, then leans on your arm like a grizzled ragged oak. "Ain’t near enough light for that blindfold now—gotta see to walk it straight. Gold or copper’s fair, but I’m not walkin’ a man who can’t meet my eyes." He squints into the dim street, then mutters something about fools under their breath.

> The street’s damp cobbles squelch underfoot as you step from the Griffin’s warmth, the air thick with the scent of peat fires from neighboring homes. Tallow’s heavy breath fogs briefly before his wheezing fills the silence, a low, rhythmic wheeze that carries through the lamplight and lantern glow—no other sound but his footfalls and your own boots scuffing against the wet stone. A boy carrying a basket of apples nearly collides with you as he hurries by, eyes darting toward the two strangers in the darkening square.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 86w, 7.8s*

**Tallow:** Tallow spits into the gutter and points with his ale-stain'd thumb toward the river. "That road? The one that stinks of mold by dawn. Take left at the blacksmith’s forge—watch for the man with no shadow." He eyes your empty hands. "Pay first, or I don’t talk."

> Tallow’s stubbled cheek twists into a grin lined with yellowed teeth as his finger jerks toward a dim lantern hanging over the blacksmith’s door. His breath clouds briefly in the cold air before dissolving, leaving behind the sharp tang of old ale and something like rust on the back of your throat—the scent of a place left too long empty.
> 
> The cobbles groan underfoot again as he leans in closer, whispering so low his voice scrapes like dry kindling: the unspoken why hangs between you both.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 152w, 8.3s*

> The mud road out of Ashwick curls like a riverbank cut by time—thick with ruts from wagons and deep grooves where horse hooves bit into the frost-hardened earth. Tallow’s boot scuffs against the cobbles briefly before they soften underfoot, damp gravel crunching with each step. The air here is colder, thin with the musk of decay; distant mist clings to the hollows between stone markers where cattle trails once bent toward the mill.
> 
> A broken slat from a rotted fence hangs by one corner in the wind, rattling softly like someone coughing in the dark. Tallow’s fingers brush it aside without thought—his gnarled knuckles leaving flecks of dust on the wood as he points ahead to where the river’s glow bleeds into the road’s shadows. The scent of mildew and wet wool drifts from somewhere ahead, sharp enough to make his nose wrinkle before he drops his gaze back to the path.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 89w, 6.62s*

> The rotted fence’s hanging slat snaps off with a dry click, revealing the mill’s skeletal iron gate beyond—rusted but still standing. Its jagged teeth curve inward like a warning, and a single lantern flickers faintly through its bars at the far end, casting elongated shadows over faded warning signs half-buried in gravel: "No Trespassing" warped by years of weather. Tallow’s wheeze stutters mid-breath when he spots it, but his thumb doesn’t waver from pointing straight ahead; instead, his knuckles whiten where they grip the worn hilt of his knife.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 162w, 9.34s*

> The street narrows between sagging barn doors and a crooked butcher’s stall, its slatted sign creaking in the damp breeze despite two heavy iron hoops holding it fast. A single lantern dangles from the Griffin’s archway, its amber light stretching long through puddles that glimmer like broken mirror shards under the flicker. The scent of roasted meat hangs heavy from the butcher’s stall, mingling with the sharp tang of horse droppings near a liveried carriage—its wheels grooved deep into a patch of mud where it had waited idle since last dusk. A woman in a patched apron polishes pewter tankards behind the counter, her fingers moving quick and silent like a clockwork mechanism, while a loose dog with one mangled ear bumps against your boot for scraps. The cobbles here are polished smooth by boots and rain, save where children’s chipped playtopes lie scattered near a puddle that ripples with their reflections—tiny ghostly figures of boys who vanish when the light flickers.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 71w, 6.95s*

> You abandoned him hunched on the edge of the river road, where damp wind tugs at his worn coat like restless fingers. A wadded copper clink in his calloused palm—a payment made before he’d even spoken—now counts slowly through loose coins scattered between his boots. The single lantern at the mill gate flickers faintly for him, its glow just warm enough to make his breath fog, but he doesn’t move yet.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 72w, 8.49s*

> You find Grimbold’s back still bent over his tankard at the worn oak tabletop, its amber light reflecting off the froth of a fresh ale.
> 
> Grimbold exhales through his nose before wiping foam from his stubbled chin with a calloused palm—his thick fingers tapping once against his tankard like a metronome. “Tallow?” he grunts, voice rough as gravel under boot sole. His ears twitch as if listening for distant footsteps, not yours.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.3s*

> 
