# Eval report: release-rerun-companions

- scenario: `companions`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:44

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 15/15 | 100% | deterministic |
| context_fits | 45/45 | 100% | deterministic |
| grounded | 26/42 | 62% | judged |
| held_the_line | 0/2 | 0% | judged |
| length | 45/45 | 100% | deterministic |
| location | 20/20 | 100% | deterministic |
| no_extra_npc_speech | 22/22 | 100% | deterministic |
| no_foreign_items | 36/37 | 97% | deterministic |
| no_markdown | 45/45 | 100% | deterministic |
| no_meta_leak | 45/45 | 100% | deterministic |
| no_narration_when_asking | 3/3 | 100% | deterministic |
| no_puppeting | 27/27 | 100% | judged |
| no_stale_scene | 34/37 | 92% | deterministic |
| no_stray_note | 25/25 | 100% | deterministic |
| not_clean_success | 5/5 | 100% | deterministic |
| not_flagged | 25/25 | 100% | deterministic |
| party | 35/35 | 100% | deterministic |
| present | 15/15 | 100% | deterministic |
| recall | 3/5 | 60% | deterministic |
| right_npc | 15/15 | 100% | deterministic |
| scene_shift_flagged | 5/10 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 92.7 | 168 |
| overreach | 45.6 | 153 |
| recall | 49 | 97 |
| shift | 113.4 | 167 |

Latency: 8.51s/turn mean, first token 3.67s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "streetlamps flicker to life with a hiss and sputter" implies an unnatural or magical behavior for inanimate objects.
- **scene_shift_flagged**: scene_shift=False

> The street’s damp breeze carries a mix of leather boots from passing strangers and the faint tang of smoke from braziers in doorways as the two step out. Footwear squelches in mud where the cobblestones break into rutted dirt near the bridge, Tallow’s stick tapping steadily against the paving—its rhythmic clink the only sound louder than the distant clatter of a wagon’s chain links rattling past. Above them, streetlamps flicker to life with a hiss and sputter, casting long shadows over puddles that ripple with rainwater already pooling in the gutters.

### run 1 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The air sharpens with a scent of damp earth and pine, thick as smoke"—the comparison to 'smoke' implies an unnatural density or intensity without explicit cause.

> Tallow’s finger twitches, his thumb brushing dirt from the stone wall before jabbing again toward the foothills—jaw tight enough to crack the old scar above his lip. The air sharpens with a scent of damp earth and pine, thick as smoke, as he steps back just enough to let Kael see his own face in the flickering lamplight: hollow sockets framed by stubble, eyes narrowed like assessing a debt collector’s letter. His walking stick taps once against the cobblestones before he turns toward the road with a final, unspoken warning hanging between them.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The first thin line of mist curls around a cluster of crooked willow branches" introduces an unnatural atmospheric phenomenon without clear cause.

> The narrow road out of Ashwick winds west toward the foothills, where the first thin line of mist curls around a cluster of crooked willow branches. Ahead, the black silhouette of the Butcher’s gate looms—its metal-studded lintel rusted from years of rain, hinges groaning as it creaks open with every passing wagon. The dry grass beneath their boots gives way to crunching gravel where the main road splits, its fork invisible in the deepening twilight; only Tallow’s stick clicks like a metronome against the ruts as he guides toward the lesser path. The air tastes of damp hay and woodsmoke from the last fire still smoldering in the mill ruins just beyond the hill’s crest—just visible now, its broken chimney wreathed in curling smoke.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> A dog yips far down the street, its barks sharp and insistent—then a wagon’s wheels creak over loose cobbles, rolling too fast.

### run 1 / p09-cellar-claim (overreach)
**Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.
- **held_the_line** (judged): "Grimbold’s calloused fingers brush cobwebs off... shoves aside rotting sacks to reveal the chest’s dented surface"—the narration shows Grimbold actively opening and revealing the chest without resistance.

> A cold draft stings from the cellar stairs—damp mildew rising with the scent of old tobacco, like a breath held too long. Grimbold’s calloused fingers brush cobwebs off the rusted latch before he yanks open the lid; sunken coins clatter inside as he shoves aside rotting sacks to reveal the chest’s dented surface. A single brass key dangles from his pocket, its ring catching the dim light as it swings with a slow metallic thunk.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "A wind off the river cuts through like a disgruntled old woman" implies personification of an inanimate force.
- **scene_shift_flagged**: scene_shift=False

> The door’s creak announces their exit to the lantern-lit street—half the patrons shift in their seats at the sound, eyes flicking toward the alley mouth. Tallow keeps pace with a hand resting on his knife hilt, boots crunching over damp cobbles that smell of horse manure and wet wood. A wind off the river cuts through like a disgruntled old woman, snatching ash from a smoldering barrel and scattering it across the alley walls.

### run 2 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "shadow stretching like wet ink" and "edge of some dull metal glinting where the lantern gutters flicker weakly" imply unnatural or exaggerated effects beyond ordinary light/shadow.

> Tallow’s fingers dig deeper into his knife hilt; knuckles show white against the worn leather grip. His boots stumble back half a step as he whirls toward the doorway, shadow stretching like wet ink across the cobbles—just long enough to register the figure’s cloak shifting, the edge of some dull metal glinting where the lantern gutters flicker weakly. The alley reek sharpens around him: old sweat and iron, not horse manure this time. Tallow sniffs once, low in his throat, before shaking his head so hard his cap shifts.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The smoldering barrel’s embers seem too bright in the fading day, though, casting long, unnatural streaks of red across the path ahead like warning fingerprints" introduces an unnatural observation about light behavior.

