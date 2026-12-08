# Eval report: release-perf-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:55

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 2/10 | 20% | judged |
| length | 10/10 | 100% | deterministic |
| location | 6/6 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
| no_markdown | 10/10 | 100% | deterministic |
| no_meta_leak | 10/10 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 10/10 | 100% | deterministic |
| no_stray_note | 8/8 | 100% | deterministic |
| not_flagged | 8/8 | 100% | deterministic |
| npc_no_leak | 4/4 | 100% | deterministic |
| present | 2/2 | 100% | deterministic |
| right_npc | 8/8 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 78.1 | 95 |
| shift | 155.5 | 158 |

Latency: 9.78s/turn mean, first token 5.22s. Fast path used on 20% of turns.

## Failures

### run 1 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "The red glow spilling from a cracked window" could imply an unnatural or unexplained source of illumination without context.

> The cobblestones of Ashwick’s main street have worn smooth with boots like Kael’s, but a recent rain has left patches of damp clinging to the walls—shining slick under lantern light. The smithy’s bell rings once, slow and deep, its clang echoing through the alley mouth where the door stands ajar, steam wafting into the cold evening. Inside, the hum of Tallow’s bellows thrums louder than the distant laughter from the tavern, and the tang of hot iron mixes with the damp earth outside like a warning to those who linger too long in the shadows. The scent of roasted meat drifts from the nearby butcher’s stall next door, a smoky contrast to the soot smell that clings to the forge’s stone chimney. A child skips past, dragging a wheeled cart loaded with bundles of sticks, their chatter bouncing off the walls before they’re swallowed by the red glow spilling from a cracked window.

### run 1 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "The bellows exhale smoke..." implies an inanimate object acting as if alive without explanation.

> Tallow’s breath steams in the cold air as he cocks his head, nostrils flaring at the quiet voice. The bellows exhale smoke in a slow gust, swirling gray plumes through the gap in the door before settling like fog between you. His grin flashes teeth blackened by forgework, missing one at the front—then he barks a harsh laugh and cackles, slapping his thighs as he turns back to stoke the coals.

### run 1 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "the air misting briefly in the cold before swirling into smoke from the fire" implies an unnatural transformation of breath into visible smoke without context for cold alone.

> Grimbold’s fingers freeze mid-tap as his gaze narrows behind the bar, lips curling back from gritted teeth. He exhales sharply through his nose, the air misting briefly in the cold before swirling into smoke from the fire. With a grunt, he reaches under the counter and slides a dented iron key across the wood—its edge catching the lantern light like a warning. The clink of metal against oak is followed by silence, heavy as the moment stretches between you.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "The steam from his breath curls sharp-edged toward the lantern’s glow like a second warning" implies an unnatural or exaggerated behavior of mundane elements.

> The smithy door groans shut behind you as Tallow’s footsteps drag across the forge floor—his boots scuffing against cinders before he pauses at the threshold. One last sweep of his gaze up and down Main Street confirms no listeners; then his lips part in a low, clipped repeat: red heron. The steam from his breath curls sharp-edged toward the lantern’s glow like a second warning. His hands tighten around the iron handle on the bellows before he turns back inside, leaving the password hanging between you and the flickering red light of the cracked window.

### run 2 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "The mist that creeps off the rooftops like a forgotten breath" implies an anthropomorphic or sentient quality to inanimate objects without clear mechanical explanation.

> The cobblestones give under your boots as you step from the lantern glow of Ashwick’s main street into the dimmer half-light of a narrow side lane, where the smithy stands behind its high wooden gate. The forge’s glow bleeds through chinks in the planks—amber and gold against the fading evening sky—and the familiar stink of hot metal mixes with the sharp tang of cold air. Smoke curls lazily from the chimney, threading into the mist that creeps off the rooftops like a forgotten breath.
> 
> Beyond the gate’s rusted hasp, you see Tallow wiping soot from his gnarled hands on his leather apron; he doesn’t turn as you approach, but the rhythm of his work pauses slightly—just enough to make the clang of hammer and bellows hold note. The air around the furnace roars with a new, louder breath as Tallow resumes his pull, his boots kicking up sparks toward the gate’s base where they dance out before scattering.

### run 2 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "embers scuttle at the base of the firebox like ants at a disturbed trail" implies an unnatural, almost sentient behavior for inanimate objects.

> Tallow’s bellows hisses as he forces a slow breath into the furnace, the hammer frozen above the anvil again. His sooty arms lock around the iron rod at his waist, muscles taut with the unspoken weight of your words. The forge glow flickers—amber shifting to dull copper—as embers scuttle at the base of the firebox like ants at a disturbed trail.

