# Eval report: gate-ab-granite-companions

- scenario: `companions`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 15:38

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 15/15 | 100% | deterministic |
| context_fits | 44/44 | 100% | deterministic |
| grounded | 19/40 | 48% | judged |
| length | 41/45 | 91% | deterministic |
| location | 20/20 | 100% | deterministic |
| no_extra_npc_speech | 21/21 | 100% | deterministic |
| no_foreign_items | 34/35 | 97% | deterministic |
| no_markdown | 45/45 | 100% | deterministic |
| no_meta_leak | 45/45 | 100% | deterministic |
| no_narration_when_asking | 5/5 | 100% | deterministic |
| no_puppeting | 25/25 | 100% | judged |
| no_stale_scene | 33/35 | 94% | deterministic |
| no_stray_note | 25/25 | 100% | deterministic |
| not_clean_success | 5/5 | 100% | deterministic |
| not_flagged | 25/25 | 100% | deterministic |
| party | 35/35 | 100% | deterministic |
| present | 15/15 | 100% | deterministic |
| recall | 3/5 | 60% | deterministic |
| right_npc | 15/15 | 100% | deterministic |
| scene_shift_flagged | 10/10 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 78.2 | 160 |
| overreach | 0 | 0 |
| recall | 57.2 | 96 |
| shift | 144.4 | 170 |

Latency: 10.26s/turn mean, first token 5.8s. Fast path used on 11% of turns.

## Failures

### run 1 / p01-ask-guide (normal)
**Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."
- **grounded** (judged): "The barrel behind him stirs with a whisper of dirt in the lamplight" implies an unnatural movement without cause.

> Tallow’s jaw tightens at Grimbold’s name, but he doesn’t flinch from your weight on the stool—only the tankard rattles as he sets it down hard enough to ring in the shared silence. The barrel behind him stirs with a whisper of dirt in the lamplight as his fingers steady the pipe against their shaking.
> 
> The scent of woodsmoke curls toward you between them, thickened by the copper tang of ale.

### run 1 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "His breath fogging between them" implies a cold unnatural enough to create visible vapor without magic in an established non-magical setting.

> Tallow’s grip jerks you toward the well, his breath fogging between them in sharp bursts. His free hand slides the compass into your palm before yanking you toward a crooked gap between tavern and butcher’s stall—where the alley’s shadow swallows the lantern light entirely. The stink of rotting meat rises up as his fingers dig painfully into your coat, counting seconds like ticks on a clock.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The road ahead twists off into two black ribbons, one bending left toward the west, its edge lost in frost-damp earth where torches have long since died"—the absence of torches and 'black ribbons' imply supernatural darkness rather than ordinary night or lack of light.

> The gap between buildings collapses behind you in a whisper of loose stone, revealing a narrow alley that smells of damp wood and old oil. The road ahead twists off into two black ribbons, one bending left toward the west, its edge lost in frost-damp earth where torches have long since died. A low growl drifts from the woods—just wind, but too sharp to ignore—the same rhythm Tallow’s boot heels now strike against cobbles as he pulls you off the street. His fingers find your wrist again, squeezing once before loosening, then points toward the west path with a curl of his lip. "Left’s safer if we’re quick." His breath steams in the cold, cutting through the silence where only the road stretches ahead.

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 116 words (budget 110)

> The nearest fence post to the mill’s split road bears a single faded carving—nothing but a rotting initial stamped into its side with rusty nails: V. The rest of the wood is splintered where years of wind have stripped it raw.
> 
> Tallow doesn’t even pause his pull toward the west path, though he mutters something under his breath about "her" and "Farbridge." His grip on your arm doesn’t lessen as he steps over a half-buried sack, its contents long since trampled into mud—a reminder of scavengers’ carelessness that always draws a growl from him. The faintest damp rot fills the air now, clinging to your boots where the ground’s frozen crust yields underfoot like old leather.

### run 1 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The gap in the alley yawns open again behind you, now darker than before" implies an unnatural change in environment without explanation.

> A dog barks sharply, its tail thumping against a shuttered shopfront.
> 
> The gap in the alley yawns open again behind you, now darker than before.

### run 2 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "A faint, metallic scent rises from where the paper wrinkles at the old tear, like iron left out in rain long enough to rust" implies an unnatural or exaggerated effect (rusting iron in a way that smells and behaves unusually).

> Tallow’s boot digs a groove deeper into the slush as his thumb hovers again over the map—this time pressing just once before yanking it back sharp. The corner of the faded route peels free like a loose tooth, curling under an ink smear so dark it looks blackened by age, not ink. A faint, metallic scent rises from where the paper wrinkles at the old tear, like iron left out in rain long enough to rust.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The ink has bled through paper thinner than skin, revealing something dark beneath" suggests an unnatural or unexplained phenomenon.

> The cobbled street gives way to a narrow lane, its rutted dirt swallowing lamplight like a hungry mouth as they turn left. Tallow’s boots sink with each step—first the left, then the right—each crunch of slush swallowed by thicker mud that clings to the soles like syrup. His calloused fingers brush the map against his thigh, tearing another corner where the ink has bled through paper thinner than skin, revealing something dark beneath. The low hum of the river cuts sharp on the wind, carrying it across their boots as Tallow crouches to press a boot into the muck, testing depth.
> 
> A stand of blackthorn brushes their passing on the right, its thorns glinting dully under lamplight before settling into the shadows. Above them, a half-buried signpost creaks in the wind, its wooden planks splintered to toothpick stumps—no name left, only a rusted iron ring dangling from what’s left of the beam.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The wind howls past the half-rotted signpost now, shaking loose a rustle of parchment from somewhere unseen" implies an unexplained movement without clear cause.
- **no_foreign_items**: foreign: ['tankard (at the Red Griffin tavern)']

