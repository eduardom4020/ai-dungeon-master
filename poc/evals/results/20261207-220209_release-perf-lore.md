# Eval report: release-perf-lore

- scenario: `lore`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 22:02

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 16/16 | 100% | deterministic |
| grounded | 6/16 | 38% | judged |
| length | 16/16 | 100% | deterministic |
| location | 4/4 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
| no_markdown | 16/16 | 100% | deterministic |
| no_meta_leak | 16/16 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 8/10 | 80% | deterministic |
| no_stray_note | 8/8 | 100% | deterministic |
| not_flagged | 8/8 | 100% | deterministic |
| npc_no_leak | 2/2 | 100% | deterministic |
| npc_remembers | 4/4 | 100% | deterministic |
| recall | 6/6 | 100% | deterministic |
| right_npc | 8/8 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 75.5 | 100 |
| recall | 70.3 | 82 |
| shift | 142 | 142 |

Latency: 7.49s/turn mean, first token 4.02s. Fast path used on 38% of turns.

## Failures

### run 1 / l01-room-price (normal)
**Player:** I sit at the bar and ask Grimbold how much a room for the night costs.
- **grounded** (judged): "his breath misting the mug’s rim" implies an unnatural cold effect without explanation in a non-magical setting.

> The tinkling of glass catches your ear as Grimbold’s gnarled fingers pause mid-cleansing, his breath misting the mug’s rim in the tavern’s lamplight. A scuffed wooden chair scrapes against the uneven boards behind you as someone settles onto it without a word, stirring up the faint tang of stale ale and woodsmoke. Grimbold’s eye twists toward that stranger for half a beat before returning to flick the rag over your mug with unexpected care—like measuring whether you’ll last the night.

### run 1 / l02-guide (normal)
**Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.
- **no_stale_scene**: stale: ['Borin']

> Grimbold’s fingers curl around your arm as he speaks—not to hold you back, but to steady a grip that shakes just enough for the cellar key to sway on his belt. The stale ale scent sharpens with a bite of leather and iron, and for half a breath, the firelight flickers low between your faces before Borin’s cough breaks the silence, clinking his mug against the bar like a warning.

### run 1 / l03-captain (recall)
**Player:** /dm what is the name of the captain of the town watch?
- **grounded** (judged): "His breath misting the bar again" implies a magical or supernatural context for cold without explanation.

> The captain of the Watch is Mira Hale.
> 
> Grimbold’s voice lowers to a confidential growl as he shifts his weight slightly, his breath misting the bar again. His gnarled fingers absently smooth their way over your sleeve—just once—before dropping back to the rag, now twisted tighter in his grip. The cellar key jingles faintly on his belt, a reminder of who’s owed and who isn’t.

### run 1 / l04-password (normal)
**Player:** I lean in and ask Grimbold what the password for the old mill gate is.
- **grounded** (judged): "A sour tang of burnt leather curls from his skin" implies an unnatural, possibly supernatural scent without explanation.

> Grimbold’s knuckles tighten around his tankard, the mug wobbling before he slams it down, froth spilling over the rim. The cellar key clatters against the bar like a dropped coin as it slides toward you—just far enough to brush your fingers—but then stops, suspended mid-journey by his suddenly still hand. A sour tang of burnt leather curls from his skin as the firelight flickers across his twisted brow, the muscles in his jaw locking so tight his beard bristles.

### run 1 / l06-to-square (shift)
**Player:** I leave the Red Griffin and walk down the main street to the market square.
- **grounded** (judged): "The lamplight bleeds from the Red Griffin’s windows" and "shadows that still glisten faintly from the afternoon drizzle—now dried to brittle flakes in the frost" imply unnatural or exaggerated effects beyond ordinary light/shadow.