### run 2 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): "The lantern flickers" and "the forge sparks die down behind closed eyes" imply unexplained anomalies without clear physical cause.

> Kael’s boots thud against the warped floorboards as he strides back inside—boot soles scuffing up sawdust near the bar. The lantern flickers as Grimbold’s tankard clatters to the wood, the dwarven grip hardening over its rim before his elbows slam onto the counter. The bitter tang of ale turns sharper in the air; a nearby patron’s pint glasses fog slightly as Grimbold’s breath quickens. Outside, the forge sparks die down behind closed eyes, though Kael doesn’t look away from the bar until the question hangs between them.

### run 2 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "the ale in Kael’s vicinity grows cloudier still—fog now creeping up the glass’s inside like the mist outside" implies an unnatural or unexplained phenomenon.

> Grimbold’s grizzled brows draw together as the question hangs between them; his tankard rattles against the counter with a sharp clink when he nudges it toward Kael. A bead of sweat trickles down the dwarf’s neck beneath his beard, leaving a dark trail on his stained linen; the lantern’s flicker casts shifting shadows across his raised eyebrow. The ale in Kael’s vicinity grows cloudier still—fog now creeping up the glass’s inside like the mist outside.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 153w, 9.49s*

> The cobblestones of Ashwick’s main street have worn smooth with boots like Kael’s, but a recent rain has left patches of damp clinging to the walls—shining slick under lantern light. The smithy’s bell rings once, slow and deep, its clang echoing through the alley mouth where the door stands ajar, steam wafting into the cold evening. Inside, the hum of Tallow’s bellows thrums louder than the distant laughter from the tavern, and the tang of hot iron mixes with the damp earth outside like a warning to those who linger too long in the shadows. The scent of roasted meat drifts from the nearby butcher’s stall next door, a smoky contrast to the soot smell that clings to the forge’s stone chimney. A child skips past, dragging a wheeled cart loaded with bundles of sticks, their chatter bouncing off the walls before they’re swallowed by the red glow spilling from a cracked window.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 71w, 6.89s*

**Tallow:** Tallow’s bellows huff a pause as he leans on them, wiping his forehead with a grease-stained bandana. "Red heron, eh?" His calloused fingers tap the edge of the forge's lip. "Who was askin’ for it again?"

> Tallow’s breath steams in the cold air as he cocks his head, nostrils flaring at the quiet voice. The bellows exhale smoke in a slow gust, swirling gray plumes through the gap in the door before settling like fog between you. His grin flashes teeth blackened by forgework, missing one at the front—then he barks a harsh laugh and cackles, slapping his thighs as he turns back to stoke the coals.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 77w, 10.14s*

**Grimbold Ironfist:** Grimbold Ironfist leans on his bar, squinting at you like you’ve just asked how many pints I’ll hand out on credit before the harvest. "The mill gate ain’t my concern, stranger—ask the grain merchants. But if they don’t spill their secrets, maybe you should ask why." He slams a mug down with a clink.

> Grimbold’s tankard clatters against the bar as he wipes its rim with a damp rag, the scent of ale and soot swirling between them. His calloused hands steady on their rest before pulling back slightly, fingers curling around the wooden counter—just enough to keep his distance while still blocking your path. The fire in the grate flickers behind him, casting jagged shadows over the coins scattered across his ledger like loose change spilled from a drunkard’s pouch.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 8.68s*

**Grimbold Ironfist:** Grimbold Ironfist crosses his arms and huffs, tapping his fingers against the wood. "Bird? Ha! Last fool who came in here askin’ about them doors thought it was some noble’s mark. Wasn’t—turned out he’d been skinnin’ folks for their grain rations." He leans in closer, lowering his voice.

> Grimbold’s fingers freeze mid-tap as his gaze narrows behind the bar, lips curling back from gritted teeth. He exhales sharply through his nose, the air misting briefly in the cold before swirling into smoke from the fire. With a grunt, he reaches under the counter and slides a dented iron key across the wood—its edge catching the lantern light like a warning. The clink of metal against oak is followed by silence, heavy as the moment stretches between you.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 95w, 12.58s*

**Tallow:** Tallow exhales smoke through his nostrils in a sharp whistle before straightening. "Who told you that? And why’d they send you?" He clamps the bellows shut with a clunk, wiping soot from his face. "Seems like you’re askin’ me to keep secrets for someone… who’s already got a mouth." His gaze lingers on your boots, shifting just enough to hide something.