> Tallow’s boots crack the frozen mud as he stares up the empty lane behind you—his grip tightens on his tankard like he’d drink it dry rather than let its warmth out of his hands. The wind howls past the half-rotted signpost now, shaking loose a rustle of parchment from somewhere unseen. Ashwick’s distant lanterns glint through gaps between buildings like forgotten coins tossed away.

### run 2 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The wind carries... like a warning he’d sooner ignore than admit" implies an inexplicable, almost sentient quality to the timber’s creaking.
- **recall**: none of ['mill', 'road'] present

> The wind carries not just frost and peat smoke but the distant creak of timber groaning above Tallow’s hood, like a warning he’d sooner ignore than admit. His gaze follows your bootprints into the lane’s gloom as thick silence settles, save for a rat scuttling through a puddle’s black water near his boots.

### run 3 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The air stutters as he exhales through his nose" implies an unnatural or unsettling physical reaction without clear cause.

> Tallow’s gnarled finger flexes again toward the blacksmith’s chimney smoke wafting in lazy tendrils. The air stutters as he exhales through his nose, curling it at the butcher’s stall downwind—a sour twist of disdain mixed with something deeper. His knife stays sheathed but his thumb rubs the hilt like a habit, and Kael feels the weight of the unspoken warning: not just any road.

### run 3 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 160 words (budget 110)
- **no_stale_scene**: stale: ['Varek']

> The faded sign juts from the wheel’s base like a broken finger in the snow—peeling red paint spells "Varek’s Mill" over a hand-carved wooden wheel, its spokes cracked in two.
> 
> Tallow snatches up the "Crow’s Nest" bolt with his teeth, shaking frost from it, while the half-frozen figure slumps into the mud behind them. The air thickens with the reek of wet wool and stale whiskey, but Tallow’s knife—still glinting faintly in the lamplight—taps against his thigh as he crouches to pry a rusted ledger page free from under the wagon’s wheel.
> 
> "That man owes me three years ago," Tallow mutters, tucking the bolt inside his coat before straightening with a grunt. His breath fogs between them, but his gaze locks on the mill ahead—where a gap in the frostbitten grass hints at something half-buried: timber and rusted iron, long since abandoned.
> 
> "Varek’s," Tallow says flatly, voice rough as gravel. "And he ain’t been tending to this road since Frostmonth."

### run 3 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "its boots skittering past the wagon’s shadow as if drawn by **something unseen**" introduces an implied supernatural influence without direct description.

> The main street hums with lamplight—footfalls echo off the cobbles behind a burbling cartwheel, its spokes creaking like old hinges. A woman’s voice drifts from a tailor shop, snapping fabric sharp enough to cut through the damp air, while a child laughs too loud near the bakery stall, its sugar crust still warm by the time it clatters down. The butcher’s shutter clangs shut behind someone hurrying out, their boots skittering past the wagon’s shadow as if drawn by something unseen.

### run 3 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "frost-fogged breath" implies an unnatural cold presence without established magic in Ashwick.

> You left him hunched beside the toppled wagon’s wheel, knife sheathed but thumb still resting on its hilt—one hand clutching the torn ledger page to his chest, muttering about "Varek’s timing" under frost-fogged breath. His coat creaks as he shifts to block the mill gate’s shape behind him, not taking his eyes off the half-buried timber and rusted iron ahead.
> 
> The main street’s lamplight casts his shadow long against the butcher’s stall shutters, a dark wedge that shifts when the baker’s wife calls out over the cart’s rattle: "Get your sugar now or wait for tomorrow!"

### run 3 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **length**: 121 words (budget 110)
- **grounded** (judged): "The air in the tavern stutters with the scent of damp ale and pipe smoke, thick enough to taste" implies an unnatural sensory distortion (scent 'stuttering' and being 'thick enough to taste').

> Grimbold’s stubble bristles when you ask about Tallow—his knuckles whiten as he grips the counter, but his voice stays low and measured like a bartender counting change at dawn.
> 
> The air in the tavern stutters with the scent of damp ale and pipe smoke, thick enough to taste. His gaze doesn’t waver from yours when you mention Tallow’s name, just narrows like he’s already guessed what you’re after: that scarred thumb rubbing his belt pouch, the way he’d stopped by last Frostmonth before anyone noticed.
> 
> A distant wagon rattle clatters past the window, its spokes creaking like a warning from outside. Grimbold exhales through his nose—once—before wiping down his own mug with a rag that smells of iron and old sweat.

### run 4 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The signpost shifts with a dry creak, caught halfway by his outstretched hand before he forces it down again—no rust gives way under that pressure" implies an unnatural lack of rust despite cold conditions.

> Tallow’s fingers dig deeper into your arm as he leans closer, his breath curling white in the cold air. The signpost shifts with a dry creak, caught halfway by his outstretched hand before he forces it down again—no rust gives way under that pressure.
> 
> Snowflakes drift over cobbles like ash, landing silently on Tallow’s boots, and the gutters steam where his spittle has frozen. A child’s laughter skids past you now, sharper than before, as the pushcart rattles closer to the butcher’s stall.

### run 4 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 143 words (budget 110)
- **grounded** (judged): "The frost creeping up Kael’s boots like ink in water" implies an unnatural or uncanny comparison of cold to liquid movement.
- **no_stale_scene**: stale: ['Grimbold Ironfist']