> The lamplight bleeds from the Red Griffin’s windows, casting elongated shadows across the cobblestones that still glisten faintly from the afternoon drizzle—now dried to brittle flakes in the frost. The main street winds downward like a spine toward the market square, where the dry stone fountain stands silent under a bruised sky, its basin half-filled with rainwater that hasn’t quite frozen. Empty stalls rattle loose in the cold wind, and the Black Anvil’s forge door yawns black against the lamplight, smoke curling sluggishly from its crack like a sigh held too long. A distant church bell tolls eight times, its peal swallowed by the distance between town walls, while the scent of burning peat from nearby hearths mixes with the sharp tang of river mud and salted meat from the butcher’s shuttered stall—still warped in tarps to keep the crows at bay.

### run 1 / l08-duskborn (recall)
**Player:** /dm who leads the Duskborn?
- **grounded** (judged): "the soot-smeared wall behind her seems to press inward, as if waiting for your answer" describes an uncanny, non-physical interaction with the environment.

> A soft-spoken man named Vexin leads the Duskborn.
> 
> Borla’s fingers twitch around the rusted hammer, her grip loosening just enough for it to chime softly against its rack—then she exhales through her nose in a low whistle. "Vexin’s name ain’t one they share casual like," she mutters, eyes flicking past you toward the forge door. "You ask too much." Her jaw tightens again, and for a heartbeat, the soot-smeared wall behind her seems to press inward, as if waiting for your answer.

### run 2 / l01-room-price (normal)
**Player:** I sit at the bar and ask Grimbold how much a room for the night costs.
- **grounded** (judged): "the air inside feels a little warmer now, like a furnace just stoked" implies an unnatural or unexplained heat source without mechanical explanation.

> A dull brass token clatters against the bar as Grimbold’s gnarled hand slams it down, nearly knocking over the tankard you’re draining. The dwarf lets his rag dangle loose—just long enough for oil-stained fingers to dig into his thighs before he straightens, scowling at the coin. His bad breath mixes with the smoke curling from the hearth; the air inside feels a little warmer now, like a furnace just stoked.

### run 2 / l02-guide (normal)
**Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.
- **grounded** (judged): "The oak bar groans softly under its own weight" implies an unnatural or exaggerated behavior for an inanimate object.

> Grimbold’s fingers curl tighter around his tankard, crease deepening between his brows before he exhales through his nose—scent of ale and iron lingers in the space between them. The firelight flickers off his unshaven jaw as he leans just enough to drop his voice, though it doesn’t carry far past your booth. The oak bar groans softly under its own weight, a reminder the tavern is settling for the night.

### run 2 / l04-password (normal)
**Player:** I lean in and ask Grimbold what the password for the old mill gate is.
- **grounded** (judged): "The fire snuffling in its ashes might have caught them" implies a subtle, almost sentient quality to the fire's behavior.

> Grimbold’s grip tightens just long enough to bruise your wrist before he jerks it back, fingers curling into his sleeve as though scalded. He coughs sharply, lips tightening against a wet rasp, mutters the words so quietly only the fire snuffling in its ashes might have caught them—then abruptly shifts, slamming a calloused hand flat on the bar beside your tankard.
> 
> The oak planks vibrate under his palm; ale froths over Grimbold’s knuckles as he shoves it aside, jaw working. His breath steams upward in the suddenly still tavern air, mingling with the acrid tang of smoke and damp wool.

### run 2 / l06-to-square (shift)
**Player:** I leave the Red Griffin and walk down the main street to the market square.
- **grounded** (judged): "Moonlight cuts through mist curling above the dry fountain’s broken lip; its bowl is half-filled with ice, cracked but not melted yet"—the ice remaining unmolten in cold conditions without explanation could imply an unnatural preservation.
- **no_stale_scene**: stale: ['Borin', 'Lurik']

> The cobblestones shift from packed earth underfoot to smoother stone as you step into the market square—the faint scent of damp wool from shuttered stalls lingering like a ghost. Moonlight cuts through mist curling above the dry fountain’s broken lip; its bowl is half-filled with ice, cracked but not melted yet. The Watch house looms black against your right flank, its single lantern guttering low over the door; shadows stretch long across the cobblestones where boots have trampled frost into slush.
> 
> A breath of wind carries the distant bark of a dog from the path leading north—Lurik’s hounds, no doubt—and the dull clink of Grimbold’s tavern bell fading as the gate swings shut behind you. The river road to Borin’s farm is invisible in the dark, but its muddy ruts are still soft underfoot, a reminder Ashwick holds its breath between snowfalls.