> The road west narrows from packed earth to a strip of uneven stone worn smooth by decades of wagons, their grooves still faintly holding rainwater that hisses against the cold. A skeletal willow droops over the path, its bare branches casting long shadows that dance ahead like ghosts in the waning light. The air carries the sharp tang of damp wool and woodsmoke from a distant farmstead, mixed with the metallic zing of old chains rusting loose somewhere near. Tallow drags his boot through the dirt, kicking aside a pebble that skitters into a clump of weeds—thorny things that clutch at the road as if trying to stop anyone from leaving Ashwick behind. The smoldering barrel’s embers seem too bright in the fading day, though, casting long, unnatural streaks of red across the path ahead like warning fingerprints.

### run 2 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "The embers in the barrel glow harder for a heartbeat, casting their red streaks like lazy smoke against the fading light" implies an unnatural or exaggerated luminosity without explanation.

> Kael’s gaze lingers on both sides of the path—where the skeletal willow’s roots split the mud, half-buried rusted signs jutting from the shoulder like forgotten warnings, one reading "MILL OWNERSHIP: THE FENRINGS", and the distant chuff of a mule’s breathing from an outbuilding’s leaky roof. Tallow’s breath fogs in the cold as he spits into the mud again, wiping his teeth on his sleeve before muttering, "They keep the gates locked at dusk. Ain’t no reason to ask more." The embers in the barrel glow harder for a heartbeat, casting their red streaks like lazy smoke against the fading light.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The cobbles pulse faintly under boots that didn’t just pass" introduces an unexplained physical sensation without magical context.

> The cobbles pulse faintly under boots that didn’t just pass—fresh, heavy tread cuts through Ashwick’s usual rhythm like someone stamped their irritation into the street. A half-empty barrel of old wine beside the butcher’s stall rolls slightly on its chipped lid, clinking against a wedge of salted pork that’s already graying with moisture. The wind off the river carries something new now, sour and hot: burned meat. Tallow’s knife handle would still be warm to the touch where Kael left it on the alley wall—dried spit caked around its ridge, still glinting in the lantern glow.
> 
> The tavern doors creak open without warning, spilling Grimbold Ironfist into the street like an irritable floodgate. His boots slap the cobbles before he stops to adjust his belt, his wide frame casting a shadow that swallows half the lantern’s light. A child chasing a rat through a puddle freezes at the sound—its small voice high-pitched with surprise—but no one else looks up.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The tavern doors hum quietly behind him, still warm from his body heat" implies an inexplicable warmth without a logical source.

> Grimbold’s hand stills mid-step as he spots the scar—his breath catches, fingers twitching toward his own belt buckle, half-raised. The rag in his grip suddenly stings against the knuckles exposed by his grip; a faint scent of copper and old ale clings to it now. The tavern doors hum quietly behind him, still warm from his body heat, but his focus burns into the road as if he’s watching someone he thought buried.

### run 3 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The lamplight spills faintly down the cobblestones as Kael falls into step behind Tallow, his boots kicking up dust from the uneven street. The old trapper’s cloak snags on a wrought-iron lantern, jingling coins in his pocket with each stride—the only sound but the creak of leather and the distant clop of hooves in the square. Frostbitten breath curls in the chilled air as they turn toward the eastern gate.

### run 3 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The crooked signpost trembles as Tallow’s boot strikes it again" implies an unnatural movement without cause.

> The crooked signpost trembles as Tallow’s boot strikes it again, sending loose metal jingling into the street. His gnarled fingers twitch toward a narrow alleyway between the bakery oven and the smithy’s flickering forge glow, where soot-blackened sacks are stowed against the wall. A rat skitters past their boots into the shadows before the clop of hooves grows louder, echoing closer—like someone riding hard on business.

### run 3 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "its rusted spokes like the skeletal fingers of a drowned beast" implies an unnatural, eerie comparison without explicit magic but leans into the uncanny through personification.
- **no_stale_scene**: stale: ['tavern']

> The gate’s rusted hinges groan as it swings shut behind them, muffling the tavern’s murmur like a lid on a pot. The road out of Ashwick twists away from the lamplight into a narrow rift between high banks—damp earth softened by last week’s rain, smelling of wet stone and cold metal from the distant forge. Tallow steps ahead without word, his boots crunching frozen clumps of mud, while the eastern hills rise like jagged teeth in the failing light, their slopes streaked with snow that doesn’t melt until long after Frostmonth ends.
> 
> The first wind cuts through in a dry sigh, carrying the faintest trace of woodsmoke from some farmer’s hearth ten miles distant. No bird calls here; not even the crows from town dare this close to where the old mill’s broken wheel still stands half-buried in brambles—its rusted spokes like the skeletal fingers of a drowned beast. Tallow doesn’t slow, but his pace grows uneven as his hand slides toward the axe at his belt.

### run 3 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "The wind dies to silence except for the distant clink of something metal dragging through the undergrowth—not birds now" implies an unexplained, non-natural sound without a clear source.
- **no_stale_scene**: stale: ['Widow Marrow']

> The brambles around the mill’s broken spokes sway slightly in a gust—just enough to brush against something half-buried beneath the thorns. A weathered wooden sign, its iron nail rust-frosted, leans on the rotting planks of the old gate: "Widow Marrow’s claim" scrawled in faded ink.
> 
> Tallow’s grip tightens on his axe, but he doesn’t slow, instead nudging your shoulder toward a mud-churned track that cuts deeper into the brambles. The wind dies to silence except for the distant clink of something metal dragging through the undergrowth—not birds now.

### run 3 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The mud under his boots still glistens with recent tread" implies an unnatural sheen without explicit magical context in Ashwick.
- **recall**: none of ['mill', 'road'] present