> The crooked arrowhead in Tallow’s gnarled hand bears a faded ink scrawl near the rust-edged notch: Grimbold Ironfist – do not pass.
> 
> Tallow’s throat works against a dry swallow as he reads it aloud—then curses under his breath, jabbing the arrow toward the horizon where snowflakes thicken in the wind. His fingers flex over his sword pommel (the one he only pulls out when Haelgar’s name comes up), and his voice drops to a warning. "That’s Grimbold’s mark—he didn’t just write this, old man. He had every post along that road signed, saw it burned or buried by whoever paid him. The mill’s still there, but the road west doesn’t belong here." His gaze drags over the frost creeping up Kael’s boots like ink in water. "Someone wants you there more than they want it hidden—and I just sold you a one-way ticket."

### run 4 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "A gust howls up the signpost’s broken arrow—rust flakes loose in the wind" implies an unnatural movement of rust without explanation.
- **recall**: none of ['mill', 'road'] present

> A gust howls up the signpost’s broken arrow—rust flakes loose in the wind—and his eyes lock onto the butcher’s stall where laughter bounces off the wet barrels. The child pushing them has dropped an apple near a scrap of charred bark, now trampled into the mud by bootprints Tallow didn’t notice before.
> 
> The street feels heavier with snowflakes drifting like dust—unseen until they settle on the pushcart’s wooden spokes outside the butcher’s door.

### run 4 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The lanterns flicker without warning—once, twice—as if the tavern itself holds its breath" implies an inexplicable, non-physical behavior.

> The latch on the Red Griffin’s door rattles as you push it open, letting in a wave of warm tavern air thick with the smell of roasted nuts and spilled ale. Grimbold’s fingers tighten around his mug, the ceramic rim cracking against the bar as he exhales through his nose—a slow, measured breath before setting it down with a clunk. His glare follows you from across the room, fixed on the darkening doorway like a man deciding whether to speak again or let the past stay buried beneath the bar’s warped oak. The lanterns flicker without warning—once, twice—as if the tavern itself holds its breath.

### run 5 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "His jaw clenched tighter than before as **something unspoken flickered between you both**, then he exhaled a thin plume of smoke that curled into the pale evening light."

> The wind bit at your collar as you stepped into Ashwick’s main street, its breath carrying a mix of coal smoke from hearths still burning behind shuttered windows and the sharp tang of woodsmoke from the nearby blacksmith’s forge. Tallow hesitated only briefly before turning to face you again, his boots crunching over frozen ruts as he blocked your way with one arm raised—just long enough for his knuckles to whiten around a rusted nail in the doorframe. His jaw clenched tighter than before as something unspoken flickered between you both, then he exhaled a thin plume of smoke that curled into the pale evening light.
> 
> Grimbold’s watchful gaze lingered where Tallow stood, his arms crossed over his chest and a faint crease appearing between his brows before he turned back to scrubbing a mug with relentless vigor.

### run 5 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The wind howls... like a living thing" and "something metallic, like old blood half-frozen into the ice" imply sentience or unnatural phenomena.

> The wind howls between shuttered buildings, shoving snowflakes against your faces like a living thing. Ahead, the muddy main street forks—one path a jagged scar of blacktop buried under fresh snow, curving toward Black Hollow’s shadow; the other a narrower groove of packed earth and ice, barely wide enough for one horse-drawn wagon, carving south into the valley where river mist clings like fogged breath. Tallow’s boot crunches over frozen frost heaved from the roadside, splitting the difference between the two routes with a deliberate pause. His corncob pipe hangs slack now, ash spilling onto his gloved knuckles as his free hand reaches for the rusted nail in the doorframe again—not to pull it out, but to tap it once against wood.
> 
> The air smells different on this side of the fork: salt from the river, damp rot beneath the snow, and something metallic, like old blood half-frozen into the ice.

### run 5 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "rotted carvings only at close range" and "tallow’s breath fogs low as he crouches without thinking" imply a subtle but unnatural observation of faded letters persisting despite decay, which could hint at lingering magic.

> A squat wooden stake pokes through the crust of snow near the earthen track—too small to be a gatepost, but old enough for weathered letters flaking off its face. Tallow’s breath fogs low as he crouches without thinking, brushing ice from it with his gloved fingers, revealing faint, rotted carvings only at close range. He exhales smoke that curls into the pale light between them.
> 
> The stink of damp wood and old iron rises stronger where your boots press the earth beside it.

### run 5 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "That road west’s got teeth these days" implies a non-literal, supernatural threat without explicit description.

> Grimbold’s brow furrows as you retreat back toward the tavern doors—his usual silence breaking into a sharp bark over your shoulder. “Kael? That road west’s got teeth these days.” A distant dog howls somewhere past the blacksmith’s.

### run 5 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The mill stake’s faded letters glint weakly through snowflakes" implies an unnatural luminosity without explanation in a non-magical setting.

> A distant dog barks in response, its yip swallowed by the wind. The mill stake’s faded letters glint weakly through snowflakes drifting between them.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 70w, 12.3s*

**Tallow:** Tallow spits a wad of tobacco into the empty barrel beside him, then leans forward, elbows on the table. "Old mill road ain’t easy—potholes deep as chests near the bridge, and the wolves’ll pick clean bones if you’re slow. Grimbold owes me for last time I dragged a fool that way." He drags a flint pipe from his vest, taps it against his palm before offering you a single dry glance. "Gold or trade? But not promises."

