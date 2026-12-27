# Eval report: judge-final-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:29

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 7/10 | 70% | judged |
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
| normal | 66.1 | 142 |
| shift | 121.5 | 122 |

Latency: 10.21s/turn mean, first token 6.1s. Fast path used on 20% of turns.

## Failures

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "a shadow slithers past the lanterns, too quick to name" implies unnatural movement without explanation.

> Tallow’s bellows pump clicks into silence with an abrupt thud. His grin vanishes behind the rag scraping his face—once, twice. The forge’s firelight flares unevenly as he mutters under his breath, the words soft but clear through the hammer’s usual rhythm, now gone.
> 
> The door latch jingles above you as it settles, and outside, a shadow slithers past the lanterns, too quick to name. Tallow’s eyes flick toward the street before darting back down, where soot dusts his calloused fingers and clings to his boots.

### run 2 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "The glow of the forge flickers as he freezes—its wings rattling into silence" implies a crow’s wings moving without physical cause (no bird shown) and no explanation for the sound.

> Tallow’s bellows shudder in mid-squeeze, his breath ragged. The glow of the forge flickers as he freezes—his knuckles turning white on the handle. A crow caws sharply from above, its wings rattling into silence.

### run 2 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "The crow above lets out another sharp caw—this time, a sound of warning" implies an unusual or ominous behavior from an animal without clear cause.

> Tallow’s hammer clatters onto the anvil with an unpleasant thunk. His bellows collapse with a hiss, smoke curling toward the ceiling in uneven plumes. The crow above lets out another sharp caw—this time, a sound of warning.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 122w, 10.12s*

> The cobbles under your boots hum with uneven steps—old leather soles against worn stone. Ashwick’s street glows dimly from lanterns strung between weathered buildings, their golden pools cutting through the thickening dusk. The scent of iron and damp wood rises here, thickened by a trace of smoke that clings to the air like a lingering question. At the end of the lane stands the smithy: its wide forge doors hang open, spilling rust-red light across the road and casting long shadows where the last light fades into twilight.
> 
> The bell above the door jingles faintly as you pass—no one answers it yet. The hammers inside strike once, twice, an iron rhythm that steadies against the town’s usual murmur of voices fading out.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 49w, 8.22s*

**Tallow:** Tallow spits on his palm and wipes a streak from the bellows handle. "Ain’t my secret to keep—just askin’ what it is again, ya mean?" He leans against the bar, grinning crooked through missing teeth.

> Tallow’s ears twitch toward your whisper—barely—but his fingers tighten on the bellows handle. His grin doesn’t falter, but the hammering inside the forge speeds up, drowning out any response. A glob of soot flakes from the chimney flap above him and lands in the cinders with a soft clink.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 142w, 13.31s*

**Grimbold Ironfist:** Grimbold Ironfist leans on the bar, wiping it hard enough to make the wood creak. "Asking ain’t gettin’ you nothin’—what’s in it for me?"

> The oak door of the Red Griffin groans shut behind you with a whisper. Grimbold’s fingers pause halfway through polishing the bar, his knuckles tightening for half a heartbeat before he returns to motioning steady circles into the wood. His stubbled jaw tightens as his gaze snaps toward the street—past the door—where a thin trickle of people still linger in the fading light, their shadows elongating.
> 
> A distant whistle cuts through the dusk—low and rough, not belonging to the tavern’s usual crowd. The forge door’s chain clanks once against its bracket as someone steps out into the lane. Grimbold’s free hand grips the bar harder, creaking its support beam with the effort. His eyes dart between you and the street, holding still, unblinking. The air smells suddenly sharper of pipe tobacco smoke and damp wool—like a man who spent too long outside.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 64w, 7.99s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs, spitting a wad of tobacco onto the floor. "Bird? Last guy askin’ about that got his head cracked for nothin’. Told ‘im they don’t teach birds to whistle like men round these parts."

> Grimbold’s knuckles whiten where they clutch the bar, his grip shifting against the grain. A slow exhale escapes him through flattened lips—huff—before the forge’s hammering booms louder next door. His stubble bristles in the dim light, each creak of the wood beneath his weight a warning against asking further. The pipe tobacco scent thickens, sharp enough to taste on the back of your throat.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 85w, 15.33s*

**Tallow:** Tallow exhales through his nose, fingers stilling on the bellows pump for half a beat. "Well now—red heron, huh?" He cackles low, wiping sweat from his brow with a dirty rag. "Go on, get outta here before Grimbold hears you askin’."

> Tallow’s bellows pump clicks into silence with an abrupt thud. His grin vanishes behind the rag scraping his face—once, twice. The forge’s firelight flares unevenly as he mutters under his breath, the words soft but clear through the hammer’s usual rhythm, now gone.
> 
> The door latch jingles above you as it settles, and outside, a shadow slithers past the lanterns, too quick to name. Tallow’s eyes flick toward the street before darting back down, where soot dusts his calloused fingers and clings to his boots.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 121w, 9.91s*

> The street slopes gently away from the Red Griffin’s lantern-lit doorway, its cobblestones worn damp underfoot. A cold wind hisses through empty stalls—tattered burlap and rusted hooks still dangling where vegetables rotted days ago. The smithy looms ahead, its forge glowing amber between the blackened frames of the shopfront’s windows, smoke curling in lazy spirals toward the frosted eaves.
> 
> The clatter of metal on anvil rings before you step closer, punctured by Tallow’s low whistle as he pumps the bellows—whuff-puff, whuff—through the half-open door. A scent of hot iron and wet wool lingers near the threshold, mingling with the sour tang of river mud from the alley beside it. The only other sound is a crow cawing from the rafters above.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 34w, 7.28s*

**Tallow:** Tallow spits into his palm and rubs it on the handle of his hammer. "I’ll keep my mouth shut—unless you ask me, then I’ll remind you of that gate like a dog with a bone." He leans against the bellows, exhaling smoke like a slow joke.

> Tallow’s bellows shudder in mid-squeeze, his breath ragged. The glow of the forge flickers as he freezes—his knuckles turning white on the handle. A crow caws sharply from above, its wings rattling into silence.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 61w, 11.09s*

**Grimbold Ironfist:** Grimbold Ironfist wipes down a tankard then barks, "Ain’t for askin’, that’s for sure—who’s asking about our mill gate?" He crosses his arms and scowls over the bar.

> Grimbold’s tankard clinks in its saucer as he sets it down. His calloused hand creeps toward Kael’s shoulder before pulling back sharp—just a brush of rough palm. The air stills between them, thick with the scent of old wood and unwashed wool from patrons deeper in the tavern. A fire crackles faintly behind Grimbold, its embers dimmed by the sudden hush.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 57w, 7.7s*

**Grimbold Ironfist:** Grimbold Ironfist snorts and shakes his head, muttering, "Birds fly, lad—not good enough for us millfolk."

> Grimbold’s knuckles whiten around the tankard rim. His free hand suddenly clamps onto Kael’s wrist, fingers digging—not to hold, but to warn. The metal band of his hammer ring catches the firelight as he hunches closer, his beard reeking sharp with ale and sweat. A floorboard creaks behind them; a customer chuckles too loud before falling silent.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 37w, 11.2s*

**Tallow:** Tallow’s hammer freezes mid-swing as his jaw tightens. "Red heron—again? You’re sure there ain’t sumpin’ better to keep ya busy than haulin’ water uphill in a sieve?" The bellows groan under his grip.

> Tallow’s hammer clatters onto the anvil with an unpleasant thunk. His bellows collapse with a hiss, smoke curling toward the ceiling in uneven plumes. The crow above lets out another sharp caw—this time, a sound of warning.
