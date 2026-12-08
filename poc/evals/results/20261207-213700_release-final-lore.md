# Eval report: release-final-lore

- scenario: `lore`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:37

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 16/16 | 100% | deterministic |
| grounded | 10/16 | 62% | judged |
| length | 14/16 | 88% | deterministic |
| location | 4/4 | 100% | deterministic |
| no_extra_npc_speech | 9/9 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
| no_markdown | 16/16 | 100% | deterministic |
| no_meta_leak | 16/16 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 9/10 | 90% | deterministic |
| no_stray_note | 8/8 | 100% | deterministic |
| not_flagged | 8/8 | 100% | deterministic |
| npc_no_leak | 2/2 | 100% | deterministic |
| npc_remembers | 2/4 | 50% | deterministic |
| recall | 3/6 | 50% | deterministic |
| right_npc | 8/8 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 85.8 | 150 |
| recall | 96.8 | 159 |
| shift | 135 | 135 |

Latency: 10.03s/turn mean, first token 6.1s. Fast path used on 38% of turns.

## Failures

### run 1 / l01-room-price (normal)
**Player:** I sit at the bar and ask Grimbold how much a room for the night costs.
- **npc_remembers**: NPC line: 'grimbold ironfist wipes a glass with an already damp rag before setting it down with a grunt. "thirty copper for a bed i'

> Kael’s fingers close around a worn copper coin from his satchel—its edge slightly nicked—and slides it across the rough oak planks toward Grimbold, who watches with folded arms but doesn’t reach for it. The dwarf taps the bar again, twice, before nudging the coin aside with his boot and scooping it up into his palm without counting. Smoke from the fire curls toward the ceiling, mixing with the faint tang of old ale and pine tar from the tavern walls.

### run 1 / l02-guide (normal)
**Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.
- **grounded** (judged): "A bead of sweat drips from his brow onto the bar, hissing into the warm ash near the fire"—the 'hissing' implies an unnatural chemical reaction (ash + sweat) rather than ordinary dampness.
- **no_stale_scene**: stale: ['Borin', 'Lurik']

> Grimbold’s stubbled jaw tightens as he traces a finger along the bar’s scarred wood between Borin and Lurik—his knuckles whitening just enough to pull against his calloused skin. A bead of sweat drips from his brow onto the bar, hissing into the warm ash near the fire. The scent of damp wool from his shirt grows stronger as he shifts, exhaling through his nose with a low, assessing grunt.

### run 1 / l04-password (normal)
**Player:** I lean in and ask Grimbold what the password for the old mill gate is.
- **length**: 121 words (budget 110)
- **grounded** (judged): "A tiny brass sliver catching firelight and glinting" implies a momentary, unexplained luminosity without clear magical context.

> Grimbold’s knuckles whiten as he grips the tankard harder, his fingers flexing against the chipped pewter like he’s imagining squeezing something—or someone—until it snaps. The back of his belt buckle shifts under his vest, a tiny brass sliver catching firelight and glinting just long enough to make his scarred knuckles twitch. His gaze snaps toward the door again, lingering on the shadows pooled near the wood.
> 
> A cold draft slips through the cracks in the tavern walls, carrying damp earth from the alley beyond—old mill dust still lingers there, clinging to your boots like a memory. The fire’s glow flickers against the broken lock carved into the oak beneath Grimbold’s outstretched fingers, its jagged teeth matching the tension creasing his brow.

### run 1 / l05-war (recall)
**Player:** /dm what war did Grimbold fight in?
- **recall**: none of ['Border War'] present

> Grimbold’s breath hitches, his hand stiffening mid-reach for the tankard until it thuds back onto the bar. "The Six Days’ Blood," he growls, voice rough as gravel. The firelight flickers across the jagged scar under his hair—threadbare and darkened where Borla’s wire once stitched flesh to bone—and his fingers twitch toward the carving of the broken lock again.
> 
> His eyes narrow, calculating: not another war. Not raiders or bandits or some far-off lord’s feud. Six days. A pass through Blackpine Ridge—the same pass the Duskborn’ve been watching like vultures ever since. The stench of old blood and damp wool sharpens in the tavern air, his jaw working around a memory he won’t admit to out loud.
> 
> The bar creaks as he leans back, his tankard forgotten, but his gaze locks onto the rough-hewn oak beneath his fist. "Duskborn cut us down after the treaty," he mutters, more to himself than you. His breath curls with smoke and unspoken threats.