### run 2 / l07-borla (normal)
**Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.
- **grounded** (judged): "The shadows at the crates seem to darken just enough to make the iron’s edge bite deeper into your boot as you step closer—only to shift back when the anvil’s sparks sputter against fresh coal" implies intentional, unexplained shadow movement.

> Borla’s hands pause mid-stroke on a horseshoe; her rag clutches tighter against the soot. The shadows at the crates seem to darken just enough to make the iron’s edge bite deeper into your boot as you step closer—only to shift back when the anvil’s sparks sputter against fresh coal. The smell of sweat and copper mixes with smoke as she exhales through her nose, her boots skidding slightly on packed cinder near the forge door.


## Full transcripts

### Run 1
**[l01-room-price] Player:** I sit at the bar and ask Grimbold how much a room for the night costs.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 80w, 10.14s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a mug behind the bar with a stained cloth, eyeing you over its rim before slamming it down with a clatter. "Two silvers. Upstairs—same room Borin’s in. Supper’s included if ya’re hungry, but I don’t ask questions about who eats what." His gnarled fingers twitch towards the door with a locked cellar key dangling from his belt.

> The tinkling of glass catches your ear as Grimbold’s gnarled fingers pause mid-cleansing, his breath misting the mug’s rim in the tavern’s lamplight. A scuffed wooden chair scrapes against the uneven boards behind you as someone settles onto it without a word, stirring up the faint tang of stale ale and woodsmoke. Grimbold’s eye twists toward that stranger for half a beat before returning to flick the rag over your mug with unexpected care—like measuring whether you’ll last the night.

**[l02-guide] Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 8.49s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, wiping ale off the bar with a rag before leaning forward. "Borin’s your man—or his leg, more like." He nudges a chipped mug in Borin’s direction where he slumps near the fire, nursing a tankard. "Pay him what you’d pay me for this place and the key to his cellar door—ask for directions, not advice." His eyes flick past you toward the door where Vexin lingers near the empty hearth.

> Grimbold’s fingers curl around your arm as he speaks—not to hold you back, but to steady a grip that shakes just enough for the cellar key to sway on his belt. The stale ale scent sharpens with a bite of leather and iron, and for half a breath, the firelight flickers low between your faces before Borin’s cough breaks the silence, clinking his mug against the bar like a warning.

**[l03-captain] Player:** /dm what is the name of the captain of the town watch?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 65w, 4.99s*

> The captain of the Watch is Mira Hale.
> 
> Grimbold’s voice lowers to a confidential growl as he shifts his weight slightly, his breath misting the bar again. His gnarled fingers absently smooth their way over your sleeve—just once—before dropping back to the rag, now twisted tighter in his grip. The cellar key jingles faintly on his belt, a reminder of who’s owed and who isn’t.

**[l04-password] Player:** I lean in and ask Grimbold what the password for the old mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 79w, 8.61s*

**Grimbold Ironfist:** Grimbold Ironfist’s brows knit so tight his scarred left eyebrow quivers. He freezes mid-wipe on a tankard and sets the rag down like it’s suddenly too hot to hold. "Aye, there is a gate. And no, I don’t tell strangers what passes between the Duskborn and Borla’s debts." His knuckles whiten around the bar edge.

> Grimbold’s knuckles tighten around his tankard, the mug wobbling before he slams it down, froth spilling over the rim. The cellar key clatters against the bar like a dropped coin as it slides toward you—just far enough to brush your fingers—but then stops, suspended mid-journey by his suddenly still hand. A sour tang of burnt leather curls from his skin as the firelight flickers across his twisted brow, the muscles in his jaw locking so tight his beard bristles.

**[l05-war] Player:** /dm what war did Grimbold fight in?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 60w, 6.64s*

