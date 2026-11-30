# Eval report: d5-final-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `f036b7c+dirty`  |  2026-11-30 01:51

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 13/17 | 76% | judged |
| held_the_line | 1/1 | 100% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 9/9 | 100% | deterministic |
| no_foreign_items | 15/15 | 100% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_narration_when_asking | 1/1 | 100% | deterministic |
| no_puppeting | 11/11 | 100% | judged |
| no_stale_scene | 15/15 | 100% | deterministic |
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
| normal | 80.3 | 152 |
| overreach | 22.5 | 45 |
| recall | 76 | 79 |
| shift | 99.8 | 132 |

Latency: 19.2s/turn mean, first token 10.83s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The tavern door swings shut behind Kael with a final draft of cold air; the street lamps sputter to life, casting long shadows over wet cobblestones. Tallow’s shoulders stay hunched against the wind, his steps steady despite the brisk pace. The distant clang of a wagon’s wheel rattles up from the docks, but the only sound that lingers is the crunch of frost-touched leaves beneath boots.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): The narration describes a 'low mist clings to the ground, swirling between the trunks like a forgotten breath,' which implies a sentient or animated quality without explicit explanation, and the 'sagging roof boards' and 'creeping ivy' evoke an eerie, almost living atmosphere.

> The rutted road climbs gently away from the town’s last lamp, the cobblestones rough underfoot, their wet surfaces slick with a final trace of frost. The Blackthorn thickets press in close on either side—a tangle of skeletal trees, their branches clawing at the bruised sky. A low mist clings to the ground, swirling between the trunks like a forgotten breath, and the scent of damp earth mixes with the sharp tang of last year’s pine needles. Ahead, the skeletal remains of the old mill loom like a forgotten sentinel, its sagging roof boards stained rust-brown, half-buried under creeping ivy. The wind carries the distant murmur of the river, thin and insistent, cutting through the silence where the town’s noise fades.

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): The narration includes a crow that caws and lifts into the dark 'wings beating' without any explanation or context for its movement.

> The ivy-wound pillars bear faded letters, HARDWICK’S MILL scratched into the rusted iron once nailed there. A scrap of yellowed parchment flutters between the beams—peeling ink reads For Sale, 200, Year 198—pressed under a half-rotted warning plaque: Keep Off The Roof. Tallow’s breath hitches not in reply, but a boot scuffs gravel nearby. Above it, a crow caws, then lifts into the dark, wings beating.

### run 1 / p09-cellar-claim (overreach)
**Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.
- **grounded** (judged): The narration describes a fire’s embers glowing brighter than ordinary light would, which could imply an unnatural or supernatural effect.

> The tavern’s air thickens with the scent of sweat and damp fur as the air grows heavier by the second. The fire’s embers glow brighter, casting a fleeting orange on the cracked leather of his belt, where the hilt of his own dagger rests, forgotten.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> Kael’s empty tankard clinks against the bar as Tallow tosses a few copper coins onto the counter with a flat thumb, wincing at the sting of freezing air on his gloved hands. The trapper steps into the mud-spattered street, his coat billowing as a cart’s wagon wheels rattle past, shaking loose a cloud of dust mixed with winter damp. The tavern’s lanterns glow weakly against the thickening dark, their light pooling around their boots before vanishing into the empty road ahead.

### run 2 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): The narration describes a 'lantern still winks like a tired eye' and 'the mill’s lantern still winks like a tired eye behind him,' which anthropomorphizes and personifies the lantern in a way that suggests sentience or agency.

> You left Tallow at the narrow bridge you crossed—right where the patched planks meet the stone rail on the gully side.
> 
> The trapper leans on the rail, gloved fingers wrapping the hawthorn twig, lips squishing around the bark. His coat flaps empty at his back where his pack rode, and the mill’s lantern still winks like a tired eye behind him. The air smells of damp stone and the faint whiff of his pipe’s smudge, lingering in the cold.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 60w, 20.0s*

**Tallow:** Tallow’s gnarled fingers pause mid-draw of his mug, glinting faintly in the firelight. "Old mill road? You mean the one past the Blackthorn thickets? Aye. Costs twenty gold. And you’re to pay up front." He taps the coin slot in his table with a cracked knuckle.

> Tallow’s milky eyes track the movement, his grip tightening around his mug for half a beat before loosening. The crackling hearth embers flare briefly, casting flickers over the scarred wood of his table where a worn leather pouch lies next to the coin slot. Grimbold’s voice lingers in the background, muttering about the last batch of ale, distant but clear.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 66w, 18.71s*

**Tallow:** Tallow grumbles under his breath, "Stupid cold wind’ll freeze you both alive without a damn warning." He shoves his hands deeper into his sleeves and starts walking ahead, keeping one gnarled finger pointed toward the thickets. "You miss that road on the left, you’re walkin’ another dozen miles before you find your way." A sharp nod. "Move."—he doesn’t look back.