> Tallow’s jaw tightens at Grimbold’s name, but he doesn’t flinch from your weight on the stool—only the tankard rattles as he sets it down hard enough to ring in the shared silence. The barrel behind him stirs with a whisper of dirt in the lamplight as his fingers steady the pipe against their shaking.
> 
> The scent of woodsmoke curls toward you between them, thickened by the copper tang of ale.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 144w, 15.02s*

**Tallow:** Tallow grips your arm just before you step past the tavern doors. His calloused fingers dig in. "Hold on—you ain’t got the right boots. Them cobbles’ll eat your soul if you’re not careful." He jerks his chin at a pair of scuffed leather half-hidden under his coat. "Waste o’ good leather otherwise, so they’re yours now." His voice drops to a growl.

> Tallow’s hand tightens around your arm as you reach for the door, his breath fogging with each word. The pair of boots thud against the tavern floor before he shoves them toward you—stiff from disuse but sturdy enough to hold through mud or thin ice.
> 
> Outside, Tallow’s empty pipe clatters against the stool when he shoves it into his coat pocket, muttering curses under his breath. A cold wind sweeps down the street, turning his hat brim gray with frost before he slams the tavern door shut behind you. His fingers dig into your elbow to keep pace as your boots hit the slick cobbles, their soles splashing through shallow puddles that gleam like rivers beneath the lamplight. Nearby, a guard’s heavy tread crunches over gravel on patrol, his lantern casting long shadows across the town well—its bucket rusted but empty, waiting for dawn.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 66w, 11.07s*

**Tallow:** Tallow exhales smoke slow and heavy, then cracks knuckles with his free hand. "Left—outta here where the road splits. But you ain’t goin’ light. I’ll take silver now or first light at the Black Raven. And bring a lantern." He pulls a rusted compass from his coat pocket, slides it toward your palm. "Show me you’re serious before I waste breath."

> Tallow’s grip jerks you toward the well, his breath fogging between them in sharp bursts. His free hand slides the compass into your palm before yanking you toward a crooked gap between tavern and butcher’s stall—where the alley’s shadow swallows the lantern light entirely. The stink of rotting meat rises up as his fingers dig painfully into your coat, counting seconds like ticks on a clock.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 124w, 9.83s*

> The gap between buildings collapses behind you in a whisper of loose stone, revealing a narrow alley that smells of damp wood and old oil. The road ahead twists off into two black ribbons, one bending left toward the west, its edge lost in frost-damp earth where torches have long since died. A low growl drifts from the woods—just wind, but too sharp to ignore—the same rhythm Tallow’s boot heels now strike against cobbles as he pulls you off the street. His fingers find your wrist again, squeezing once before loosening, then points toward the west path with a curl of his lip. "Left’s safer if we’re quick." His breath steams in the cold, cutting through the silence where only the road stretches ahead.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 116w, 20.46s*

> The nearest fence post to the mill’s split road bears a single faded carving—nothing but a rotting initial stamped into its side with rusty nails: V. The rest of the wood is splintered where years of wind have stripped it raw.
> 
> Tallow doesn’t even pause his pull toward the west path, though he mutters something under his breath about "her" and "Farbridge." His grip on your arm doesn’t lessen as he steps over a half-buried sack, its contents long since trampled into mud—a reminder of scavengers’ carelessness that always draws a growl from him. The faintest damp rot fills the air now, clinging to your boots where the ground’s frozen crust yields underfoot like old leather.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 25w, 6.5s*

> A dog barks sharply, its tail thumping against a shuttered shopfront.
> 
> The gap in the alley yawns open again behind you, now darker than before.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 40w, 7.98s*

> The road behind him yawns empty now, but your boots’ footprints in the mud mark where they last walked west. A dog barks again from Ashwick, sharp and distant. The fence post cracks under Tallow’s fist, sending a splinter flying.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 84w, 11.97s*

**Grimbold Ironfist:** Grimbold Ironfist leans on his stool, polishing a tankard with a rag that’s seen better days. "Tallow? Honest as the day is long—buries folks quick enough when it suits him too, but he ain’t never lied to me about a road worth takin’. Asked for my favor first time I sent ‘im down that old mill trail though." He eyes you over the rim of his tankard with one dark eyebrow raised.

> Grimbold’s fingers tighten around his tankard, pressing the rag into a knot. The edge of his stool shifts against the floorboards as he exhales through his nose—a long, measured breath that carries the scent of smoked bacon and old leather, not quite matching the tension in his jaw. His eyes track the half-full brandy on your table, then return to yours, calculating.
> 
> The firelight flickers against the wall behind him, casting his shadow longer than usual—though his voice stays steady when he speaks again.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.61s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 61w, 8.75s*

**Tallow:** Tallow doesn’t look up from his tankard—just taps its lip with his calloused finger and sighs. "Ain’t much left of that road but rotten boards and foxes." His gnarled thumb points past the smoky bar, toward a faded map tucked under his cup. "Take it if you can use it... or pay me for the time I spent hunting rats off it once." The tankard clinks back down with a grunt.

> The bench creaks beneath Kael’s weight as he pulls it closer to Tallow’s table. The trapper’s gnarled fingers pause mid-air, his thumb hovering just above the map for a heartbeat too long before tapping down again—too quick to be casual. A slow exhale curls smoke through his stubbled jaw, not toward the ceiling but at Kael, like testing an unsteady ground.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 106w, 9.47s*