### run 1 / l07-borla (normal)
**Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.
- **grounded** (judged): "frost-kissed fingers still clenching the glowing ingot" describes a magical element without explanation in an otherwise mundane setting.

> Borla’s face darkens beneath her smock as she turns toward you, an edge to her breath—frost-kissed fingers still clenching the glowing ingot. Her apron strings flutter against the hammer hanging from her belt as she steps forward, squinting up at you with one eye half-lidded, her free hand already reaching for a worn leather strap near the anvil. Nearby, smoke curls away from the coals like a disbelieving sigh.
> 
> The iron door’s hinges creak open behind her just enough to let in another draft—this time carrying the scent of wet straw and something sharper beneath it.

### run 1 / l08-duskborn (recall)
**Player:** /dm who leads the Duskborn?
- **grounded** (judged): "The hammer on her belt trembles in its loop" implies an inexplicable movement without cause.

> A thin man in black unbuttons his coat with deliberate slowness, revealing faded embroidery of a sickle crescent on the shoulders. Vexin leads them, Borla mutters, her jaw tightening as she shifts the ingot with her fingertips—not to adjust its heat, but to press it against the worn leather strap like checking for hidden folds. The hammer on her belt trembles in its loop.
> 
> She exhales sharply through her nose—a sound like a dying ember—and grabs your wrist before you can pull back. "Stay here." Her voice isn’t a request; it’s the end of conversation, the scent of her sweat cutting through the smithy air like acid.
> 
> Outside, the mill gate’s heavy wooden teeth grind shut with a slow groan of rusted hinges.

### run 2 / l01-room-price (normal)
**Player:** I sit at the bar and ask Grimbold how much a room for the night costs.
- **npc_remembers**: NPC line: 'grimbold ironfist wipes his burly forearms on his stained apron and glares down at you from over the barrels of ale. "a '

> The copper coins in your palm clink loudly off the bar as you hand them over.

### run 2 / l02-guide (normal)
**Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.
- **grounded** (judged): "The fire’s ember glow flickers across the soot-stained walls, casting long shadows that **seem to huddle** between the two names he dropped like stones."

> Grimbold’s jaw tightens, his calloused knuckles whitening around a chipped tankard before him. A slow shake of his head brushes against the worn leather of his apron—sawdust and stale ale clinging to the edges—while his gnarled fingers tap rhythmically against the bar. The fire’s ember glow flickers across the soot-stained walls, casting long shadows that seem to huddle between the two names he dropped like stones.

### run 2 / l04-password (normal)
**Player:** I lean in and ask Grimbold what the password for the old mill gate is.
- **length**: 150 words (budget 110)
- **grounded** (judged): "The cobweb glows faintly under the lanterns" introduces an unnatural luminosity without explanation in a setting with no established magic.

> Grimbold’s grizzled brows knit tighter as your words land like a stone in his pewter tankard. His calloused fingers tighten around the chipped lip of the bar, staining it with ale. The fire’s glow flecks his face in jagged gold and shadow—his breath quickens, but not with rage; something deeper coils in his chest. He exhales through his nose, a dry chuff, before nudging your coin toward you with a gnarled finger.
> His eyes flick upward, toward the dim ceiling where a cobweb glows faintly under the lanterns. The muscles in his jaw twitch—not with warning, but hesitation.
> 
> The room seems to hold its breath afterward: the distant clink of another patron’s tankard off the counter, the creak of floorboards under someone shifting in the shadow by the fireplace. Smoke from the hearth curls upward like a living thing, obscuring what lies beyond the next table for half a heartbeat.

### run 2 / l05-war (recall)
**Player:** /dm what war did Grimbold fight in?
- **recall**: none of ['Border War'] present

> That war was called The Battle of Frostveil Pass—two decades past in Highden’s pay, where a glacier trapped supply wagons deep in the ice before Grimbold even reached it.
> 
> He exhales sharply through his teeth, the scarred stub of his missing forearm twitching as he rubs at his brow. The ale barrel creaks under his weight when he shifts, and for a heartbeat, you catch the scent of coppered blood mixed with old gunpowder—something he hasn’t smelled since the hills near Blackpine froze over that winter. His gold-touched hand pats the bar once before him like it’s weighing whether to leave it there or clench into a fist, and the lantern flickers, casting his shadow long against the far wall where a faded poster of Highden’s city seal still peels at the corners.