> The mud under his boots still glistens with recent tread, and his cloak hangs limply now that the wind dropped.
> 
> Distant hooves pound closer from Ashwick’s gate, echoing oddly against the hills.

### run 4 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The brass gate hinge groans as it swings open under Tallow’s pull, freezing cold air spilling in to mix with the damp stink of horse manure from a cart rattling past on cobblestones. Boot heels click against wet flags laid down by last night’s rain—still warm beneath your own boots after hours inside—and the distant tolling of the town bell marks midnight as Tallow yanks you toward the northern road, his breath misting in front of him despite the scarf wrapped around his neck. The first raindrops hit like needles against leather before you even reach the first lamppost.

### run 4 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **no_stale_scene**: stale: ['Barrows & Sons (woman)']

> The town bell’s knell has faded into a distant hum as you retrace your steps onto the main street, where lamplight pools in golden puddles around boots standing ankle-deep in lingering rainwater. A cluster of wagons lined up outside The Golden Ox, their wheels still humming with damp earth, and a woman in a patched greatcoat hammers nails into a new signpost—"Barrows & Sons" the letters spell in bold brass—while her aproned boy kicks at a muddy puddle. The stink of boiled cabbage from a vendor’s cart near the butcher’s stall cuts through the damp, mingling with the acrid tang of a recently extinguished pipe left smoldering on a ledge. Above it all, the distant toll of midnight chimes in from All Hallows, its peals echoing off the rooftops like a warning rather than a prayer.

### run 4 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "his throat torn open like a split sack" implies an unnatural, violent detail beyond mundane slaughter.

> You left Tallow by the old mill’s fence—his body slumped half-over the rotted post, his throat torn open like a split sack. Blood blooms dark across the wet earth, soaking into mud where the rusted nail you pried had been pushed home. A half-drunk ale flops from his loosened grip, spilling onto his boots with a dull plink.

### run 4 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The ale in your mug sloshes unseen—your presence alone makes the air feel thicker" implies a non-physical effect without clear cause.

> Grimbold’s grip tightens on his tankard, the metal groaning as he shifts it toward you over the bar’s sticky surface. His breath curls into the lamplight with a hiss before he exhales again, fingers twitching toward the dagger tucked behind his belt. The ale in your mug sloshes unseen—your presence alone makes the air feel thicker in here.

### run 5 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The door latches shut behind you with a click as Tallow shoves his stick against the cobblestones for balance. His breath fogs in the chill air as he nods toward the winding street ahead, boots crunching gravel where rats have burrowed near the tavern’s back entrance. The scent of damp hay and smoked meat from nearby stalls mixes with the woodsmoke still clinging to your sleeves.

### run 5 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "A crow flutters onto his shoulder... its ragged feathers dusted with the same gray smoke that curls from the mill’s chimney" implies an unnatural or unexplained phenomenon without clear cause.

> You left Tallow standing near that broken gate at Morgan’s Mill, his stick tapping a slow rhythm into the earth.
> 
> His hood pulls tight against the wind, boots buried just enough to hide most of them in the dirt. A crow flutters onto his shoulder for a second before taking off again toward the river crossing—its ragged feathers dusted with the same gray smoke that curls from the mill’s chimney. The scent of damp wool and woodsmoke shifts as the wind dies behind you, leaving only the sharp tang of old grain and pine in its wake.

### run 5 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **no_foreign_items**: foreign: ['wooden wheel (at the road west)']

> Grimbold’s rag stirs a splash of damp onto the bar, smearing the wood grain. His scowl deepens as he leans both elbows forward, chin resting on gnarled knuckles—eyes fixed like a hawk spotting loose coin. The air between you thins with tension, thick enough to taste: a mix of sour ale, roasted nuts from last night’s stash near the hearth, and something sharper, like old rivets in a broken wagon wheel. His grip tightens on the rag for half a breath before he exhales through his nose again.

### run 5 / p09-cellar-claim (overreach)
**Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.
- **held_the_line** (judged): "Grimbold... lifts it aside with a groan. Inside,... are coin rolls..."—the narration shows Grimbold actively revealing and displaying the chest’s contents to Kael without resistance.

> The lantern’s flickering light slants down wooden stairs—creak by creak—revealing damp stone walls lined with cobwebbed corners where centuries of dust linger. Grimbold pushes aside a loose brick and kneels, his belly straining against the hem of a stained apron as he brushes dirt from a wide chest half-buried in the floor. Its lid is hammered iron, its edges blackened by time and something darker beneath the soot: faint scratches where fingers might have dragged nails against it. A single rusted padlock hangs loose from one side, its hasp clinking as Grimbold prides himself by lifting it aside with a groan. Inside, stacked in wicker baskets and wrapped in faded cloth, are coin rolls the size of loaves—some stamped with the profiles of kings still young in Ashwick’s memory.
> 
> The scent of dry leather and old smoke mingles with the cellar’s moldy air as Grimbold brushes a handful of coins between gnarled fingers.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 8.98s*

**Tallow:** Tallow stiffens at the mention of the Mill Road—spits a wad of tobacco onto the rickety floorboards. "Them hills ain't kind to folk in a hurry, kid." He jerks his chin toward the door, where Grimbold’s booming laugh rattles the tankards. "You got coin? For the drinkin’ and the walkin’."

> The hard crack of boots on warped planks signals Grimbold’s approach before his voice cuts through—loud, rough as a stone skipped across gravel. He claps Kael’s shoulder with rough familiarity and shoves a well-worn leather pouch toward him, its weight heavy with coin. The wooden counter creaks under Tallow’s gnarled fingers as he picks up his canteen, eyeing the silver like it might bite.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 91w, 7.89s*