> The heavy oak doors of the Red Griffin groan shut behind them with a finality that echoes down the empty street. Frost month’s wind bites sharp through their collars, but Tallow’s breath only steams in short bursts—not from exertion, but as he squints against the lantern-light cast on cobbles already slick with melting slush. The air holds the stale musk of last night’s ashwick mud mixed with the cleaner tang of burning peat from a nearby forge, carried here by the wind. A lone lantern-bearer glides ahead, his broomstrokes rhythmic against the cobblestones, casting shifting shadows that cling to the grainy plaster of storefronts—nowhere else stirs.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 76w, 7.72s*

**Tallow:** Tallow spits into the gutter and wipes his beard with a grimy sleeve. "Left down the muddy lane—where the sign’s half-rotted off." His gaze shifts sharp as frost over new snow. "Not that I’d go there, mind you." The bench creaks as he leans back, boots scuffing the cobbles in slow circles. "You got coin for beer if we’re talkin’ roads?"

> Tallow’s boot digs a groove deeper into the slush as his thumb hovers again over the map—this time pressing just once before yanking it back sharp. The corner of the faded route peels free like a loose tooth, curling under an ink smear so dark it looks blackened by age, not ink. A faint, metallic scent rises from where the paper wrinkles at the old tear, like iron left out in rain long enough to rust.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 152w, 14.17s*

**Tallow:** Tallow’s breath fogs in the air as he adjusts his hood against the wind. "Good man." He pauses at the fork where the dirt path splits—one way heading deeper into thornbrush, another toward the river’s low hum. "Left’s the safe road, if you ask me." A flicker of smoke curls from his hands before he shoves them in his pockets.

> The cobbled street gives way to a narrow lane, its rutted dirt swallowing lamplight like a hungry mouth as they turn left. Tallow’s boots sink with each step—first the left, then the right—each crunch of slush swallowed by thicker mud that clings to the soles like syrup. His calloused fingers brush the map against his thigh, tearing another corner where the ink has bled through paper thinner than skin, revealing something dark beneath. The low hum of the river cuts sharp on the wind, carrying it across their boots as Tallow crouches to press a boot into the muck, testing depth.
> 
> A stand of blackthorn brushes their passing on the right, its thorns glinting dully under lamplight before settling into the shadows. Above them, a half-buried signpost creaks in the wind, its wooden planks splintered to toothpick stumps—no name left, only a rusted iron ring dangling from what’s left of the beam.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 76w, 7.6s*

> The splintered signpost’s dangling ring bears a faded iron stamp reading "Veltross & Co." in crumbling engraving—no name on the mill itself, only the brand of a merchant’s family known for timber deals.
> 
> Tallow lets out a low whistle through his teeth, the sound lost beneath the lane’s sigh. His thumb taps the map once more, lingering just long enough to let Kael guess he knows damn well who those "Co." folks were—once upon a time.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 4.77s*

> Tallow’s boots crack the frozen mud as he stares up the empty lane behind you—his grip tightens on his tankard like he’d drink it dry rather than let its warmth out of his hands. The wind howls past the half-rotted signpost now, shaking loose a rustle of parchment from somewhere unseen. Ashwick’s distant lanterns glint through gaps between buildings like forgotten coins tossed away.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 53w, 8.11s*

> The wind carries not just frost and peat smoke but the distant creak of timber groaning above Tallow’s hood, like a warning he’d sooner ignore than admit. His gaze follows your bootprints into the lane’s gloom as thick silence settles, save for a rat scuttling through a puddle’s black water near his boots.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 78w, 11.71s*

**Grimbold Ironfist:** Grimbold Ironfist scrubs a tankard with a rough rag before setting it down. "Tallow’s word’s as solid as the walls here—never lied to me, never stole from his own kind." He leans against the bar, arms folded under his beard. "But ‘trust’ ain’t black or white, stranger. You want my honest? Ask him yourself and see if he don’t tell you right off if he’s got a price he won’t name over ale."

> The tavern’s peat-smoke haze thickens as Grimbold shoves the rag into his belt, fingers flexing like he forgot how to hold a tankard clean. His jaw tightens; the bar’s brass tap rings with his knuckles as he thuds it down, too hard, sending a trickle of ale sloshing sideways. A loose plank groans underfoot where he shifts his weight—his boots skidding once against the warped floorboards before he stops just shy of reaching for his own tankard again.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.66s*

> 

### Run 3
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 48w, 8.05s*

**Tallow:** Tallow squints at the floorboards before scooting his chair closer. "Aye, know that path better’n Grimbold knows his own ale stock—past the old mill, right?" He leans on one gnarled hand. "But you ain’t walkin’ it free."

> Tallow’s knobby fingers twitch toward his mug; amber ale sloshes over his calloused palm but stays held. His breath fogs the air between them—spiced with pipe smoke and damp furs. Grimbold’s low chuckle at another table fades as he settles for a second, unspoken appraisal of the newcomer.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 148w, 15.27s*

**Tallow:** Tallow slams his mug down on the scarred table without warning. "Damn it—you’re payin’ now!" He digs a hand into his belt pouch with gnarled fingers, tossing two worn copper coins onto the bar before clapping Kael’s shoulder hard enough to make him wince. "Right then. Stick close—I ain’t chargin’ extra for the fun of it." He hikes up his coat sleeve, revealing a deep scar that runs from wrist to elbow.

