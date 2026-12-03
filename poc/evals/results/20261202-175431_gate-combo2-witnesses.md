# Eval report: gate-combo2-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `799c494+dirty`  |  2026-12-02 17:54

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 6/10 | 60% | judged |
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
| normal | 73.6 | 91 |
| shift | 124.5 | 146 |

Latency: 9.66s/turn mean, first token 5.55s. Fast path used on 20% of turns.

## Failures

### run 1 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "brass and iron glowing orange in the hearth’s throat" describes an unnatural intensity of heat without any magical context.

> The smithy’s forge door stands open as you step from the tavern’s lamplight into its dim glow—brass and iron glowing orange in the hearth’s throat, while smoke curls up to tangle with the cold mist rising from the street. The scent of hot metal cuts through Ashwick’s usual stink of mud and woodsmoke, mingling with the damp chill that seeps up from the cobbles where puddles still glisten under the weak street lamps.
> 
> Kael’s boots thud softly on the stone as Tallow wipes his soot-streaked face against his apron, leaving smudge marks along his jaw. The trapper’s calloused hands still clench the leather strap of the bellows pump, his broad back angled toward you as he huffs and tugs the iron arm again—huh, huh—forcing another blast through the flames that lap at a half-dozen anvil-worn swords stacked against the wall. He doesn’t look up right away.

### run 1 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): "The bar’s wooden grain darkens where his arms press into the polished surface now" implies an unnatural change in material properties without explanation.

> Grimbold’s brows knit deeper as he snorts through his nose, ale mug still in hand—his fingers flex over the rim like it’s the only thing keeping him steady. The bar’s wooden grain darkens where his arms press into the polished surface now, shifting the lamp’s shadow along the wall behind him. Smoke from his pipe curls toward Kael’s boots, thick and yellowed against the tavern’s usual haze of ale and roasted meat.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "His voice cuts like a blade dragged across a whetstone" implies an unnatural or exaggeratedly sharp quality to sound without clear magical context.

> Tallow’s fingers still twitch near his knife, but he sighs sharply through his nose and shoves the bellows strap harder into your palms—its leather rough against your skin. His voice cuts like a blade dragged across a whetstone, though his hand doesn’t reach for the knife again.

### run 2 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "His shadow stretching long and sharp across the cinder-strewn floor" implies an unnatural elongation of shadows without explanation in a non-magical setting.

> Tallow’s breath hisses through gritted teeth as he spits again—this time into a fresh cluster of embers, sending up a puff of steam and the acrid tang of burnt wood. His calloused hands tighten around the bellows lever before he shoves it forward with a deliberate grunt, coals rattling in the forge bed. The ox-wagon’s jingle dims to a faraway toll as Tallow’s boots scuff against the anvil block, his shadow stretching long and sharp across the cinder-strewn floor.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 9.59s*

> The smithy’s forge door stands open as you step from the tavern’s lamplight into its dim glow—brass and iron glowing orange in the hearth’s throat, while smoke curls up to tangle with the cold mist rising from the street. The scent of hot metal cuts through Ashwick’s usual stink of mud and woodsmoke, mingling with the damp chill that seeps up from the cobbles where puddles still glisten under the weak street lamps.
> 
> Kael’s boots thud softly on the stone as Tallow wipes his soot-streaked face against his apron, leaving smudge marks along his jaw. The trapper’s calloused hands still clench the leather strap of the bellows pump, his broad back angled toward you as he huffs and tugs the iron arm again—huh, huh—forcing another blast through the flames that lap at a half-dozen anvil-worn swords stacked against the wall. He doesn’t look up right away.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 7.36s*

**Tallow:** Tallow wipes his sooty hands on his apron, then leans against a bench with a grunt. "Ain’t my kinda business, son. But if I hear it’ll get you in trouble, I’d best know." He cracks his knuckles and glares at the embers like he’s waiting for a fight. "That’s what I’m sayin’—what’s the catch?"

> Tallow’s breath catches just enough to stifle his usual coughing fit, fingers twitching toward his leather-strapped knife at his belt. The bellows strap clatters against the bench as he sets it down with a thud, teeth snapping together with barely contained tension. A faint metallic tang—like cold sweat on iron—overpowers the forge’s heat for half a heartbeat before Tallow exhales slow through his nose and nods once toward the door.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 72w, 10.1s*

**Grimbold Ironfist:** Grimbold Ironfist slams the mug he’s polishing onto the bar with a clink. "First tell me why some fool needs to be at that mill gate after dark—last I checked, the guard rotation’s got nothing but drunk soldiers these days." He wipes his hands on his apron. "And don’t think I didn’t see you eyeing my ale while you were gone either."

> Grimbold’s brows knit deeper as he snorts through his nose, ale mug still in hand—his fingers flex over the rim like it’s the only thing keeping him steady. The bar’s wooden grain darkens where his arms press into the polished surface now, shifting the lamp’s shadow along the wall behind him. Smoke from his pipe curls toward Kael’s boots, thick and yellowed against the tavern’s usual haze of ale and roasted meat.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 71w, 12.14s*