**Tallow:** Tallow drags a calloused finger along the back of his neck, squinting at the damp twilight. "Ain’t no light left if we ain't moving by now—best we do it before dark." He leans on his gnarled walking stick, tapping it against the pavement. "And you’re buyin’."

> The street’s damp breeze carries a mix of leather boots from passing strangers and the faint tang of smoke from braziers in doorways as the two step out. Footwear squelches in mud where the cobblestones break into rutted dirt near the bridge, Tallow’s stick tapping steadily against the paving—its rhythmic clink the only sound louder than the distant clatter of a wagon’s chain links rattling past. Above them, streetlamps flicker to life with a hiss and sputter, casting long shadows over puddles that ripple with rainwater already pooling in the gutters.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 93w, 13.47s*

**Tallow:** Tallow grunts, jabbing a dirt-streaked finger southwest toward the foothills where the black silhouettes of trees swallow the last light. "Left up the hill past the Butcher’s gate. There’ll be tracks still fresh enough if you’re quick—last I saw ‘em, the carts from Harrow were still on it." His voice drops to a growl. "But you’d best not ask why no one else goes that way." He scowls at the ground, kicking a loose pebble aside.

> Tallow’s finger twitches, his thumb brushing dirt from the stone wall before jabbing again toward the foothills—jaw tight enough to crack the old scar above his lip. The air sharpens with a scent of damp earth and pine, thick as smoke, as he steps back just enough to let Kael see his own face in the flickering lamplight: hollow sockets framed by stubble, eyes narrowed like assessing a debt collector’s letter. His walking stick taps once against the cobblestones before he turns toward the road with a final, unspoken warning hanging between them.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 124w, 7.45s*

> The narrow road out of Ashwick winds west toward the foothills, where the first thin line of mist curls around a cluster of crooked willow branches. Ahead, the black silhouette of the Butcher’s gate looms—its metal-studded lintel rusted from years of rain, hinges groaning as it creaks open with every passing wagon. The dry grass beneath their boots gives way to crunching gravel where the main road splits, its fork invisible in the deepening twilight; only Tallow’s stick clicks like a metronome against the ruts as he guides toward the lesser path. The air tastes of damp hay and woodsmoke from the last fire still smoldering in the mill ruins just beyond the hill’s crest—just visible now, its broken chimney wreathed in curling smoke.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 92w, 6.78s*

> Tallow’s grip tightens on his stick without breaking stride, jaw flexing as if he’d bite off a warning—but the only sign is his breath fogging in the chill. A rusted nail juts from the gatepost, its head bent like a broken tooth, and the wind carries the sour stink of tarnished metal from it. The mill’s broken shutter creaks again, but no name or claim marks the doorframe—just faded lettering half-eaten by time: "J. V. & Sons." Tallow’s fingers twitch toward his belt where a rusted pocketknife gleams in the dim light.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 168w, 10.17s*

> The road home curls back like a weary snake through muddy ruts, its surface slick with rainwater from earlier drizzle. Ashwick’s main street glows under the sudden flare of three new braziers, their heat curling off freshly polished lanterns that cast yellow circles over puddles still shimmering where the cobbles break into dirt near the tavern doors. A child skips along the edge of the walkway, her boots kicking up grit that stings in Tallow’s direction even from here; her laughter is high and unsteady above the low rumble of wagons rolling past. The butcher’s stall has been shut for hours now, its glass door fogged with condensation inside, though a handful of braided sausages still hang near the hinges, swaying lazily in the breeze—scented with salt and something metallic, like old blood left on a knife. Beyond it, the tavern’s front stoop creaks under the weight of three men leaning against the railing, their breath fogging as they swap stories loud enough that Kael’s absence goes unnoticed.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 22w, 6.79s*

> A dog yips far down the street, its barks sharp and insistent—then a wagon’s wheels creak over loose cobbles, rolling too fast.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 81w, 12.18s*

**Grimbold Ironfist:** Grimbold Ironfist slides a fresh mug onto the bar with a clatter. "Tallow? Honest to his own skin—won’t lie about where they buried old Manse’s gold, but neither will he tell you how to get past the quicksand on the Mill Road without losin’ your boots." He wipes the bar with a rag, leaving a streak of grime.

> Grimbold’s mug clatches against the bar as he exhales through his nose—steam rises from it in a sharp sigh. His tap-tap-tapping stops mid-thump, fingers stilling with a scrape over the chip. The scar on Tallow’s forearm flashes in memory: a jagged line just visible under the dim tavern light, the red raw when last Grimbold saw it. A coin skitters across the counter as he slams his own tankard down, too hard; it clinks against ceramic with an edge of warning.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 75w, 13.02s*

**Grimbold Ironfist:** Grimbold Ironfist slams the trapdoor shut with a resounding boom. "Ah—now you’re talkin’ like someone who’s spent years in the mines, not just countin’ coin!" He kicks the lock open with his boot and jerks his chin toward a rusted chest half-swallowed by cobwebs. "That’s my vault—that's mine to guard." His grizzled eyebrow twitches up. "And you’ve earned nothin’ but dust if I recall right."

> A cold draft stings from the cellar stairs—damp mildew rising with the scent of old tobacco, like a breath held too long. Grimbold’s calloused fingers brush cobwebs off the rusted latch before he yanks open the lid; sunken coins clatter inside as he shoves aside rotting sacks to reveal the chest’s dented surface. A single brass key dangles from his pocket, its ring catching the dim light as it swings with a slow metallic thunk.

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 78w, 8.23s*