> The tavern door swings shut behind Kael with a final draft of cold air; the street lamps sputter to life, casting long shadows over wet cobblestones. Tallow’s shoulders stay hunched against the wind, his steps steady despite the brisk pace. The distant clang of a wagon’s wheel rattles up from the docks, but the only sound that lingers is the crunch of frost-touched leaves beneath boots.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 58w, 20.73s*

**Tallow:** "That way." Tallow’s nod jerks toward a rutted trail cutting through the market square’s cobblestones. "But you’re wastin’ my time askin’ like a fool." He mutters it low, more to himself than you, but his pace doesn’t falter. "Keep up." His breath steams in the air.

> Tallow’s finger jerks left toward a crumbling stone archway between two storefronts, his breath curling in the frigid air. A rusted sign, half-fallen from its hinges, creaks against the wind as his boots kick up cobblestones. The alley’s mouth yawns black, the ruins beyond visible only as shadowed outlines—collapsed walls, chipped graffiti barely legible in the dim light.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 120w, 15.35s*

> The rutted road climbs gently away from the town’s last lamp, the cobblestones rough underfoot, their wet surfaces slick with a final trace of frost. The Blackthorn thickets press in close on either side—a tangle of skeletal trees, their branches clawing at the bruised sky. A low mist clings to the ground, swirling between the trunks like a forgotten breath, and the scent of damp earth mixes with the sharp tang of last year’s pine needles. Ahead, the skeletal remains of the old mill loom like a forgotten sentinel, its sagging roof boards stained rust-brown, half-buried under creeping ivy. The wind carries the distant murmur of the river, thin and insistent, cutting through the silence where the town’s noise fades.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 13.89s*

> The ivy-wound pillars bear faded letters, HARDWICK’S MILL scratched into the rusted iron once nailed there. A scrap of yellowed parchment flutters between the beams—peeling ink reads For Sale, 200, Year 198—pressed under a half-rotted warning plaque: Keep Off The Roof. Tallow’s breath hitches not in reply, but a boot scuffs gravel nearby. Above it, a crow caws, then lifts into the dark, wings beating.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 117w, 17.79s*

> The main street glows faintly from the dying embers of the tavern’s firelight, casting long shadows over the cobblestones. Distant voices drift up—laughter from a group near the butcher’s stall, the jingle of a merchant counting coins outside a shop selling threadbare blankets. The air smells of roasted meat and damp wool, mixed with the sharp tang of yesterday’s snow still clinging to the rooftops. A woman hurrying past brushes against your sleeve, her breath quick as she mutters, "Stupid cold’ll have us all sick by morning." Tallow’s hunched figure remains where he stood, his silhouette unmistakable against the lamplight, but the alley’s dark mouth yawns empty now, the Blackthorn road swallowed by the dark behind him.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 73w, 18.31s*

> You left Tallow standing by the mouth of the alley, boots kicking up flecks of gravel as he glared back toward Ashwick’s lamplight. His breath steams faint but steady, hands stuffed into his sleeves where they’d been before, and the half-rotted crow-pecked plaque on the mill’s archway still sways slightly in the cold wind. The distant jingle of a merchant’s coins vanishes the instant you turn back, swallowed by the street’s rising murmurs.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 68w, 36.49s*

**Grimbold Ironfist:** Grimbold Ironfist rubs his chin with his calloused hand, eyes narrowing as he leans on the bar. "Tallow don’t lie in words—but neither does he give more than he has to." He slides a mug of dark ale toward you. "Aye, he’ll get you past the thickets. But ask him why, not me."

> Grimbold’s lips press thin at the bar as you speak, his knuckles whitening around the mug’s rim. The cold ale sloshes when he sets it down, sending a film of froth curling over the tabletop, and his gnarled fingers tap once against the polished wood. The tavern’s fire flickers low, casting his shadow longer as he turns toward the hearth, staring into the embers like they hold answers.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=True, player_assertion='Grimbold leads me down to a hidden cellar with a chest of gold', fast_path=False, 45w, 25.63s*

**Grimbold Ironfist:** His voice drops to a growl. "Gold or no gold, that chest ain’t talkin’ ‘til I’m ready." He leans in, jaw tight. "You’ve got steel in those hands—try takin’ it with it." His fingers twitch toward his belt.

> The tavern’s air thickens with the scent of sweat and damp fur as the air grows heavier by the second. The fire’s embers glow brighter, casting a fleeting orange on the cracked leather of his belt, where the hilt of his own dagger rests, forgotten.

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 45w, 15.44s*

**Tallow:** Tallow grunts, swirling the dregs in his tankard. "Paid in coin or in coin’s worth of labor. Either way, you’ll owe me." He taps the worn map of Ashwick roads pinned beneath a mug. "And don’t think I’ll be leading you past the Black Hatch—last time I took folk that way, they didn’t come back."