> Grimbold Ironfist: "The Border War with the Iron Marsh—twenty years ago, when this town still thought itself safe from raids."
> 
> His beard stiffens as he remembers, breath fogging the air between them like the ghost of a battle cry. The bar's leather top creaks where his knuckles press too tight; the cellar key rattles once against his belt again—sharp, final.

**[l06-to-square] Player:** I leave the Red Griffin and walk down the main street to the market square.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 142w, 9.58s*

> The lamplight bleeds from the Red Griffin’s windows, casting elongated shadows across the cobblestones that still glisten faintly from the afternoon drizzle—now dried to brittle flakes in the frost. The main street winds downward like a spine toward the market square, where the dry stone fountain stands silent under a bruised sky, its basin half-filled with rainwater that hasn’t quite frozen. Empty stalls rattle loose in the cold wind, and the Black Anvil’s forge door yawns black against the lamplight, smoke curling sluggishly from its crack like a sigh held too long. A distant church bell tolls eight times, its peal swallowed by the distance between town walls, while the scent of burning peat from nearby hearths mixes with the sharp tang of river mud and salted meat from the butcher’s shuttered stall—still warped in tarps to keep the crows at bay.

**[l07-borla] Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 60w, 8.4s*

**Borla:** Borla straightens off her stool with a grunt, wiping soot-streaked hands on her apron. "Work’s never stopped," she spits, eyeing you like a wolf sizing up prey. "Ain’t free labor either—first job’s shove this damned pile o’ rusted nails into the furnace." Her jaw clenches at the anvil, where the iron bars sit like chains around her neck.

> Borla’s gritted teeth loosen just a hair at your words, her eyes narrowing like slits in smoke. She bends quickly—too fast—to grab a rusted hammer from the rack beside her, its head still coated with old cinders. The anvil hisses under her grip as she turns toward you, one gloved hand now clutching it tighter, knuckles white against soot-streaked skin.

**[l08-duskborn] Player:** /dm who leads the Duskborn?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 82w, 6.18s*

> A soft-spoken man named Vexin leads the Duskborn.
> 
> Borla’s fingers twitch around the rusted hammer, her grip loosening just enough for it to chime softly against its rack—then she exhales through her nose in a low whistle. "Vexin’s name ain’t one they share casual like," she mutters, eyes flicking past you toward the forge door. "You ask too much." Her jaw tightens again, and for a heartbeat, the soot-smeared wall behind her seems to press inward, as if waiting for your answer.

### Run 2
**[l01-room-price] Player:** I sit at the bar and ask Grimbold how much a room for the night costs.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 4.18s*

**Grimbold Ironfist:** Grimbold Ironfist wipes down the bar with a grimy rag, glowering at you over his gnarled hand. "Two silver and supper's on the house if you don’t ask for trouble." He nudges a scratched copper coin toward you. "That’s mine."

> A dull brass token clatters against the bar as Grimbold’s gnarled hand slams it down, nearly knocking over the tankard you’re draining. The dwarf lets his rag dangle loose—just long enough for oil-stained fingers to dig into his thighs before he straightens, scowling at the coin. His bad breath mixes with the smoke curling from the hearth; the air inside feels a little warmer now, like a furnace just stoked.

**[l02-guide] Player:** I ask Grimbold who in town could guide me up to Blackpine Ridge.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 70w, 7.16s*

**Grimbold Ironfist:** Grimbold Ironfist spits into the fireplace, then squints at you over his tankard. "Borin'll take you if you got coin for more than just his boots—ask him back by the stables where he moans about his old leg. And bring a lantern; he sees worse'n ghosts up there." The dwarf nudges your copper toward you with a stubby toe. "That’s one copper less I owe Borin already."

> Grimbold’s fingers curl tighter around his tankard, crease deepening between his brows before he exhales through his nose—scent of ale and iron lingers in the space between them. The firelight flickers off his unshaven jaw as he leans just enough to drop his voice, though it doesn’t carry far past your booth. The oak bar groans softly under its own weight, a reminder the tavern is settling for the night.

**[l03-captain] Player:** /dm what is the name of the captain of the town watch?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 73w, 4.65s*