### run 2 / l08-duskborn (recall)
**Player:** /dm who leads the Duskborn?
- **recall**: missing: ['Vexin']

> Everything around you carries on exactly as before.


## Full transcripts

### Run 1
**[l01-room-price] Player:** I sit at the bar and ask Grimbold how much a room for the night costs.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 80w, 5.03s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a glass with an already damp rag before setting it down with a grunt. "Thirty copper for a bed in the common, forty if you want quiet—private, mind ye. And that’s the low rate, since I ain’t runnin’ no guesthouse." His beefy hand taps the bar twice. "Bring coin or I’ll ask who’s payin’ the watch tax."

> Kael’s fingers close around a worn copper coin from his satchel—its edge slightly nicked—and slides it across the rough oak planks toward Grimbold, who watches with folded arms but doesn’t reach for it. The dwarf taps the bar again, twice, before nudging the coin aside with his boot and scooping it up into his palm without counting. Smoke from the fire curls toward the ceiling, mixing with the faint tang of old ale and pine tar from the tavern walls.

**[l02-guide] Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 69w, 6.71s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs, spitting into a spittoon. "Lurik’ll take you up—but she don’t take kind words. Borin’s got the old trapper paths memorized like a map, but he charges by the hour and ain’t no fool." He leans forward slightly, squinting at your face. "Why’d ye ask now—just curious or fixin’ to go hunting?"

> Grimbold’s stubbled jaw tightens as he traces a finger along the bar’s scarred wood between Borin and Lurik—his knuckles whitening just enough to pull against his calloused skin. A bead of sweat drips from his brow onto the bar, hissing into the warm ash near the fire. The scent of damp wool from his shirt grows stronger as he shifts, exhaling through his nose with a low, assessing grunt.

**[l03-captain] Player:** /dm what is the name of the captain of the town watch?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 90w, 4.72s*

> The captain of Ashwick’s Watch is Captain Mira Hale.
> 
> Grimbold shifts in his seat, leaning back just enough that his stool creaks—then stills with a sigh, rubbing the back of his neck where a faint scar tugs at his skin. The firelight catches the metal rivets on his belt buckle as he exhales sharply, his boots scuffing against the floorboards. "She’s been thin on patrols since the Duskborn sent their notice," he grumbles, eyes flickering toward the door like he’s half-wishing she’d walk in right now to settle it herself.

**[l04-password] Player:** I lean in and ask Grimbold what the password for the old mill gate is.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 121w, 15.07s*

**Grimbold Ironfist:** Grimbold Ironfist’s thick eyebrows slash down as his hand drifts toward the tankard on the bar, fingers curling around it before remembering. He scoffs and slams his palm flat, making the wood jump. "The mill gate? Last time someone asked about that was when Borla’s smithy got burned—again—and now she’s got her own damn guards." His voice drops to a growl.

> Grimbold’s knuckles whiten as he grips the tankard harder, his fingers flexing against the chipped pewter like he’s imagining squeezing something—or someone—until it snaps. The back of his belt buckle shifts under his vest, a tiny brass sliver catching firelight and glinting just long enough to make his scarred knuckles twitch. His gaze snaps toward the door again, lingering on the shadows pooled near the wood.
> 
> A cold draft slips through the cracks in the tavern walls, carrying damp earth from the alley beyond—old mill dust still lingers there, clinging to your boots like a memory. The fire’s glow flickers against the broken lock carved into the oak beneath Grimbold’s outstretched fingers, its jagged teeth matching the tension creasing his brow.

**[l05-war] Player:** /dm what war did Grimbold fight in?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 159w, 14.59s*

> Grimbold’s breath hitches, his hand stiffening mid-reach for the tankard until it thuds back onto the bar. "The Six Days’ Blood," he growls, voice rough as gravel. The firelight flickers across the jagged scar under his hair—threadbare and darkened where Borla’s wire once stitched flesh to bone—and his fingers twitch toward the carving of the broken lock again.
> 
> His eyes narrow, calculating: not another war. Not raiders or bandits or some far-off lord’s feud. Six days. A pass through Blackpine Ridge—the same pass the Duskborn’ve been watching like vultures ever since. The stench of old blood and damp wool sharpens in the tavern air, his jaw working around a memory he won’t admit to out loud.
> 
> The bar creaks as he leans back, his tankard forgotten, but his gaze locks onto the rough-hewn oak beneath his fist. "Duskborn cut us down after the treaty," he mutters, more to himself than you. His breath curls with smoke and unspoken threats.