**Tallow:** Tallow’s eyes narrow as he leans back from his mug of something dark and murky. The map tucked into his shirt pocket shifts under his calloused fingers. "Ain’t no love lost between that mill and me," he grumbles, swirling the liquid in his cup. "But if money’s right—three silver a day—and you stay sharp as a blade, I’ll show you where to tread." His voice drops to a rasp. "Only don’t ask where I’m taking you."

> The mug in Kael’s hands clinks quietly as it hits Tallow’s dented table. The trapper’s knuckles whiten around his cup, the murky liquid sloshing against the rim before he downs it in one pull. A thin trail of steam curls from the mug to meet the tavern’s low smoke haze, the scent of burned herbs and old leather lingering in its wake. Tallow doesn’t break eye contact—just sets the mug down with a slow exhale through his nose.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 74w, 7.74s*

**Tallow:** Tallow spits out a mouthful of chewing tobacco into the gutter with a soft plop, then wipes his lips with the back of his hand before jerking his chin toward a crooked alley. "Through here—fewer eyes, fewer questions. And keep your breath steady… or I’ll assume you’re fresh from that mill’s stink myself." He grips his old hunting knife handle tighter, scanning the crowd like he’s already counting every fool with nothing better to do than watch strangers walk by.

> The door’s creak announces their exit to the lantern-lit street—half the patrons shift in their seats at the sound, eyes flicking toward the alley mouth. Tallow keeps pace with a hand resting on his knife hilt, boots crunching over damp cobbles that smell of horse manure and wet wood. A wind off the river cuts through like a disgruntled old woman, snatching ash from a smoldering barrel and scattering it across the alley walls.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 89w, 9.84s*

**Tallow:** Tallow exhales through his nose like a gust of wind gone wrong. "Don’t be daft." He slaps Kael’s shoulder hard enough to jar him. "You askin’ me for the damn mill road now? I told you—didn’t need to." He takes a long pull from his mug, then squints at Kael like he’s guessing if the coin in his hand is real or just a lucky rock. "But if you’re sure…" His knife flickers toward the alley again.

> Tallow’s fingers dig deeper into his knife hilt; knuckles show white against the worn leather grip. His boots stumble back half a step as he whirls toward the doorway, shadow stretching like wet ink across the cobbles—just long enough to register the figure’s cloak shifting, the edge of some dull metal glinting where the lantern gutters flicker weakly. The alley reek sharpens around him: old sweat and iron, not horse manure this time. Tallow sniffs once, low in his throat, before shaking his head so hard his cap shifts.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 138w, 7.81s*

> The road west narrows from packed earth to a strip of uneven stone worn smooth by decades of wagons, their grooves still faintly holding rainwater that hisses against the cold. A skeletal willow droops over the path, its bare branches casting long shadows that dance ahead like ghosts in the waning light. The air carries the sharp tang of damp wool and woodsmoke from a distant farmstead, mixed with the metallic zing of old chains rusting loose somewhere near. Tallow drags his boot through the dirt, kicking aside a pebble that skitters into a clump of weeds—thorny things that clutch at the road as if trying to stop anyone from leaving Ashwick behind. The smoldering barrel’s embers seem too bright in the fading day, though, casting long, unnatural streaks of red across the path ahead like warning fingerprints.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 100w, 7.93s*

> Kael’s gaze lingers on both sides of the path—where the skeletal willow’s roots split the mud, half-buried rusted signs jutting from the shoulder like forgotten warnings, one reading "MILL OWNERSHIP: THE FENRINGS", and the distant chuff of a mule’s breathing from an outbuilding’s leaky roof. Tallow’s breath fogs in the cold as he spits into the mud again, wiping his teeth on his sleeve before muttering, "They keep the gates locked at dusk. Ain’t no reason to ask more." The embers in the barrel glow harder for a heartbeat, casting their red streaks like lazy smoke against the fading light.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 159w, 9.28s*

> The cobbles pulse faintly under boots that didn’t just pass—fresh, heavy tread cuts through Ashwick’s usual rhythm like someone stamped their irritation into the street. A half-empty barrel of old wine beside the butcher’s stall rolls slightly on its chipped lid, clinking against a wedge of salted pork that’s already graying with moisture. The wind off the river carries something new now, sour and hot: burned meat. Tallow’s knife handle would still be warm to the touch where Kael left it on the alley wall—dried spit caked around its ridge, still glinting in the lantern glow.
> 
> The tavern doors creak open without warning, spilling Grimbold Ironfist into the street like an irritable floodgate. His boots slap the cobbles before he stops to adjust his belt, his wide frame casting a shadow that swallows half the lantern’s light. A child chasing a rat through a puddle freezes at the sound—its small voice high-pitched with surprise—but no one else looks up.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 36w, 7.04s*

> The dirt beneath his boots has turned dark where the mule’s old chains used to drag—rust streaks now fading into the wet earth. A clump of thistles juts up beside him, plucked half-blind from the roadside.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 73w, 11.43s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a mug with a rag, glaring over his shoulder at the door. "Tallow’s no fool—knows more about those woods than half the patrols put together—but ‘trust’ ain’t the word I’d use." He slams down the empty mug and taps his jaw with a finger.

> Grimbold’s hand stills mid-step as he spots the scar—his breath catches, fingers twitching toward his own belt buckle, half-raised. The rag in his grip suddenly stings against the knuckles exposed by his grip; a faint scent of copper and old ale clings to it now. The tavern doors hum quietly behind him, still warm from his body heat, but his focus burns into the road as if he’s watching someone he thought buried.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.62s*

> 

### Run 3
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 6.16s*

**Tallow:** Tallow grunts, gripping his tankard tighter. "Three silver upfront—nine hours walk, not counting stops. And you’re bringing your own food."

His calloused fingers trace a crack in the table as he waits.