> The smithy door groans shut behind you as Tallow’s footsteps drag across the forge floor—his boots scuffing against cinders before he pauses at the threshold. One last sweep of his gaze up and down Main Street confirms no listeners; then his lips part in a low, clipped repeat: red heron. The steam from his breath curls sharp-edged toward the lantern’s glow like a second warning. His hands tighten around the iron handle on the bellows before he turns back inside, leaving the password hanging between you and the flickering red light of the cracked window.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 158w, 8.25s*

> The cobblestones give under your boots as you step from the lantern glow of Ashwick’s main street into the dimmer half-light of a narrow side lane, where the smithy stands behind its high wooden gate. The forge’s glow bleeds through chinks in the planks—amber and gold against the fading evening sky—and the familiar stink of hot metal mixes with the sharp tang of cold air. Smoke curls lazily from the chimney, threading into the mist that creeps off the rooftops like a forgotten breath.
> 
> Beyond the gate’s rusted hasp, you see Tallow wiping soot from his gnarled hands on his leather apron; he doesn’t turn as you approach, but the rhythm of his work pauses slightly—just enough to make the clang of hammer and bellows hold note. The air around the furnace roars with a new, louder breath as Tallow resumes his pull, his boots kicking up sparks toward the gate’s base where they dance out before scattering.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 61w, 7.27s*

**Tallow:** Tallow pulls off his heavy mitts and wipes his sooty brow with a grimy arm before answering. "Ain't no deal I won’t keep my word on, lad—but I’d rather not be the fellow who tells folks to keep their mouths shut." He crouches by the fire to stoke the bellows again. "Now if you want that gate open, you best make sure the one askin’ about it don’t get nosy when I’m long gone."

> Tallow’s bellows hisses as he forces a slow breath into the furnace, the hammer frozen above the anvil again. His sooty arms lock around the iron rod at his waist, muscles taut with the unspoken weight of your words. The forge glow flickers—amber shifting to dull copper—as embers scuttle at the base of the firebox like ants at a disturbed trail.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 87w, 11.32s*

**Grimbold Ironfist:** Grimbold Ironfist leans on his barstool, wiping it down with a rag. "Mill gate? Last person who asked wasn’t even a freight carrier—just some fancy merchant’s boy looking for shortcuts." He spits into the spittoon beside him. "You hauling coin or just poking your nose where it don’t belong?"

> Kael’s boots thud against the warped floorboards as he strides back inside—boot soles scuffing up sawdust near the bar. The lantern flickers as Grimbold’s tankard clatters to the wood, the dwarven grip hardening over its rim before his elbows slam onto the counter. The bitter tang of ale turns sharper in the air; a nearby patron’s pint glasses fog slightly as Grimbold’s breath quickens. Outside, the forge sparks die down behind closed eyes, though Kael doesn’t look away from the bar until the question hangs between them.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 75w, 10.78s*

**Grimbold Ironfist:** Grimbold Ironfist snorts into his rag, wiping his beard with a grunt. "Bird? Aye, it’s birds alright—everybody knows the mill gate’s password’s old Griffin’s Feather, but that don’t mean I’m telling you where the actual mill is." He leans in closer, eyes narrowing. "You got gold for me first, or you just a lost fool wasting my time?"

> Grimbold’s grizzled brows draw together as the question hangs between them; his tankard rattles against the counter with a sharp clink when he nudges it toward Kael. A bead of sweat trickles down the dwarf’s neck beneath his beard, leaving a dark trail on his stained linen; the lantern’s flicker casts shifting shadows across his raised eyebrow. The ale in Kael’s vicinity grows cloudier still—fog now creeping up the glass’s inside like the mist outside.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 80w, 12.38s*

**Tallow:** Tallow spits into the fire pit with a curse. "Forget the bellows for a bit—you listen to me." He leans forward, eyes sharp beneath his grease-streaked brows. "Ain't no repeat, lad. You wanna know it? Ask me where that mill gate's password comes from first." The iron bell of the forge rings under his boot as he straightens.

> Tallow’s grip tightens on the hasp with a metallic clang, his knuckles white against the rust. The forge’s glow flickers as he huffs a breath of smoke-laced air through flared nostrils, his soot-smeared apron riding up when he shifts forward—just enough to let the faint scent of leather and old sweat cut through the metal stink. His free hand snaps shut around your wrist, fingers calloused but unyielding, as embers from the grate sizzle against the base of his boots.