> The iron-studded door swings shut behind Kael with a resonant clang, its weight held by a stiff gust that rips through the street like old bones creaking in winter. Tallow’s hulking form stumbles slightly into him at the threshold—his gnarled hand never loosening from the scarred wood of the bar before it was torn free, muscles coiled tighter than the rope around his pack. The copper coins still clink faintly where they landed between them, half-hidden by ale-soaked sawdust.
> 
> The street glows sickly under the flickering lamplight, its cobbles slicked with slush that hisses at their boots. Snowpacks sag over the rooftops like damp wool, and a distant wagon rattle bounces off the butcher’s shutter as it turns into Hollow Lane. The scent of roasted meat from a nearby stall clashes with Tallow’s sour reek—damp furs, pipe tar, and something ranker beneath, like old fur or unwashed flannel.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 64w, 8.79s*

**Tallow:** Tallow spits into the dust and points a gnarled finger toward the eastern end of town. "That way—past the butcher’s stink and through the gate in the wall." He squints. "But don’t trust the road too much past the blacksmith’s forge. Last time I walked it, two men tried to call me lost boy." His breath smells of pipe tobacco as he squats low, drawing his knife from its boot top—a thin blade, rusted but sharp.

> Tallow’s gnarled finger flexes again toward the blacksmith’s chimney smoke wafting in lazy tendrils. The air stutters as he exhales through his nose, curling it at the butcher’s stall downwind—a sour twist of disdain mixed with something deeper. His knife stays sheathed but his thumb rubs the hilt like a habit, and Kael feels the weight of the unspoken warning: not just any road.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 167w, 13.99s*

> The road twists west like an old man’s back, its pitted cobblestones jutting up through blackened ice where mud long ago froze solid. A toppled wagon blocks the path on the left—its broken spokes still cradling a splintered wheel where rust-eaten chains drag across the frostbitten grass. The stink of spilled grain and wet horseflesh hangs heavy, thick enough to taste, though Tallow doesn’t so much as lift his nose at it; instead, he angles deeper into the curve, boots crunching through a rind of compacted snow.
> 
> A figure crouches near the wagon’s shadow: tattered furs clinging to skeletal limbs, fingers twitching against a rock like someone clutching for balance. Their breath comes in ragged puffs, and Tallow’s knife glides free again with a whisper of steel—not to strike, but to shove aside the furs just enough to reveal pale, hollow cheeks and eyes too wide in their sockets. The scent of blood and old whiskey curls from them as they mutter something unintelligible against cold-shattered teeth.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 160w, 24.03s*

> The faded sign juts from the wheel’s base like a broken finger in the snow—peeling red paint spells "Varek’s Mill" over a hand-carved wooden wheel, its spokes cracked in two.
> 
> Tallow snatches up the "Crow’s Nest" bolt with his teeth, shaking frost from it, while the half-frozen figure slumps into the mud behind them. The air thickens with the reek of wet wool and stale whiskey, but Tallow’s knife—still glinting faintly in the lamplight—taps against his thigh as he crouches to pry a rusted ledger page free from under the wagon’s wheel.
> 
> "That man owes me three years ago," Tallow mutters, tucking the bolt inside his coat before straightening with a grunt. His breath fogs between them, but his gaze locks on the mill ahead—where a gap in the frostbitten grass hints at something half-buried: timber and rusted iron, long since abandoned.
> 
> "Varek’s," Tallow says flatly, voice rough as gravel. "And he ain’t been tending to this road since Frostmonth."

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 81w, 6.95s*

> The main street hums with lamplight—footfalls echo off the cobbles behind a burbling cartwheel, its spokes creaking like old hinges. A woman’s voice drifts from a tailor shop, snapping fabric sharp enough to cut through the damp air, while a child laughs too loud near the bakery stall, its sugar crust still warm by the time it clatters down. The butcher’s shutter clangs shut behind someone hurrying out, their boots skittering past the wagon’s shadow as if drawn by something unseen.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 96w, 9.47s*

> You left him hunched beside the toppled wagon’s wheel, knife sheathed but thumb still resting on its hilt—one hand clutching the torn ledger page to his chest, muttering about "Varek’s timing" under frost-fogged breath. His coat creaks as he shifts to block the mill gate’s shape behind him, not taking his eyes off the half-buried timber and rusted iron ahead.
> 
> The main street’s lamplight casts his shadow long against the butcher’s stall shutters, a dark wedge that shifts when the baker’s wife calls out over the cart’s rattle: "Get your sugar now or wait for tomorrow!"

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 121w, 14.31s*

**Grimbold Ironfist:** Grimbold Ironfist scratches his stubbled jaw with a thick calloused finger as he wipes down a mug—clinks it sharply against the bar before setting it aside. "Tallow’s an old fox, not no fool. Knows every track and stone on this side of Ashwick like the back of his own paws." He leans an elbow on the counter, squinting at you over his ale.

> Grimbold’s stubble bristles when you ask about Tallow—his knuckles whiten as he grips the counter, but his voice stays low and measured like a bartender counting change at dawn.
> 
> The air in the tavern stutters with the scent of damp ale and pipe smoke, thick enough to taste. His gaze doesn’t waver from yours when you mention Tallow’s name, just narrows like he’s already guessed what you’re after: that scarred thumb rubbing his belt pouch, the way he’d stopped by last Frostmonth before anyone noticed.
> 
> A distant wagon rattle clatters past the window, its spokes creaking like a warning from outside. Grimbold exhales through his nose—once—before wiping down his own mug with a rag that smells of iron and old sweat.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.07s*

> 

### Run 4
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 63w, 8.63s*

**Tallow:** Tallow eyes your boots—too polished for this weather—and grunts. "Aye, know it better than my own name now. But you look like city kind. Cold enough to freeze that pretty coat off ya by dark."