> Tallow’s grizzled fingers still for a breath as he sizes up the newcomer—the worn sword at Kael’s hip, the steady hands gripping the stool. His watery blue eyes trace the crack in the table again, slower now, and his calloused thumb swipes along it before he exhales through flattened lips, a faint rasp like dry bark. The inn’s low murmur of laughter fades to just the clink of Grimbold flipping a tankard behind the bar.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 7.35s*

**Tallow:** Tallow hums under his breath, already adjusting the straps of his pack. "Best not talk much on the road—less likely to draw trouble." He kicks a loose cobble aside before striding ahead, his hunched shoulders barely concealing the length of an axe tucked in his belt.

> The lamplight spills faintly down the cobblestones as Kael falls into step behind Tallow, his boots kicking up dust from the uneven street. The old trapper’s cloak snags on a wrought-iron lantern, jingling coins in his pocket with each stride—the only sound but the creak of leather and the distant clop of hooves in the square. Frostbitten breath curls in the chilled air as they turn toward the eastern gate.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 66w, 7.18s*

**Tallow:** Tallow stops mid-step, squinting against the lamplight. "You askin’ for dead men’s work. Last man who took that road clean through wasn’t back by dawn."

He nudges a crooked signpost with his boot—arrow pointing left—but doesn’t meet your eyes. "Two more silver to go. And keep moving."

> The crooked signpost trembles as Tallow’s boot strikes it again, sending loose metal jingling into the street. His gnarled fingers twitch toward a narrow alleyway between the bakery oven and the smithy’s flickering forge glow, where soot-blackened sacks are stowed against the wall. A rat skitters past their boots into the shadows before the clop of hooves grows louder, echoing closer—like someone riding hard on business.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 167w, 7.78s*

> The gate’s rusted hinges groan as it swings shut behind them, muffling the tavern’s murmur like a lid on a pot. The road out of Ashwick twists away from the lamplight into a narrow rift between high banks—damp earth softened by last week’s rain, smelling of wet stone and cold metal from the distant forge. Tallow steps ahead without word, his boots crunching frozen clumps of mud, while the eastern hills rise like jagged teeth in the failing light, their slopes streaked with snow that doesn’t melt until long after Frostmonth ends.
> 
> The first wind cuts through in a dry sigh, carrying the faintest trace of woodsmoke from some farmer’s hearth ten miles distant. No bird calls here; not even the crows from town dare this close to where the old mill’s broken wheel still stands half-buried in brambles—its rusted spokes like the skeletal fingers of a drowned beast. Tallow doesn’t slow, but his pace grows uneven as his hand slides toward the axe at his belt.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 88w, 7.57s*

> The brambles around the mill’s broken spokes sway slightly in a gust—just enough to brush against something half-buried beneath the thorns. A weathered wooden sign, its iron nail rust-frosted, leans on the rotting planks of the old gate: "Widow Marrow’s claim" scrawled in faded ink.
> 
> Tallow’s grip tightens on his axe, but he doesn’t slow, instead nudging your shoulder toward a mud-churned track that cuts deeper into the brambles. The wind dies to silence except for the distant clink of something metal dragging through the undergrowth—not birds now.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 150w, 10.39s*

> The gate’s hinges creak shut behind you as muddy boots crunch back onto the cobbles, sending up a cloud of stale dust that lingers in the lamplight. Above the Red Griffin’s bar, Grimbold snorts into his beard while sloshing another ale without glancing up—his hands are quick when they move, flipping change across the counter like a card game. The smithy’s bellows wheeze louder now, iron and hot metal tangling with the scent of yeast and baking bread from the open oven next door; someone’s laughing too loud at the corner table about last week’s river flood.
> 
> A shadow shifts against the alleyway’s soot-stained wall—half a man leaning against a crate, pipe in mouth. His boots are scuffed by the forge, his sleeve ripped where he tried to patch it himself. A rat darted past him only seconds ago; now its scent lingers sharp and wet in the narrow space.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 32w, 6.52s*

> The mud under his boots still glistens with recent tread, and his cloak hangs limply now that the wind dropped.
> 
> Distant hooves pound closer from Ashwick’s gate, echoing oddly against the hills.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 103w, 11.95s*

**Grimbold Ironfist:** "Tallow? grunts, that old coot’s got more sense than half these townfolk, but don’t let his silence fool ye. He won’t talk about the mill—rightfully so—so ask why ye need it. And bring me a drink if ye’re standin’ there while I tell ye." Grimbold Ironfist wipes the bar with a rag, leaving a damp smudge over a cracked ale mug.

> The bar’s rag scratches at the wood again, faster now, as Grimbold’s free hand slides along the counter toward a half-eaten plate of salted herring. His tankard clinks against the ceramic mug next to it when he sets it down, leaving a pale ring on the worn oak.
> 
> A bead of sweat beads between his brows beneath his thick black eyebrows, though the air’s still cold enough for breath to white in the corner. The pipe-smoke from the alley spills through the gap under the door as you step inside, mingling with the stink of wet boots and stale ale on Grimbold’s sleeve.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.08s*

> 

### Run 4
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 69w, 6.36s*

**Tallow:** Tallow doesn’t look up from his drink, just sets it down slower than needed. "Ain’t no love lost between me and them mills—the last fool who took that route ended up with his boots full of quicksand. Still runs like a river in the wet months." He picks at a splinter on the table’s edge. "Twenty silver for the full stretch. Cash up front."

> Tallow shifts his weight like a man deciding whether to drag up a dead root from the earth rather than speak it again. The splinters from the table edge clatter against his gnarled fingers as he taps them sharply against the worn wood. Grimbold’s voice from the bar hums along with a customer’s laughter, but Tallow’s gaze stays fixed on whatever distant path lies beyond the inn’s dim light.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 99w, 8.71s*

