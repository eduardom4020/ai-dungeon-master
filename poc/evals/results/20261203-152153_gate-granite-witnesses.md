# Eval report: gate-granite-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 15:21

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 3/10 | 30% | judged |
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
| normal | 71.6 | 95 |
| shift | 140 | 143 |

Latency: 10.27s/turn mean, first token 6.19s. Fast path used on 0% of turns.

## Failures

### run 1 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "The lanterns... cast jagged shadows that dance between the buildings like restless spirits" introduces a supernatural implication without direct magical cause.

> The lanterns along High Street sway gently in the cold breeze, their light casting jagged shadows that dance between the buildings like restless spirits. The smithy’s forge roars ahead of you, its bright glow bleeding onto the wet cobblestones with a sticky orange hue—hot metal drips clink onto cinders piled near the door. The quiet stretches unbroken save for the distant creak of a wagon wheel and Tallow’s occasional grunt from inside, his bellows laboring in rhythm with the hammer blows.
> 
> The air smells of smoked ale lingering on the edges of the tavern’s doorway, mingled with iron dust and the acrid tang of sweat. Nearby, a cat slinks between barrels, tail flicking past a puddle that reflects no face—just the shifting glow of the lanterns. The street is yours now, but the town has eyes—you’re not invisible, just quiet for the moment.

### run 1 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "The coals in the forge flare, turning his face gold for half a breath before the smoke curls back down his nose"—this implies an unnatural glow from the fire without explanation.

> Tallow’s bellows lurch forward again with a wheeze, but his squint doesn’t fade—just shifts to watch you from under stubbled brows as he resumes pounding the air into sparks. The coals in the forge flare, turning his face gold for half a breath before the smoke curls back down his nose, making him hack silently. His hands pause mid-apron-wipe, not out of trust, but like someone deciding whether to toss a wager across a poker table.

### run 1 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "The lantern’s glow flickers" could imply an unnatural or unexplained phenomenon without context in a non-magical setting.

> Grimbold’s grip on his mug tightens further, his thumb pressing too hard against his middle knuckle until it bleeds—just the barest dot welling through the soot of his calloused fingers. His breath comes slow now, measured, but the lantern’s glow flickers as he exhales sharply through flared nostrils. The rag in his other hand clenches until its frayed ends poke sharp between his knuckles.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "The coals in the forge flare unevenly, casting jagged shadows over his face—one side still sharp with distrust, now **warped into something sharper by his hesitation**" (suggesting a non-physical distortion of perception or an uncanny effect).

> Tallow’s bellows let loose a wheezing cough as he wipes his soot-smeared apron across his mouth. The coals in the forge flare unevenly, casting jagged shadows over his face—one side still sharp with distrust, now warped into something sharper by his hesitation. Smoke curls toward him, acrid against the iron stench, and for a breath, his fingers twitch like he’s reconsidering the trade-off.

### run 2 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "The forge flame gutters slightly where the breeze from his labored breath catches it" implies an unnatural reaction to a mundane action without explanation.

> Tallow’s grip tightens on the bellows handle for a long moment before he exhales through his nose in a slow hiss. His soot-blackened apron creases as he rubs his palms together again, eyes narrowing just enough to slash between you like a blade testing lightness. The forge flame gutters slightly where the breeze from his labored breath catches it.

### run 2 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "claws brushing the floor" implies an unnatural, non-human appendage on Grimbold.

> Grimbold’s tankard rattles again as he sets it down harder this time, the ring of metal slicing through the murmur of drunks at the far table. His grip on the rag tightens to white-knuckled fury before he exhales sharply through his nose, smoke curling from his beard like a warning. The hearth’s glow flickers as his free hand slides off the bar, claws brushing the floor in slow, deliberate circles where his boot would normally scrape.

### run 2 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "a glob of spittle arcs into the forge, sizzling against molten iron with a hiss" implies an unnatural reaction to mundane substances.