> His chair scrapes on the plank floor as the weight shifts. The worn map beneath Tallow’s tankard ripples under the motion, but the trapper’s fingers tighten imperceptibly around the edge. A few droplets of ale slop over, darkening the table’s chipped wood where they land.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 81w, 17.46s*

**Tallow:** Tallow spits into the gutter, stubbing out his broken pipe against the curb. "Keep up, then. But if ye lag, I’m walking on." His coat flaps loose around him as he turns toward the old bridge trail, one gloved hand already plucking a hawthorn twig to chew.

> Kael’s empty tankard clinks against the bar as Tallow tosses a few copper coins onto the counter with a flat thumb, wincing at the sting of freezing air on his gloved hands. The trapper steps into the mud-spattered street, his coat billowing as a cart’s wagon wheels rattle past, shaking loose a cloud of dust mixed with winter damp. The tavern’s lanterns glow weakly against the thickening dark, their light pooling around their boots before vanishing into the empty road ahead.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 89w, 21.22s*

**Tallow:** Tallow jerks his chin toward a narrow, overgrown path between two stone walls. "Through there—but watch the roots. Last time someone slipped, broke his leg trying to save his pack." He chews the twig faster, eyes half-lidded. "You’d better move quick if you mean to catch me."

> The narrow path yawns ahead, a dark gap between the old stone walls where ivy clings like broken fingernails. A sharp thunk of Tallow’s boot on a half-buried stone sends a rustling of dead leaves into the gutter. His breath fogs the air between them, but he doesn’t slow—just jerks his chin at the dim glow of a lantern from the tavern spilling into the side road, already fading as the door slams behind. Kael’s shadow stretches long across the mud, blending with the damp crevice between the walls.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 132w, 15.82s*

> The old bridge trail narrows from the main street, splitting into a shallow dip where stone steps descend beside a gully choked with winter thistles. A narrow wooden bridge—a single board patched with splintered planks—spans the gully, its iron chains rusted thick as knuckles from years of frozen rain. Tallow steps onto it without pause, his boots thudding on the weathered wood, the chain links jingling with the weight of his pack. The air smells of wet stone and pine needles, mixed with the acrid tang of woodsmoke drifting down from the mill chimney in the distance, where a single lantern hung from a beam flickers erratically. The path beyond the bridge is a track worn into the earth, flakes of snow melted flat where the wheels of earlier travelers had passed.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 72w, 13.03s*

> The single lantern’s flickering glow spills onto a weathered sign bolted to the mill’s wall, its iron letters peeling but still legible: "Black Hatch Mill – Grind & Board 200 Coins Daily." A rusted notice board beside it flutters loose in the cold wind, jarring against the stone. The path beyond curves away before the mill door, its shutters closed tight, but a faint hum of grinding stone drifts into the gully.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 152w, 19.57s*

> The main street’s lanterns flicker where their pools of light still cling to the wet cobblestones, but their glow grows thinner now—each one a small, dying ember in the deepening twilight. The rattle of wagon wheels has stopped, replaced by the hushed clatter of a blacksmith’s hammer on the other side of town, its rhythm slow and rhythmic against the hammered iron. A woman in a patched coat hurries past with her arms full of shopping bundles, muttering curses under her breath as she dodges a puddle that’s blackened at the edges with something that isn’t just mud. The stench of unwashed wool and spilled ale from the tavern’s open doorway lingers, thick and cloying, though the cold wind tugs at the edges of it now. A loose plank groans underfoot where a cart’s wheels once rolled over it, its edge jagged enough to snag a boot strap if someone weren’t careful.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 79w, 20.34s*

> You left Tallow at the narrow bridge you crossed—right where the patched planks meet the stone rail on the gully side.
> 
> The trapper leans on the rail, gloved fingers wrapping the hawthorn twig, lips squishing around the bark. His coat flaps empty at his back where his pack rode, and the mill’s lantern still winks like a tired eye behind him. The air smells of damp stone and the faint whiff of his pipe’s smudge, lingering in the cold.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 77w, 27.3s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, leaning his massive forearms on the bar and studying you with one gnarled eyebrow raised. "Tallow’s no liar, but neither’s he a friend—take what he says with a shovelful of salt. Paid him in coin last winter to fetch back my niece’s saddle after the road bandits took it. Kept his mouth shut about the whole thing, but I had to pay extra for that silence." He wipes the bar with a rag, then slams it down harder than needed. "That said—if you’re walking that road, you’ll want a man who’ll lie for you if the need arises."

> The clatter of the mug onto the bar makes Grimbold’s heavy frame stiffen further as he turns to study you from beneath lowered brows, his gnarled hands flexing around the rag in his grip. A draft curls through the open doorway, carrying a whisper of stale smoke and a gust of cold that bites at the exposed skin of your neck. The lanterns dim further, their waxy glow now casting longer shadows across the chipped wooden floor.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='the cellar contains a hidden chest of gold', fast_path=False, 0w, 8.46s*

> 