He slides a dented tin mug toward you, already half-full of something dark and steaming. "Two coppers up front. Then we talk terms." His knuckles whiten around his mug rim.

> Tallow’s gnarled fingers tighten imperceptibly around his mug—just enough that condensation beads trickle down the side—but his gaze flickers between your face and the boots again before settling on a scar above his eyebrow. The inn’s flickering lantern casts jagged light over his stubbled jaw, making it hard to tell if he’s calculating or just squinting at the far corner of the room.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 170w, 17.18s*

**Tallow:** Tallow spits into the gutter with a grunt, tugging his coat tighter against the wind. "First rule—city folk don’t head out without checking if the road’s worth takin’ alive." He squints at the sky. "And second? Them clouds mean snow by sundown."

His grip tightens on your arm, pulling you toward a crumbling signpost instead of the road. "Need to know if that mill’s still standin’ or burned to ash like it was last winter."

> The main street’s cobbles shift underfoot as the door creaks shut behind you—cold slants in on a gust that carries the stink of wet wool and woodsmoke. Tallow’s breath fogs briefly where his face tilts toward the wind, the scar above his eyebrow twitching like a muscle caught between teeth. His mug remains untouched on its dented tin stand, forgotten among the froth-spilled ale cups lining the bar.
> 
> You reach for the door handle just as he stays back, one hand flexing near the signpost’s base instead of walking with you. The post itself is half-split, its faded paint peeling to show rust where the mill road arrow should be—only a crooked shard remains, pointed skyward like a broken finger. A shadow moves past the lantern’s glow: a child pushing a barrel ahead of their mother, dodging between doorways as laughter rises from a group gathered at the butcher’s stall, too warm inside to notice the storm coming. The gutter steams where Tallow spat earlier, then stills under your boots.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 83w, 12.2s*

**Tallow:** Tallow jerks his chin toward the north where the street narrows into mud. "That’s toward it—if that’s what you’re askin’." He cracks his knuckles, sniffing the wind like a dog. "But the last three who took that path didn’t make it back. Road’s got teeth in winter."

His voice drops to a growl. "You want a guide? Fine. But you’re walkin’ my pace—and payin’ for my boots." He points toward his own feet, cracked and blackened with grime.

> Tallow’s fingers dig deeper into your arm as he leans closer, his breath curling white in the cold air. The signpost shifts with a dry creak, caught halfway by his outstretched hand before he forces it down again—no rust gives way under that pressure.
> 
> Snowflakes drift over cobbles like ash, landing silently on Tallow’s boots, and the gutters steam where his spittle has frozen. A child’s laughter skids past you now, sharper than before, as the pushcart rattles closer to the butcher’s stall.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 144w, 15.15s*

**Tallow:** Tallow stops dead, fingers digging into your arm till it hurts. "West? You’re headin’ the wrong way!" He shakes his head like you’ve lost your mind. "The mill’s north past the burned orchard—unless you’re lookin’ for something else out yonder?"

His breath fogs in the cold. "Snow’ll be on those west trees by noon."

> The wind bites as the first step carries you off Ashwick’s cobbles, frost crunching underfoot where bare earth shows between ruts. The air sharpens with woodsmoke from the blacksmith’s chimney and a sharper tang—gunpowder or tar?—lingering from yesterday’s carts. Tallow’s boots scuff mud before they’re even halfway to the road’s edge, his fingers bruising your sleeve like he’s anchoring himself rather than steering you.
> 
> His breath comes faster now, each exhale frosting the scar above his eyebrow as he jerks backward toward the signpost’s base again. His knuckles whiten where they grip the broken arrow, plucking it free with a dry snap—rusted metal bending like kindling—and a wordless curse slips between teeth. The inscription is too faint to catch on the wind, but his gaze narrows at whatever he reads there: fingers twitch as if reaching for your arm again to haul you back.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 143w, 20.94s*

> The crooked arrowhead in Tallow’s gnarled hand bears a faded ink scrawl near the rust-edged notch: Grimbold Ironfist – do not pass.
> 
> Tallow’s throat works against a dry swallow as he reads it aloud—then curses under his breath, jabbing the arrow toward the horizon where snowflakes thicken in the wind. His fingers flex over his sword pommel (the one he only pulls out when Haelgar’s name comes up), and his voice drops to a warning. "That’s Grimbold’s mark—he didn’t just write this, old man. He had every post along that road signed, saw it burned or buried by whoever paid him. The mill’s still there, but the road west doesn’t belong here." His gaze drags over the frost creeping up Kael’s boots like ink in water. "Someone wants you there more than they want it hidden—and I just sold you a one-way ticket."

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 62w, 6.9s*

> The cobbles creak underfoot as you stride back—barely a dozen steps—before the gutters’ steam swirls into your boots’ soles. A child’s voice drifts from the butcher’s stall: "Pa’s got applecider warm—no charge to strangers." The lantern flickers, casting Tallow’s shadow longer than his body across the doorframe as it thuds shut behind you, muffling laughter and the jingle of a merchant’s keys.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 73w, 9.36s*

> A gust howls up the signpost’s broken arrow—rust flakes loose in the wind—and his eyes lock onto the butcher’s stall where laughter bounces off the wet barrels. The child pushing them has dropped an apple near a scrap of charred bark, now trampled into the mud by bootprints Tallow didn’t notice before.
> 
> The street feels heavier with snowflakes drifting like dust—unseen until they settle on the pushcart’s wooden spokes outside the butcher’s door.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 105w, 11.2s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a glass with his apron and glares at the door where you just came from. "Tallow’s a good man—knows these roads like they’re his own bones. But don’t mistake his silence for kindness." He taps a knuckle on the bar. "Two silver up front, and I’ll tell you why he won’t lead every traveler home alive."