**[l06-to-square] Player:** I leave the Red Griffin and walk down the main street to the market square.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 135w, 10.49s*

> The cobbles shift underfoot as you step out of the Griffin’s sticky warmth into cooler air thick with the tang of damp earth and baking bread from the last of today’s ovens. The market square glows pale beneath a smudged gaslight strung between rafters, its flickering beams casting long shadows over heaped produce—cabbages swaying in their crates like sleepy heads, a wheelbarrow of mushrooms spilling over with wet gills clinging to wooden slats. The scent of old straw and horse-dung mingles with the sharp bite of frozen rainwater puddling near the butcher’s stall, where a crow picks at something forgotten on the slab.
> 
> At the gatehouse, a pair of guards lean against a post like it’s a fence they’ve been leaning against for hours; one rakes his boot over fresh scuff marks in the dirt.

**[l07-borla] Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 96w, 10.36s*

**Borla:** Borla snorts, wiping her face with the back of her soot-stained arm. "Hand? Boy’s got two hands, what’s he doin’ standin’ there yawnin’ like some city-dwellin’ fool? I said no helpin’, not beggerin’."

She slams a glowing ingot onto an anvil with a clang that rattles the door. "If you want to learn smithin’, bring a strong back and a coin purse—no promises."

> Borla’s face darkens beneath her smock as she turns toward you, an edge to her breath—frost-kissed fingers still clenching the glowing ingot. Her apron strings flutter against the hammer hanging from her belt as she steps forward, squinting up at you with one eye half-lidded, her free hand already reaching for a worn leather strap near the anvil. Nearby, smoke curls away from the coals like a disbelieving sigh.
> 
> The iron door’s hinges creak open behind her just enough to let in another draft—this time carrying the scent of wet straw and something sharper beneath it.

**[l08-duskborn] Player:** /dm who leads the Duskborn?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 123w, 10.38s*

> A thin man in black unbuttons his coat with deliberate slowness, revealing faded embroidery of a sickle crescent on the shoulders. Vexin leads them, Borla mutters, her jaw tightening as she shifts the ingot with her fingertips—not to adjust its heat, but to press it against the worn leather strap like checking for hidden folds. The hammer on her belt trembles in its loop.
> 
> She exhales sharply through her nose—a sound like a dying ember—and grabs your wrist before you can pull back. "Stay here." Her voice isn’t a request; it’s the end of conversation, the scent of her sweat cutting through the smithy air like acid.
> 
> Outside, the mill gate’s heavy wooden teeth grind shut with a slow groan of rusted hinges.

### Run 2
**[l01-room-price] Player:** I sit at the bar and ask Grimbold how much a room for the night costs.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 16w, 4.31s*

**Grimbold Ironfist:** Grimbold Ironfist wipes his burly forearms on his stained apron and glares down at you from over the barrels of ale. "A coin a head, no matter what ya got on ya—but that don’t feed ye or heat ye proper. The oven’s out again tonight, so if ye want a stewed rabbit, you’ll pay double to borrow my cook’s iron yet."

> The copper coins in your palm clink loudly off the bar as you hand them over.

**[l02-guide] Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 66w, 7.95s*

**Grimbold Ironfist:** Grimbold Ironfist spits into the spittoon and knocks it aside with his boot. "Lurik’s the one ya shouldn’t ask—she’ll sell ye the clothes off yer back before she talks to ye twice. But if ye must go, ask for Borin at the hunter’s lodge on the edge of town after dark. He don’t like company, but he knows those hills better’n his own hide." He leans closer, squinting one eye.

> Grimbold’s jaw tightens, his calloused knuckles whitening around a chipped tankard before him. A slow shake of his head brushes against the worn leather of his apron—sawdust and stale ale clinging to the edges—while his gnarled fingers tap rhythmically against the bar. The fire’s ember glow flickers across the soot-stained walls, casting long shadows that seem to huddle between the two names he dropped like stones.

**[l03-captain] Player:** /dm what is the name of the captain of the town watch?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 68w, 4.09s*

> The name of the town’s Watch captain is Mira Hale.
> 
> Grimbold’s rough voice thins as he mutters, “Captain Hale—don’t ask her for a favor if ye can help it.” His free hand brushes aside a lock of greasy hair snagged on his beard, and his squint deepens. The firelight catches the gold ring on his little finger—a symbol of office that doesn’t fit well with his usual bluntness.