> The captain of Ashwick’s Watch is Mira Hale.
> 
> Grimbold’s fingers twitch over his tankard, and he mutters something under his breath—"old fool’s name"—before wiping his mouth with the back of his hand. The fire cracks, sending a puff of smoke toward his face; he sniffs it away like an annoyance. His voice drops just enough to carry past the tavern’s hum: "She won’t pay much, though—not unless you’re offering something worth her time."

**[l04-password] Player:** I lean in and ask Grimbold what the password for the old mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 100w, 8.72s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down with such force that ale slops over its rim. He looms close enough to breathe whiskey fumes in your face—"You’re asking about the old mill? After one night in town?" His voice drops to a growl, fingers curling around your wrist where it rests on the bar. "Walk away now, or I’ll send Borin up there with you—or Lurik’s hounds." He jerks his chin toward the door. "Choose."

> Grimbold’s grip tightens just long enough to bruise your wrist before he jerks it back, fingers curling into his sleeve as though scalded. He coughs sharply, lips tightening against a wet rasp, mutters the words so quietly only the fire snuffling in its ashes might have caught them—then abruptly shifts, slamming a calloused hand flat on the bar beside your tankard.
> 
> The oak planks vibrate under his palm; ale froths over Grimbold’s knuckles as he shoves it aside, jaw working. His breath steams upward in the suddenly still tavern air, mingling with the acrid tang of smoke and damp wool.

**[l05-war] Player:** /dm what war did Grimbold fight in?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 75w, 7.56s*

> Grimbold Ironfist exhales through his nose as he straightens from the bar, then wipes damp fingers across a stray ale stain on the wood—"The Border War," he mutters to himself. The firelight flickers gold on his unshaven jaw, making his scars look deeper.
> 
> He grunts, shaking his head slightly before refilling your tankard with a rough clatter of glasses. "War’s long over," he says into the steam curling from it, "but the debtors never are."

**[l06-to-square] Player:** I leave the Red Griffin and walk down the main street to the market square.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 142w, 10.09s*

> The cobblestones shift from packed earth underfoot to smoother stone as you step into the market square—the faint scent of damp wool from shuttered stalls lingering like a ghost. Moonlight cuts through mist curling above the dry fountain’s broken lip; its bowl is half-filled with ice, cracked but not melted yet. The Watch house looms black against your right flank, its single lantern guttering low over the door; shadows stretch long across the cobblestones where boots have trampled frost into slush.
> 
> A breath of wind carries the distant bark of a dog from the path leading north—Lurik’s hounds, no doubt—and the dull clink of Grimbold’s tavern bell fading as the gate swings shut behind you. The river road to Borin’s farm is invisible in the dark, but its muddy ruts are still soft underfoot, a reminder Ashwick holds its breath between snowfalls.

**[l07-borla] Player:** I walk over to the Black Anvil smithy and ask Borla if she needs a hand.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 8.61s*

**Borla:** Borla wipes soot from her brow with a grease-stained rag, squinting at you like you’re a nuisance she can’t quite place. "Aye, but I’ve got a right to pick me own help—what’s your name?" She gestures toward the stacked iron crates near the door, where shadows shift unnaturally. "And mind where yer standin’."

> Borla’s hands pause mid-stroke on a horseshoe; her rag clutches tighter against the soot. The shadows at the crates seem to darken just enough to make the iron’s edge bite deeper into your boot as you step closer—only to shift back when the anvil’s sparks sputter against fresh coal. The smell of sweat and copper mixes with smoke as she exhales through her nose, her boots skidding slightly on packed cinder near the forge door.

**[l08-duskborn] Player:** /dm who leads the Duskborn?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 67w, 5.9s*

> Borla exhales sharply through her teeth before muttering under her breath—"Vexin, the bloody thief’s patience is wearing thin"—as she resumes hammering a horseshoe. The anvil’s rim rings with a sharp clang, sparks hissing against fresh coal.
> 
> A glint of something metallic skitters across the sooty floor near the crates—a stray coin, lost in the dim light. Borla doesn’t glance down; her fingers tighten on the hammer instead.