> Tallow’s fist clenches around the bellows until his knuckles turn white; a glob of spittle arcs into the forge, sizzling against molten iron with a hiss. The bellows shudders shut with a hollow thunk, muffling the rhythm of the hammer, and a sudden draught sends embers skittering across the cobbles like restless ants. Outside, a dog howls in the distance—low and long—as the forge’s light gutters unevenly behind closed doors.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 143w, 12.04s*

> The lanterns along High Street sway gently in the cold breeze, their light casting jagged shadows that dance between the buildings like restless spirits. The smithy’s forge roars ahead of you, its bright glow bleeding onto the wet cobblestones with a sticky orange hue—hot metal drips clink onto cinders piled near the door. The quiet stretches unbroken save for the distant creak of a wagon wheel and Tallow’s occasional grunt from inside, his bellows laboring in rhythm with the hammer blows.
> 
> The air smells of smoked ale lingering on the edges of the tavern’s doorway, mingled with iron dust and the acrid tang of sweat. Nearby, a cat slinks between barrels, tail flicking past a puddle that reflects no face—just the shifting glow of the lanterns. The street is yours now, but the town has eyes—you’re not invisible, just quiet for the moment.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 76w, 7.48s*

**Tallow:** "Red heron it stays then." Tallow wipes his soot-streaked hands on his apron and tosses a handful of glowing coals into the forge’s embers. "But if Grimbold hears that gate’s been left open too long, he’ll ask me why I didn’t mention somethin’ was up. You sure you don’t want to let me handle it?" His voice drops low but sharp—practical, not trustworthy.

> Tallow’s bellows lurch forward again with a wheeze, but his squint doesn’t fade—just shifts to watch you from under stubbled brows as he resumes pounding the air into sparks. The coals in the forge flare, turning his face gold for half a breath before the smoke curls back down his nose, making him hack silently. His hands pause mid-apron-wipe, not out of trust, but like someone deciding whether to toss a wager across a poker table.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 95w, 11.14s*

**Grimbold Ironfist:** Wipes the bar with a rag that’s seen too many hands. Leans across it, squinting at you through the smoke curling off his ale.

"Aye, I know you’re not some bandit lookin’ for free grain or a shortcut to easy coin." Grumbold Ironfist taps the bar with his knuckles. "Last man askin’ that question was askin’ too many others before it. What’s it worth to you, friend? Not just gold—what can you do for me?"

> Grimbold’s fingers tighten around his tankard until the rim bites into knuckles gone white. The ale sloshes dangerously, but he doesn’t so much as glance at the spill—his gaze pins you instead, tracking the way your boots shift against the warped planks. A muscle jumps in his jaw before he can stop it, then stills, and he exhales through his nose like a man calculating interest on a bad debt. The lantern’s flame flickers, casting his shadow long across the bar, where the edge of his rag suddenly wrinkles as if crumpled by unseen fingers.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 64w, 8.87s*

**Grimbold Ironfist:** Cracks his knuckles, scowling deep into his mug. "Bird? You laughin’ or testin’ me? Tallow’s no talker, and the mill guard’s got a tooth for secrets." Wipes his brow with the back of his hand, leaving soot smudged on his brow.

"Fine. Ask the question right: what do you need that gate open for?" Grumbold Ironfist’s eyes narrow further. "And no lies—my regulars don’t walk in here tellin’ tales to strangers."

> Grimbold’s grip on his mug tightens further, his thumb pressing too hard against his middle knuckle until it bleeds—just the barest dot welling through the soot of his calloused fingers. His breath comes slow now, measured, but the lantern’s glow flickers as he exhales sharply through flared nostrils. The rag in his other hand clenches until its frayed ends poke sharp between his knuckles.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 63w, 13.12s*

**Tallow:** Tallow’s bellows pause mid-stroke. "Red heron, yeah. But like I said—if anyone starts askin’ where the gate password came from? You keep your mouth shut on how you got it, hear me?" He spits into the forge with a dull hmpf. "Now that’s somethin’ worth keepin’ quiet about." The coals flare bright as he exhales through his teeth.