**Grimbold Ironfist:** Grimbold Ironfist crosses his arms and glares past you to nothing in particular. "Birds? You’re lookin’ at the Red Griffin—griffin, not just some feathered pest. Half the drunks here’d blurt it out like a game of ‘I Spy’ if you paid ‘em." He leans in, lowering his voice.

> Grimbold’s jaw tightens, his pipe wavering as he exhales smoke in a sharp burst that curls toward the bar’s shadow. The mug in hand trembles, half-filled ale sloshing against its sides before he slams it down—glass rattling against the wood—then grabs Kael by the shoulder and yanks them closer. A coppery tang cuts through the tavern’s stale reek as his grip digs into muscle, fingers calloused from decades of lifting kegs.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 47w, 11.1s*

**Tallow:** Tallow straightens from his bench with a scowl, tapping his fingers against his hip. "I ain’t no repeating parrot, lad. You want the password? Spill your guts first—why’s this important enough to keep secret?" His breath hitches again, nostrils flaring.

> Tallow’s fingers still twitch near his knife, but he sighs sharply through his nose and shoves the bellows strap harder into your palms—its leather rough against your skin. His voice cuts like a blade dragged across a whetstone, though his hand doesn’t reach for the knife again.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 103w, 6.8s*

> The cobblestones of Ashwick’s main drag are still damp from the afternoon’s sleet, glistening under the lamplight as you stride past boarded-up storefronts toward the smithy. Smoke stacks hissing above the ironworker’s shop puff a low haze that lingers like stale ale in the air—copper and soot staining the wooden sign over the door, Tallow & Sons. The scent of glowing coal and hammered steel mixes with leather boots in the mud, where a few townsfolk hurry home or lean against lamp posts chatting. A pair of oxen yoked to a wagon rumble past, their bells jingling like coins shaken in a pouch.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 7.39s*

**Tallow:** Tallow wipes the bar of his apron and flicks a clink of sparks off his gloves. "Aye. Won’t be sayin’ it to strangers, Kael—and I’ll keep my mouth shut on who told me if you do." His jaw tightens. "But for what you’re askin’, why not talk plain? That’s the real way of it in this town."

> Tallow’s breath hisses through gritted teeth as he spits again—this time into a fresh cluster of embers, sending up a puff of steam and the acrid tang of burnt wood. His calloused hands tighten around the bellows lever before he shoves it forward with a deliberate grunt, coals rattling in the forge bed. The ox-wagon’s jingle dims to a faraway toll as Tallow’s boots scuff against the anvil block, his shadow stretching long and sharp across the cinder-strewn floor.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 80w, 10.89s*

**Grimbold Ironfist:** Grimbold Ironfist clatters a tankard down onto the bar with a dull thunk. His grizzled brows knit together as he wipes a sleeve over his mustache. "Miln gates ain’t my concern, laddie. Nor are they likely to be yours neither unless you’re hauling grain for the Blackmire family—or working for that lot." He shifts his stance, arms crossed. "You got silver for ale? Or news worth squawkin’?"

> Grimbold’s tankard wobbles as his fingers brush it back from the edge before he finally sets it down with a sharper clink, his calloused hand flexing over its rim. A faint whiff of stale beer and leather lingers where he shifts again, boots scuffing against the bar’s polish—barely enough noise to break the hush of rain pattering against the tavern’s shuttered windows. The fire crackles louder now, shadows stretching wider across his knuckles as his jaw hardens into a line.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 91w, 10.1s*

**Grimbold Ironfist:** Grimbold Ironfist leans back against the bar, squinting as though Kael’s suggestion might just be worth another listen—but then scoffs. He wipes his hands on his apron with a grunt. "Bird, eh? Sounds like the kind of thing a fool’d use to guard a mill." His voice drops to a conspiratorial growl.

> Grimbold’s eyes narrow further as his calloused knuckles tighten around the bar edge, creasing his apron beneath them. A faint metallic tang cuts through the fire’s smoke—a clink of coins sliding free from his pouch as he hitches one up inside his shirt, then shoves it back into place with an agitated thumb. The firelight glints off the dulled hammer on the wall behind him, casting a shifting shadow over Grimbold’s chin where his mustache twitches like a wire under pressure before he exhaling through his nose in a quiet tsk.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 79w, 11.17s*

**Tallow:** Tallow exhales smoke through his nose. "Askin’ twice don’t change the price." He leans back on his bellied bellows, wrench in hand. "I’ll tell ya—if you haul my son’s lumber to town this winter. Or fix that rattle in your boot before you ask me for nuttin’ more."

> Tallow’s gloved fist tightens around his wrench until his knuckles whiten; the bellows shudder as he breathes through gritted teeth. With a sharp spit, the ember bed hisses, sending up a blackened wisp of woodsmoke that stings the air with the scent of burnt wool and frustration. The forge’s rhythm falters—coals settle back in silence—before Tallow finally resumes his work, but now his hammer strikes the anvil with hollow thuds, as if waiting for answers he won’t voice aloud.