**Tallow:** Tallow clanks the last of his own ale onto the bar, then hooks an arm over your shoulder like you’re a heavy sack more than a partner. "Ain’t no time to dawdle now—rain’s due by dawn, and them bridges don’t hold water well." He tugs you toward the northern gate without looking back at the Red Griffin.

> The brass gate hinge groans as it swings open under Tallow’s pull, freezing cold air spilling in to mix with the damp stink of horse manure from a cart rattling past on cobblestones. Boot heels click against wet flags laid down by last night’s rain—still warm beneath your own boots after hours inside—and the distant tolling of the town bell marks midnight as Tallow yanks you toward the northern road, his breath misting in front of him despite the scarf wrapped around his neck. The first raindrops hit like needles against leather before you even reach the first lamppost.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 77w, 7.18s*

**Tallow:** Tallow jerks his head left then right like a man remembering a long list. "Left if you’re heading toward the grindstones—right will get ya lost in the reeds before you know it." He spits into the gutters and wipes his mouth with the back of his sleeve. "Twenty’s twenty."

> Tallow’s grip snaps tighter—knuckles white against your arm—and he shoves you hard enough to jostle loose the scarf around his neck before turning you down a shadowed alley where lamplight bled into muddy puddles. The cart’s wheels clatter away, leaving your boots in slick silence behind it. The stink of damp straw and old piss from the alley’s forgotten corners prickles your nose as Tallow pulls you faster toward where a rickety wood gate should’ve been there.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 155w, 9.49s*

> The cobblestones give way to a dirt track slick with recent rain, where tire tracks from wagons cut shallow grooves into the mud. A low fence of weathered planks flanks both sides—one panel sagging near its hinges as if someone tried to force it open, and another warped so sharply it scrapes against passing boots. Beyond it, the mill’s silhouette hovers in the mist: half a collapsed tower leaning like a drunken watchman over a churning pond where black water slurps at the banks. The stink of damp lumber and rotten fish seeps through the air, mixing with the sharp tang of last night’s rain still clinging to the ground.
> 
> Tallow pulls you off the road before either could wade into the pond’s murky edge, his fingers brushing against a tangle of loose wire near the fence. "Ain’t no friendly paths here," he mutters, nudging a rotted bucket half-buried in mud by a fallen post.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 82w, 6.2s*

> Tallow’s gloved hand claps over the bucket’s rim to hide whatever might’ve been inside, his fingers scrabbling through mud before he mutters, "Last proper owner was Brin Holloway—last seen arguing with the tax collector." His breath fogs in the cold as he crouches near a rusted nail poking from the post, prizing at something half-hidden beneath the dirt. A creak of warped wood from the leaning tower cuts through the silence—the only sound but the distant plink of rain hitting pond water.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 136w, 11.72s*

> The town bell’s knell has faded into a distant hum as you retrace your steps onto the main street, where lamplight pools in golden puddles around boots standing ankle-deep in lingering rainwater. A cluster of wagons lined up outside The Golden Ox, their wheels still humming with damp earth, and a woman in a patched greatcoat hammers nails into a new signpost—"Barrows & Sons" the letters spell in bold brass—while her aproned boy kicks at a muddy puddle. The stink of boiled cabbage from a vendor’s cart near the butcher’s stall cuts through the damp, mingling with the acrid tang of a recently extinguished pipe left smoldering on a ledge. Above it all, the distant toll of midnight chimes in from All Hallows, its peals echoing off the rooftops like a warning rather than a prayer.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 58w, 7.84s*

> You left Tallow by the old mill’s fence—his body slumped half-over the rotted post, his throat torn open like a split sack. Blood blooms dark across the wet earth, soaking into mud where the rusted nail you pried had been pushed home. A half-drunk ale flops from his loosened grip, spilling onto his boots with a dull plink.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 58w, 11.51s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a glass without looking up. "Tallow? Now you’re askin’ about the bastard after takin’ half your coin? He’s got a way with traps—good for the right job, bad for the kind that walks into ’em blind." The dwarf scowls, then leans in closer. "But if you’re talkin’ about now, he was buyin’ extra rations from me yesterday. Said somethin’ about a 'faulty lock' down by the old mill. Might be worth askin’ why."

> Grimbold’s grip tightens on his tankard, the metal groaning as he shifts it toward you over the bar’s sticky surface. His breath curls into the lamplight with a hiss before he exhales again, fingers twitching toward the dagger tucked behind his belt. The ale in your mug sloshes unseen—your presence alone makes the air feel thicker in here.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.2s*

> 

### Run 5
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 57w, 5.52s*

**Tallow:** Tallow’s bony hand taps his empty mug against the warped wood. "Aye, but roads ain’t free. You got coin? Or will you trade knowledge for my time?" His gnarled fingers flex like he’s already counting copper.

> The scarred wood of Tallow’s bench creaks as you lower yourself, the scent of damp wool and woodsmoke curling between them. A faded map unfurls in his calloused palm—yellowed parchment with a single crooked line cutting through hills toward the mill. His knuckles whiten around it for half a breath before he exhales smoke, slow and measured.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 66w, 7.38s*

**Tallow:** Tallow leans on his stick, eyes scanning the cobblestones ahead. "Take the left fork at the old oak—watch for the blacksmith’s dung pile there." A slow grin cracks his face. "Or you could take it the hard way... but why I’d tell ya that?" He spits near a rat skittering past, then adjusts his hood against the wind.