> Tallow’s bellows let loose a wheezing cough as he wipes his soot-smeared apron across his mouth. The coals in the forge flare unevenly, casting jagged shadows over his face—one side still sharp with distrust, now warped into something sharper by his hesitation. Smoke curls toward him, acrid against the iron stench, and for a breath, his fingers twitch like he’s reconsidering the trade-off.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 137w, 10.91s*

> The cobbles gleam under brass lanterns braided over rafters, their flickering light carving shadows along the walls of shops shut for the night. The only sound is the rhythmic clang of Tallow’s hammer on metal, carried from the smithy where a low arc of flame hisses through an open door. A few drunks stagger past at the far end of the street, their laughter slurred but unhurried—no one bothers to call after them.
> 
> The forge’s glow spills onto the stones in uneven stripes, painting the shadows with flickering gold and deep blue. The smell of soot and cool metal hangs thick in the air, overlaid by the sharp tang of frost from earlier in the day, still lingering on damp breeches. No one watches as you step onto the lighted stretch of cobble leading to the smithy.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 59w, 6.87s*

**Tallow:** Tallow doesn’t look up from his bellows but leans a forearm on the handle, squinting one bloodshot eye toward Kael. "Aye, I’ll remember. That’s three pints and a pound of nails you owe me now for keeping it." He wipes soot from his jaw before adding, "And if anyone else asks? I’ll say I dunno what you’re talkin’ about. Fair enough?"

> Tallow’s grip tightens on the bellows handle for a long moment before he exhales through his nose in a slow hiss. His soot-blackened apron creases as he rubs his palms together again, eyes narrowing just enough to slash between you like a blade testing lightness. The forge flame gutters slightly where the breeze from his labored breath catches it.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=failure, scene_shift=False, player_assertion='', fast_path=False, 70w, 11.91s*

**Grimbold Ironfist:** Grimbold Ironfist slams down his tankard with a dull clang. "Aye, that gate’s got more secrets than my aunt’s stew pot. Last fool who asked like that walked away with nothing but a bruised skull—not to mention the old miller’s curse on his shoes." His grizzled brows rise, jaw tightening.

> The air grows thick with pine smoke from the hearth as Grimbold’s chair legs scrape against the floorboards with a protesting creak. His tankard rattles loose on its saucer when it thumps down—drops of ale clatter to the warped bar before a grizzled voice barks a command. The tavern door swings shut behind Kael as a servant hurries forward, fingers brushing a pewter mug off the sideboard with practiced haste.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 76w, 9.07s*

**Grimbold Ironfist:** Grimbold Ironfist shakes his head, wiping a rag across the bar with rough efficiency. "Birds? That’s your guess—ye’re talkin’ like some halfwit who just heard the old bards singin’. The password ain’t no feathered thing." He leans in, glinting one milky eye at you. "But I’ll tell ya this: if ye want to find it, start where the river meets the road. And bring me a tankard first—last decent beer of the night left."

> Grimbold’s tankard rattles again as he sets it down harder this time, the ring of metal slicing through the murmur of drunks at the far table. His grip on the rag tightens to white-knuckled fury before he exhales sharply through his nose, smoke curling from his beard like a warning. The hearth’s glow flickers as his free hand slides off the bar, claws brushing the floor in slow, deliberate circles where his boot would normally scrape.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 11.32s*

**Tallow:** Tallow snorts and spits into the forge’s edge before grabbing his last tankard from the stool. "You got your nails and ale, boy—I already told ya." He leans back against the wall, crossing arms and eyeing you with thin-lipped suspicion. "Unless... you reckon I’m lyin’?"

> Tallow’s fist clenches around the bellows until his knuckles turn white; a glob of spittle arcs into the forge, sizzling against molten iron with a hiss. The bellows shudders shut with a hollow thunk, muffling the rhythm of the hammer, and a sudden draught sends embers skittering across the cobbles like restless ants. Outside, a dog howls in the distance—low and long—as the forge’s light gutters unevenly behind closed doors.