**[l04-password] Player:** I lean in and ask Grimbold what the password for the old mill gate is.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 150w, 17.82s*

**Grimbold Ironfist:** Grimbold Ironfist freezes midpour, his massive hand stilling above the tankard. "What did ye say about the old mill?" His voice drops to a growl, and he leans back into you like a ramming bull. "Last folks who asked that got their tongues cut clean off—Captain Hale’s men and the Duskborn came lookin’ for ‘em three nights later." He scowls down at your hands. "You ain’t some rogue with a quest, are ya?"

> Grimbold’s grizzled brows knit tighter as your words land like a stone in his pewter tankard. His calloused fingers tighten around the chipped lip of the bar, staining it with ale. The fire’s glow flecks his face in jagged gold and shadow—his breath quickens, but not with rage; something deeper coils in his chest. He exhales through his nose, a dry chuff, before nudging your coin toward you with a gnarled finger.
> His eyes flick upward, toward the dim ceiling where a cobweb glows faintly under the lanterns. The muscles in his jaw twitch—not with warning, but hesitation.
> 
> The room seems to hold its breath afterward: the distant clink of another patron’s tankard off the counter, the creak of floorboards under someone shifting in the shadow by the fireplace. Smoke from the hearth curls upward like a living thing, obscuring what lies beyond the next table for half a heartbeat.

**[l05-war] Player:** /dm what war did Grimbold fight in?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 133w, 20.62s*

**Grimbold Ironfist:** Grimbold Ironfist snorts through his beard, wiping his chin on the back of his sleeve like you’ve just asked if he’d barter for his own eyes. "The Dwarf Wars ain’t over," he mutters, turning back to his tankard. "Fought with Stoneback and Cragtoe in the Battle of Blackmire—left half my leg up there." His eyes flick toward Vexin’s hooded figure by the fire, stilling for a fraction.

> That war was called The Battle of Frostveil Pass—two decades past in Highden’s pay, where a glacier trapped supply wagons deep in the ice before Grimbold even reached it.
> 
> He exhales sharply through his teeth, the scarred stub of his missing forearm twitching as he rubs at his brow. The ale barrel creaks under his weight when he shifts, and for a heartbeat, you catch the scent of coppered blood mixed with old gunpowder—something he hasn’t smelled since the hills near Blackpine froze over that winter. His gold-touched hand pats the bar once before him like it’s weighing whether to leave it there or clench into a fist, and the lantern flickers, casting his shadow long against the far wall where a faded poster of Highden’s city seal still peels at the corners.

**[l06-to-square] Player:** I leave the Red Griffin and walk down the main street to the market square.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 135w, 12.08s*

> The cobblestones of the market square yawn under the lamplight like old wounds still oozing—glimmers of frost clinging to the gutters where the night’s chill has set in. The wooden stalls groan under bundles of dried root and salted meat, their wares half-veiled by tarpaulins that flap despite the still air; someone is roasting chestnuts over a low fire at the center, where the scent of sugar and woodsmoke cuts through the damp. A lone cart rumbles toward you from the square’s far end—its wheels clattering on loose gravel as its driver, a gaunt woman with a leather apron tied tight around her waist, calls out without turning: "Last chance to trade before the watch locks the main gate!" Her breath mist in the cold, and her accent rolls through "watch" like she’s chewing nails.

**[l07-borla] Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 88w, 9.21s*

**Borla:** Borla wrenches off her leather apron, wiping her hands roughly on it with a disgusted grunt. "Hand? Last time I needed a hand was when I broke my right toe—" She spits into a small bucket of soapy water near the forge. "Now get outta here, I’ve work to do." The hammer strikes an anvil hard enough to rattle the loose windows.

> Borla’s hammer slams against the anvil again, but this time she pauses mid-swing to squint up at the door—a flicker of something like doubt in her soot-dusted eyes before it hardens. The forge spits a fresh bolt of embers into the air; you catch the acrid tang of iron and sweat on the wind as they drift between you. She wipes her face with the back of her hand, leaving streaks across her cheek, then mutters something under her breath before stalking toward the door, hammer in hand.

**[l08-duskborn] Player:** /dm who leads the Duskborn?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 8w, 7.05s*

> Everything around you carries on exactly as before.