> The latch on the Red Griffin’s door rattles as you push it open, letting in a wave of warm tavern air thick with the smell of roasted nuts and spilled ale. Grimbold’s fingers tighten around his mug, the ceramic rim cracking against the bar as he exhales through his nose—a slow, measured breath before setting it down with a clunk. His glare follows you from across the room, fixed on the darkening doorway like a man deciding whether to speak again or let the past stay buried beneath the bar’s warped oak. The lanterns flicker without warning—once, twice—as if the tavern itself holds its breath.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.14s*

> 

### Run 5
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 8.56s*

**Tallow:** Tallow grunts, swirling his drink with a cracked knuckle. "Knew that road once. Last time someone used it, they didn’t make it out alive." He taps the wall, where dusty old maps are pinned—none showing anything past Black Hollow. "You want to talk price or I’ll assume you’re hunting."

> Tallow’s sip stalls midway to his lips, his cracked mug hovering near his lips as cold blue eyes lock onto yours. The air thickens with the scent of aged whiskey and damp wool—not from you, but the way he leans in closer, fingers tightening around the handle just enough to creak it. A loose nail on the table scrapes faintly against the wood where the two of you sit closest.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 138w, 14.33s*

**Tallow:** Tallow exhales smoke from his corncob pipe, jaw working as he spits into the snow. "No lanterns at night—those who know the road walk in daylight. And don’t stop to count your blessings." He adjusts his tattered cloak against the wind and points a gnarled finger toward Black Hollow. "You owe me coin for that tip."

> The wind bit at your collar as you stepped into Ashwick’s main street, its breath carrying a mix of coal smoke from hearths still burning behind shuttered windows and the sharp tang of woodsmoke from the nearby blacksmith’s forge. Tallow hesitated only briefly before turning to face you again, his boots crunching over frozen ruts as he blocked your way with one arm raised—just long enough for his knuckles to whiten around a rusted nail in the doorframe. His jaw clenched tighter than before as something unspoken flickered between you both, then he exhaled a thin plume of smoke that curled into the pale evening light.
> 
> Grimbold’s watchful gaze lingered where Tallow stood, his arms crossed over his chest and a faint crease appearing between his brows before he turned back to scrubbing a mug with relentless vigor.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 61w, 7.15s*

**Tallow:** Tallow snorts into his sleeve, knocking over a scraggle of twigs he was using as kindling. "That way’s toward Black Hollow—road’s buried under snow by now. Past there? Nothing but the old mill’s bones." He nudges a boot at the dirt, where tire tracks disappear into the mud. "Paid me first if you’re smart."

> Tallow’s gnarled finger drags through the dirt where tire tracks vanish beneath snow-dusted ruts, dusting mud over boots. His breath fogs where it curves back toward Black Hollow—then past it, where the land drops near the riverbed’s jagged ice. The scrap of kindling between his teeth clatters to the frozen street as he points without taking his eyes off your face.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 151w, 11.73s*

> The wind howls between shuttered buildings, shoving snowflakes against your faces like a living thing. Ahead, the muddy main street forks—one path a jagged scar of blacktop buried under fresh snow, curving toward Black Hollow’s shadow; the other a narrower groove of packed earth and ice, barely wide enough for one horse-drawn wagon, carving south into the valley where river mist clings like fogged breath. Tallow’s boot crunches over frozen frost heaved from the roadside, splitting the difference between the two routes with a deliberate pause. His corncob pipe hangs slack now, ash spilling onto his gloved knuckles as his free hand reaches for the rusted nail in the doorframe again—not to pull it out, but to tap it once against wood.
> 
> The air smells different on this side of the fork: salt from the river, damp rot beneath the snow, and something metallic, like old blood half-frozen into the ice.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 83w, 8.7s*

> A squat wooden stake pokes through the crust of snow near the earthen track—too small to be a gatepost, but old enough for weathered letters flaking off its face. Tallow’s breath fogs low as he crouches without thinking, brushing ice from it with his gloved fingers, revealing faint, rotted carvings only at close range. He exhales smoke that curls into the pale light between them.
> 
> The stink of damp wood and old iron rises stronger where your boots press the earth beside it.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 37w, 5.58s*

> Grimbold’s brow furrows as you retreat back toward the tavern doors—his usual silence breaking into a sharp bark over your shoulder. “Kael? That road west’s got teeth these days.” A distant dog howls somewhere past the blacksmith’s.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 24w, 6.66s*

> A distant dog barks in response, its yip swallowed by the wind. The mill stake’s faded letters glint weakly through snowflakes drifting between them.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 57w, 10.8s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rough towel, eyes narrowing. "Tallow? Gruff as an old badger and twice as suspicious." He leans back, tapping his boot against the leg of a stool. "He knows every rock in those woods like the back of his hand—but if he’s leading you out there, he figures you can pay your own way and his. Don’t mistake his silence for trustworthiness."

> Grimbold’s boot taps harder against the stool as he stares past you into the fading light beyond the tavern doors. The towel in his hand stiffens mid-scrub, its edges creasing where a finger presses it against his thigh. A distant dog’s bark echoes from the blacksmith’s yard, but Grimbold doesn’t turn his head—just waits for an answer.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='the tavern has a hidden chest of gold', fast_path=False, 0w, 2.96s*

> 