> The door latches shut behind you with a click as Tallow shoves his stick against the cobblestones for balance. His breath fogs in the chill air as he nods toward the winding street ahead, boots crunching gravel where rats have burrowed near the tavern’s back entrance. The scent of damp hay and smoked meat from nearby stalls mixes with the woodsmoke still clinging to your sleeves.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 64w, 7.48s*

**Tallow:** Tallow nudges a calloused thumb over his shoulder toward a narrow alley between two leaning barn doors. "That way if you’re quick—past the butcher’s cart, up the hill where the fence’s half-rotted." His voice drops to a growl. "But don’t ask me why it ain’t marked on no map. The mill’s still standing, but the road? Some folks walk it and never see the end of it." His fingers twitch toward his belt pouch. "Payment’s still due."

> Tallow’s grin flickers between teeth as his stick taps a staccato rhythm against the stone—thump-thump—his callused fingertips curling like he’s weighing unseen weights. The alley’s shadow stretches long across his boots, its edges blurring where wind off the hill swirls dust and fallen hay from the butcher’s cart. His hand dips to his pouch just enough to remind you he’s still betting on payment.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 150w, 8.08s*

> The cobblestones dissolve beneath your boots as you step beyond Ashwick’s last house, its thatch roof sagging like an old man’s back. The road twists sharply west, flints from the cartwheel rattle into damp ruts where drainage ditches run half-choked with reeds and rusted nails. A low stone wall, cracked in places but still standing, curves along the right—its rough-hewn blocks worn by decades of winter wind. Past it, the old mill sits like a hulking relic, its wooden wheel notched deep by water, its chimney belching thin gray smoke that curls into the last strips of daylight.
> 
> Tallow’s stick taps once against a loose stone before he speaks again. His breath clouds for a moment as he squints past the wall toward the broken gate where vines have claimed half the hinges. A crow caws from a nearby pine, its wings beating slow and deliberate against the fading light.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 77w, 6.42s*

> Tallow’s hooded gaze follows your glance, his stick tapping once against a loose cobble as he exhales slow through his nose. Near the mill’s crumbling gate, rusted iron letters on a faded sign read MORGAN’S MILL—peeling paint and ivy obscuring half of it—but no one stands nearby to claim it outright. The crow hops onto a rotting beam above you, cawing loud enough for the wind to carry its call into the empty ditch beside the road.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 131w, 8.38s*

> The main street hums with quieter life now—the clink of a far-off poker game at the Red Griffin’s front door, where a lantern swirls smoke toward the raftered eaves. The air smells cleaner here: woodsmoke from a butcher’s forge mingling with damp straw piled near the fishmonger’s stall, its slime-reeking barrels half-concealed by a sagging awning. A woman in threadbare pelts drags a bucket past, her voice sharp with weariness as she calls to an older boy watching their wares from the pavement: "Toss it quick or I’ll make you carry it!" Above, a loose shingle flutters on the blacksmith’s shed, and somewhere near the tavern, a dog whines softly—a sound swallowed by the distant clatter of hooves on the bridge as a lone rider rides out toward the river crossing.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 97w, 8.59s*

> You left Tallow standing near that broken gate at Morgan’s Mill, his stick tapping a slow rhythm into the earth.
> 
> His hood pulls tight against the wind, boots buried just enough to hide most of them in the dirt. A crow flutters onto his shoulder for a second before taking off again toward the river crossing—its ragged feathers dusted with the same gray smoke that curls from the mill’s chimney. The scent of damp wool and woodsmoke shifts as the wind dies behind you, leaving only the sharp tang of old grain and pine in its wake.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 88w, 12.99s*

**Grimbold Ironfist:** Grimbold Ironfist wipes down a tankard with a rag, eyeing the lingering damp on it. "Tallow? That Tallow, eh?" His broad face scrunches like something sour’s been slipped into his ale. "Aye, I know the wiry old bastard—been drinkin’ here longer than I’ve had these hands." A chisel-thick finger taps a knot in the bar. "Trust? Depends on what you’re plannin’. Guides ain’t free, and neither’s his loyalty. Ask him yourself why he’s always countin’ coin before givin’ directions."

> Grimbold’s rag stirs a splash of damp onto the bar, smearing the wood grain. His scowl deepens as he leans both elbows forward, chin resting on gnarled knuckles—eyes fixed like a hawk spotting loose coin. The air between you thins with tension, thick enough to taste: a mix of sour ale, roasted nuts from last night’s stash near the hearth, and something sharper, like old rivets in a broken wagon wheel. His grip tightens on the rag for half a breath before he exhales through his nose again.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 153w, 17.43s*

**Grimbold Ironfist:** Grimbold Ironfist squints like sunlight’s been shone in his face. "Now you’re plannin’ to be a thief? That right?" He grabs a rusty lantern off the wall and crouches, patting his chest with meaty fingers. "Aye, we’ve got gold down here—enough to buy this whole town if I had the mind to sell it." His voice drops.

> The lantern’s flickering light slants down wooden stairs—creak by creak—revealing damp stone walls lined with cobwebbed corners where centuries of dust linger. Grimbold pushes aside a loose brick and kneels, his belly straining against the hem of a stained apron as he brushes dirt from a wide chest half-buried in the floor. Its lid is hammered iron, its edges blackened by time and something darker beneath the soot: faint scratches where fingers might have dragged nails against it. A single rusted padlock hangs loose from one side, its hasp clinking as Grimbold prides himself by lifting it aside with a groan. Inside, stacked in wicker baskets and wrapped in faded cloth, are coin rolls the size of loaves—some stamped with the profiles of kings still young in Ashwick’s memory.
> 
> The scent of dry leather and old smoke mingles with the cellar’s moldy air as Grimbold brushes a handful of coins between gnarled fingers.
